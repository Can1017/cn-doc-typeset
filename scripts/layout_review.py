"""Bounded pagination trials and side-by-side document previews."""

import re
from collections import Counter
from pathlib import Path
from unicodedata import normalize

import pymupdf
from pdf_audit import audit, internal_page, visible_links


def metrics(path):
    report = audit(path)
    warnings = [item for row in report["pages"] for item in row["warnings"]]
    short = "正文较短，检查分页"
    soft = {"页末可能有孤立标题", short, "检查伪代码是否跨页"}
    score = (
        sum(w not in soft for w in warnings),
        sum(w in soft and w != short for w in warnings),
        warnings.count(short),
        report["total"],
    )
    return score, report


def table_headers(page, lines):
    """Recognize a row between two full-width rules; keep its text and column positions."""
    bars = sorted(
        {
            round(r.y0)
            for obj in page.get_drawings()
            if (r := obj["rect"]).height < 2 and r.width > page.rect.width * 0.5
        }
    )
    for start, end in zip(bars, bars[1:]):
        if not 10 <= end - start <= 45:
            continue
        cells = [
            (i, round(x), text)
            for i, (x, center, text) in enumerate(lines)
            if start < center < end and text
        ]
        if len({x for _, x, _ in cells}) >= 2:
            yield tuple((x, t) for _, x, t in cells), [i for i, _, _ in cells]


def body(path):
    """Ignore changed TOC folios only for a complete, verified sequence of jumps."""
    with pymupdf.open(path) as doc:
        outline = [
            (level, re.sub(r"\s+", "", title), page)
            for level, title, page in doc.get_toc()
            if level <= 3
        ]
        names = doc.resolve_names()
        parts, images, rows, links = [], [], [], []
        prior = set()
        repeats = []
        for page in doc:
            page_lines = []
            offset = len(parts)
            jumps = []
            for link in visible_links(page):
                dest = internal_page(link, names, len(doc))
                links.append((link["kind"], link.get("uri"), bool(dest)))
                if dest:
                    rect = link["from"]
                    jumps.append(((rect.y0 + rect.y1) / 2, dest))
            lines = page.get_text(
                "dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES
            )["blocks"]
            for line in (line for block in lines for line in block.get("lines", [])):
                _, y, _, bottom = line["bbox"]
                text = "".join(span["text"] for span in line["spans"])
                if bottom <= page.rect.height * 0.08 or y >= page.rect.height * 0.92:
                    continue
                raw = re.sub(r"\s+", "", text)
                match = re.fullmatch(r"(.+?)\.{4,}\u2060?(\d+)", raw)
                if match and outline:
                    destinations = [
                        dest for center, dest in jumps if y <= center <= bottom
                    ]
                    if len(destinations) == 1:
                        rows.append(
                            (len(parts), match[1], int(match[2]), destinations[0])
                        )
                page_lines.append((line["bbox"][0], (y + bottom) / 2, raw))
                parts.append(raw)
            current = set()
            for signature, indices in table_headers(page, page_lines):
                current.add(signature)
                if indices[0] == 0 and signature in prior:
                    # Pagination can move an identical continuation header. Still
                    # compare every occurrence, independently of its position.
                    repeats.append(signature)
                    for i in indices:
                        parts[offset + i] = ""
            prior = current
            images.extend(img["digest"] for img in page.get_image_info(hashes=True))
        if (
            rows
            and len(rows) == len(outline)
            and all(
                target == physical
                and printed == physical - outline[0][2] + 1
                and normalize("NFKC", title).endswith(normalize("NFKC", heading))
                for (_, title, printed, target), (_, heading, physical) in zip(
                    rows, outline
                )
            )
        ):
            for index, title, _, _ in rows:
                parts[index] = title
        return "".join(parts), images, links, [entry[:2] for entry in outline], repeats


def balance(pdf, compile_trial, gentle_trial=None):
    score, report = metrics(pdf)
    if not any(score[:3]):
        return False

    def risks(data):
        return Counter(w for row in data["pages"] for w in row["warnings"])

    candidate = Path(pdf).with_name("trial.pdf")
    for name, render in (("轻度", gentle_trial), ("紧凑", compile_trial)):
        if render is None:
            continue
        render(candidate)
        new_score, trial = metrics(candidate)
        if new_score >= score or trial["total"] > report["total"]:
            reason = "评分或页数未改善"
        elif not risks(trial) <= risks(report):
            reason = "出现新增风险"
        elif (
            trial["internal_links"] < report["internal_links"]
            or trial["links"] < report["links"]
        ):
            reason = "链接减少"
        elif body(pdf) != body(candidate):
            reason = "正文、图像、链接或大纲存在差异"
        else:
            candidate.replace(pdf)
            print(f"分页优化通过（{name}）  {report['total']} → {trial['total']} 页")
            return True
        print(f"{name}试排未采用，{reason}")
    print("分页试排未能确认改善，保留原版")
    return False


def balance_word(docx, pdf, render):
    from docx import Document
    from docx.shared import Pt

    candidate = docx.with_name("compact.docx")

    def compile_trial(path):
        doc = Document(docx)
        for style in (
            "Normal",
            "First Paragraph",
            "Body Text",
            "Heading 1",
            "Heading 2",
            "Heading 3",
        ):
            if style not in doc.styles:
                continue
            fmt = doc.styles[style].paragraph_format
            for key in ("space_before", "space_after"):
                gap = getattr(fmt, key)
                if gap and gap.pt >= 4:
                    setattr(fmt, key, Pt(gap.pt * 0.75))
        doc.save(candidate)
        render(candidate, path)

    if balance(pdf, compile_trial):
        candidate.replace(docx)


def gallery(target, variants, page_number, render):
    # Draw thumbnails from actual pages with a common scale and labeled gutters.
    cols = min(3, len(variants))
    rows = (len(variants) + cols - 1) // cols
    with pymupdf.open() as sheet:
        page = sheet.new_page(width=cols * 340, height=rows * 490)
        page.draw_rect(page.rect, fill=(0.93, 0.94, 0.96), color=None)
        for index, variant in enumerate(variants):
            x, y = index % cols * 340, index // cols * 490
            path, caption = render(index, variant)
            with pymupdf.open(path) as src:
                if page_number > len(src):
                    raise ValueError(f"{variant} 只有 {len(src)} 页")
                page.insert_text(
                    (x + 16, y + 25),
                    f"{index + 1:02d}   {caption}",
                    fontname="hebo",
                    fontsize=14,
                    color=(0.1, 0.2, 0.32),
                )
                page.insert_text(
                    (x + 260, y + 24), f"{page_number} / {len(src)}", fontsize=11
                )
                box = pymupdf.Rect(x + 16, y + 37, x + 324, y + 474)
                page.draw_rect(box, fill=(1, 1, 1), color=None)
                page.show_pdf_page(box, src, page_number - 1)
        png = page.get_pixmap(matrix=pymupdf.Matrix(2, 2)).tobytes("png")
        with target.open("xb") as out:
            out.write(png)

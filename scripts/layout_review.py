"""Bounded pagination trials and side-by-side document previews."""

import re
from collections import Counter
from pathlib import Path

import pymupdf
from pdf_audit import audit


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


def body(path):
    # Exclude running heads/feet and whitespace introduced by line wrapping.
    with pymupdf.open(path) as doc:
        parts = []
        for page in doc:
            for x, y, _, bottom, text, *_ in page.get_text("blocks"):
                if bottom > page.rect.height * 0.08 and y < page.rect.height * 0.92:
                    parts.append(re.sub(r"\s+", "", text))
        return "".join(parts), sum(len(p.get_image_info()) for p in doc)


def balance(pdf, compile_trial):
    score, report = metrics(pdf)
    if not any(score[:3]):
        return
    candidate = Path(pdf).with_name("trial.pdf")
    compile_trial(candidate)
    new_score, trial = metrics(candidate)

    def risks(data):
        return Counter(w for row in data["pages"] for w in row["warnings"])

    if (
        new_score < score
        and risks(trial) <= risks(report)
        and trial["total"] <= report["total"]
        and trial["internal_links"] >= report["internal_links"]
        and trial["links"] >= report["links"]
        and body(pdf) == body(candidate)
    ):
        candidate.replace(pdf)
        print(f"分页优化通过  {report['total']} → {trial['total']} 页")
        return True
    else:
        print("分页试排未能确认改善，保留原版")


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

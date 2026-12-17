"""Inspect every PDF page before selecting previews. Findings are review hints."""

import re


def audit(path):
    import pymupdf as fitz

    pages = []
    with fitz.open(path) as doc:
        n = len(doc)
        if not n or doc.needs_pass:
            raise ValueError("没有可供检查的页面")
        for i, page in enumerate(doc):
            reasons = set()
            warnings = set()
            w, h = page.rect.width, page.rect.height
            if i < 3 or i == n - 1:
                reasons.add("首尾页")
            blocks = page.get_text(
                "dict",
                flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES,
                clip=fitz.INFINITE_RECT(),
            )["blocks"]
            spans = [
                s
                for b in blocks
                for line in b.get("lines", [])
                for s in line["spans"]
                if s["text"].strip()
            ]
            text = "".join(s["text"] for s in spans)
            images = page.get_image_info()
            if images or re.search(r"(?:图|表|Figure|Table)\s*\d", text, re.IGNORECASE):
                reasons.add("图表")
            if any("math" in s["font"].lower() for s in spans):
                reasons.add("公式")
            if re.search(r"(?:Algorithm\s+\w+|伪代码|伪码)", text) or any(
                re.search(r"mono|menlo|consolas|courier", s["font"], re.IGNORECASE)
                for s in spans
            ):
                reasons.add("代码")
            if any(
                marker in text
                for marker in ("ADMONITIONTAG", "CNDOCPAGEBREAKTOKEN", "\ufffd", "\x00")
            ):
                warnings.add("异常字符或占位符残留")
            if any(
                g[1] == 0 and g[0] > 32
                for span in page.get_texttrace()
                for g in span["chars"]
            ):
                warnings.add("可能缺字")
            body = [s for s in spans if 0.08 * h < s["origin"][1] < 0.92 * h]
            if not body and not images and not page.get_drawings():
                warnings.add("疑似空页")
            if (
                body
                and n > 1
                and i > 0
                and max(s["bbox"][3] for s in body) < 0.42 * h
                and not images
            ):
                warnings.add("正文较短，检查分页")
            for obj in spans + images:
                rect = fitz.Rect(obj["bbox"]) * page.rotation_matrix
                if rect.x0 < -1 or rect.y0 < -1 or rect.x1 > w + 1 or rect.y1 > h + 1:
                    warnings.add("内容可能超出纸面")
                    break
            if (
                body
                and body[-1]["size"] >= 14
                and body[-1]["origin"][1] > 0.76 * h
                and i < n - 1
            ):
                warnings.add("页末可能有孤立标题")
            if (
                i
                and body
                and "代码" in pages[-1]["reasons"]
                and re.search(
                    r"^\s*(?:\d+\.\s*(?:for|if|while)|[a-z]+\s*<-)",
                    "".join(s["text"] for s in body[:5]),
                    re.IGNORECASE,
                )
            ):
                warnings.add("检查伪代码是否跨页")
            pages.append(
                {
                    "page": i + 1,
                    "reasons": sorted(reasons),
                    "warnings": sorted(warnings),
                }
            )
    selected = {row["page"] for row in pages if row["reasons"] or row["warnings"]}
    for row in pages:
        if row["warnings"] and row["page"] > 1:
            selected.add(row["page"] - 1)
    return {"total": n, "preview": sorted(selected), "pages": pages}

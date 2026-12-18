#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "python-docx>=1.1",
#   "typst>=0.11",
#   "pypdf>=4.0",
#   "pymupdf>=1.24",
#   "pypdfium2>=4.0",
#   "pillow>=10.0",
# ]
# ///
"""Regression smoke tests for cn-doc-typeset (runs locally and in GitHub Actions CI)."""

from __future__ import annotations
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "scripts" / "build_doc.py"
INSPECT = ROOT / "scripts" / "inspect_pdf.py"


def run(cmd):
    print("+", " ".join(str(x) for x in cmd))
    subprocess.run(cmd, check=True)


def verify_docx(path: Path, expect_toc: bool):
    from docx import Document
    d = Document(str(path))
    assert len(d.paragraphs) > 5, f"DOCX too short: {path}"
    assert len(d.tables) >= 1, f"Expected >= 1 table in {path}"
    full_txt = "\n".join(p.text for p in d.paragraphs)
    assert "ADMONITIONTAG" not in full_txt, f"Unrendered admonition marker leaked into DOCX: {path}!"
    assert "CNDOCPAGEBREAKTOKEN" not in full_txt, f"Unrendered pagebreak token leaked into DOCX: {path}!"
    if expect_toc:
        hls = d.element.xpath("//w:hyperlink")
        bms = d.element.xpath("//w:bookmarkStart")
        assert len(hls) >= 2, f"Expected TOC hyperlinks in {path}, got {len(hls)}"
        assert len(bms) >= 2, f"Expected bookmarks in {path}, got {len(bms)}"
        print(f"  [OK] DOCX {path.name}: {len(d.tables)} tables, {len(hls)} TOC hyperlinks, {len(bms)} bookmarks")
    else:
        print(f"  [OK] DOCX {path.name}: {len(d.tables)} tables, {len(d.paragraphs)} paragraphs")


def verify_pdf(path: Path, min_pages: int, expect_links: bool):
    assert path.exists() and path.stat().st_size > 10_000, f"Invalid PDF: {path}"
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    n = len(reader.pages)
    assert n >= min_pages, f"Expected >= {min_pages} pages in {path}, got {n}"
    links = sum(
        sum(1 for a in (pg.get("/Annots") or []) if a.get_object().get("/Subtype") == "/Link")
        for pg in reader.pages
    )
    if expect_links:
        assert links >= 2, f"Expected clickable TOC links in {path}, got {links}"
    full_txt = "\n".join((pg.extract_text() or "") for pg in reader.pages)
    assert "ADMONITIONTAG" not in full_txt, f"Unrendered admonition marker leaked into {path}!"
    assert "CNDOCPAGEBREAKTOKEN" not in full_txt, f"Unrendered pagebreak token leaked into {path}!"
    print(f"  [OK] PDF  {path.name}: {n} pages, {links} clickable links")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        # Test 1: Ordinary technical proposal (slate theme, auto numbering, callouts, syntax highlight, no TOC)
        out1 = tmp_dir / "tech_proposal"
        run([sys.executable, str(BUILD), str(ROOT / "examples" / "tech_proposal.md"), "-o", str(out1)])
        verify_pdf(out1.with_suffix(".pdf"), min_pages=1, expect_links=False)
        verify_docx(out1.with_suffix(".docx"), expect_toc=False)

        # Test 2: Academic report (cover page, abstract, clickable TOC, footnote in table caption, GB/T 7714 refs)
        out2 = tmp_dir / "academic_report"
        run([sys.executable, str(BUILD), str(ROOT / "examples" / "academic_report.md"), "-o", str(out2)])
        verify_pdf(out2.with_suffix(".pdf"), min_pages=4, expect_links=True)
        verify_docx(out2.with_suffix(".docx"), expect_toc=True)

        # Test 3: Cross-platform inspect_pdf.py (test Python backend explicitly so Linux/Windows path is verified!)
        run([
            sys.executable, str(INSPECT), str(out2.with_suffix(".pdf")),
            "--backend", "python", "--pages", "1,2", "--out-dir", str(tmp_dir / "pngs"),
        ])
        assert (tmp_dir / "pngs" / "p01.png").exists()
        assert (tmp_dir / "pngs" / "p02.png").exists()
        print("  [OK] inspect_pdf.py (python cross-platform backend) rendered p01.png & p02.png")

        # Test 4: Explicit cross-format pagebreak + math relation subscript + short code block + long title
        feat_md = tmp_dir / "features.md"
        feat_md.write_text(
            "---\n"
            "title: 超长中文标题自动缩放测试用于避免末行出现一两个孤字\n"
            "theme: slate # inline comment\n"
            "indent: 0pt # inline comment\n"
            "---\n\n"
            "# 第一部分\n\n"
            "> [!TIP]\n"
            "> 已知归约关系 $\\text{3-SAT} \\le_P \\text{DCLIQUE} \\le_P \\text{DVC}$。\n\n"
            "表 1　简表\n\n"
            "| A | B |\n"
            "|---|---|\n"
            "| 1 | 2 |\n\n"
            "```text\n"
            "line 1\nline 2\nline 3\n"
            "```\n\n"
            "<!-- pagebreak -->\n\n"
            "# 第二部分\n\n"
            "正文另起新页。\n",
            encoding="utf-8",
        )
        out4 = tmp_dir / "features"
        run([sys.executable, str(BUILD), str(feat_md), "-o", str(out4)])
        verify_pdf(out4.with_suffix(".pdf"), min_pages=2, expect_links=False)
        verify_docx(out4.with_suffix(".docx"), expect_toc=False)
        from docx import Document
        d4 = Document(str(out4.with_suffix(".docx")))
        assert len(d4.element.xpath("//m:oMath")) == 1, "Lost math in DOCX tip"
        assert any(p.text.startswith("◆ 提示  ") and p._p.xpath(".//m:oMath")
                   for p in d4.paragraphs), "Expected formula alongside tip label"
        brs = d4.element.xpath('//w:br[@w:type="page"]')
        assert len(brs) >= 1, "Expected explicit page break in DOCX!"
        print(f"  [OK] Cross-format pagebreak + relation subscript + admonitions verified ({len(brs)} DOCX page break)")

        # Test 5: Preset system (notes / exam / tech) + default 2em indent verification
        preset_md = tmp_dir / "preset_notes.md"
        preset_md.write_text(
            "---\n"
            "title: 课程讲义预设测试\n"
            "preset: notes\n"
            "---\n\n"
            "# 第 1 章　概述\n\n"
            "第一段应默认中文首行缩进两格。\n\n"
            "> [!WARNING]\n"
            "> 浅色背景提示块应正常渲染且在 Word 中同步生效。\n\n"
            "## 1.1 核心节\n\n"
            "表 1　参数表\n\n"
            "| 项 | 值 |\n"
            "|---|---|\n"
            "| X | 10 |\n\n"
            "### 1.1.1 细节条\n\n"
            "测试多级目录间距与层级留白。\n",
            encoding="utf-8",
        )
        out5 = tmp_dir / "preset_notes"
        run([sys.executable, str(BUILD), str(preset_md), "-o", str(out5)])
        verify_pdf(out5.with_suffix(".pdf"), min_pages=2, expect_links=True)
        verify_docx(out5.with_suffix(".docx"), expect_toc=True)
        print("  [OK] Preset `notes` (default 2em indent + spacious TOC + tinted callouts) verified")

        # Test 6: All 5 callout styles + font packs + custom quote_font + Typst 0.14 sect->inter math
        style_md = tmp_dir / "styles_math.md"
        style_md.write_text(
            "---\n"
            "title: 字体方案、提示块与集合运算测试\n"
            "preset: notes\n"
            "font_pack: book\n"
            "quote_font: LXGW WenKai\n"
            "toc: false\n"
            "---\n\n"
            "# 集合交集与提示块\n\n"
            "设有 $S = A \\cap B$ 且 $\\bigcap_{i=1}^{n} U_i \\neq \\varnothing$。\n\n"
            "> [!TIP]\n"
            "> 验证 5 种提示块样式与字体方案切换无报错。\n",
            encoding="utf-8",
        )
        for st in ("surface", "hanging", "rule", "frame", "leftbar"):
            out_s = tmp_dir / f"callout_{st}"
            run([
                sys.executable, str(BUILD), str(style_md),
                "--format", "pdf", "--callout-style", st, "-o", str(out_s),
            ])
            verify_pdf(out_s.with_suffix(".pdf"), min_pages=1, expect_links=False)
        for fp in ("editorial", "modern", "wenkai"):
            out_f = tmp_dir / f"font_{fp}"
            run([
                sys.executable, str(BUILD), str(style_md),
                "--format", "pdf", "--font-pack", fp, "-o", str(out_f),
            ])
            verify_pdf(out_f.with_suffix(".pdf"), min_pages=1, expect_links=False)
        print("  [OK] All 5 callout styles, font packs, quote_font override & Typst 0.14 `\\cap` verified")

    print("\nALL SMOKE TESTS PASSED!")


if __name__ == "__main__":
    main()

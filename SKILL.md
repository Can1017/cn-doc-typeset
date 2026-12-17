---
name: cn-doc-typeset
description: >-
  Typeset clean, publication-grade Chinese and bilingual Markdown documents into
  high-precision PDF (via Pandoc + Typst) and synced Word (.docx) files. Use
  whenever the user wants to write, polish, format, or export any formal or
  semi-formal document — including ordinary reports, technical proposals,
  project memos, manuals, course reports, or academic theses — with clean
  typography, 1.5x line spacing, standard three-line tables, LaTeX math,
  high-res figures, optional clickable TOC, and visual page verification.
---

# Chinese & Bilingual Clean Document Typesetting (`cn-doc-typeset`)

Turn any clean Markdown file into an airy, publication-grade **PDF** (Pandoc → Typst) and synced **Word (`.docx`)** document. Works equally well for **ordinary documents** (tech proposals, memos, manuals, project summaries — no forced abstract, TOC, or references) and **long reports / academic papers** (optional Abstract, clickable TOC, Roman/Arabic dual pagination, GB/T 7714 references, and appendices).

## Core Aesthetic & Layout Principles

1. **No textbook clutter**: Never wrap summaries, abstracts, or callouts in heavy colored background boxes; never draw decorative horizontal lines under section headings.
2. **Airy, readable Chinese typography**: A4 page (`28 mm` top/bottom, `30 mm` left/right), `12 pt` Songti SC + Times New Roman body, Heiti SC headings, equivalent Word **1.5× line spacing** (`leading: 1.32em`, `spacing: 1.72em`), and unmistakable vertical gaps between consecutive headings and between headings and body prose.
3. **True three-line tables**: Only 3 horizontal rules (`1.5 pt` top, `0.75 pt` header-bottom, `1.5 pt` bottom), pure white background, zero vertical or interior row lines. Column widths and alignments are auto-estimated from cell contents; short tables (< 9 rows) stay intact, while tall tables break cleanly across pages with repeating headers and bottom rules.
4. **Adapt to the document — never force academic boilerplate**:
   - **Ordinary doc / proposal / memo** (no `摘要` at top): Title + optional subtitle/author/date flows directly into body prose on Page 1 with continuous Arabic page numbers `1, 2, 3…`.
   - **Academic / long report** (starts with `**摘　要**：...` or passes `--mode academic` / `--toc on`): Front matter uses uppercase Roman numerals (`I`, `II`…), body resets to Arabic `1, 2, 3…`, and `# 参考文献` / `# 附录` automatically receive hanging indent and clean page breaks.

## Workflow

### Step 1: Author Clean Markdown Source

Use standard Markdown with optional YAML frontmatter:

```markdown
---
title: 文档主标题
subtitle: 可选副标题
author: 可选作者或团队
date: 2026-12-18
toc: false       # 可选：auto（默认）| true | false
indent: 2em      # 可选：2em（中文叙事默认）| 0pt（现代技术文档无缩进）
theme: black     # 可选：black（纯黑经典，默认）| slate（深灰蓝科技）
header: true     # 可选：auto（默认多节自动开启）| true | false
---
```

Authoring conventions that guarantee clean output:
- Use `# ` / `## ` / `### ` for headings (avoid `---` decorative dividers).
- Write equations with `$...$` and `$$...$$`. Keep long numbers or formulas in display math (`$$...$$`) rather than inline to avoid stretched Chinese justification.
- Write table captions immediately above Markdown tables as `表 1　表格标题` (or `Table 1 ...`), and optional notes immediately below as `注：...`.
- Write figure embeds as `![图 1　图题说明](figures/fig1.png)` (use 300 DPI PNGs with large, readable text).
- Keep code lines under ~78 characters so code blocks never wrap mid-statement.
- For academic papers with inline citations, keep body prose clean (`[1]`, `[2]`) and place verbose page numbers or repository paths in footnotes (`[^fn1]`).

### Step 2: Compile PDF and/or Word

Always ensure `~/.local/bin` is on `PATH` (where `uv` and `pandoc` live), then run [build_doc.py](./scripts/build_doc.py):

```bash
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

# Ordinary document / tech proposal (auto-detected: no abstract, no forced TOC)
uv run --with typst --with python-docx python3 \
  "<skill-dir>/scripts/build_doc.py" report.md

# Modern technical spec (no first-line indent, subtle slate accent, PDF only)
uv run --with typst python3 \
  "<skill-dir>/scripts/build_doc.py" spec.md \
  --format pdf --indent 0pt --theme slate --toc on

# Academic paper / thesis (auto-detected from 摘　要, or force --mode academic --toc on)
uv run --with typst --with python-docx python3 \
  "<skill-dir>/scripts/build_doc.py" thesis.md --mode academic --toc on
```

Replace `<skill-dir>` with the directory containing this `SKILL.md` (e.g., `~/.gemini/config/skills/cn-doc-typeset`).

### Step 3: Mandatory Visual Verification (Never Skip on Final Delivery)

Always inspect the compiled PDF before handing it to the user using [inspect_pdf.py](./scripts/inspect_pdf.py):

```bash
python3 "<skill-dir>/scripts/inspect_pdf.py" report.pdf --pages auto --out-dir /tmp/pdf_inspect
```

Then read the rendered PNGs (`p01.png`, TOC page, table/figure pages, last page) with your image-reading tool and check:
1. Title / Abstract / Keywords (if present) fit cleanly on Page 1 with no orphaned trailing lines.
2. TOC links count matches headings and no heading collides with body prose.
3. Every table has clean 3-line borders, readable column widths, and zero text overlap or bottom-margin overflow.
4. Code blocks have clean line breaks and figures are sharp with non-overlapping labels.

For detailed Typst / Pandoc Chinese typography pitfalls and tuning formulas, consult [typst_cn_pitfalls.md](./references/typst_cn_pitfalls.md).

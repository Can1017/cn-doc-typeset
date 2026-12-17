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

Turn any clean Markdown file into an airy, publication-grade **PDF** (Pandoc → Typst) and synced **Word (`.docx`)** document across **macOS, Windows, and Linux**. Works seamlessly for **ordinary documents** (tech proposals, design specs, memos, manuals — no forced abstract, cover, TOC, or references) as well as **long reports and academic papers** (optional cover page, Abstract, clickable TOC, Roman/Arabic dual pagination, GB/T 7714 references, and appendices).

## Core Writing & Layout Principles

Read [writing_and_style_guide.md](./references/writing_and_style_guide.md) when drafting or polishing formal documents. Key non-negotiables:

1. **Adapt to document type — never force academic boilerplate**:
   - **Ordinary doc / proposal / memo** (no `摘要` at top): Title + optional subtitle/author/date flows straight into body prose on Page 1 with continuous Arabic pages `1, 2, 3…`.
   - **Academic / formal report** (starts with `**摘　要**：...` or passes `--mode academic` / `--toc on`): Front matter uses uppercase Roman numerals (`I, II…`), body resets to Arabic `1, 2, 3…`, and `# 参考文献` / `# 附录` automatically receive hanging indent and clean page breaks.
2. **No textbook clutter**: Never wrap abstracts or summaries in heavy shaded callout boxes; never draw horizontal lines under headings. Use GitHub-style alerts (`> [!NOTE]`, `> [!TIP]`, `> [!WARNING]`, `> [!IMPORTANT]`, `> [!CAUTION]`) for restrained 2 pt left-bar callouts in technical docs.
3. **Airy cross-platform typography**: A4 (`28 mm` T/B, `30 mm` L/R), cross-platform CJK/Latin font fallback (`Songti SC`/`SimSun`/`Noto Serif CJK` + `Times New Roman`, `Heiti SC`/`SimHei`/`Noto Sans CJK` headings), equivalent Word **1.5× line spacing** (`leading: 1.32em`, `spacing: 1.72em`), unmistakable heading gaps, and clean CJK–Latin spacing.
4. **Publication-grade tables & figures**:
   - **Tables**: Standard three-line tables (`1.5 pt` top, `0.75 pt` header-mid, `1.5 pt` bottom, pure white background, zero vertical/interior lines). Column widths and alignments are auto-estimated; short tables (< 9 rows) stay intact, tall tables break cleanly with repeating headers and bottom rules. Captions go above (`表 1　...`); notes go below (`注：...`).
   - **Figures**: Captions go below (`图 1　...`); external figures cite source & page; self-drawn figures must be 300 DPI with legible ≥ 10 pt text. Explicit widths (`{width=70%}`) are respected and tall vertical figures are automatically capped at `175 mm` height so they never overflow a page.
5. **Clean citations, page breaks & code**: Keep inline citations concise (`[1]`, `[2, 3]`) and move verbose page numbers or repo file paths to footnotes (`[^fn1]`). Keep code lines ≤ 78 chars to prevent mid-statement wrapping; short code blocks (≤ 18 lines) stay intact without mid-block page splits. Use standalone `<!-- pagebreak -->` (or `\newpage`) for clean cross-format page breaks in both PDF and Word.

## Workflow

### Step 1: Author Clean Markdown Source

YAML frontmatter is completely optional; supported fields:

```markdown
---
title: 文档主标题
subtitle: 可选副标题
author: 可选作者或团队
org: 可选单位或课程名（用于封面页或元信息）
date: 2026-12-18
mode: auto       # auto（默认）| doc | academic
cover: false     # true 生成独立正式封面页
toc: auto        # auto | true | false
numbering: false # true 自动多级章节编号（如 1.1）
indent: 2em      # 2em（中文叙事默认）| 0pt（现代技术方案无缩进）
theme: black     # black（纯黑正式，默认）| slate（深灰蓝科技风）
highlight: auto  # auto（slate 开启、black 关闭）| true | false
header: auto     # auto | true | false
---
```

See [examples/tech_proposal.md](./examples/tech_proposal.md) and [examples/academic_report.md](./examples/academic_report.md) for ready-to-follow templates.

### Step 2: Locate Skill Directory & Compile PDF / Word

Resolve the skill directory reliably across harnesses (Antigravity, Codex, Claude Code, Cursor):

```bash
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
SKILL_DIR=""
for d in "$HOME/.gemini/config/skills/cn-doc-typeset" \
         "$HOME/.codex/skills/cn-doc-typeset" \
         "$HOME/.claude/skills/cn-doc-typeset" \
         "$HOME/.agent-skills/cn-doc-typeset"; do
  [ -f "$d/scripts/build_doc.py" ] && SKILL_DIR="$d" && break
done

# 1) Ordinary technical proposal (auto mode=doc, slate theme, no indent, auto numbering)
uv run --with typst --with python-docx python3 "$SKILL_DIR/scripts/build_doc.py" \
  proposal.md --theme slate --indent 0pt --numbering on

# 2) Formal course/academic report (auto mode=academic from 摘　要, clickable TOC + dynamic Word TOC)
uv run --with typst --with python-docx python3 "$SKILL_DIR/scripts/build_doc.py" \
  report.md --toc on

# 3) PDF-only with formal cover page
uv run --with typst python3 "$SKILL_DIR/scripts/build_doc.py" \
  spec.md --format pdf --cover on --toc on --theme slate --indent 0pt
```

### Step 3: Mandatory Cross-Platform Visual Verification

Inspect every final PDF before delivering it to the user:

```bash
# macOS (native PDFKit, instant):
python3 "$SKILL_DIR/scripts/inspect_pdf.py" report.pdf --pages auto --out-dir /tmp/pdf_inspect

# Linux / Windows (automatic Python fallback):
uv run --with pypdf --with pypdfium2 --with pillow python3 \
  "$SKILL_DIR/scripts/inspect_pdf.py" report.pdf --pages auto --out-dir /tmp/pdf_inspect
```

Open the rendered PNG previews (`p01.png`, TOC page, table/figure pages, last page) with your image-reading tool and confirm:
1. Title / Cover / Abstract + Keywords sit cleanly without orphaned trailing lines.
2. TOC clickable links and outline bookmarks match headings and start body at Page `1`.
3. Every table has clean three-line rules, sensible column widths, and zero row collisions.
4. Figures, formulas, callouts, and code blocks have clean margins and zero awkward breaks.

For Typst / Pandoc Chinese typography pitfalls and tuning details, see [typst_cn_pitfalls.md](./references/typst_cn_pitfalls.md).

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

1. **Adapt to document genre via presets (`--preset` / YAML `preset:`) — never force boilerplate**:
   - `academic`（论文 / 课程报告，遵循 GB/T 7713.1）：pure black, Chinese 2-char indent (`2em`), Roman front matter + Arabic body pagination, clickable TOC, GB/T 7714 references.
   - `tech`（技术方案 / 架构设计，遵循 IEEE/RFC 规范）：slate theme, block paragraphs (`indent: 0pt`), auto multi-level numbering, syntax highlighting.
   - `notes`（课程讲义 / 学习手册）：slate theme, Chinese 2-char indent (`2em`), clickable TOC, syntax highlighting.
   - `exam`（试卷 / 模拟卷 / 习题集）：pure black, `2em` indent, no TOC, clean header, pairs with `<!-- pagebreak -->` for separate answer keys.
   - `memo`（普通备忘 / 短报告 / 速记卡）：slate theme, `2em` indent, no cover/TOC.
   - Default (`auto` / omitted): Chinese 2-char first-line indent (`2em`) unless explicitly overridden (`indent: 0pt` or `preset: tech`).
2. **Authoritative visual hierarchy & restrained callouts**: Never wrap abstracts or summaries in heavy boxes; never draw horizontal lines under headings. Use GitHub-style alerts (`> [!NOTE]`, `> [!TIP]`, `> [!WARNING]`, `> [!IMPORTANT]`, `> [!CAUTION]`) rendered with a crisp `2.5 pt` colored left bar plus an ultra-subtle pastel tint (GitHub Primer / Springer technical box palette) synced across PDF and Word.
3. **Airy cross-platform typography & stepped spacing**: A4 (`28 mm` T/B, `30 mm` L/R), cross-platform CJK/Latin font fallback (`Songti SC`/`SimSun`/`Noto Serif CJK` + `Times New Roman`, `Heiti SC`/`SimHei`/`Noto Sans CJK` headings), equivalent Word **1.5× line spacing** (`leading: 1.30em`), generous TOC breathing room, and clearly stepped vertical whitespace (`H1 36/18 pt > H2 26/13 pt > H3 20/10 pt > body paragraph spacing`).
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
preset: auto     # auto（默认）| academic | tech | notes | exam | memo
mode: auto       # auto | doc | academic
cover: false     # true 生成独立正式封面页
toc: auto        # auto | true | false
numbering: false # true 自动多级章节编号（如 1.1）
indent: auto     # auto（中文默认 2em，tech 预设 0pt）| 2em | 0pt
theme: auto      # auto | black（纯黑正式）| slate（深灰蓝科技风）
highlight: auto  # auto | true | false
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

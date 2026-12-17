---
name: cn-doc-typeset
description: >-
  Draft and typeset Chinese or bilingual reports, handouts, proposals and papers
  for delivery as PDF or editable Word from Markdown. Match the layout of an
  explicitly selected Word or PDF example, or fill a DOCX form with named fields.
  Use for formatted document deliverables, not ordinary chat rewrites.
---

# 中文与双语文档排版

从这份 SKILL.md 所在目录运行脚本，输入和输出可用绝对路径。保留用户原稿与参考文件。已有文件用作资料来源时，区分内容参考和格式参考。

## 选择工作方式

1. **直接调用**。默认沿用内置排版，无需追问模板或自行查找范文。按文体选择预设，不强加封面、摘要或参考文献。
2. **照范文排版**。用户明确要求参照现有 Word、DOTX 或文本型 PDF 的版式时使用 `--template`。可保存、预览、校正和复用 JSON 版式。先读 [模板操作说明](references/template_workflow.md)。
3. **填写既有表单**。用户要求保留表单、校徽、页眉等原始结构时，检查占位符并按[固定表单说明](references/template_workflow.md#填写固定-word-表单)使用 fill_docx.py。别把普通范文原文带入新稿。

## 编写与导出

撰写正式文稿时参考[写作指南](references/writing_and_style_guide.md)。已有原稿只按请求改动。用 Markdown 表示层级、列表、脚注、管道表格和 LaTeX 数学公式。图注置下、表题置上。代码使用带语言的围栏，提示框使用 GitHub 风格的 NOTE、TIP、IMPORTANT、WARNING、CAUTION，显式分页用单独一行 `<!-- pagebreak -->`。参考[技术方案](examples/tech_proposal.md)和[学术报告](examples/academic_report.md)。

| 预设 | 默认用途与格式 |
|---|---|
| auto | 按摘要判断文体，普通中文正文首行缩进两字 |
| academic | 学术报告，黑色、目录、前置页和正文独立编号 |
| tech | 技术文档，蓝灰标题、顶格正文、章节编号、代码高亮 |
| notes | 讲义，目录、代码高亮、彩色提示框 |
| exam | 试卷，黑色、无目录，题目与答案可显式分页 |
| memo | 备忘与速记，简短、无目录 |

需要 Pandoc 与 uv。默认生成 PDF 和 DOCX，同一输出基名会替换旧结果。只需一种格式可用 `--format pdf` 或 `--format docx`。用 `--help` 查完整参数。Markdown 可选元数据包括 title、subtitle、org、author、date、preset、mode、theme、indent、toc、cover、header、numbering、highlight。开关在文稿中用 true 或 false，命令行用 on 或 off。

```bash
uv run --with typst --with python-docx python scripts/build_doc.py draft.md -o result
uv run --with typst --with python-docx python scripts/build_doc.py report.md --preset academic --cover on --toc on -o report-formatted
```

默认 PDF 由 Typst 生成。Word 使用原生多级列表、目录及页码域，打开时请求更新域。阅读器不刷新域时目录页码可能为空。需要缓存实际页码时加 `--refresh-toc`。要求 PDF 与 Word 走同一个分页引擎时用 `--pdf-engine libreoffice`。两种功能都需 PATH 中的 soffice 和额外的 `--with pymupdf`。确认本机中文字体可用，LibreOffice 与 Microsoft Word 仍可能有排版差异。

## 交付前检查

对最终 PDF 做逐页扫描，打开渲染图检查标题、首尾页、目录页码和跳转、表格、图注、代码、公式及提示的分页和缺字情况。自动提示需要人工判断。需要时用 `--pages all` 或 `--pages 2,5`。Word 排版前后自动核对正文公式、图片、表格、脚注和外链。需要交付 Word 时还要渲染检查，尤其关注分节和字体替代。

```bash
uv run --with pymupdf --with pypdf --with pypdfium2 --with pillow python scripts/inspect_pdf.py result.pdf --report check.json --out-dir previews
```

遇到编译与断行问题时查看 [Typst 中文排版说明](references/typst_cn_pitfalls.md)。说明无法验证的部分和重要的模板回退项。

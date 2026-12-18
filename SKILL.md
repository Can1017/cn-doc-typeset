---
name: cn-doc-typeset
description: >-
  撰写、修订和排版中文或中英双语报告、方案、讲义、试卷与论文，尤其适合需要
  审核作业要求、引用来源或修订差异，交付 Markdown、Word、PDF 成品，指定 Word 或 PDF 范文版式，或填写有占位符的 DOCX 表单。
  Use for formatted writing and template-based document delivery. Skip ordinary chat rewrites,
  arbitrary PDF editing and tracked changes on an existing Word file.
---

# 中文与双语文稿（AI 执行手册）

从这份 `SKILL.md` 所在目录调用脚本；项目文件一律使用绝对路径，成品写回用户的项目目录。保留原始输入文件和范文，已有成品需保留时另起输出名。

## 1. 先区分任务

| 用户要做什么 | 采取的动作 |
|---|---|
| 新写、扩写或润色 | 读 [写作指南](references/writing_and_style_guide.md)。先明确读者目标与结论，按请求严控改动范围 |
| 邮件、周报、纪要、作业要求或润色核对 | 读 [日常写作与证据复核](references/daily_writing.md)。只需纯文字时直接交付文稿 |
| 只排版已有稿件 | 严守原文数字、术语、公式和引用；发现事实疑点另列说明，不擅自改写 |
| 直接调用，未提模板 | 按文体直接选下表内置预设，不必寻找或索要外部模板 |
| 附件仅作参考资料 | 只用其内容；仅当明确要求仿照版式时才传 `--template` |
| 借用范文版式或复用命名模板 | 读 [模板操作说明](references/template_workflow.md)，先检查识别值与回退样式，必要时 `--preview` |
| 保留固定 Word 表单并填表 | 读 [固定表单说明](references/template_workflow.md#填写固定-word-表单)。先列 `{{字段}}`；需在原模板内插多段正文用 `fill_docx.py --body`。缺值不编造 |

信息充分就直接写；若缺失关键证据或决定会实质改变结论，先查已有材料再合并询问。

## 2. 预设、字体与提示块速查

| 预设 `preset` | 适用文体 | 默认字体 `font_pack` | 首行缩进 | 目录 / 配色 |
|---|---|---|---|---|
| `notes` | 课程讲义、复习笔记、学习手册 | `editorial`（思源宋+思源黑+霞鹜文楷） | `2em` | 开目录 / `slate` |
| `academic` | 课程论文、实验/研究报告 | `classic`（经典宋体+黑体） | `2em` | 开目录 / `black` |
| `tech` | 技术方案、架构设计、API 规范 | `modern`（全思源黑体） | `0pt` | 自动编号 / `slate` |
| `exam` | 闭卷试卷、随堂测验与解析 | `classic`（纯黑印刷风） | `2em` | 关目录 / `black` |
| `memo` | 决策备忘录、单页速记小抄 | `modern` | `2em` | 关目录 / `slate` |

- **5 套字体方案**（`--font-pack` 或 YAML `font_pack`）：`classic`（国标黑宋）、`editorial`（报刊编辑风）、`modern`（现代无衬线）、`book`（典雅全衬线）、`wenkai`（霞鹜文楷笔记）。亦可在 YAML 中单项覆盖 `body_font`、`heading_font`、`quote_font`、`code_font`、`math_font`（自动扫描系统及用户字体目录）。
- **5 种提示块样式**（`--callout-style` 或 YAML `callout_style`）：默认 `surface`（无框暖纸底纹 + `◆` 微符号，去 AI 味），另支持 `hanging`（悬出旁注）、`rule`（顶部断线+眉标）、`frame`（嵌线定理框）、`leftbar`（传统左竖线）。
- **Markdown 语法约定**：行内公式 `$...$`，独立公式 `$$...$$`；表题置上，图片用带说明语法；提示用 GitHub 风格 `> [!NOTE]` / `TIP` / `IMPORTANT` / `WARNING` / `CAUTION`；强制分页用独立一行 `<!-- pagebreak -->`；文献库引用用 `[@key]`。

### 标准 YAML 元数据模板（按需删减，单行值）

```yaml
---
title: 《算法分析与设计》核心考点精讲
subtitle: 全 6 章系统梳理与典型例题
author: 课程复习整理
org: 北京大学软件与微电子学院
date: 2026-12-18
preset: notes          # auto | notes | academic | tech | exam | memo
font_pack: editorial   # auto | classic | editorial | modern | book | wenkai
callout_style: surface # auto | surface | hanging | rule | frame | leftbar
toc: true              # true | false
cover: false           # true | false
numbering: false       # 稿件已手写章节编号时设为 false
---
```

## 3. 关键场景命令示例

以下命令在技能目录执行，将 `draft.md` 与 `out/result` 替换为实际绝对路径（需 `uv` 与 `Pandoc`）：

```bash
# 1) 标准写作交付（默认同时生成 PDF + DOCX，并做原稿与 PDF 验收）
uv run scripts/check_draft.py draft.md
uv run scripts/build_doc.py draft.md -o out/result
uv run scripts/inspect_pdf.py out/result.pdf --report out/check.json --out-dir out/previews

# 2) 仅导出 PDF，指定典雅书刊字体与顶部断线提示块
uv run scripts/build_doc.py draft.md --format pdf --preset notes --font-pack book --callout-style rule -o out/notes

# 3) 学术报告：自动交叉引用 + 本地 BibTeX 文献库（可选 --csl 指定期刊样式）
uv run scripts/check_draft.py draft.md --bibliography sources.bib --strict
uv run scripts/build_doc.py draft.md --crossrefs --bibliography sources.bib -o out/paper

# 4) 同稿多版快速选型预览（不覆盖正式成品）
uv run scripts/build_doc.py draft.md --compare classic,editorial,wenkai --preview out/styles.png

# 5) 借用 Word/PDF 范文版式，或复用已保存的命名模板
uv run scripts/build_doc.py draft.md --template /path/to/ref.docx --deep-template --preview out/check.png
```

> 命令行开关用 `on` / `off`，YAML 元数据用 `true` / `false`。完整参数见 `uv run scripts/build_doc.py --help` 与 [真实构建示例与截图](docs/examples.md)。

## 4. 按需增强

遇到以下需求时先读 [高级功能与限制](references/advanced.md)，保留用户明确指定的样式与分页：

- **作业/规范复核与润色比对**：`review_writing.py --brief spec.json` 核查要求，`--against 原稿.md` 检查修订前后的数字、公式与文献变化；检查中文行首尾标点加 `inspect_pdf.py --zh-lines`。
- **智能试排分页**：内置版式出现短页或孤立标题时加 `--balance`。
- **Microsoft Word 实测**：macOS 要求按 Word 真实分页验收时加 `--pdf-engine word`，确认成功并查看渲染页。
- **成品一致性核验**：同参数分别运行 `--verify-docx 文件.docx` 或 `--verify-pdf 文件.pdf`（Typst 版）。

## 5. 交付前检查

1. **内容**：假设读者看不到对话，核对稿件能否独立回答关键问题，核实数字、公式、出处与适用边界；不编造无依据事实。
2. **成品**：查看 `inspect_pdf.py` 报告和渲染图（重点核对封面、目录、表图、公式、代码与答案分页）；需可点击目录时加 `--require-internal-links`。Word 导出若需回填目录页码加 `--refresh-toc`（需 LibreOffice `soffice`）。排错查 [Typst 中文排错表](references/typst_cn_pitfalls.md)。
3. **回复**：交付用户要求的成品路径，如实说明关键假设、未核实项与版式偏差；仅对实际检查过的环境声称验证通过。

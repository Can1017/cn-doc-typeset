# cn-doc-typeset · 中文与双语文档写作排版工具

把一段写作需求、现有 Markdown 或一份参考范文，整理成可编辑的 Word 和适合阅读、打印的 PDF。既可以直接在终端当独立命令行工具使用，也可以作为 Agent Skill 交给 AI 自动撰稿、校对并排版交付。

[一分钟上手](#一分钟上手) · [字体与无框提示块](#字体方案与无框提示块) · [按任务选入口](#按任务选入口) · [写作实例](docs/examples.md) · [Word 实测与样张](docs/word-validation.md) · [模板与表单](references/template_workflow.md) · [AI 执行说明](SKILL.md)

## 同一篇讲义，两种版式

> 给初学者写一页讲义。用只剩一个元素的例子解释二分查找为什么会死循环，再给出 Python 实现和一个重复值测试。不要目录。

下面两张图均为实际导出的 PDF 首页，点击可放大。[讲义原稿](examples/lesson.md)中的文字、代码与公式完全相同。

| 内置讲义版（`editorial` + `surface` 无框提示块） | 套用[研讨课版式](examples/seminar.json) |
|:---:|:---:|
| [![内置讲义版，无框暖纸提示块与思源宋体正文](docs/previews/lesson.png)](docs/previews/lesson.png) | [![暖棕色左对齐标题，正文顶格的讲义](docs/previews/seminar.png)](docs/previews/seminar.png) |

## 一分钟上手

先安装 [uv](https://docs.astral.sh/uv/) 和 [Pandoc](https://pandoc.org/installing.html)（本机基于 Pandoc 3.14 测试）。首次运行 `uv run` 会自动准备 Python 依赖；Linux 环境建议预装 `fonts-noto-cjk` 与 `fonts-stix`，如需霞鹜文楷可将 TTF 放入 `~/.local/share/fonts/`（macOS 放入 `~/Library/Fonts/`），脚本会自动发现。

### 方式 A：直接当命令行工具用（适合人）

```bash
git clone https://github.com/Can1017/cn-doc-typeset.git
cd cn-doc-typeset

# 1. 一键生成讲义的 PDF + DOCX
uv run scripts/build_doc.py examples/lesson.md -o out/lesson

# 2. 仅导出 PDF，切换字体方案与提示块样式
uv run scripts/build_doc.py examples/lesson.md --format pdf --font-pack book --callout-style rule -o out/lesson-book

# 3. 借用参考范文版式（支持 .docx / .dotx / 文本型 .pdf / .json）
uv run scripts/build_doc.py examples/lesson.md --template examples/seminar.json -o out/seminar
```

只需 PDF 时加 `--format pdf`，只需 Word 时加 `--format docx`；同一输出名会覆盖旧文件，重要版本请换名。

### 方式 B：作为 AI 技能安装（适合人机协作）

将仓库保存在固定目录，在 macOS / Linux 仓库根目录运行 `bash install.sh` 即可为检测到的客户端建立软链接（已有链接时运行 `git pull --ff-only` 更新）。重启会话后通过 `/cn-doc-typeset` 或 `$cn-doc-typeset` 调用，并在提示词里直接说明文体、受众与格式即可。

## 字体方案与无框提示块

为了让中文文档摆脱千篇一律的“默认字体 + 左竖线提示框” AI 味，内置了 **5 套出版级字体方案** 与 **5 种印刷级提示块样式**，均可通过命令行参数或 Markdown 顶部的 YAML 元数据一键切换。

### 5 套内置字体方案（`--font-pack` / `font_pack`）

| 方案名 | 视觉气质 | 适用场景 |
|---|---|---|
| `classic` | 经典国标：宋体正文 + 黑体标题 | 学位/课程论文、闭卷试卷（`academic`、`exam` 默认） |
| `editorial` | 报刊编辑：Charter/思源宋体 + 思源黑体 + 霞鹜文楷引文 | 课程讲义、深度综述、复习全书（`notes` 默认） |
| `modern` | 现代技术：全思源黑体 + 等宽代码 | 技术方案、架构文档、速记小抄（`tech`、`memo` 默认） |
| `book` | 典雅书刊：全衬线宋体（含标题）+ 霞鹜文楷引文 | 社科人文报告、专题书稿、长篇讲义 |
| `wenkai` | 温润手记：霞鹜文楷正文 + 思源黑体标题 | 个人读书笔记、轻阅读学习资料 |

> 需要精细微调时，可在 YAML 中单项覆盖：`body_font`、`heading_font`、`quote_font`、`code_font`、`math_font`。

### 5 种提示块样式（`--callout-style` / `callout_style`）

在 Markdown 中使用标准 GitHub 提示语法（`> [!NOTE]` / `[!TIP]` / `[!IMPORTANT]` / `[!WARNING]` / `[!CAUTION]`），默认采用 **`surface`（无框暖纸底纹 + `◆` 微符号）**，也可以切换为 `hanging`（悬出旁注）、`rule`（顶部断线+眉标）、`frame`（嵌线定理框）或 `leftbar`（传统左竖线）：

[![四种印刷级提示块样式实渲染对照](docs/previews/callouts.png)](docs/previews/callouts.png)

### 推荐的 Markdown 稿件头（YAML 模板）

```yaml
---
title: 《算法分析与设计》核心考点精讲
subtitle: 全 6 章系统梳理与典型例题
author: 课程复习整理
date: 2026-12-18
preset: notes           # auto | notes | academic | tech | exam | memo
font_pack: editorial    # classic | editorial | modern | book | wenkai
callout_style: surface  # surface | hanging | rule | frame | leftbar
toc: true
---
```

## 按任务选入口（对 AI 怎么说 & 对应机制）

| 你可以直接对 AI 这样说 | 技能执行的处理方式 |
|---|---|
| “把这些观察记录写成一页给馆长看的建议，导 PDF。” | 按 [决策备忘录](examples/decision_memo.md) 结论先行，自动选 `memo` 预设与单页排布 |
| “按课程讲义排版，用典雅书刊字体和顶部断线提示块。” | `preset: notes` + `--font-pack book --callout-style rule` |
| “只润色语句，保留原有术语、公式和数字，并核对差异。” | 按 [写作指南](references/writing_and_style_guide.md) 限域润色，用 `review_writing.py --against` 核查 |
| “按学校发的 Word 样例排版，不要带入范文旧姓名。” | `--template 范文.docx --deep-template` 提取封面/页眉/编号并套用于新稿 |
| “保留校徽和原表格，只填写指定字段。” | 用 [fill_docx.py](references/template_workflow.md#填写固定-word-表单) 填充原 DOCX 中的 `{{字段名}}` |
| “出一套 20 分随堂练习，试题与答案分页。” | [试卷示例](examples/practice_exam.md) 用 `preset: exam` + `<!-- pagebreak -->` 显式分页 |
| “按本地文献库生成引用，并切换为数字编号样式。” | [阅读记录](examples/reading_note.md) 使用 `[@key]`，传入 `--bibliography` 与 `--csl` |

## 常用操作（可直接复现）

以下命令在仓库根目录执行，均使用内置素材：

```bash
# 1. 原稿体检（带行号提示占位符、标题跳级、缺图等，不改原文）
uv run scripts/check_draft.py examples/decision_memo.md examples/lesson.md

# 2. 同稿多版快速对照预览（支持混用字体方案与外部模板路径）
uv run scripts/build_doc.py examples/lesson.md --compare classic,editorial,wenkai,examples/seminar.json --preview out/styles.png

# 3. 保存可复用命名模板并复用
uv run scripts/build_doc.py examples/lesson.md --template examples/seminar.json --save-layout @研讨课 --preview out/preview.png
uv run scripts/build_doc.py --list-templates
uv run scripts/build_doc.py examples/lesson.md --template @研讨课 -o out/reused

# 4. 文献库与交叉引用构建
uv run scripts/check_draft.py examples/reading_note.md --bibliography examples/sample.bib --strict
uv run scripts/build_doc.py examples/research.md --crossrefs --bibliography examples/sample.bib -o out/research

# 5. 成品 PDF 自动化验收（逐页体检、目录链接检查、导出审阅图）
uv run scripts/inspect_pdf.py out/lesson.pdf --require-internal-links --report out/check.json --out-dir out/previews
```

[![同一页的多种字体方案与研讨课模板对照](docs/previews/compare.png)](docs/previews/compare.png)

> **关键说明**
> - **命名模板目录**：默认保存在 `~/.config/cn-doc-typeset/templates`（可用 `CN_DOC_TEMPLATE_DIR` 覆盖），同名不覆盖。详见 [模板与表单指南](references/template_workflow.md)。
> - **PDF 引擎选择**：默认使用内置 Typst 独立编译；如需按 Word 分页导出或刷新 Word 目录页码，可加 `--pdf-engine libreoffice` 或 `--refresh-toc`（需安装 LibreOffice），macOS 亦可加 `--pdf-engine word` 调用本机 Microsoft Word 验收。
> - **检查的边界**：`check_draft.py` 与 `inspect_pdf.py` 可加 `--strict` 在发现风险时返回退出码 2，但论据准确性、公式推导和图表内容仍需人工抽查；遇排版疑难可查 [Typst 中文排错表](references/typst_cn_pitfalls.md)。

## 进阶阅读与测试

- **更多示例与样张**：[写作实例与成品预览](docs/examples.md) · [高级功能与完整命令](references/advanced.md) · [日常写作与作业核对](references/daily_writing.md)
- **自动化测试**：[场景测试说明](docs/testing.md) 列出完整测试范围与复现命令；查看所有 CLI 选项可运行 `uv run scripts/build_doc.py --help`。

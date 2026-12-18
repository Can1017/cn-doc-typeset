# cn-doc-typeset · 中文与双语文档写作

把一段需求、现有 Markdown 或一份参考范文，整理成可编辑的 Word 和适合阅读、打印的 PDF。直接调用就能使用内置排版。也可以只借用范文的版式，或保留现有 Word 表单并填写指定字段。

[安装与试跑](#安装与试跑) · [写作实例](docs/examples.md) · [Word 实测与样张](docs/word-validation.md) · [模板与表单](references/template_workflow.md) · [AI 执行说明](SKILL.md) · [测试](#测试)

## 同一篇讲义，两种版式

> 给初学者写一页讲义。用只剩一个元素的例子解释二分查找为什么会死循环，再给出 Python 实现和一个重复值测试。不要目录。

下面两张图均为实际导出的 PDF 首页，点击可放大。[讲义原稿](examples/lesson.md)中的文字、代码与公式完全相同。

| 内置讲义版 | 套用[研讨课版式](examples/seminar.json) |
|:---:|:---:|
| [![蓝色居中标题，正文首行缩进的讲义](docs/previews/lesson.png)](docs/previews/lesson.png) | [![暖棕色左对齐标题，正文顶格的讲义](docs/previews/seminar.png)](docs/previews/seminar.png) |

## 安装与试跑

先安装 [uv](https://docs.astral.sh/uv/) 和 [Pandoc](https://pandoc.org/installing.html)。本项目在本机使用 Pandoc 3.14 测试。首次运行 uv 会准备 Python 依赖。Linux 还需要中文字体，例如 Noto CJK。

```bash
git clone https://github.com/Can1017/cn-doc-typeset.git
cd cn-doc-typeset
uv run scripts/build_doc.py examples/lesson.md -o out/lesson
uv run scripts/build_doc.py examples/lesson.md --template examples/seminar.json -o out/seminar
```

打开 `out/lesson.pdf` 和 `out/lesson.docx` 即可核对。第二条构建命令输出另一组文件。同一输出名会替换旧成品，重要版本请换名。只需 PDF 时加 `--format pdf`，只需 Word 时加 `--format docx`。

**作为 AI 技能安装**　将仓库保存在固定位置。在 macOS 或 Linux 仓库根目录运行 `bash install.sh`，重新打开会话后调用 `$cn-doc-typeset`。安装脚本为检测到的客户端建立软链接，遇到冲突会保留原路径并提示。已有链接指向本仓库时，在仓库里运行 `git pull --ff-only` 即可更新。Windows 可直接使用上面的 uv 命令。

## 按任务选入口

| 你可以这样说 | 处理方式 |
|---|---|
| “把这些观察记录写成一页给馆长看的建议。” | [决策备忘录](examples/decision_memo.md)先给建议，再说明数据和判断条件 |
| “只润色语句，保留原有术语和数字。” | 按[写作指南](references/writing_and_style_guide.md)限定改动，逐项核对事实 |
| “按学校发的 Word 样例排版，不带入旧姓名。” | 用 `--template` 提取样式，也可参考 DOTX 或文本型 PDF |
| “保留校徽和原表格，只填写指定字段。” | 用 [fill_docx.py](references/template_workflow.md#填写固定-word-表单) 填写已有的 `{{字段名}}` |
| “出一套 20 分随堂练习，答案另起一页。” | [试卷示例](examples/practice_exam.md)用显式分页分开题目和答案 |
| “按文献库生成引用，采用给定的期刊样式。” | [阅读记录](examples/reading_note.md)使用 `[@key]`，传入文献库和可选 CSL 文件 |

## 常用操作

以下命令在仓库根目录执行。示例采用内置素材，可以直接试跑。

```bash
# 检查原稿。提示中带原文行号，不改文件
uv run scripts/check_draft.py examples/decision_memo.md examples/lesson.md

# 保存可复用的版式并预览首页，不输出正式文档
uv run scripts/build_doc.py examples/lesson.md --template examples/seminar.json --save-layout @研讨课 --preview out/preview.png
uv run scripts/build_doc.py --list-templates
uv run scripts/build_doc.py examples/lesson.md --template @研讨课 -o out/reused

# 文献库演示。采用指定 CSL 时追加 --csl 路径
uv run scripts/check_draft.py examples/reading_note.md --bibliography examples/sample.bib
uv run scripts/build_doc.py examples/reading_note.md --bibliography examples/sample.bib -o out/reading

# 检查实际导出的 PDF，生成逐页报告和重点页图片
uv run scripts/inspect_pdf.py out/lesson.pdf --report out/check.json --out-dir out/previews
```

[组合示例](docs/examples.md#带引用的短稿)演示如何同时使用 memo 预设、JSON 范文样式与 BibTeX。

模板名默认保存在 `~/.config/cn-doc-typeset/templates`，同名配置不会被覆盖。可用 `CN_DOC_TEMPLATE_DIR` 指定其他目录。把示例中的 JSON 换成实际 DOCX 路径，即可从范文开始。详见[版式参数及限制](references/template_workflow.md)。

**如何选择 PDF 引擎**　默认 Typst 可独立排版。Word 目录在打开时请求刷新，部分预览器会显示空白页码。需预填目录页码时加 `--refresh-toc`。需按 Word 文档的分页生成 PDF 时加 `--pdf-engine libreoffice`。这两种操作都要求 PATH 中有 LibreOffice 的 soffice。Microsoft Word 的字体和分页仍可能不同。

**交付带目录的电子版**　用 `uv run scripts/inspect_pdf.py out/report.pdf --require-internal-links --report out/check.json` 检查成品。缺少可解析的文内跳转时返回退出码 2。按页核对目录目标的方法见 [Word 实测与样张](docs/word-validation.md)。

**检查的边界**　稿件检查能发现常见占位符、标题跳级、缺图、脚注和手写编号文献问题。PDF 检查会提示疑似缺字、越界和分页问题。两个检查命令都可加 `--strict`，有提示时返回退出码 2。仍需人工核实论据、图表、公式和页码。遇到问题可查[排版排错表](references/typst_cn_pitfalls.md)。

## 同稿多版预览与验收

```bash
uv run scripts/build_doc.py examples/lesson.md --compare classic,modern,examples/seminar.json --preview out/styles.png
```

[![同一页的两种字体方案与研讨课模板](docs/previews/compare.png)](docs/previews/compare.png)

[高级功能和完整命令](references/advanced.md)涵盖多版预览、智能分页、Word 深度模板、Mac 上的 Word 原生导出、成品内容核对和学术交叉引用。所有新功能按需开启。[查看带公式、表格与文献的原稿](examples/research.md)及[排版样张](docs/previews/research.png)。

## 日常写作与提交前检查

[邮件、纪要、周报、课程论文及复习资料的写法](references/daily_writing.md) · [在原 Word 模板中填入正文](references/template_workflow.md#保留原-word-模板并插入正文)

```bash
uv run scripts/review_writing.py examples/research.md --brief examples/brief.json --strict
```

检查字数要求、指定标题、术语和本地证据摘录。润色后可加 `--against 原稿.md` 查看数字、限定词、公式和文献键变化。摘录匹配仍需结合原文判断结论。

## 测试

[场景测试说明](docs/testing.md)列出了测试范围和复现命令。测试在临时目录运行示例。GitHub Actions 在 Linux 上额外验证 LibreOffice。完整命令参数见 `uv run scripts/build_doc.py --help`。

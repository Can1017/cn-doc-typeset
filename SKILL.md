---
name: cn-doc-typeset
description: >-
  撰写、修订和排版中文或中英双语报告、方案、讲义、试卷与论文，尤其适合需要
  审核作业要求、引用来源或修订差异，交付 Markdown、Word、PDF 成品，指定 Word 或 PDF 范文版式，或填写有占位符的 DOCX 表单。
  Use for formatted writing and template-based document delivery. Skip ordinary chat rewrites,
  arbitrary PDF editing and tracked changes on an existing Word file.
---

# 中文与双语文稿

从这份 SKILL.md 所在目录调用脚本。项目文件使用绝对路径，输出写到用户的项目目录。保留输入文件和范文。已有版本需要保留时指定新输出名。

## 先区分任务

| 用户要做什么 | 采取的动作 |
|---|---|
| 新写、扩写或润色 | 读[写作指南](references/writing_and_style_guide.md)。先判断读者要理解什么或做什么。按请求控制修改范围 |
| 邮件、周报、会议纪要、作业要求或润色核对 | 读[日常写作和证据复核](references/daily_writing.md)。用户只要文字时直接提供文稿 |
| 只排版已有稿 | 保留数字、文字、公式和引用。发现内容疑点单列告知，避免顺手改写 |
| 直接调用，没提模板 | 按文体选内置预设。无需寻找或索要模板 |
| 提供附件作为资料 | 用其内容。只有明确要求仿照版式时才用 `--template` |
| 借用范文版式或复用命名模板 | 读[模板操作说明](references/template_workflow.md)，先看识别值。有必要时预览，检查回退样式。仅在需要复用时保存 |
| 保留表单结构并填写 | 读[固定表单说明](references/template_workflow.md#填写固定-word-表单)。先列字段。要在原模板保留校徽、文本框、奇偶页格式并填入多段正文，用独立的 `{{正文}}` 段和 `fill_docx.py --body`。缺少实际值时不要编造。无占位符的表单或需要修订痕迹时用原生 Word 编辑流程 |

信息充分就直接写。若缺少关键证据、读者或决定会实质改变结论，优先查已有材料，再合并询问。用户只要文稿或评审时，交付相应结果即可。

## 写稿与选版

- 先写核心结论或要解决的问题，再放依据、推理和适用边界。按读者问题组织章节。没有依据的数字、来源、承诺和人名不得补造。
- `auto` 适合一般稿件。`memo` 适合短备忘录。`notes` 为讲义开启目录和高亮，短讲义可关闭目录。`exam` 默认黑色无目录。`tech` 自动编号并高亮代码，原稿已有手写编号时关掉自动编号。`academic` 默认目录，按实际要求添加摘要或封面。字体方案通过 `--font-pack` 或 YAML `font_pack` 选择（`classic` / `editorial` / `modern` / `book` / `wenkai`，默认随预设匹配），亦支持 `body_font`、`heading_font`、`quote_font`、`code_font`、`math_font` 单项覆盖。
- 正文用 Markdown。行内公式用 `$...$`，独立公式用 `$$...$$`。表题置上，图片用带说明的 Markdown 图片语法。代码标明语言。提示用 GitHub 风格的 NOTE、TIP、IMPORTANT、WARNING 或 CAUTION（默认 `callout_style: surface` 无框暖纸底纹 + `◆` 微符号，亦支持 `--callout-style` / YAML `callout_style` 切换 `surface` / `hanging` / `rule` / `frame` / `leftbar`）。独立一行 `<!-- pagebreak -->` 用于答案等明确的分页要求。
- 文献库使用 `[@key]`，检查和构建都传入 `--bibliography`。指定引用样式时构建另传 `--csl`。人工编号与自动文献库择一。参考[真实构建示例与截图](docs/examples.md)。样例数据不可当作真实证据。

## 执行

命令中的 draft.md 和 out/result 换成实际路径。需要 uv 与 Pandoc。脚本声明了 Python 依赖。

```bash
uv run scripts/check_draft.py draft.md
uv run scripts/build_doc.py draft.md -o out/result
uv run scripts/inspect_pdf.py out/result.pdf --report out/check.json --out-dir out/previews
```

含文献键的原稿使用下面这一组命令。已提供的本地文献库可直接使用，不要用示例条目替代缺失的真实来源。

```bash
uv run scripts/check_draft.py draft.md --bibliography sources.bib
uv run scripts/build_doc.py draft.md --bibliography sources.bib -o out/result
```

默认输出两种格式。按需加 `--format pdf`、`--format docx` 或 `--preview out/page.png`。只做预览时不写正式文档。可选元数据有 title、subtitle、org、author、date、preset、mode、theme、indent、toc、cover、header、numbering 和 highlight。用简单单行值。元数据开关写 true 或 false，命令行用 on 或 off。可用 `--help` 查询。

## 按需增强

遇到以下需求时读[高级功能与限制](references/advanced.md)。保留用户明确指定的样式和分页。

- 有提交规范或来源清单时用 `review_writing.py --brief`。修订前后用 `--against` 检查重要变化。只使用真实要求，摘录匹配后还要看上下文。检查中文标点可给 `inspect_pdf.py` 加 `--zh-lines`。
- 多版本选版用 `--compare classic,modern,book --preview out/styles.png`，可混入模板路径。套用 Word 封面、页眉页脚、表格或编号时，在 `--template` 后加 `--deep-template`。
- 需要优化短页或孤立标题时对内置版式用 `--balance`。要求 Microsoft Word 实测时在 Mac 上用 `--pdf-engine word`，确认运行成功并查看实际页面。
- 公式和图表联动用 `--crossrefs` 及[标记示例](examples/research.md)。已有手写编号的稿件先区分引用和题注，避免重复编号。
- 要求核对成品时对同参数原稿分别运行 `--verify-docx 文件.docx` 或 `--verify-pdf 文件.pdf`。PDF 重建核对只用于 Typst 成品。

## 交付前

1. **内容**。假设读者看不到对话，核对稿件能否独立回答关键问题。核实数字、出处、条件和不确定性。原稿检查仅提示常见结构问题。
2. **成品**。查看 PDF 检查报告和实际渲染图，重点检查首尾、目录、表图、公式、代码和答案分界。需要时加 `--pages all`。Word 构建会比对公式及部分对象数量，仍须渲染检查版面。可用 `--pdf-engine libreoffice` 渲染 DOCX 或用 `--refresh-toc` 回填页码，两者需要 soffice。要求 Microsoft Word 实测时，用 Word 打开副本核对打印布局，参照[Word 验收样张](docs/word-validation.md)。需要可点击目录的 PDF 时，加 `--require-internal-links --report out/check.json` 检查最终 PDF，再核对目录页的 `internal_targets`。参考[排错表](references/typst_cn_pitfalls.md)。
3. **回复**。交付用户要求的格式，说明重要假设、未核实处及版式偏差。只有检查过的环境才可以声称验证通过。预览、日志与临时文件按需保留。

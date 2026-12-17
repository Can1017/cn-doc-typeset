# 选择版式和填写表单

以下命令从本技能目录运行，输入输出可以使用绝对路径。使用默认版式时跳过这里的步骤。附件可能只是资料来源，仅在用户要求匹配版式时将其传给 `--template`。

## 从范文提取格式

```bash
uv run --with typst --with python-docx --with pymupdf python scripts/build_doc.py draft.md \
  --template 范文.docx --save-layout @课程 --preview preview.png
python3 scripts/build_doc.py --list-templates
uv run --with typst --with python-docx python scripts/build_doc.py draft.md --template @课程 -o result
```

- 指定 `--template` 即可直接导出。保存和预览均可选，仅在用户需要复用时保存到版式库。预览会临时排完整稿，只输出第 1 页 PNG。控制台给出识别结果和采样数量。
- DOCX 和 DOTX 提取末节的纸张、四边页边距、常见命名样式和手工设置。前两个居中段落可能被识别为标题或副标题。普通段落按属性取众数。核对标题、字体和缩进是否匹配。若不匹配，保存到任务目录的 JSON，修改并用 `--template 修改后.json` 再试。
- 文本型 PDF 参考需要额外的 `--with pymupdf`。通过前八页估计正文和标题字体、字号、颜色和粗细，读取首页纸张。印刷或扫描图像无法可靠提供这些信息。遇到扫描件或旧版 DOC 时优先找可编辑原件。
- 仅提取格式。原文、外部关系、页眉文字、签名和校徽不会复制。表格、提示框与独立封面使用内置布局。已识别属性优先，缺项回退预设。Word 与 Typst 的字体替代、行距及分页可能不同。需要跟随 Word 分页时用 `--pdf-engine libreoffice`，详见主说明。
- `@名称` 默认对应 `~/.config/cn-doc-typeset/templates/名称.json`，可设置环境变量 `CN_DOC_TEMPLATE_DIR`。保存不覆盖已有文件。JSON 也可以独立于版式库分享，检查字体授权与机器可用性。

下面是一份可直接使用的最小配置。页面以毫米计，字号与首行缩进以磅计。颜色为六位十六进制。角色有 title、subtitle、body、h1、h2、h3。可设置 font、pt、bold、color。段前与段后用 before、after 表示，单位为磅。Word 还可设置 align、indent、line 与 exact。exact 为 true 表示固定磅值，否则为倍数。Typst 支持正文固定行距和缩进，倍数行距按字号估算，支持主标题对齐与正文两端对齐。

```json
{
  "version": 1,
  "page": {"left": 30, "right": 25, "top": 26, "bottom": 26},
  "title": {"pt": 20, "bold": true, "align": "center"},
  "body": {"pt": 12, "line": 22, "exact": true, "indent": 24},
  "h1": {"color": "143C58", "pt": 16}
}
```

## 填写固定 Word 表单

只在用户要保留现有 DOCX 内容和结构时使用。先查看模板与占位符。支持正文、表格、页眉页脚、脚注及尾注内的单行 `{{字段名}}`，可跨同一段落里的多个文字片段。新文字沿用占位符起始位置的格式。未指定的数据不能凭空补齐。

```bash
uv run --with lxml python scripts/fill_docx.py 申请表.docx
uv run --with lxml python scripts/fill_docx.py 申请表.docx --data fields.json -o 已填写.docx
```

例如表单写有 `{{课程}}` 和 `{{学期}}` 时，可使用 `{"课程":"算法分析与设计","学期":"秋季"}`。缺失字段、额外字段、跨行占位符和已存在的输出路径都会被拒绝。仅用于可信的无宏表单，不执行模板指令。模板其余内容保留，包括旧文字、作者、批注和外部链接，交付前需检查。此模式不支持将任意 Markdown 插入表单或自动猜测空白区域。

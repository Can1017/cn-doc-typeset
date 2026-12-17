# cn-doc-typeset

通用中文 / 双语规范文档排版 Agent Skill（Markdown → 高精度 Typst PDF + 同步 Word `.docx`）。

适用于 **Antigravity**、**Codex**、**Claude Code**、**Cursor** 等支持 Agent Skills 规范的工具链，原生兼容 **macOS / Windows / Linux**。

## 参考现成文档排版

不指定模板时保留内置预设。要按指定范文排版，在本目录运行下列命令。输出名请与参考文件区分。

```bash
uv run --with typst --with python-docx python scripts/build_doc.py draft.md -o default
uv run --with typst --with python-docx python scripts/build_doc.py draft.md --template example.docx -o custom
uv run --with typst --with python-docx --with pymupdf python scripts/build_doc.py draft.md --template example.pdf -o from_pdf
```

Word 版式来源可以是 DOCX 或 DOTX。脚本读取末节纸张、页边距、常见命名样式及部分段落的直接格式。PDF 仅估计纸张、正文和主标题的部分属性，扫描件不支持。控制台显示提取结果。已识别的属性优先，未覆盖部分使用预设。复杂页眉、标识、表格及分节结构不随范文复制。PDF 与 Word 的换行和分页可能不同。版式测试可运行 `uv run --with python-docx --with typst --with pymupdf python tests/test_template.py`。

安装脚本遇到其他已有路径时会跳过并报告，不覆盖独立副本。

## 版式库、固定表单与检查

[模板操作说明](references/template_workflow.md) 包含 JSON 示例、支持的属性和适用范围。无需安装脚本即可在仓库根目录试用。

```bash
# 保存版式并只预览第一页。@名称 由本机版式库管理
uv run --with typst --with pymupdf python scripts/build_doc.py draft.md --template example.docx --save-layout @课程 --preview preview.png
python3 scripts/build_doc.py --list-templates
uv run --with typst --with python-docx python scripts/build_doc.py draft.md --template @课程 -o result

# 保留表单结构，先查看字段，再用 JSON 填充已有的 {{字段名}}
uv run --with lxml python scripts/fill_docx.py form.docx
uv run --with lxml python scripts/fill_docx.py form.docx --data fields.json -o completed.docx

# 扫描所有页面并渲染首尾、图表、公式、代码及待检查页
uv run --with pymupdf --with pypdf --with pypdfium2 --with pillow python scripts/inspect_pdf.py result.pdf --report checks.json --out-dir previews
```

默认 PDF 用 Typst 排版。Word 使用动态目录域，打开时请求更新。需要在不刷新域的阅读器中显示目录页码时，加 `--refresh-toc`。若要求两个文件采用相同的分页方式，使用 `--pdf-engine libreoffice`，根据生成的 DOCX 排版并回填实际目录页码。两种选项均需安装 LibreOffice，确保 PATH 下有 soffice，并在 uv 命令中增加 `--with pymupdf`。不同机器上的字体及 Microsoft Word 版本仍可能改变分页。

检查脚本的 `--strict` 在有待检查项时返回退出码 2。短尾页、标题位置和代码跨页属于启发式提示，需结合预览判断。缺少 PyMuPDF 时，auto 会改为渲染全部页面，JSON 报告及严格模式需要该依赖。

## 核心特性

- **普通文档与学术报告自适应**：
  - **普通文档 / 技术方案 / 调研备忘 / 手册**：无摘要时自动直出正文（无多余摘要页、无强加目录或参考文献，阿拉伯页码连续编号 `1, 2, 3…`）。
  - **长篇报告 / 课程论文 / 学位论文**：检测到 `摘　要` 或指定 `--mode academic` / `--toc on` 时，自动启用前置罗马页码（`I, II…`）、可点击目录、正文阿拉伯页码重置（`1, 2, 3…`）、GB/T 7714 悬挂缩进参考文献与附录分页。
  - **可选增强能力**：独立正式封面（`--cover on`）、多级章节自动编号（`--numbering on`）、GitHub 风格轻量提示块（`> [!NOTE]` / `[!TIP]` / `[!WARNING]` / `[!IMPORTANT]` / `[!CAUTION]`）、科技风代码语法高亮（`--theme slate` 默认开启）。
- **跨平台出版级排版美学**：
  - 跨平台中英文字体回退链（覆盖 macOS `Songti/Heiti SC`、Windows `SimSun/SimHei/Microsoft YaHei`、Linux `Noto/Source Han CJK`），A4 留白（上下 28 mm、左右 30 mm），等效 Word **1.5 倍行距**，无课本底纹框、无标题下装饰横线。
- **全自动标准三线表与图片防撑页**：
  - 自动按单元格视觉宽度估算列宽与列对齐；短表不拆页、长表跨页自动重复表头与封口线。
  - 尊重 Markdown 显式图片宽度（`{width=70%}`），同时对竖长图自动施加 `175 mm` 高度上限防止溢出单页。
- **Word `.docx` 真动态目录同步**：
  - 内嵌 Word 真实书签、动态 `TOC` + `PAGEREF` 域（右键“更新域”可自动刷新页码）以及前后置分节符双页码。
- **全平台视觉验收**：
  - `scripts/inspect_pdf.py` 在 macOS 上调用原生 `PDFKit`，在 Linux / Windows 上自动切换为 `pypdf + pypdfium2`，一键检查书签、可点击链接并渲染 PNG 供 Agent 肉眼验收。

## 跨设备一键安装 / 更新

```bash
# 首次安装（克隆并自动软链至本机已安装的 Antigravity / Codex / Claude Code / Cursor）
git clone https://github.com/Can1017/cn-doc-typeset.git ~/.agent-skills/cn-doc-typeset
bash ~/.agent-skills/cn-doc-typeset/install.sh

# 后续更新（任意设备拉取最新即可，所有 harness 软链自动同步）
git -C ~/.agent-skills/cn-doc-typeset pull
```

### 依赖准备（macOS / Linux / Windows）

- [uv](https://docs.astral.sh/uv/)（自动按需缓存 `typst`、`python-docx`、`pypdf`、`pypdfium2`，不污染全局 Python）
- [pandoc](https://pandoc.org/)（macOS：`brew install pandoc` 或放至 `~/.local/bin/pandoc`；建议使用已验证的 3.14 或更新版本，较旧发行版可能缺少 Typst 支持）
- Linux 建议安装中文字体：`sudo apt install fonts-noto-cjk`

## 命令行快速使用

```bash
# 1. 普通技术方案（科技灰蓝主题、无首行缩进、自动编号、轻量提示块、PDF + DOCX）
uv run --with typst --with python-docx python3 scripts/build_doc.py \
  examples/tech_proposal.md --theme slate --indent 0pt --numbering on

# 2. 学术报告 / 课程论文（纯黑经典、含独立封面 + 摘要 + 可点击目录 + GB/T 7714 文献）
uv run --with typst --with python-docx python3 scripts/build_doc.py \
  examples/academic_report.md --cover on --toc on

# 3. 跨平台 PDF 视觉与链接自检
uv run --with pypdf --with pypdfium2 --with pillow python3 scripts/inspect_pdf.py examples/tech_proposal.pdf --pages all
```

## 测试

```bash
uv run --with typst --with python-docx --with pypdf --with pypdfium2 --with pillow python tests/run_smoke_tests.py
uv run --with typst --with python-docx --with pymupdf python tests/test_template.py
uv run --with typst --with python-docx --with pypdf --with pypdfium2 --with pillow --with pymupdf python tests/test_workflows.py
```

工作流测试在检测到 LibreOffice 后会额外检查重复标题对应的目录页码和独立封面。所有测试在临时目录内生成文件。

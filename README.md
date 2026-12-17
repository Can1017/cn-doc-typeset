# cn-doc-typeset

通用中文 / 双语规范文档排版 Agent Skill（Markdown → 高精度 Typst PDF + 同步 Word `.docx`）。

适用于 **Antigravity**、**Codex**、**Claude Code**、**Cursor** 等支持 Agent Skills 规范的工具链，原生兼容 **macOS / Windows / Linux**。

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
- [pandoc](https://pandoc.org/)（macOS：`brew install pandoc` 或放至 `~/.local/bin/pandoc`；Ubuntu/Debian：`sudo apt install pandoc`）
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
python3 scripts/inspect_pdf.py examples/tech_proposal.pdf --pages all
```

## 仓库结构

```text
cn-doc-typeset/
├── SKILL.md                              # Agent Skill 主指令
├── README.md                             # 使用与跨设备安装说明
├── install.sh                            # 多 harness 自动软链安装脚本
├── scripts/
│   ├── build_doc.py                      # 通用 Markdown → PDF(Typst) + DOCX 引擎
│   └── inspect_pdf.py                    # 跨平台 PDF 检查与 PNG 渲染自检脚本
├── references/
│   ├── writing_and_style_guide.md        # 中文/双语文档完整写作与排版规范手册
│   └── typst_cn_pitfalls.md              # Typst/Pandoc 中文排版避坑速查
├── examples/
│   ├── tech_proposal.md                  # 普通技术方案范例（含提示块、三线表、代码）
│   └── academic_report.md                # 学术研究报告范例（含摘要、公式、脚注、参考文献）
├── tests/
│   └── run_smoke_tests.py                # 自动化回归测试套件（PDF + DOCX 完整性核验）
└── .github/workflows/ci.yml              # GitHub Actions 跨平台持续集成测试
```

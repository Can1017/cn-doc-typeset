# cn-doc-typeset

通用中文 / 双语规范文档排版 Agent Skill（Markdown → 高精度 Typst PDF + 同步 Word `.docx`）。

适用于 **Antigravity**、**Codex**、**Claude Code**、**Cursor** 等支持 Agent Skills 规范的工具链。

## 特性

- **普通文档与学术论文自适应**：
  - **普通文档 / 技术方案 / 调研备忘 / 项目汇报**：无摘要时自动直出正文（无多余摘要页、无强加目录或参考文献，阿拉伯页码连续编号 `1, 2, 3…`）。
  - **长篇报告 / 课程论文 / 学位论文**：检测到 `摘　要` 或指定 `--mode academic` / `--toc on` 时，自动启用前置罗马页码（`I, II…`）、可点击目录、正文阿拉伯页码重置（`1, 2, 3…`）、GB/T 7714 悬挂缩进参考文献与附录分页。
- **出版级中英混排默认美学**：A4（上下 28 mm、左右 30 mm）、小四宋体 + Times New Roman、黑体标题、等效 Word **1.5 倍行距**、清晰标题层级间距、无课本底纹框、无章节下装饰横线。
- **全自动标准三线表**：自动按单元格视觉宽度估算比例列宽、智能对齐数值列与文本列；短表不拆页、长表跨页自动重复表头与封口线。
- **支持视觉验收**：配套 `scripts/inspect_pdf.py` 一键检查页数、书签大纲、可点击目录链接并渲染 PNG 供 Agent 肉眼自检。

## 跨设备一键安装 / 更新

```bash
# 首次安装（克隆并自动软链至本机已安装的 Antigravity / Codex / Claude Code / Cursor）
git clone https://github.com/Can1017/cn-doc-typeset.git ~/.agent-skills/cn-doc-typeset
bash ~/.agent-skills/cn-doc-typeset/install.sh

# 后续更新（任意设备拉取最新即可，所有 harness 软链自动同步）
git -C ~/.agent-skills/cn-doc-typeset pull
```

### 依赖准备（macOS / Linux）

- [uv](https://docs.astral.sh/uv/)（自动按需缓存 `typst` 与 `python-docx`，无需污染全局 Python）
- [pandoc](https://pandoc.org/)（macOS 可执行 `brew install pandoc` 或放置二进制至 `~/.local/bin/pandoc`）

## 命令行快速使用

```bash
# 1. 普通文档（默认自动导出同名 PDF + DOCX，无摘要页与多余样板）
uv run --with typst --with python-docx python3 scripts/build_doc.py memo.md

# 2. 现代技术方案（无首行缩进、深灰蓝配色、仅导 PDF、带目录）
uv run --with typst python3 scripts/build_doc.py proposal.md \
  --format pdf --indent 0pt --theme slate --toc on

# 3. 学术报告 / 论文（含摘要、可点击目录、GB/T 7714 参考文献）
uv run --with typst --with python-docx python3 scripts/build_doc.py thesis.md \
  --mode academic --toc on

# 4. 视觉核验（macOS）
python3 scripts/inspect_pdf.py thesis.pdf --pages auto
```

## 目录结构

```text
cn-doc-typeset/
├── SKILL.md                      # Agent Skill 主指令
├── README.md                     # 使用与跨设备安装说明
├── install.sh                    # 多 harness 自动软链安装脚本
├── scripts/
│   ├── build_doc.py              # 通用 Markdown → PDF(Typst) + DOCX 引擎
│   └── inspect_pdf.py            # PDF 链接检查与 PNG 渲染自检脚本
└── references/
    └── typst_cn_pitfalls.md      # 中文 Typst/Pandoc 排版调优与避坑速查
```

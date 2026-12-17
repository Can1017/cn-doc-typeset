# 中文文档 Typst / Pandoc 排版调优与避坑速查

## 1. 行距与标题间距：为什么 Typst 数值要比直觉大

- **等效 Word 1.5 倍行距**：Microsoft Word 对小四号（`12 pt`）宋体单倍行距约 `15.6 pt`，因此 **1.5 倍行距** 基准线距约 `23.5–24.5 pt`。Typst 的 `par(leading)` 衡量的是相邻行盒之间的净空隙，设为 `1.05em` 实际只接近 Word 的 1.25 倍；设为 **`leading: 1.32em`** + **`spacing: 1.72em`** 才与 Word 1.5 倍行距 + 段后微距视觉一致。
- **标题间距必须显著大于行距**：由于正文行间净距已有 `1.32em ≈ 15.8 pt`，且黑体字形上下顶格较满，如果标题 `below` 设为 `6–12 pt`，视觉上反而会比正文两行之间更挤！推荐：
  - 一级标题（`16 pt` 黑体）：`above: 32pt, below: 22pt`
  - 二级标题（`14 pt` 黑体）：`above: 26pt, below: 18pt`
  - 三级标题（`12.5 pt` 黑体）：`above: 22pt, below: 16pt`

## 2. Pandoc → Typst 必加参数与常见坑

- **必须加 `--wrap=none`**：否则 Pandoc 会把较长的表题（如 `表 1　...`）或含脚注的标题折成两行，导致后处理正则只匹配第一行，出现“第一行居中加粗、第二行左对齐细体”的断层。
- **清除 `#horizontalrule`**：Markdown 中的 `---` 分割线会被 Pandoc 转成 `#horizontalrule`，正式文档中通常应移除，避免章节间出现杂乱横线。
- **长数字破坏中文两端对齐**：若中文段落中夹带超长不可断行数字或长公式（如 19 位大整数），两端对齐会把前一行汉字拉得极稀疏；应将长数值/长公式单独放进 `$$...$$` 展示公式块。
- **列表内嵌套展示公式**：有序列表项内如果放了 `$$...$$` 且后面还有续段，续段必须按列表正文对齐缩进（3 空格）并在下一项前空一行，否则 Pandoc 会提前结束列表并把下一项编号拼进正文。
- **关系符下标竖排碰撞**：Pandoc 会把 LaTeX 的 `\le_P` 转为 Typst `lt.eq_P`，Typst 默认将关系运算符的下标正放在符号下方，容易与目录或表格邻行重叠；`build_doc.py` 已自动将关系符下标改写为 `scripts(lt.eq)_P`，使其与 LaTeX 一致地落在右下方。
- **跨格式手动分页**：如需在试题与答案、正文与附表之间强制分页，在 Markdown 单独一行写入 `<!-- pagebreak -->` 或 `\newpage` 即可同时在 PDF 与 Word 中生效，无需手写原生 Typst 分页块。
- **短代码块防撕裂**：`build_doc.py` 已对 `<= 18` 行的短代码块/伪码/ASCII 图自动启用 `breakable: false`，避免页底仅残留 1–2 行后被腰斩至下一页。

## 3. 标准学术三线表（跨页不破版）

- **切勿在 `#set table(stroke: ...)` 中无条件写 `bottom: 1.5pt + black`**，否则每一行底部都会画出粗黑线！
- 正确做法：`#set table(stroke: none)`，并把顶线与栏目线放入 `table.header(...)`：
  ```typst
  table.header(
    table.hline(stroke: 1.5pt + black),
    [列1], [列2],
    table.hline(stroke: 0.75pt + black),
  ),
  ```
- **短表不拆页、长表优雅跨页**：
  - 数据行 `< 9` 行的短表用 `#block(breakable: false)[#table(...)]` 并在表尾加单条 `table.hline(stroke: 1.5pt + black)`，防止 3 行小表被拆成“1 行在页底 + 2 行在下一页”。
  - 数据行 `>= 9` 行的长表保持外层 `breakable: true`，并用 `table.footer(table.hline(stroke: 1.5pt + black))`，这样跨页时每页顶部自动重复三线表头、每页底部自动封口。
- **列对齐**：Pandoc 对无冒号的 Markdown 表格 `|---|---|` 会输出 `align: (auto, ...)`，在居中包裹下容易使所有长文本列都居中；应自动将长文本列强制设为 `left`，纯数值列设为 `right`，短标签列设为 `center`。

## 4. macOS 工具链注意事项

- Apple Silicon（arm64）下切勿安装 `pypandoc-binary`（自带 x86_64 二进制会报 `Bad CPU type`）；应使用原生 arm64 `pandoc`（如 `brew install pandoc` 或官方 arm64 压缩包放至 `~/.local/bin/pandoc`）。
- 导出 PDF 优先使用 `uv run --with typst`，完全绕开 Microsoft Word 的 macOS 沙盒弹窗限制，且 60+ 页文档编译仅需 ~3 秒。
- 中文字体栈推荐：`("Times New Roman", "Songti SC", "Hiragino Sans GB")`（正文）与 `("Times New Roman", "Heiti SC", "Hiragino Sans GB")`（标题），代码使用 `("Menlo", "Heiti SC", "Hiragino Sans GB")`。

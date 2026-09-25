# 论文版式修复说明

本轮仅修复版式，不重新写作。版式基准为项目根目录 main.typ 与 paper/original_template.typ；修复前核对两份原模板 SHA256 完全一致。

## 修改范围

已有文件只修改 paper/main.typ，并重新生成 paper/paper_preview.pdf。新增本说明，以及 paper/assets/logo1.png 至 logo4.png（从根目录 assets 原样复制，哈希一致），使论文入口在以 paper 为编译根目录时可直接读取封面图片。

paper/cover.typ 与既有 cover_preview.pdf 保留为旧简化版备份，正式论文入口不引用它们。此次恢复的正式封面直接写入 paper/main.typ，其结构来自原始模板。

## 页面、字体与行距

- 沿用原模板 A4 页面和页边距：上 2.35cm、下 2.15cm、左/右 2.55cm。
- 恢复原模板字体变量 songti、heiti、kaiti，正文 12pt 宋体。
- leading 从 0.25em 改为 0.45em；在 12pt 正文中，对应附加行间距从 3pt 增至 5.4pt。此参数不是 Word 行距倍数，以最终渲染的可读性检查为准。
- 保留两端对齐及首行缩进 2em。
- 所有页面均不设置页眉；摘要页上的赛事文字是模板正文中的固定版式元素，不是页眉。

## 正式封面如何恢复

恢复了原模板完整的 fill-line 函数、四 logo 网格、赛事文字和填写网格，封面几何代码与原模板对应片段完全相同：

- logo 网格列宽为 1.45fr、1fr、1fr、1fr，间隔 0.22cm；四个原图片分别高 2.0、2.0、2.15、2.0cm。
- “中国研究生创新实践系列大赛”使用原模板 18pt 楷体加粗。
- “华为杯”第二十三届中国研究生数学建模竞赛沿用原模板两行 21pt 楷体加粗结构与垂直间距。
- 恢复学校、参赛队号的两列布局，以及三名队员姓名的三列布局、序号和逐条填写横线。
- 填写值沿用原模板占位：填写学校名称、填写参赛队号、队员一、队员二、队员三，未虚构身份。
- 封面 header、footer 和 numbering 均为 none，独占物理第 1 页且无页码。

## 摘要页如何恢复

- 封面后显式分页，恢复 footer: auto、numbering: "1"、number-align: center + bottom，并将页码计数器重置为 1。
- 恢复原模板赛事抬头、0.95cm 间隔、“题　目：”与标题下横线的网格结构。
- 论文题目文字不变，保持三号 16pt 黑体加粗；长题目在标题栏内自然换成两行。
- 恢复“摘　要”居中、14pt 黑体加粗，以及标题前 1.1cm、标题后 0.6em 的间隔。
- 恢复“关键词：”标签的 12pt 黑体加粗，关键词内容保持原样。
- sections/abstract.typ 没有编辑。main.typ 仅在 include 的局部作用域中，对已有题目、摘要标题、关键词标签及相应间距应用 show 规则；规则不影响后面的章节。
- 当前摘要占一页：物理第 2 页、印刷页码 1。正文从物理第 3 页、页码 2 开始。

## 标题样式与分页

- 一级标题：heiti、14pt、bold、居中；标题前 1.0em、后 0.8em。
- 二级标题：恢复 heiti、12pt、bold；标题前 0.8em、后 0.4em，与原模板一致。
- 三级标题：恢复原模板的 songti、12pt 设置。
- 保留现有章节编号、公式编号、图表编号及所有 include 的顺序；正文仍按 sections 拆分。
- 按原模板让参考文献另起页，避免增大行距后最后一条文献孤立成页。bibliography 文件和引用内容完全未改。
- 默认仍不启用独立目录，原有 toc=true 工作版选项保留。

## 完全未改的内容

逐文件 SHA256 核对确认：全部 12 个 sections/*.typ（含摘要、正文、公式、附录）逐字节不变；bibliography.bib、bibliography.typ、figures/、data/、自动结果表、helpers.typ、claims_evidence_matrix.md、paper_audit.md、draft_review.md、FINAL_AUDIT.md 及其他既有审查文件均未改。根目录 main.typ、original_template.typ、简化 cover.typ 和辅助脚本也未改。

本次快照共 125 个既有文件：只有 main.typ 和 paper_preview.pdf 发生变化，其余 123 个逐字节一致。既有技术审计结论保持原样；其中旧页数与 PDF 哈希仍描述前一版输出，本说明记录本次版式变化。上轮 ZIP 未重新打包，请以本地当前 main.typ 和 paper_preview.pdf 为准。

## 编译与版面检查

使用 Typst 0.15.0 重新编译成功。当前 PDF 共 21 个物理页：无页码封面 1 页，摘要及后续内容连续编号 1–20。

已检查全部页面的缩略渲染，并放大检查封面、摘要、正文标题及最后调整的参考文献页面。四个 logo 齐全，摘要从 1 编号，页脚居中，无页眉；无文字越界、裁切或重叠。PDF 字体检查确认题目为 16pt 黑体，一级标题为 14pt 黑体，二级标题为 12pt 黑体。

当前 PDF SHA256：`92b40bac6d82f8fac08b41fe0a5d91dc811b8df5f94971de45a0eb6018fc65ad`。

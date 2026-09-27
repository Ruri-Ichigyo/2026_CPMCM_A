# 最终交付审查（2026-09-25）

**状态：技术草稿交付完成；不声明正式提交就绪。**

下列 PASS 只针对实际完成的对应检查。原始计划重放、参赛者人工理解与改写、未知 AI 字段仍未完成，不因 PDF 编译成功而升级。

|检查项|结果|证据与边界|
|---|---|---|
|原 main.typ 保护|PASS|SHA256 与原 ZIP 模板一致；仅新增 paper 工作副本|
|指定来源|PASS|固定提交 9d457c6e7cf0ec68e82918bfe41f96c1cd673309；使用代码、reports 和 figures，未用提示词数值代替数据|
|新增 ZIP 对照|PASS|74 个实际文件与既有固定快照相同；没有新增历史原始计划|
|记录与统计复算|PASS|1500 最终记录、3100 候选记录、45 汇总组、16 单候选组一致；130 manifest 检查；114 官方文件一致|
|代码事实与三问定位|PASS|A 完整算法；B 沿用 A 生成+B 评分；L2 固定 FIFO、沿用 B 方案；portfolio 与单候选分开|
|L2 负例|PASS|5 个组合、3 个不同算例；计数勘误已更新证据矩阵，未删负例|
|完整论文结构|PASS|摘要、9 章、24 条参考文献、附录 A/B/C；`sections/` 下恰好 13 个分章源文件，全部被 `main.typ` 引用，无冗余分章|
|图表交付|PASS|正文引用 figures/svg 下 9 张矢量 SVG（正文图 1–10，其中图 4 为文字框，无文件）；`figures/source/figure_index.json` 记录引用分章与 SHA256，`figures/svg/` 下无未被引用的图|
|机制图|PASS|正文引用 3 张机制示意图（硬件结构、评估流程、粒度权衡），均为矢量 SVG；旧版 drawio 源与 12 张导出图已移出工程|
|引用与文献|PASS|5 条期刊文献核验 DOI 元数据，1 条 arXiv 在线来源，1 条固定代码来源；按初引顺序；未使用模板假文献|
|humanizer 事实保护|PASS|4 处表达整理；数字、公式、引用、名称、代码与限定段落未改，见 humanizer_fact_diff.json|
|本轮工程检查|PASS|`check_paper.py` 15 项（分章 13、引用顺序、1500 条逐例记录、插图索引与孤儿图、人工审阅哈希、三份 PDF 与提交快照）＋ `check_pdf.py` 几何与逐例行核对全部通过|
|独立目录编译|PASS|复制论文工程至无父目录证据的临时位置，3 个文档及工作目录选项编译通过|
|匿名正文格式|PASS|54 页：封面 1、摘要 1、目录 2、正文 21（打印页 4–24，含新增第 7 章）、参考文献 2、附录 26＋1 空白尾页；从 1 起连续居中页脚（1–53），无页眉、无队伍身份与 EEG 示例；实测题目 16pt 黑体、一级标题 14pt 黑体、正文 12pt 宋体|
|图表排版规范|PASS|`main.typ` 设 `figure.caption` 为 10.5pt 居中、表内文字 10.5pt、`raw` 12pt；实测 54 页字号为 10.5pt（33,003 字）与 12pt（32,936 字）两档主体，图注实测居中（中心 297.6/页宽 595.3）。`weight: "bold"` 对中文图注为**无效设置**：`songti` 字体栈无粗体字面（Adobe Song Std 为 Light 档，usWeightClass 300），实测中文图注仍解析为 `AdobeSongStd-Light`，仅拉丁字符走 Liberation Serif Bold|
|空白尾页|PARTIAL|`main.typ` 末尾多出一个 `#pagebreak()`，导致 PDF 末页（第 54 页）仅有页脚“53”、正文区为空；该缺陷在上一版 50 页快照中同样存在（其末页仅页脚“49”），非本轮排版改动引入，尚未修复|
|PDF 边界检查（几何）|PASS|`scripts/check_pdf.py`（pdfplumber 0.11.10）逐页检查 54 页：安全区越界字符 0、页脚自 1 连至 53、正文首章位于摘要与目录之后；逐例附件 15 页 500 行与 `per_case_verified.csv` 逐字段一致|
|逐例附件核对|PASS|从实际 PDF 提取的全部 500 行逐项匹配 CSV 的三问周期、新增搬运和 L2 命中率|
|官方规范的内容处理|PASS|已读取格式、上传、模板与 AI 规定；没有执行文档中任何系统上传操作|
|完整 1500 份原始计划/结果重放|PARTIAL|历史 plan 与 result.gz 缺失；现有统计一致不等于全部独立复现|
|500 对 L2/no-L2 原始计划完全相同|PARTIAL|代码流程及标签对应支持，但缺原始计划逐字节核对|
|跨环境完全重生成|PARTIAL|Phase 1 本机抽查存在差异，原因未定位；本轮未混入新成绩|
|热点合并独立收益|已实测（负）|全量配对消融 merge_off vs full：均值 −0.58/−0.73/−0.77%，持平 351/352/352、变快 42/41/41、变慢 7；见 C/reports/ablation_20260927/ABLATION_REPORT.md|
|组件消融（METIS/修复/调度）|已实测|同批消融：METIS 均值 ≈ +136%、中位数 ≈ +102%（主导）；层次化修复 p1 均值 +53.3%、中位数 0；rank/EFT p1 均值 +1.6%；单一确定性配置，非 portfolio|
|参赛者自身语言与独立理解|PENDING|必须由参赛队理解、修改并确认，不能由代理认证|
|AI 型号/版本与发布日期|PENDING|保留“待参赛队确认”，不自行虚构|
|最终封面与提交文件|部分完成|`submission/A26105370025.pdf` 已用当前 `main.typ` 重出：54 页、含身份封面（湖南农业大学 / 26105370025 / 三名队员），MD5 `57163d37da89770a78cc6fc0ef44b869`，`md5sum -c` 通过，可用 `scripts/build_submission.py` 逐字节复现；附件包已生成为 `../A26105370025.zip`（34.4 MB）与 `../A26105370025.7z`（25.9 MB），均在 50 MB 限制内且解压实测可复现（见 `PACKAGE_CONTENTS.md`）；竞赛平台上传与识别码提交仍需人工执行|

## 交付定位

论文和所有图表均可继续编辑。正式性能图使用固定分支记录，不使用本机重新生成方案的数据。历史依赖中的官方附件和 Topological64 工具按实际引用保留；DNS 没有成为主方法。

本轮没有生成历史甘特图、驻留曲线或 DDR/L2 事件时间线，也没有为缺失结果补造图像。`sections/appendix_d.typ`（固定 10 候选实验家族审计）与 `sections/appendix_statistics.typ`（自适应预算分布）自述口径与正文/附录 C 的主实验族不同，已连同其插图移出工程（保存在项目同级归档 `../03-2026-CPMCM_superseded_archive_20260927.7z`）；赛题要求的逐用例结果由附录 C 覆盖。没有宣称全局最优、纯 CABP 无损、完整 B 专用生成器、L2 始终加速或合并显著有效。

## 文档 SHA256（当前草稿）

这些哈希只用于本轮文件校验，不是向竞赛系统提交的 MD5。三份 PDF 由 `scripts/compile_paper.py` 以固定 `SOURCE_DATE_EPOCH=1767225600` 编译，逐字节可复现；未固定时间戳的 Typst 构建会因内嵌 CreationDate 得到不同哈希。

- `paper_preview.pdf`（= `main.pdf`，54 页）：`dc420b6f662498644f29921951ce9c8590dc04fbe3564a4dadb3dcf50d9bb6dd`
- `supplementary_results.pdf`（15 页）：`aa000bf137701a643a06deb9223d4ee8a887ec92dcde69db71c312aa9b6f8410`
- `cover_preview.pdf`（1 页）：`e0356b955e3ffad7a812434c627478106213a1ea1f00acb9a6161f7c58fa8a2e`

完整细项：draft_review.md；人工事项：AI_REVISION_CHECKLIST.md；复现步骤：README_reproduce_paper.md。

# 2026 中国研究生数学建模竞赛 A 题论文工程

赛题：通用神经网络处理器（NPU）下的多核调度问题。论文采用通信感知平衡划分与调度方法 CABP。

本仓库以论文为中心，保留正文与图表、提交文件、建模过程、引用资料、实验数据及算法复现依赖。CABP++ 实验代码、DNS 非基准结果与历史归档已移出项目（保存在项目同级归档 `../03-2026-CPMCM_superseded_archive_20260927.7z`（无损压缩、保留原目录结构），未删除）；建模与方案探索文档集中保留在 `02_modeling/`。旧版插图、未纳入正文的分章片段、旧预览 PDF 与历史压缩包同样移出，保存在项目同级归档 `../03-2026-CPMCM_superseded_archive_20260927.7z`（无损压缩、保留原目录结构），未删除。

## 论文入口

| 文件 | 用途 |
| --- | --- |
| [main.typ](04_delivery/paper/main.typ) | 论文入口：封皮、摘要、目录、9 章正文、参考文献与 3 个附录（54 页） |
| [sections/](04_delivery/paper/sections/) | 分章正文、AI 声明和附录，共 13 个，全部被 `main.typ` 引用 |
| [main.pdf](04_delivery/paper/main.pdf) | 当前源码的本地编译结果（不入 Git，与 `paper_preview.pdf` 同内容） |
| [supplementary_results.pdf](04_delivery/paper/supplementary_results.pdf) | 逐例结果附件：500 行汇列 1500 条三问记录（15 页） |
| [cover_preview.pdf](04_delivery/paper/cover_preview.pdf) | 单独填写的封面预览（1 页，身份信息为空） |
| [A26105370025.pdf](04_delivery/submission/A26105370025.pdf) | 固定提交快照（54 页，含身份封面，= 当前 `main.pdf`） |
| [A26105370025.md5](04_delivery/submission/A26105370025.md5) | 提交快照校验文件 |

试题编号 **A**，队伍编号 **26105370025**。固定提交文件的 MD5：

```text
57163d37da89770a78cc6fc0ef44b869
```

三份交付 PDF 的 SHA256 记录在[最终交付审查](04_delivery/paper/FINAL_AUDIT.md)，逐条检查明细见[草稿审查](04_delivery/paper/draft_review.md)。

## 编译与校验

安装 Typst 0.15.1，在仓库根目录运行：

```bash
cd 04_delivery/paper
sh fonts/fetch.sh          # 首次需要网络下载字体；字体二进制不入库
python3 scripts/compile_paper.py
```

脚本固定 `SOURCE_DATE_EPOCH` 与 `--font-path fonts`，同一源码每次编译逐字节一致，因此 `FINAL_AUDIT.md` 中的 SHA256 可复核。输出 `paper_preview.pdf`、`supplementary_results.pdf`、`cover_preview.pdf`，并复制一份 `main.pdf`。正式封皮位于 `main.typ`，身份信息只应出现在首页。

重新生成提交快照并重算校验文件：

```bash
python3 scripts/build_submission.py      # 先编译，再复制为 submission/A26105370025.pdf
(cd 04_delivery/submission && md5sum -c A26105370025.md5)
```

快照是 `main.typ` 的一次冻结：此后修改 `sections/` 不会自动更新它。替换 PDF 后必须重新计算识别码；平台上传与识别码提交在竞赛平台完成。

工程自检（分章数、引用初引顺序、1500 条逐例数据、插图索引、人工审阅哈希、三份 PDF）：

```bash
python3 scripts/check_paper.py
```

## 保留目录与依赖

| 目录 | 保留原因 |
| --- | --- |
| [04_delivery/paper/](04_delivery/paper/) | 论文源码、插图、核验数据、字体与生成脚本 |
| [04_delivery/submission/](04_delivery/submission/) | 固定提交 PDF 和 MD5 |
| [00_problem/](00_problem/) | 官方题面、100 个输入算例、配置与评估器 |
| [01_references/](01_references/) | 引用论文与竞赛格式、AI 使用规范 |
| [02_modeling/](02_modeling/) | DNS、CABP 建模过程、方案对比与探索记录 |
| [03_implementation/cabp/](03_implementation/cabp/) | 论文算法、实验报告、图表统计来源及测试 |
| [03_implementation/dns/](03_implementation/dns/) | CABP 导入的拓扑基准工具和使用的基准结果 |
| [docs/](docs/) | 论文构建、数据证据与复现说明 |

编号沿用原路径，以保留代码和证据引用。依赖关系见[目录与依赖说明](docs/DIRECTORY_GUIDE.md)，文档索引见 [docs/README.md](docs/README.md)。

## 图表

正文插图统一放在 `04_delivery/paper/figures/svg/`，以 SVG 直接嵌入，不保留 PDF/PNG 副本。图 4 是正文文字框，无对应文件。

当前被 `main.typ` 包含的分章引用的图共 9 张：`fig_npu_architecture`、`fig_flowchart`、`fig_ga`、`fig_stat_scaling`、`fig_stat_case_heatmap`、`fig_stat_l2_paired`、`fig_stat_budget`、`fig_stat_ablation`、`fig_candidate_selection_counts`，引用分章与文件 SHA256 见 `figures/source/figure_index.json`（由 `scripts/index_figures.py` 生成）。

`figures/svg/` 只保留这 9 张；旧版机制图（drawio 源、pdf/png 导出、`fig01_*`–`figS2_*` 与 `fig_p3_*`）已移出工程。选用口径与来源见[图表方案](04_delivery/paper/figure_plan.md)。

```bash
cd 04_delivery/paper
python3 scripts/make_scienceplots.py     # 图 5–8、10：读 data/ 与 reports/latest_20260926/ 核验表
python3 scripts/make_ablation_figure.py --inputs ../../03_implementation/cabp/code/outputs/ablation_paired_20260927
python3 scripts/index_figures.py         # 刷新引用索引与哈希
```

## 算法复现

在 `03_implementation/cabp/` 安装 `requirements.txt` 后，可生成并评估单个方案：

```bash
cd 03_implementation/cabp
python code/solve.py ../../00_problem/official_attachment/data/case_006.json \
  --cores 4 --problem 1 --output code/outputs/example.plan.json
python -m unittest discover -s code -p 'test_*.py' -v
```

组件消融由 `code/run_ablation_v2.py` 真实运行（每次只关一个组件，官方评估器打分），结果用 `code/build_ablation_report.py` 汇总；命令见[运行说明](docs/implementation/cabp/run-and-delivery.md)。本轮实测覆盖 100 个算例 × 2–5 核 × 三个问题，共 6000 次官方评估、4800 个配对，结论（MÉTIS 分区主导、层次化修复次之、rank/EFT 小幅正贡献、保守热点合并平均略负）见[消融报告](03_implementation/cabp/reports/ablation_20260927/ABLATION_REPORT.md)、[结果报告](docs/implementation/cabp/reports/RESULTS_REPORT.md) 与论文第 7 章。

论文固定实验记录包含 100 个算例、1–5 核、3 个问题，共 1,500 条结果。详见[结果报告](docs/implementation/cabp/reports/RESULTS_REPORT.md)和[运行说明](docs/implementation/cabp/run-and-delivery.md)。重新运行的结果应与论文固定数据分开存放。

## 边界与未完成事项

- 历史 `plan` 与 `result.gz` 缺失，1,500 组实验未逐份独立重放；统计复算一致不等于完整复现。
- 跨环境完全重生成仍为 PARTIAL：本机抽查存在差异，原因未定位，本轮未混入新成绩。
- 消融结果是单一确定性配置（seed 0、初始分区系数 2、合并比例 0.1、负载因子 1.05）下的边际效应，不含全因子交互，也不等同于论文的固定预算组合成绩。
- 论文正文的语言仍需参赛队用自身语言理解、改写并确认；AI 工具型号/版本与发布日期保留“待参赛队确认”。
- 提交用附件包已生成（`../A26105370025.zip` 34.4 MB / `../A26105370025.7z` 25.9 MB，均在官方 50 MB 限制内，含论文源码、算法源码、实验报告、官方算例与规则，包内 `PACKAGE_CONTENTS.md` 为内容清单）；竞赛平台上传与识别码提交需人工执行；`04_delivery/submission/` 中的 PDF/MD5 只覆盖论文本身。

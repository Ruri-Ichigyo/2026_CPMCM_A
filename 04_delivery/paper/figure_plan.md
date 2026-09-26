# 图表方案与交付清单（2026-09-27 更新）

论文正文使用 `figures/svg/` 下的 9 个 SVG；`figures/source/figure_index.json` 由
`scripts/index_figures.py` 从 `main.typ` 实际包含的分章正文 `image(...)` 引用生成，是正文插图对应关系的唯一清单。
正文以 SVG 矢量嵌入，不引用 PDF/PNG 副本。

`figures/svg/` 下另有 15 个未被正文引用的 SVG（`fig01_hardware`…`figS2_merge` 共 12 个，以及 `fig_p3_*` 3 个），`figures/pdf/`、`figures/png/` 各 12 个历史副本，它们分别来自未纳入 `main.typ` 的 `sections/appendix_d.typ`、`sections/appendix_statistics.typ` 与旧版清单，当前不参与编译。

| 正文图号 | 文件 | 类型及证据等级 | 分章 | 来源与口径 |
|---|---|---|---|---|
| 图 1 | `figures/svg/fig_npu_architecture.svg` | 机制示意，CONFIRMED | problem_statement | 官方硬件结构（`00_problem/official_attachment` 附录 A）；示意，不代表测量数据 |
| 图 2 | `figures/svg/fig_flowchart.svg` | 机制示意，CONFIRMED | analysis | 评估流程与算法定位；示意，不代表测量数据 |
| 图 3 | `figures/svg/fig_ga.svg` | 机制示意，CONFIRMED | problem1 | 划分粒度—通信代价权衡；示意，不代表测量数据 |
| 图 4 | 正文文字框，无文件 | 公式与判定条件说明 | problem1 | 直接排版的文字块，不是数据图 |
| 图 5 | `figures/svg/fig_stat_scaling.svg` | 已报记录复算，PARTIAL | problem1 | `data/per_case_verified.csv`；`mean(T_single/T_problem)`，每组 100 例 |
| 图 6 | `figures/svg/fig_stat_case_heatmap.svg` | 已报记录复算，PARTIAL | problem2 | `data/per_case_verified.csv`；`100*(1-T/T_topological64)`，100 例 × 4 核 × 2 场景 |
| 图 7 | `figures/svg/fig_stat_l2_paired.svg` | 已报记录复算，PARTIAL | problem3 | `data/l2_tables.csv`、`data/l2_slower_cases.csv`；500 个同方案配对，保留并列与负例 |
| 图 8 | `figures/svg/fig_stat_budget.svg` | 已报记录复算，PARTIAL | ablation_study §7.2 | `03_implementation/cabp/reports/latest_20260926/` 与 `data/` 同源核验表；候选预算策略对比，非组件消融 |
| 图 9 | `figures/svg/fig_stat_ablation.svg` | 全量实测，CONFIRMED（单一确定性配置） | ablation_study §7.4 | `03_implementation/cabp/code/outputs/ablation_paired_20260927/`；6000 次官方评估、4800 个配对 |
| 图 10 | `figures/svg/fig_candidate_selection_counts.svg` | 已报记录复算，PARTIAL | appendix_results | `data/selection_shares.csv`；候选被选中次数，含名称平局规则 |

生成方式：`fig_stat_scaling`、`fig_stat_case_heatmap`、`fig_stat_l2_paired`、`fig_stat_budget` 由
`scripts/make_scienceplots.py` 生成（来源哈希见 `figures/source/scienceplots_manifest.json`）；
`fig_stat_ablation` 由 `scripts/make_ablation_figure.py` 生成，依据
`03_implementation/cabp/reports/ablation_20260927/{ablation_effects.json,ABLATION_REPORT.md}`；
机制示意前三张为直接维护的矢量 SVG，没有生成脚本。数据图由 Matplotlib 直接读取核验数据，
未平滑、未剔除负例、未补造观测值。

未生成的图：历史甘特图、原计划驻留曲线、DDR/L2 原始时间线、case_006/069 历史计划结构归因。
历史计划与轨迹缺失，不能从汇总数值构造。

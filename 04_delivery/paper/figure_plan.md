# 图表方案与交付清单（2026-09-25 更新）

替代 Phase 1 的拟议清单：正文 10 张核心图，附录 2 张图。旧清单已保存在工作目录的 phase1-preserved 中。

|编号|文件基名|类型及证据等级|实际来源|口径|
|---|---|---|---|---|
|1|fig01_hardware|机制示意，CONFIRMED|../official/data/config.txt；figures/source/fig01_hardware.drawio|机制示意；不代表测量数据|
|2|fig02_roadmap|机制示意，CONFIRMED|../evidence/cabp-results-delivery/03_CABP新方案/code/full_suite.py；figures/source/fig02_roadmap.drawio|机制示意；不代表测量数据|
|3|fig03_granularity|机制示意，CONFIRMED|../official/docs/多核并行模拟执行算法.md；figures/source/fig03_granularity.drawio|机制示意；不代表测量数据|
|4|fig04_algorithm|机制示意，CONFIRMED|../evidence/cabp-results-delivery/03_CABP新方案/code/cabp.py；../evidence/cabp-results-delivery/03_CABP新方案/code/full_suite.py；figures/source/fig04_algorithm.drawio|机制示意；不代表测量数据|
|5|fig05_p1_speedup|已报记录复算，PARTIAL|data/per_case_verified.csv|mean(T_single / T_problem1)，n=100|
|6|fig06_p1_candidates|已报记录复算，PARTIAL|data/candidate_tables.csv；data/paper_tables.csv|mean[100(1-T_candidate/T_topological64)]，problem=1，n=100|
|7|fig07_p1_cases|已报记录复算，PARTIAL|data/per_case_verified.csv|每 case 100(1-T_portfolio/T_topological64)，problem=1, cores=4|
|8|fig08_p2|已报记录复算，PARTIAL|data/per_case_verified.csv；data/selection_shares.csv|problem=2：mean(T_single/T2)；每核100例选择份额（含同分规则）|
|9|fig09_l2|已报记录复算，PARTIAL|data/per_case_verified.csv；data/l2_tables.csv|mean(T_single/T2), mean(T_single/T3), mean(T2/T3), mean(case byte-hit-rate)，100例|
|10|fig10_l2_slower|已报记录复算，PARTIAL|data/l2_slower_cases.csv|T3/T2，列出全部5个已报退化组合（3个case）|
|11|figS1_sensitivity|已报记录复算，PARTIAL|../evidence/cabp-results-delivery/03_CABP新方案/figures/calibration_data.json|前10图：N/2N seed0；N分区seed0-4，非全量消融|
|12|figS2_merge|已报记录复算，PARTIAL|../evidence/cabp-results-delivery/03_CABP新方案/reports/merge_audit.json|按 reason 统计1421个事件；并非性能收益消融|

另有由 `scripts/make_scienceplots.py` 与 `scripts/make_ablation_figure.py` 生成的统计图，均以 `figures/svg/` 下的 SVG 交付（正文以 SVG 嵌入，故无对应 PDF/PNG）：`fig_stat_scaling`、`fig_stat_case_heatmap`、`fig_stat_l2_paired`、`fig_stat_budget`（来源 `03_implementation/cabp/reports/latest_20260926/` 及 `data/` 下同源核验表）与 `fig_stat_ablation`（组件消融实测，来源 `03_implementation/cabp/code/outputs/ablation_paired_20260927/`，报告 `ABLATION_REPORT.md` 由 `03_implementation/cabp/code/build_ablation_report.py` 生成）。

第 1-12 图均有 PDF、SVG、PNG；前 4 图另有可编辑 draw.io XML。数据图由 Matplotlib 直接读取核验数据，未平滑、裁去负例或补造观测值。

draw.io 原生 CLI 在本机不可用，故使用只支持本图所用矩形、文字、折线的受限渲染器：先写 XML，再读取 XML 几何生成矢量与位图。4 个源文件的技能 check_layout 检查均为 FAIL 0 / WARN 0；做过两轮视觉复核。复杂样式若后续在 diagrams.net 中添加，应使用原生导出重新检验。

暂缓图：历史真实甘特图、原计划驻留曲线、DDR/L2 原始时间线、case_006/069 历史计划结构归因。原因是历史计划与轨迹缺失，不能从汇总数值构造。

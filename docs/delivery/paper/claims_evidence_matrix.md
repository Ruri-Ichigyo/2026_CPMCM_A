# 论文关键主张与证据矩阵

本矩阵与 `paper_audit.md` 配套。C/、O/、R/ 的相对路径解释同该文件。CONFIRMED/PARTIAL/UNSUPPORTED 的对象必须限定为该行主张，不能用“表格通过”代替“实验完整复验通过”。

阶段更新（2026-09-25）：依用户后续要求，已完成正文、摘要及 PDF 技术草稿。PARTIAL 已报统计可在草稿中带限定语使用；完整包及差异澄清前不作为无条件定稿结论。下表原“暂缓定稿”不阻止有范围声明的技术草稿，证据等级未升级。

| ID | Claim | 论文位置 | 来源文件 | 字段/函数/表格 | 是否直接证据 | 状态与限制 | 是否允许写入摘要 |
|---|---|---|---|---|---|---|---|
| C01 | 问题一为场景 A，问题二为场景 B，问题三在 B 上加 L2 | §1、§2 | 题面 1.5；O/code 三题 evaluator | Task 构造与 evaluate_* | 是 | CONFIRMED；题面/代码直接一致 | 可，按准确题意 |
| C02 | 选手决策仅为操作分组及各核子图顺序 | §3、§4.2 | 题面 B.5；O/code/stub_multicore_cut_and_schedule.py | derive_multicore_plan | 是 | CONFIRMED；时刻、spill、Cache 不可直接控制 | 可 |
| C03 | 固定配置为 L1 512 KiB、UB 128 KiB、DDR 60 bytes/cycle、L2 1 MiB/250 | §3、§6 | O/data/config.txt | capacity/bandwidth/problem_3 | 是 | CONFIRMED；评估不得更改，参数扫描只能另标扩展实验 | 可但无须堆参数 |
| C04 | 实现包含 METIS、DAG 修复、热点筛选、rank/EFT | §4.3–4.8 | C/code/cabp.py | Graph、balanced_partition、repair_acyclic、merge_hotspots、heft_schedule | 是 | CONFIRMED；这些是求解步骤，不叫数学模型 | 可 |
| C05 | 初始分区 N/2N 不保证最终恰好 N/2N 个子图 | §4.4–4.5 | C/code/cabp.py | repair_acyclic；build_plan | 是 | CONFIRMED；不能把初始分区数当最终任务数 | 一般放正文 |
| C06 | 最终 portfolio 含 CABP-N、CABP-2N、Topological64 | §4.8、§5 | C/code/full_suite.py；reports/candidate_scores.csv | job_worker；candidate/status | 是 | CONFIRMED；3 候选评分计入成本，单核整图 | 摘要需明确组合选优 |
| C07 | 1500 行覆盖 100×5×3，无重复/缺组合 | §4.10、附录 C | C/reports/all_cases.csv；data/verification_summary.json | case/cores/problem 唯一键 | 是 | CONFIRMED 为记录完整；不等于原始模拟完整重验 | 仅可写“已提交记录覆盖”，勿当完整复验结论 |
| C08 | 已完整独立核验 1500 份官方原始成绩 | 摘要、结论 | C/reports/final_audit.json；缺逐任务原始结果 | valid/complete_100_cases/final_official_results | 否，仅报告声明 | PARTIAL；原始计划与 gzip 未入库，本机抽查有差异 | 否，待补包和定位 |
| C09 | 问题一四核 portfolio 平均耗时降低 42.567450% | §4.10 | C/reports/all_cases.csv；aggregate.json | all/problem=1/cores=4；逐例 mean_reduction_pct | 直接支持已报统计 | PARTIAL 总体；统计复算 CONFIRMED，执行证据待补 | 暂不用于定稿摘要；草稿须注明已报统计 |
| C10 | 问题二四核 portfolio 平均耗时降低 39.145851% | §5 实验 | C/reports/all_cases.csv；aggregate.json | all/problem=2/cores=4 | 直接支持已报统计 | PARTIAL 总体；相同复现限制 | 暂缓 |
| C11 | 组合选优相对可行 Topological64 无负例 | §4.8、§4.10、§5 | C/code/full_suite.py；reports/aggregate.json | 可行候选 min(makespan,traffic,name)；losses=0 | 是 | CONFIRMED 为所报表格及集合内设计性质；不是 CABP 理论保证 | 可表述设计机制；性能结论暂缓 |
| C12 | CABP-N/CABP-2N 本身始终优于拓扑基准 | 摘要、结论 | C/reports/candidate_aggregate.json | losses：多行大于 0 | 反证 | UNSUPPORTED，已被单候选负例否定 | 否 |
| C13 | 问题二采用场景 B 专用代价生成候选 | §5 | C/code/full_suite.py、solve.py | read_scene_a_config → build_plan | 反证 | UNSUPPORTED；实际沿用 A 估计，B evaluator 独立评分 | 否 |
| C14 | 问题三沿用所选问题二方案 | §6 方法 | C/code/full_suite.py；reports/final_audit.json | selected[2]；problem_2/3.plan.json 保存语句；same_plan_l2_comparisons | 代码直接；历史计划缺失 | PARTIAL 历史逐例同计划，代码机制 CONFIRMED；500 对候选名称一致不足以验证计划相同 | 可解释代码机制，历史同计划证明待包 |
| C15 | L2 是只读 FIFO，算法不能直接 LRU/pin | §6 | O/code/multicore_cut_evaluate_problem_3.py | cache_eligible、insert_cache、popitem(last=False) | 是 | CONFIRMED；命中不更新队列 | 可 |
| C16 | L2 在 1–5 核已报平均加速比为 1.008622–1.022037 | §6 实验 | C/reports/all_cases.csv；data/l2_tables.csv | mean(T2/T3) | 直接支持已报统计 | PARTIAL 执行证据；仅约 0.862%–2.204% 加速幅度 | 暂缓定稿数字 |
| C17 | L2 带来 12%–18% 提升或所有算例都变快 | 摘要、结论 | C/reports/aggregate.json；data/l2_slower_cases.csv | mean_l2_speedup/l2_slower_cases | 反证 | UNSUPPORTED；有 5 个变慢组合、3 个独立 case | 否 |
| C18 | 命中率等于访问命中次数比例 | §6 指标 | O/code/multicore_cut_evaluate_problem_3.py | cache_stats.hit_rate | 反证 | UNSUPPORTED；官方使用命中字节率 | 否 |
| C19 | L2 平均命中字节率从 9.2037% 到 20.4579% | §6 实验 | C/reports/all_cases.csv；data/l2_tables.csv | mean(cache_hit_rate) | 直接支持已报统计 | PARTIAL 执行证据；是逐例率平均，不是全体字节加权率 | 暂缓定稿数字 |
| C20 | L2 后 scheduled_copy_bytes 就是真实 DDR 服务流量 | §6 DDR 讨论 | O/code/problem_3._build_scene_b_tasks/evaluate_problem_3 | data_movement_bytes 在 Cache 仿真前形成 | 反证 | UNSUPPORTED；须分离 hit bytes/DDR 路径流量 | 否 |
| C21 | 热点筛选 1421 次、接受 156 次 | §4.6、§7 | C/reports/merge_audit.json | events/accepted/reasons | 是，已复数 | CONFIRMED 为事件记录；包括两个候选、不能当案例数 | 正文可写事件事实 |
| C22 | 热点合并显著提升总体性能 | §7 消融 | C/reports/ablation_20260927/ablation_effects.json | merge_off 与 full 配对：均值 −0.58/−0.73/−0.77%（问题一/二/三），持平 351/352/352，变快 42/41/41，变慢 7 | 是，实测 | REFUTED；保守合并在全量算例上无正收益，略负 | 否 |
| C23 | 前 10 图校准、后 90 图验证 | 实验设计 | C/code/outputs/final_pilot、full_validation/manifest.json | cases=1:10/11:100；固定候选 | 分组直接；时序间接 | PARTIAL；不得推成未知图理论保证 | 可写分组设计，避免无泄漏证明 |
| C24 | HEFT 风格算法具有无条件 2 倍近似保证 | §4、§7 | 早期建模文档；当前报告明确撤回 | 缺与本题资源约束对应的定理 | 否 | UNSUPPORTED | 否 |
| C25 | METIS 强制最终负载比不超过 1.05 并保证并行度 | §4.4 | C/code/cabp.py | ufactor=50；后续 repair/merge | 否 | UNSUPPORTED；仅启发式目标与初始参数 | 否 |
| C26 | 替换官方 Belady、主动缓存驻留已实现 | §5、§6 | C/code/cabp.py、official.py | 无该输出接口或实现 | 否 | UNSUPPORTED；官方自主执行 spill/FIFO | 否 |
| C27 | 全部候选已做 CPython/PyPy 双重验证 | 可复现性 | C/reports/interpreter_equivalence.json | checks 数量 50；25 条内部元数据有差异 | 反证 | UNSUPPORTED；仅报告内特定样本核对 | 否 |
| C28 | 本机 12 项仓库测试通过 | §7.3 | data/structural_tests.log | Ran 12 tests / OK | 是，本次执行 | CONFIRMED；不证明全量成绩复现 | 正文可写 |
| C29 | 本机全部抽查结果与报告一致 | §7.3 | data/sample_recheck.json | 22 次评估；21 项可配对，10 项指标不同 | 反证 | UNSUPPORTED；需原计划定位 | 否 |
| C30 | 收益与成本可据现有 seconds 推出冷启动效率 | §7.3 | C/reports/candidate_scores.csv；RESULTS_REPORT.md | seconds/cached_from；缺任务原日志 | 否 | UNSUPPORTED；含缓存复用和中断恢复 | 否 |
| C31 | Scene-B-aware、局部搜索、自适应预算是已验证改进 | §7.4 | 当前代码缺相应实现/实验 | 未来方向 | 否 | UNSUPPORTED 为已实现；可明确标为未来工作 | 否 |
| C32 | 参考文献验证报告中全部作者与年份可靠 | 参考文献 | R/04_参考文献/A题_文献验证报告.md；arXiv:2503.22365 | 仓库列 J. Herrmann，原文作者列表未列 | 反证 | UNSUPPORTED；逐条重核，example bib 排除 | 否 |
| C33 | METIS 分区是 CABP 的主导组件 | §7 消融 | C/reports/ablation_20260927/ablation_effects.json；figures/svg/fig_stat_ablation.svg | partition_topological 与 full 配对：均值 ≈ +136%，中位数 ≈ +102%，胜/平/负 ≈ 361/23/16 | 是，实测 | CONFIRMED（100 算例×2–5 核×三问，单一确定性配置，非 portfolio） | 可，须注明为组件消融 |
| C34 | 层次化修复与 rank/EFT 为次要组件 | §7 消融 | C/reports/ablation_20260927/ablation_effects.json | repair_singleton_fallback：p1 均值 +53.3%、中位数 0；scheduler_topological_eft：p1 均值 +1.6% | 是，实测 | CONFIRMED 为所测配置下的贡献量级；中位数 0 表示多数算例方案不变，不等于组件无用 | 可，须附限定语 |

## 主张使用规则

1. 引用数值必须由 `scripts/verify_evidence.py` 从逐例数据生成，查对 `data/paper_tables.csv` 和 `candidate_tables.csv`；不能从本矩阵的舍入文本反推原始精度。
2. 任何 UNSUPPORTED 行不得改写为肯定结论；可以写作局限或未来方向。涉及原始结果的 PARTIAL 行待补包后更新，不能删掉限定词提高结论强度。
3. 图题、摘要、结论与正文使用同一个候选名称和分母。若说“CABP”，须说明是单候选还是固定预算 portfolio。
4. 新增论点须追加证据行；正文最终章节位置变化时同步更新。数字和证据不由 humanizer 改写。
5. 本轮论文实际引用的 7 个来源已核验；不表示历史参考目录所有文献都已核验。未声称参赛队已完成最终人工审阅。正式 AI 使用说明区分本次 Codex 工作与团队实际审阅记录。

## 2026-09-25 计数勘误（正文写作前）

直接读取 data/l2_slower_cases.csv 得到 5 个退化组合、3 个不同算例：case_028、case_067、case_006。原审计的“4 个不同 case”为计数笔误，现更正为 3；5 对周期值与 PARTIAL 证据等级均不改变。

## 2026-09-27 组件消融实测更新

原“消融实验”数值（18%/7%/15%/11%）由 `generate_ablation_data.py` 按固定比例合成，并非移除组件后跑出；该脚本与 `ablation_study.csv`、`ablation_summary.json` 已删除，正文不再引用。真实组件消融由 `03_implementation/cabp/code/run_ablation_v2.py` 完成：100 算例 × 2–5 核 × 问题一/二/三，每个变体独立构造并由未修改的官方评估器打分，产物见 `03_implementation/cabp/reports/ablation_20260927/ABLATION_REPORT.md`。据此 C22 由 UNSUPPORTED 改为 REFUTED（保守合并在本轮算例无正收益），新增 C33、C34。C08/C09/C16/C19 等原始成绩的 PARTIAL 等级不因消融改变。

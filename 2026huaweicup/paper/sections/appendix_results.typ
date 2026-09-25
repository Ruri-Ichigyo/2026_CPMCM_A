#import "../helpers.typ": *


#heading(numbering: none)[附录 C 补充实验结果]
#ai-note

本附录沿用正文的固定分支统计口径。表格完整列出校准/验证分组及两种 CABP 单候选的全量比较。电子数据 `per_case_verified.csv` 含 1500 条最终记录，另附逐例结果 PDF，按 100 个算例、5 个核数汇列三问 Makespan 与新增搬运，便于逐项核对。

#result-table(splitresults, [校准集 10 例与验证集 90 例分开汇总。])
#result-table(candidates1, [问题一纯 CABP 单候选的全 100 例比较。])
#result-table(candidates2, [问题二纯 CABP 单候选的全 100 例比较。])
#result-table(slower, [全部 L2 退化组合及已报原始周期值。])

#ptext[初始分区数与 seed 敏感性仅来自前 10 图的校准记录，不能替代 100 图消融。早期校准中合并开关的汇总指标相同，只能说明该轮统计未观察到收益；缺少逐例原计划时，不能进一步声称每例执行过程完全相同。]
#fig("figS1_sensitivity", [校准集的初始粒度与随机种子敏感性。左图固定 seed=0，右图固定初始分区数为 N。])

#ptext[最终两个 CABP 候选的合并审计共记录 1421 个筛选事件，其中 156 个接受。事件可能来自同一算例的不同候选或多个对子，不能解释为 156 个获益算例。缺少最终全量合并开关配对实验，当前无法估计合并组件对总体 Makespan 的独立贡献。]
#fig("figS2_merge", [热点合并筛选事件统计。接受表示通过保护条件，不表示经过性能增益验证。])

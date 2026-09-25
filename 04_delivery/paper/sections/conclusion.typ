#import "../helpers.typ": *


= 结论
本文围绕多核 NPU 的操作分组、子图分核和核内排序，建立以官方 Makespan 为主目标、以新增搬运为辅助指标的求解框架。CABP 使用加权图划分、商图无环修复、受保护通信热点合并与 rank/EFT 列表调度，构造两种粒度候选，再与 Topological64 组成固定预算 portfolio。

#ptext[依据固定分支保存的 100 例统计，五核时问题一、二 portfolio 的平均单核加速比分别为 #fmt(stat(1,5).mean_speedup,digits:6) 与 #fmt(stat(2,5).mean_speedup,digits:6)，相对各自场景 Topological64 的平均降低率分别为 #fmt(stat(1,5).mean_reduction_pct,digits:6)% 与 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。这些结果属于给定候选集合的已报表现，不构成纯 CABP 单候选的无损保证。]

#ptext[问题二通过 B 的官方执行机制选择候选，尚未构造完整的 B 专用代价；问题三沿用问题二计划，分析只读 FIFO L2 的影响。已报 L2 平均加速幅度较小且存在退化组合，说明命中率不能代替最终执行时间评价。模型后续改进应同时完善代价函数与原始实验归档，以支持更细的因果分析和跨环境重放。]


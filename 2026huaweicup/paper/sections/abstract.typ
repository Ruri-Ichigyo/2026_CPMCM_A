#import "../helpers.typ": *


#align(center, text(font: ("Heiti SC", "PingFang SC"), size:16pt, weight:"bold")[基于通信感知平衡划分的多核 NPU 计算图调度与缓存性能分析])
#v(1em)
#align(center)[摘要]
多核神经网络处理器的执行时间同时受到操作依赖、计算负载、张量搬运与存储容量约束。针对三个逐步改变执行机制的场景，本文以操作分组、子图分核和核内顺序为决策，以官方执行模型的最终 Makespan 为主目标，以新增搬运为辅助指标，建立通信感知平衡划分与调度方法 CABP。

对于每子图独立 Task 的场景 A，以操作周期和张量字节数构造加权图，通过 METIS 初始划分、商图无环修复及受保护通信热点合并形成子图，再依据 upward rank 与近似最早完成时间分配核心。分别从 N 和 2N 个初始分区构造 CABP 候选，与 Topological64 组成固定预算 portfolio，使用官方 Makespan、额外搬运和候选名称的字典序选择方案。其特点是将便于构造的近似模型与真实执行评分分开，并保留单候选评价。

对于允许同核复用的场景 B，沿用上述候选生成框架，以 B 的官方执行模型重新评价和选优；当前生成器尚未显式建立完整的驻留收益与容量压力代价。对于加入共享只读 FIFO L2 的场景，固定问题二所选计划，开展无 L2 与有 L2 的配对性能分析。

#ptext[固定分支保存的 100 个算例记录中，五核时问题一、二 portfolio 的平均单核加速比分别为 #fmt(stat(1,5).mean_speedup,digits:6) 和 #fmt(stat(2,5).mean_speedup,digits:6)，相对各自场景 Topological64 的平均耗时降低率分别为 #fmt(stat(1,5).mean_reduction_pct,digits:6)% 和 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。1 至 5 核的 L2 平均加速比减 1 约为 #fmt(100*(stat(3,1).mean_l2_speedup - 1),digits:3)% 至 #fmt(100*(stat(3,5).mean_l2_speedup - 1),digits:3)%，且存在退化组合。统计结果已完成一致性复算；部分原始逐实例执行计划缺失，跨环境完全重生成一致性仍需进一步核验。]

结果支持在给定候选预算内联合考虑通信与负载，并通过真实执行模型选择方案；不构成全局最优或纯 CABP 无损保证。进一步改进需细化场景 B 代价、共享带宽竞争模型，并补齐原始执行计划和组件配对消融。

#v(0.8em)
*关键词：* 多核 NPU；计算图划分；通信感知；列表调度；FIFO 缓存

#import "../helpers.typ": *


#align(center, text(font: ("Heiti SC", "PingFang SC"), size:16pt, weight:"bold")[基于通信感知平衡划分的多核 NPU 计算图调度])
#v(1em)
#align(center)[摘要]
多核神经网络处理器的执行效率同时受到操作依赖、计算负载、数据搬运和片上存储容量等因素影响。针对不同执行机制下的多核计算图划分与调度问题，本文以最小化最终执行时间为主要目标，并兼顾新增数据搬运开销，建立通信感知平衡划分与调度方法（Communication-Aware Balanced Partitioning，CABP）。

对于场景 A，首先依据操作周期和张量字节数构造加权操作图，采用 METIS 图划分算法完成初始划分，并通过商图无环修复和通信热点安全合并得到可执行子图；随后结合异构最早完成时间算法（Heterogeneous Earliest Finish Time，HEFT）中的上行排序值（upward rank）和最早完成时间准则，完成多核分配与核内排序。为提高方案稳定性，分别从 \(N\) 和 \(2N\) 个初始分区生成 CABP 候选，并与 Topological64 拓扑划分基准共同构成固定预算候选集，再依据实际执行时间与通信开销完成选优。对于场景 B，沿用 CABP 候选生成框架，并采用场景 B 的执行模型重新评价候选方案；对于加入共享只读 FIFO L2 的场景，则固定问题二所选方案，对比无 L2 与有 L2 条件下的性能变化。


#ptext[在 100 个测试算例上，五核条件下问题一和问题二的平均单核加速比分别达到 #fmt(stat(1,5).mean_speedup,digits:4) 和 #fmt(stat(2,5).mean_speedup,digits:4)，相较对应场景下的 Topological64 基准，平均执行时间分别降低 #fmt(stat(1,5).mean_reduction_pct,digits:2)% 和 #fmt(stat(2,5).mean_reduction_pct,digits:2)%。在问题三中，1 至 5 核条件下 L2 带来的平均加速幅度约为#fmt(100*(stat(3,1).mean_l2_speedup - 1),digits:2)% 至 #fmt(100*(stat(3,5).mean_l2_speedup - 1),digits:2)%，同时存在少量性能退化算例，说明缓存命中率并不能直接等价为整体执行时间收益。]

结果表明，在固定候选预算下，联合考虑计算负载与通信代价，并利用真实执行模型对候选方案进行评价，能够有效改善多核 NPU 计算图的调度性能。

#v(0.8em)
*关键词：* 多核 NPU；计算图划分；通信感知；列表调度；FIFO 缓存

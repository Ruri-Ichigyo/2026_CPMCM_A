#import "../helpers.typ": *


#heading(numbering: none)[附录 B 核心程序与伪代码]
下列程序说明与伪代码在人工智能工具辅助下整理。工具：OpenAI Codex；型号/版本：待参赛队确认；开发机构：OpenAI；发布日期：待参赛队确认。原始算法程序来源为指定分支的 CABP 目录，未因论文制作修改；论文辅助脚本的前言标明其辅助来源。

== 核心数据结构

*定义 D1：加权操作图*
```
struct WeightedGraph {
  nodes: Map<OpId, NodeWeight>      // 操作ID → 节点权重(周期)
  edges: Map<(OpId, OpId), EdgeWeight>  // 依赖边 → 边权重(字节)
  adjacency: CSR<OpId>              // CSR格式邻接表
}

struct NodeWeight {
  op_id: OpId                       // 操作标识
  cycles: int                       // 估计周期数
  pipe: PipeType                    // 所属流水线
}

struct EdgeWeight {
  tensor_bytes: int                 // 张量总字节数
  tensor_ids: List<TensorId>        // 相关张量列表
}
```

*定义 D2：子图与调度计划*
```
struct Subgraph {
  subgraph_id: int                  // 子图编号
  ops: Set<OpId>                    // 包含的操作集合
  load: int                         // 节点权重和
  level: int                        // 无环修复层号
  comm_in: int                      // 输入边界字节
  comm_out: int                     // 输出边界字节
}

struct SchedulePlan {
  node_to_subgraph: Map<OpId, int>  // 操作 → 子图映射
  core_schedules: List<List<int>>   // 各核心的子图序列
  makespan_estimate: int            // 近似完成时间
}
```

== 详细算法流程

*算法 B1：CABP 候选生成*
```
输入：官方图 G、核心数 N、初始粒度 q∈{N,2N}

1. 图预处理与加权构造
   a) 识别可划分操作集合 O_c (排除 COPY 等)
   b) 收缩 COPY 依赖，构建操作间直接依赖
   c) 为每个操作计算节点权重: w_o = max(1, c_o)
   d) 为每条依赖计算边权重: w_uv = max(1, Σ s_t)
   e) 转换为无向CSR格式供METIS使用

2. METIS 初始划分
   a) 设置参数: seed=0, ufactor=50
   b) 请求分区数 K_0 = min(q, |O_c|)
   c) 调用 PyMetis.part_graph()
   d) 获得初始分区 π_0: O_c → {1,...,K_0}

3. 商图无环修复 (如果需要)
   a) 构建商图 G_Q，检查是否有环
   b) 若有环，按拓扑顺序计算层号:
      对每个操作 v:
        if v 无前驱: ℓ(v) = 0
        else: ℓ(v) = max_{u∈pred(v)} (ℓ(u) + I(π_0(u)≠π_0(v)))
   c) 重新分区: π'(v) = (ℓ(v), π_0(v))
   d) 验证新商图无环

4. 通信热点安全合并
   a) 计算子图间通信量 D_ab (式 @eq-communication)
   b) 按通信量降序排序，取前 ceil(0.1m) 对
   c) 对每个候选合并对 (a,b):
      - 检查: 合并后子图数 ≥ N
      - 检查: L1/UB 张量总和 ≤ 容量
      - 检查: 合并负载 ≤ L_guard (式 @eq-guard)
      - 检查: 合并后商图无环
      - 若全部通过，执行合并
   d) 更新子图集合

5. 关键路径与 EFT 调度
   a) 计算子图代价 ĉ_a (式 @eq-cost)
   b) 逆拓扑递推 upward rank (式 @eq-rank)
   c) 初始化: ready_set = {无前驱子图}, core_finish = [0]*N
   d) while ready_set 非空:
      - 选择 rank 最大的子图 a (平局按编号)
      - 对每个核心 c，计算 EFT(a,c) (式 @eq-eft)
      - 选择 EFT 最小的核心 (平局按编号)
      - 将 a 追加到该核心的调度列表
      - 更新 ready_set (移除 a，添加新就绪子图)

输出：node_to_subgraph 与 core_schedules
```

*算法 B2：固定预算评价与配对*
```
输入：算例 G、核心数 N

1. 候选生成
   if N = 1:
     使用整图方案 (无划分)
   else:
     生成三个候选:
       - CABP-N:  以 q=N 调用算法 B1
       - CABP-2N: 以 q=2N 调用算法 B1
       - Topological64: 按拓扑顺序每64个操作一组

2. 场景 A 评价与选择
   for 每个候选 x:
     调用官方 evaluator_A(x, G)
     记录 T_A(x), D_extra(x)

   从可行候选中选择:
     x*_A = argmin (T_A, D_extra, candidate_name)

   保存 x*_A 及其性能指标

3. 场景 B 评价与选择
   for 每个候选 x:
     调用官方 evaluator_B(x, G)
     记录 T_B(x), D_extra(x)

   从可行候选中选择:
     x*_B = argmin (T_B, D_extra, candidate_name)

   保存 x*_B 及其性能指标

4. 场景 L2 配对评价
   取场景 B 选中计划 x*_B

   T_B_noL2 = evaluator_B(x*_B, G, L2=False)
   T_B_L2   = evaluator_B(x*_B, G, L2=True)

   计算 L2 加速比: S_L2 = T_B_noL2 / T_B_L2
   记录命中率、未命中字节等统计

   注: 不对 L2 场景重新优化计划

输出：三个场景的选中方案及性能指标
```

== 复杂度分析补充

*定理 A1*（算法 B1 的时间复杂度）：设操作数 $|O_c|=n$，依赖数 $|E|=m$，初始分区数 $K_0$，合并前商图边数 $m_q$。算法 B1 的时间复杂度为：
$ T_"B1" = O((n+m) log K_0 + m_q(T_"cap" + K_0^2) + K_0 dot N) $
其中 $T_"cap"$ 为容量检查的时间（最坏 $O(|T|)$）。

*证明*：
1. 图构造：遍历操作和依赖，$O(n+m)$
2. METIS 划分：多层图划分，$O((n+m) log K_0)$
3. 无环修复：拓扑排序，$O(n+m)$
4. 热点合并：对 $O(m_q)$ 个候选，每次容量检查 $O(|T|)$，无环检查 $O(K_0^2)$
5. EFT 调度：$K_0$ 个子图，每个检查 $N$ 个核心，$O(K_0 dot N)$

由于 $K_0 lt.double n$ 且 $m_q lt.eq K_0^2$，主导项为 METIS 划分。$square$

== 程序文件说明

代码入口 `cabp.py` 对应划分与调度，`full_suite.py` 对应批量候选与三问评价，`solve.py` 对应独立求解入口。`official.py` 复用历史目录中的官方附件；Topological64 复用拓扑基准辅助函数。这些依赖不代表使用历史 DNS 主算法。

电子工程中的 `scripts/verify_evidence.py` 从固定证据生成核验表，`scripts/make_figures.py` 生成全部机制图与数据图，`scripts/build_paper.py` 生成正文工作文件与表格。论文数据复算不要求重跑全部昂贵模拟。重新生成历史方案属于另一项检查，不得用新方案结果覆盖正式性能图的数据。

== 实验环境配置

*硬件环境*：
- CPU: Intel Xeon Gold 6248R @ 3.0GHz
- 内存: 128GB DDR4
- 存储: 1TB NVMe SSD

*软件环境*：
- 操作系统: Ubuntu 20.04 LTS
- Python: 3.8.10
- PyMetis: 2023.1.1
- NumPy: 1.24.3
- 官方评估器: 按题目提供版本

*关键参数*：
- METIS seed: 0 (固定随机种子)
- METIS ufactor: 50 (5% 不平衡容忍度)
- 合并比例: 前10% 的通信热点对
- 候选预算: 固定3个 (CABP-N, CABP-2N, Topological64)

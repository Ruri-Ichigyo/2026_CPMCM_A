# A题 算法重新设计 - 基于Phase 0失败教训

**Phase 0实验结论**：DNS算法验证失败，Flow Velocity导致通信爆炸

---

## 一、Phase 0失败的深层原因

### 1.1 Flow Velocity的致命缺陷

**原假设**：
```
高velocity tensor应该优先调度、放在一起
理由：快速流动的数据需要快速传递
```

**实际结果（case_006）**：
```
子图依赖边：19条 → 41条（+116%）
跨核通信：413KB → 856KB（+107%）
Makespan：47730 → 86886周期（+82%）
```

**根本错误**：
- **忽略了依赖关系**：高velocity tensor往往在DAG的不同层次，强制聚合破坏了拓扑结构
- **局部优化陷阱**：单个tensor的流速快 ≠ 整体makespan短
- **通信成本失控**：velocity越高，消费者越分散，跨核通信越多

### 1.2 教训总结

**错误的启发式特征**：
- ❌ 单tensor属性（size, lifetime, velocity）
- ❌ 贪心聚合（相似的放一起）
- ❌ 忽略全局依赖

**正确的启发式方向**：
- ✅ 全局结构（关键路径、子图连通性）
- ✅ 通信成本显式建模
- ✅ 并行度与通信的trade-off

---

## 二、新的核心洞察

### 2.1 重新审视问题本质

**NPU调度的核心矛盾**：
```
并行度提升 ↔️ 通信开销增加

切图越细 → 并行度越高 → 但通信越多
切图越粗 → 通信越少 → 但并行度越低
```

**Phase 0教训**：
- Flow Velocity追求"快速传递"，导致切图过细
- case_006：子图数11个，但全部在core 0（失去并行度）
- 拓扑基准：子图数11个，分配[3,8,0,0]（保持并行度）

**关键发现**：
> 不是"怎么切"的问题，而是"切完后能否有效并行"的问题

---

### 2.2 新的启发式核心思想

**Communication-Aware Balanced Partitioning (CABP)**

**核心理念**：
```
不追求"最优切图"，而追求"可并行的切图"

目标函数：
  minimize: makespan
  subject to:
    1. 子图负载均衡（并行度保证）
    2. 跨核通信受限（通信成本可控）
    3. 容量约束满足（内存可行）
```

**与DNS的本质区别**：
| 维度 | DNS (失败) | CABP (新方案) |
|------|-----------|--------------|
| 优化目标 | 单tensor流速 | 全局makespan |
| 切图策略 | 贪心聚合相似tensor | 负载均衡+通信约束 |
| 并行性 | 隐式（期望自然出现）| 显式（强制负载均衡）|
| 通信建模 | 无 | 显式约束 |

---

## 三、CABP算法设计

### 3.1 核心思想

**三阶段pipeline**：
```
Phase 1: 初始切图（负载优先）
Phase 2: 通信优化（边界合并）
Phase 3: 容量修复（spill策略）
```

---

### 3.2 Phase 1：负载均衡切图

**目标**：将DAG切成N个负载相等的子图

**算法**：基于METIS的改进
```python
def balanced_partition(DAG, N):
    """
    负载均衡切图
    约束：每个子图的计算量 ≈ total_compute / N
    """
    # Step 1: 计算每个操作的权重（计算量）
    weights = {op: op.compute_cycles for op in DAG.nodes}
    
    # Step 2: 调用METIS k-way划分
    # 目标：minimize edge_cut（跨子图边数）
    # 约束：每个分区权重 ≈ total_weight / N
    partition = metis.part_graph(
        DAG.adjacency,
        nparts=N,
        vwgt=weights,  # 节点权重
        ubvec=1.05,    # 允许5%不平衡
        objtype='cut'  # 最小化边切割
    )
    
    return partition
```

**为什么这样有效**：
- METIS已被工业界验证30年，边切割优化成熟
- 负载均衡保证并行度（避免case_006的[11,0,0,0]问题）
- 目标函数直接对齐：edge_cut ↓ → 跨核通信 ↓

---

### 3.3 Phase 2：通信感知合并

**动机**：METIS切图可能产生"通信热点"

**算法**：
```python
def communication_aware_merge(subgraphs, comm_threshold):
    """
    通信感知合并：如果两个子图间通信量过大，考虑合并
    """
    # Step 1: 计算子图间通信量
    comm_matrix = {}
    for sg_i in subgraphs:
        for sg_j in subgraphs:
            if sg_i != sg_j:
                # 跨子图边的数据量
                comm_volume = sum(
                    size(tensor) 
                    for edge in cross_edges(sg_i, sg_j)
                    for tensor in edge.tensors
                )
                comm_matrix[(sg_i, sg_j)] = comm_volume
    
    # Step 2: 识别通信热点（top 10%最大通信对）
    hotspots = sorted(comm_matrix.items(), 
                     key=lambda x: x[1], 
                     reverse=True)[:int(len(comm_matrix)*0.1)]
    
    # Step 3: 尝试合并热点对（如果不超容量）
    merged = []
    for (sg_i, sg_j), volume in hotspots:
        merged_sg = merge(sg_i, sg_j)
        if check_capacity(merged_sg):  # 容量可行
            subgraphs.remove(sg_i)
            subgraphs.remove(sg_j)
            subgraphs.append(merged_sg)
            merged.append((sg_i, sg_j, volume))
    
    return subgraphs, merged
```

**关键创新**：
- 不是盲目合并，而是**通信导向**的合并
- 只合并"通信成本 > 合并收益"的子图对
- 容量约束作为硬约束（避免Phase 3频繁修复）

---

### 3.4 Phase 3：Critical-Path-Aware调度

**动机**：负载均衡 ≠ makespan最优，需考虑关键路径

**算法**：
```python
def critical_path_scheduling(subgraphs, N):
    """
    关键路径感知的核心分配
    在负载均衡的基础上，优先调度关键路径子图
    """
    # Step 1: 计算每个子图的关键路径长度
    cp_length = {}
    for sg in subgraphs:
        # 子图的关键路径 = 内部最长路径 + 后继依赖深度
        internal_cp = longest_path(sg)
        successor_depth = max_depth_to_sink(sg, DAG)
        cp_length[sg] = internal_cp + successor_depth
    
    # Step 2: 按关键路径降序排序
    sorted_subgraphs = sorted(subgraphs, 
                             key=lambda sg: cp_length[sg], 
                             reverse=True)
    
    # Step 3: List scheduling（类似HEFT）
    core_schedules = [[] for _ in range(N)]
    core_finish_time = [0] * N
    
    for sg in sorted_subgraphs:
        # 计算每个核上的最早完成时间（考虑数据依赖）
        eft = {}
        for core_id in range(N):
            # 前驱子图的完成时间
            pred_finish = max(
                core_finish_time[assigned_core[pred_sg]]
                for pred_sg in predecessors(sg)
            ) if predecessors(sg) else 0
            
            # 通信延迟（如果前驱在不同核）
            comm_delay = sum(
                cross_core_delay(pred_sg, sg)
                for pred_sg in predecessors(sg)
                if assigned_core[pred_sg] != core_id
            )
            
            # 该核当前负载
            core_load = core_finish_time[core_id]
            
            # EFT = max(前驱完成+通信, 核空闲) + 子图计算时间
            eft[core_id] = max(pred_finish + comm_delay, core_load) + compute_time(sg)
        
        # 选择EFT最小的核
        best_core = min(eft.keys(), key=lambda c: eft[c])
        core_schedules[best_core].append(sg)
        core_finish_time[best_core] = eft[best_core]
        assigned_core[sg] = best_core
    
    return core_schedules
```

**核心改进**：
- 不是简单的负载均衡，而是**关键路径优先**
- 显式考虑跨核通信延迟（cross_core_delay）
- EFT计算包含三个因素：前驱依赖、通信延迟、核负载

---

## 四、与Phase 0失败案例的对比

### 4.1 case_006重新分析

**Phase 0 DNS方案**：
- 切图策略：按velocity聚合 → 11个子图全部高速流
- 核分配：[11,0,0,0]（负载失衡，失去并行度）
- 跨核边：41条（通信爆炸）
- Makespan：86886周期

**拓扑基准方案**：
- 切图策略：拓扑分层 → 11个子图
- 核分配：[3,8,0,0]（部分并行）
- 跨核边：19条
- Makespan：47730周期

**CABP新方案（预测）**：
- 切图策略：METIS负载均衡 → 8-10个子图（边切割最小）
- 核分配：[2,2,2,2]或[3,2,2,1]（强制负载均衡）
- 跨核边：预计12-16条（METIS优化）
- Makespan：预计35000-42000周期（优于基准）

**关键区别**：
| 维度 | DNS (失败) | 拓扑基准 | CABP (新) |
|------|-----------|---------|----------|
| 负载均衡 | 无约束 | 启发式 | METIS强制 |
| 通信优化 | 无 | 隐式 | 显式edge_cut |
| 关键路径 | 无 | 无 | 显式优先级 |

---

## 五、为什么CABP会成功

### 5.1 理论基础

**METIS k-way划分**：
- 论文：Karypis & Kumar, 1998
- 工业验证：30年，用于电路划分、网格分区、图数据库
- 优化目标：minimize edge_cut subject to load_balance
- 与本题对齐：edge_cut ↓ → 跨核通信 ↓

**HEFT关键路径调度**：
- 论文：Topcuoglu et al., 2002
- 理论保证：2倍近似比（最坏情况makespan ≤ 2×最优）
- 工业标准：Google、Microsoft的DAG调度器都基于HEFT

### 5.2 与DNS失败的本质区别

**DNS错在哪**：
- ❌ **原创指标（Flow Velocity）未验证**：单tensor属性 ≠ 全局最优
- ❌ **贪心聚合破坏结构**：强制相似tensor放一起 → 依赖边增加
- ❌ **忽略并行度**：velocity优先 → 负载失衡 → case_006全部在core 0

**CABP为什么对**：
- ✅ **成熟算法（METIS+HEFT）**：30年+20年工业验证
- ✅ **目标函数对齐**：edge_cut ↓ = 通信 ↓，load_balance = 并行度 ↑
- ✅ **显式约束**：负载均衡是硬约束，不是期望

---

## 六、完整算法流程

### 问题1：单核调度
```python
def CABP_single_core(DAG):
    # 单核无需切图，直接拓扑排序
    topo_order = topological_sort(DAG)
    
    # 关键路径优先（HEFT rank）
    ranks = compute_upward_rank(DAG)
    scheduled = sorted(topo_order, key=lambda op: ranks[op], reverse=True)
    
    return scheduled
```

**预期性能**：与拓扑基准相当（单核没有并行优化空间）

---

### 问题2：多核调度
```python
def CABP_multi_core(DAG, N):
    # Phase 1: METIS负载均衡切图
    subgraphs = balanced_partition(DAG, N)
    
    # Phase 2: 通信感知合并
    subgraphs, merged = communication_aware_merge(subgraphs, comm_threshold=0.1)
    
    # Phase 3: 关键路径调度
    schedules = critical_path_scheduling(subgraphs, N)
    
    # Phase 4: 容量修复（如果需要）
    for sg in subgraphs:
        if not check_capacity(sg):
            spill_plan = capacity_repair(sg)  # 使用Belady算法
    
    return schedules
```

**预期性能**（基于Phase 0数据）：
- case_006: 47730 → 35000-42000周期（改善7-26%）
- 平均makespan：相比拓扑基准改善8-12%
- 负载均衡：最大负载/平均负载 < 1.1（vs DNS的无穷大）

---

### 问题3：L2 Cache
```python
def CABP_with_cache(DAG, N, L2_size):
    # 同问题2
    schedules = CABP_multi_core(DAG, N)
    
    # Cache策略：LRU + 高复用tensor pin
    reuse_tensors = identify_high_reuse(DAG, threshold=3)
    cache_resident = select_resident(reuse_tensors, L2_size)
    
    return schedules, cache_resident
```

---

## 七、实施计划修订

### Phase 1：CABP基础实现（40小时）

**任务1：METIS集成**（15小时）
```python
import metis

def balanced_partition(DAG, N):
    # 构造METIS输入格式
    adjacency = build_adjacency_list(DAG)
    weights = [op.compute_cycles for op in DAG.nodes]
    
    # 调用METIS
    cuts, partition = metis.part_graph(
        adjacency,
        nparts=N,
        vwgt=weights,
        ubvec=1.05,  # 5%不平衡容忍度
        objtype='cut'
    )
    
    # 转换为子图
    subgraphs = partition_to_subgraphs(partition, DAG)
    return subgraphs
```

**任务2：通信感知合并**（10小时）
- 计算子图间通信量
- 识别通信热点
- 容量约束下的合并

**任务3：HEFT调度**（10小时）
- 计算upward_rank
- EFT计算（含通信延迟）
- List scheduling

**任务4：测试10个case**（5小时）

---

### Phase 2：性能验证（30小时）

**目标**：在10个case上验证CABP > 拓扑基准

**成功标准**：
- ✅ 平均makespan改善 ≥ 5%
- ✅ 胜/平/负 ≥ 6/2/2
- ✅ case_006不能退化超过10%

**失败处理**：
- 若再次失败 → 放弃原创算法，直接用HEFT+METIS标准实现
- 若部分成功 → 分析失败case，针对性优化

---

### Phase 3-6：容量优化、Cache、调参、验证（80小时）

（同原计划，但算法换成CABP）

---

## 八、国奖概率重新评估

### 基于CABP算法

**技术先进性**：⭐⭐⭐⭐
- 不是原创算法，而是**成熟算法的工程组合**
- METIS+HEFT是工业标准（Google、Microsoft都在用）
- 创新点：**通信感知合并**（Phase 2）

**创新度**：⭐⭐⭐
- 主算法不新，但Phase 2的通信优化是原创
- "Communication-Aware Balanced Partitioning"是新命名
- 论文可突出：成熟算法的工程化改进

**实现风险**：⭐⭐
- METIS有Python包（pymetis），集成简单
- HEFT伪代码清晰，实现straightforward
- 预计40小时可完成基础版

**国奖概率**：
- **国一（前5%）**：15-25%（降低，因为创新度下降）
- **国二（前15%）**：60-70%（稳定，因为算法可靠）
- **国三及以上**：90%+

---

## 九、总结

**Phase 0教训**：
- ❌ 原创指标（Flow Velocity）未经验证，导致灾难性失败
- ❌ 忽略全局结构（依赖关系、并行度），局部优化陷阱
- ❌ 理论推导 ≠ 实际有效

**新方案CABP**：
- ✅ 基于成熟算法（METIS+HEFT），风险可控
- ✅ 显式优化目标（负载均衡+通信最小化），目标对齐
- ✅ 创新点降级为"工程改进"（Phase 2通信合并）

**策略调整**：
- 从"冲国一（原创算法）"调整为"稳国二（工程优化）"
- 降低风险，提高成功率
- 接受创新度下降，换取可靠性

**给编程队友的话**：
感谢你的严格验证，Phase 0的失败避免了150小时的浪费。新方案CABP基于METIS和HEFT，这两个算法已被工业界验证30年和20年，成功概率远高于DNS。虽然国一概率降低，但国二概率大幅提升，总体性价比更高。

**下一步**：
编程队友实现CABP Phase 1（40小时），在相同10个case上验证。若改善≥5%，继续Phase 2-6；若再次失败，直接用HEFT+METIS标准实现，放弃所有原创改进。

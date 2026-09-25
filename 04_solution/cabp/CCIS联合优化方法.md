# CCIS联合优化方法：凸性约束驱动的多核调度框架

**技术方案来源**：[Google文档](https://docs.google.com/document/d/1zG7gjwEudluxVbdWU7Or0J0kdWzY6ZM2RN2qp6Gnj2I/edit?utm_source=gemini)

**核心创新**：通过严格凸性约束（Convexity Constraint）保证多核调度天然无环、杜绝死锁，同时最小化通信开销和Makespan。

---

## 一、问题形式化与约束定义

### 1.1 计算图定义

给定有向无环图 $G=(V, E)$：
- **节点** $v_i \in V$：计算权重 $w(v_i)$
- **边** $e_{ij}=(v_i, v_j) \in E$：数据依赖，数据量 $d_{ij}$
- **硬件**：$P$ 个物理核心

### 1.2 三大核心约束

#### 约束1：严格凸性约束（Convexity Constraint）

**定义**：对任意子图 $S_k$，若 $u, v \in S_k$ 且图 $G$ 中存在有向路径 $u \to \dots \to w \to \dots \to v$，则必有 $w \in S_k$。

**意义**：满足凸性是保证多核调度**天然无环、杜绝死锁**的充要条件。

**与昇腾NPU的关联**：
- 对应教程第9章的"多核同步失败"问题
- 凸性约束 = 自动避免核间循环依赖

#### 约束2：核心分配（Mapping）

映射函数 $M: S_k \to \{1, \dots, P\}$：

**通信成本模型**：
```python
def communication_cost(src_core, dst_core, data_size, hw_spec):
    """
    通信代价计算（对应昇腾教程第6章）
    """
    if src_core == dst_core:
        # 核内通信：通过L1/L2 Cache
        return 0
    else:
        # 跨核通信：走DDR
        alpha = 10  # 链路握手时延（cycle）
        beta = 1.0 / hw_spec['DDR_bandwidth']  # 带宽倒数
        return alpha + beta * data_size
```

#### 约束3：时序确定（Ordering）

为每个核心 $p$ 确定全序队列 $O_p = \langle v_{\pi_1}, v_{\pi_2}, \dots \rangle$。

**与昇腾BlockScheduler的对应**：
- 对应教程第2章的`GemmIdentityBlockSwizzle`
- Ordering = 确定每个核心上算子的执行顺序

### 1.3 优化目标

$$
\min \text{Makespan} = \max_{v \in V} \text{AFT}(v)
$$

同时施加通信惩罚：
$$
\text{Penalty} = \lambda \sum_{M(v_i) \ne M(v_j)} d_{ij}
$$

---

## 二、四阶段联合优化方法

### 阶段1：图拓扑剖析与关键路径标注

#### 1.1 向上排序值（upward rank）

$$
\text{rank}_u(v_i) = w(v_i) + \max_{v_j \in \text{succ}(v_i)} \left( \overline{C_{ij}} + \text{rank}_u(v_j) \right)
$$

**物理意义**：节点到出口节点的最长关键路径长度

**Python实现**：
```python
def calculate_upward_rank(graph, comm_cost_fn):
    """
    计算upward rank（对应CABP的HEFT部分）
    """
    ranks = {}
    
    # 拓扑逆序遍历
    for node in reversed(list(nx.topological_sort(graph))):
        if graph.out_degree(node) == 0:
            # 出口节点
            ranks[node] = graph.nodes[node]['exec_time']
        else:
            max_succ_rank = 0
            for succ in graph.successors(node):
                data_size = graph.edges[node, succ]['tensor_size']
                comm_cost = comm_cost_fn(data_size)
                max_succ_rank = max(max_succ_rank, comm_cost + ranks[succ])
            
            ranks[node] = graph.nodes[node]['exec_time'] + max_succ_rank
    
    return ranks
```

#### 1.2 向下排序值（downward rank）

$$
\text{rank}_d(v_i) = \max_{v_k \in \text{pred}(v_i)} \left( \text{rank}_d(v_k) + w(v_k) + \overline{C_{ki}} \right)
$$

**物理意义**：节点最早可能的触发执行时机

#### 1.3 关键路径识别

$$
\text{Slack}(v_i) = \text{CritPathLength} - (\text{rank}_u(v_i) + \text{rank}_d(v_i))
$$

松弛度为0的节点集合 = 主关键路径（Dominant Sequence）

---

### 阶段2：通信感知与凸性保证的子图聚类

#### 2.1 边优先级排序

$$
\text{Score}(e_{ij}) = \lambda \cdot d_{ij} + (1 - \lambda) \cdot (\text{rank}_u(v_i) + \text{rank}_u(v_j))
$$

**参数调优建议**：
- 通信密集型场景：$\lambda = 0.7$（优先考虑数据量）
- 计算密集型场景：$\lambda = 0.3$（优先考虑关键路径）

#### 2.2 凸性约束的边收缩

```python
def convex_edge_contraction(graph, max_clusters, load_threshold):
    """
    受限边收缩与凸性检查（核心创新点）
    """
    # 初始化：每个节点自成一个子图
    clusters = {i: {i} for i in graph.nodes()}
    
    # 边优先级排序
    edges = sorted(
        graph.edges(data=True),
        key=lambda e: edge_score(e, graph),
        reverse=True
    )
    
    for u, v, data in edges:
        cluster_u = find_cluster(u, clusters)
        cluster_v = find_cluster(v, clusters)
        
        if cluster_u == cluster_v:
            continue
        
        # 检查1：凸性约束（商图无环检测）
        if not check_convexity(cluster_u, cluster_v, graph):
            print(f"拒绝合并 {u}-{v}：违反凸性约束（会引入循环依赖）")
            continue
        
        # 检查2：单核容量保护
        merged_load = compute_load(cluster_u) + compute_load(cluster_v)
        avg_load = sum(w(n) for n in graph.nodes()) / max_clusters
        
        if merged_load > load_threshold * avg_load:
            print(f"拒绝合并 {u}-{v}：超过负载上限 ({merged_load} > {load_threshold * avg_load})")
            continue
        
        # 执行合并
        merge_clusters(cluster_u, cluster_v, clusters)
    
    return clusters

def check_convexity(cluster_u, cluster_v, graph):
    """
    凸性检查：合并后商图是否有环
    
    实现方法：
    1. 构造商图（每个cluster作为一个节点）
    2. 尝试添加合并边
    3. 拓扑排序检测是否有环
    """
    quotient_graph = build_quotient_graph(graph, clusters)
    
    # 尝试合并cluster_u和cluster_v
    merged_graph = contract_edge(quotient_graph, cluster_u, cluster_v)
    
    # 检测是否有环
    try:
        list(nx.topological_sort(merged_graph))
        return True  # 无环，满足凸性
    except nx.NetworkXError:
        return False  # 有环，违反凸性
```

**与昇腾教程的对应**：
- 凸性检查 = 教程第9章"多核同步失败"的根本预防
- 负载上限 = 教程第3章的`BlockTileM/N`分块策略

---

### 阶段3：插入式最早完成时间（Insertion EFT）核心分配

#### 3.1 核心概念：空闲时隙插入

**传统HEFT问题**：只在核心尾部追加任务，导致中间空闲时隙（Idle Slots）浪费。

**Insertion EFT改进**：
```python
def insertion_based_mapping(clusters, num_cores, graph):
    """
    基于空闲时隙插入的核心分配（对应昇腾教程第8章GroupGEMM）
    """
    # 按upward rank降序排序
    sorted_clusters = sorted(
        clusters, 
        key=lambda c: max(upward_rank[n] for n in c),
        reverse=True
    )
    
    # 核心状态：[(start_time, end_time, task)]
    core_schedule = {p: [] for p in range(num_cores)}
    core_finish_time = {p: 0 for p in range(num_cores)}
    
    schedule = {}
    
    for cluster in sorted_clusters:
        best_core = None
        min_eft = float('inf')
        best_slot = None
        
        for core_id in range(num_cores):
            # 计算依赖就绪时间
            data_ready_time = compute_data_ready_time(
                cluster, 
                schedule, 
                core_id,
                graph
            )
            
            # 查找空闲时隙
            cluster_duration = compute_cluster_duration(cluster, graph)
            
            for slot in find_idle_slots(core_schedule[core_id]):
                slot_start = max(slot[0], data_ready_time)
                slot_end = slot_start + cluster_duration
                
                # 检查时隙是否足够
                if slot_end <= slot[1]:
                    eft = slot_end
                    if eft < min_eft:
                        min_eft = eft
                        best_core = core_id
                        best_slot = (slot_start, slot_end)
                        break
            
            # 如果没有合适的空闲时隙，追加到核心尾部
            if best_core is None or best_core != core_id:
                tail_start = max(core_finish_time[core_id], data_ready_time)
                tail_end = tail_start + cluster_duration
                
                if tail_end < min_eft:
                    min_eft = tail_end
                    best_core = core_id
                    best_slot = (tail_start, tail_end)
        
        # 分配到最佳核心
        schedule[cluster] = {
            'core': best_core,
            'start_time': best_slot[0],
            'finish_time': best_slot[1]
        }
        
        # 更新核心调度表
        core_schedule[best_core].append(best_slot)
        core_schedule[best_core].sort()  # 保持时间顺序
        core_finish_time[best_core] = max(core_finish_time[best_core], best_slot[1])
    
    return schedule, max(core_finish_time.values())

def find_idle_slots(schedule):
    """
    查找核心调度表中的空闲时隙
    
    Returns:
        [(start, end), ...] 空闲时隙列表
    """
    if not schedule:
        return [(0, float('inf'))]
    
    slots = []
    
    # 开头的空闲时隙
    if schedule[0][0] > 0:
        slots.append((0, schedule[0][0]))
    
    # 中间的空闲时隙
    for i in range(len(schedule) - 1):
        gap_start = schedule[i][1]
        gap_end = schedule[i+1][0]
        if gap_end > gap_start:
            slots.append((gap_start, gap_end))
    
    # 尾部的无限空闲时隙
    slots.append((schedule[-1][1], float('inf')))
    
    return slots
```

**与昇腾教程的对应**：
- `find_idle_slots` = 教程第6章的Double Buffer优化思想
- 空闲时隙插入 = 减少核心等待时间（类似流水线气泡消除）

---

### 阶段4：核心内拓扑时序固化与DMA通信重叠

#### 4.1 局部全序确定

```python
def finalize_core_ordering(schedule, graph):
    """
    核心内拓扑时序固化（对应昇腾教程第2章BlockScheduler）
    """
    core_orders = {}
    
    for core_id in set(s['core'] for s in schedule.values()):
        # 获取该核心上的所有cluster
        core_clusters = [
            c for c, s in schedule.items() if s['core'] == core_id
        ]
        
        # 按start_time排序
        core_clusters.sort(key=lambda c: schedule[c]['start_time'])
        
        # 展开为节点序列（拓扑排序）
        node_order = []
        for cluster in core_clusters:
            cluster_subgraph = graph.subgraph(cluster)
            cluster_order = list(nx.topological_sort(cluster_subgraph))
            node_order.extend(cluster_order)
        
        core_orders[core_id] = node_order
    
    return core_orders
```

#### 4.2 双缓冲与异步DMA插入

```python
def insert_async_dma(schedule, graph, hw_spec):
    """
    异步DMA插入（对应昇腾教程第3章Double Buffer）
    """
    dma_schedule = {}
    
    for node, node_schedule in schedule.items():
        core_id = node_schedule['core']
        
        for pred in graph.predecessors(node):
            pred_core = schedule[pred]['core']
            
            if pred_core != core_id:
                # 跨核通信：插入异步DMA
                tensor_size = graph.edges[pred, node]['tensor_size']
                dma_duration = tensor_size / hw_spec['DDR_bandwidth']
                
                # DMA提前触发时间（在前序算子执行期间）
                dma_start = max(
                    schedule[pred]['finish_time'],  # 数据生产完成
                    node_schedule['start_time'] - dma_duration  # 预取窗口
                )
                
                dma_schedule[(pred, node)] = {
                    'start_time': dma_start,
                    'duration': dma_duration,
                    'buffer': 'ping'  # 双缓冲标记
                }
    
    return dma_schedule
```

**与昇腾教程的对应**：
- 异步DMA = 教程第3章的`MmadAtlasA2Pingpong`
- 双缓冲 = 教程第6章的`BUFFER_NUM=2`

#### 4.3 轻量级局部迁移优化（KL/FM搜索）

```python
def local_migration_optimization(schedule, graph, max_iterations=10):
    """
    KL/FM局部搜索（对应昇腾教程第9章Bank冲突规避）
    """
    current_makespan = compute_makespan(schedule)
    
    for _ in range(max_iterations):
        improved = False
        
        # 找到关键路径上的边界节点
        critical_path = find_critical_path(schedule, graph)
        boundary_nodes = find_boundary_nodes(critical_path, schedule)
        
        for node in boundary_nodes:
            current_core = schedule[node]['core']
            
            # 尝试迁移到相邻核心
            for neighbor_core in range(len(set(s['core'] for s in schedule.values()))):
                if neighbor_core == current_core:
                    continue
                
                # 试探性迁移
                new_schedule = try_migrate(schedule, node, neighbor_core, graph)
                new_makespan = compute_makespan(new_schedule)
                
                if new_makespan < current_makespan:
                    schedule = new_schedule
                    current_makespan = new_makespan
                    improved = True
                    break
        
        if not improved:
            break
    
    return schedule
```

---

## 三、算法工程落地核对清单

### 3.1 依赖图规范检查

```python
def validate_input_graph(graph):
    """
    输入DAG规范检查（对应昇腾教程第7章调试）
    """
    # 检查1：是否为DAG
    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("输入图包含环，不是DAG")
    
    # 检查2：节点是否有计算权重
    for node in graph.nodes():
        if 'exec_time' not in graph.nodes[node]:
            raise ValueError(f"节点 {node} 缺少exec_time属性")
    
    # 检查3：边是否有数据量
    for u, v in graph.edges():
        if 'tensor_size' not in graph.edges[u, v]:
            raise ValueError(f"边 ({u}, {v}) 缺少tensor_size属性")
    
    # 检查4：重名张量检查
    tensor_names = set()
    for u, v, data in graph.edges(data=True):
        tensor_name = data.get('tensor_name', f"{u}_to_{v}")
        if tensor_name in tensor_names:
            raise ValueError(f"重复的张量名称: {tensor_name}")
        tensor_names.add(tensor_name)
    
    return True
```

### 3.2 严格凸性无环验证

```python
def verify_schedule_deadlock_free(schedule, graph):
    """
    验证调度结果无死锁（凸性保证）
    """
    # 构造核心间依赖图
    core_dependency_graph = nx.DiGraph()
    
    for u, v in graph.edges():
        core_u = schedule[u]['core']
        core_v = schedule[v]['core']
        
        if core_u != core_v:
            core_dependency_graph.add_edge(core_u, core_v)
    
    # 检测核心间是否有环
    if not nx.is_directed_acyclic_graph(core_dependency_graph):
        raise ValueError("核心间存在循环依赖，会导致死锁")
    
    return True
```

### 3.3 硬件通信模型标定

```python
def calibrate_communication_model(hw_spec, test_data_sizes):
    """
    硬件通信模型标定（对应昇腾教程第11章msprof）
    
    使用msprof测量实际通信延迟，拟合α和β参数
    """
    measured_latencies = []
    
    for data_size in test_data_sizes:
        # 使用msprof测量实际传输时间
        latency = measure_cross_core_transfer(data_size, hw_spec)
        measured_latencies.append((data_size, latency))
    
    # 线性回归拟合 latency = α + β * data_size
    data_sizes = np.array([d for d, _ in measured_latencies])
    latencies = np.array([l for _, l in measured_latencies])
    
    # 最小二乘法
    A = np.vstack([np.ones(len(data_sizes)), data_sizes]).T
    alpha, beta = np.linalg.lstsq(A, latencies, rcond=None)[0]
    
    return {'alpha': alpha, 'beta': beta}
```

### 3.4 内存足迹约束

```python
def check_memory_footprint(schedule, graph, hw_spec):
    """
    检查各核心内存占用（对应昇腾教程第1章L1/UB限制）
    """
    for core_id in set(s['core'] for s in schedule.values()):
        peak_memory = 0
        current_memory = 0
        
        # 模拟核心执行过程，跟踪内存占用
        core_nodes = [n for n, s in schedule.items() if s['core'] == core_id]
        
        for node in core_nodes:
            # 输入张量占用
            for pred in graph.predecessors(node):
                tensor_size = graph.edges[pred, node]['tensor_size']
                current_memory += tensor_size
            
            # 输出张量占用
            output_size = graph.nodes[node].get('output_size', 0)
            current_memory += output_size
            
            peak_memory = max(peak_memory, current_memory)
            
            # 释放不再使用的张量
            for pred in graph.predecessors(node):
                if all(schedule[succ]['start_time'] > schedule[node]['finish_time'] 
                       for succ in graph.successors(pred)):
                    tensor_size = graph.edges[pred, node]['tensor_size']
                    current_memory -= tensor_size
        
        # 检查是否超过L1限制
        if peak_memory > hw_spec['L1_size']:
            raise ValueError(f"核心 {core_id} 内存占用 {peak_memory} 超过L1限制 {hw_spec['L1_size']}")
    
    return True
```

---

## 四、核心调度策略对比表

| 维度 | HEFT | METIS | DSC/Sarkar | **CCIS (本方案)** |
|------|------|-------|-----------|------------------|
| **算法阶段** | 单阶段 | 三阶段（粗化-划分-细化） | 两阶段（聚类-折叠） | **三阶段（收缩-插入-固化）** |
| **时间复杂度** | $O(V^2 \cdot P)$ | $O(V + E)$ | $O((V+E) \log V)$ | **$O(E \log E + K \cdot P \cdot V)$** |
| **死锁预防** | 拓扑排序，无死锁 | 易发生跨核时序环 | 需额外验证 | **构造性凸性约束，绝对无死锁** |
| **通信控制** | 局部贪心，易跨核切断 | 全局割边优化 | 关键路径优先 | **结合权重+张量大小，精准消除** |
| **Makespan** | 轻通信场景优异 | 均衡性好，但缺时序感知 | 关键路径优化 | **综合最优** |
| **昇腾NPU适配** | 对应HEFT基础调度 | 对应METIS图划分 | 对应聚类调度 | **全面整合教程第2-9章技术** |

---

## 五、与CABP方案的关系

### 5.1 技术演进路径

```
Phase 0: DNS (失败)
    ↓
Phase 1: CABP = METIS + HEFT
    ↓
Phase 2: CCIS = CABP + 凸性约束 + 插入式优化
```

### 5.2 CABP vs CCIS

| 特性 | CABP | CCIS |
|------|------|------|
| **图划分方法** | METIS标准割边 | METIS + 凸性约束收缩 |
| **调度策略** | HEFT尾部追加 | Insertion EFT空闲时隙插入 |
| **死锁保证** | 依赖后验检测 | 凸性约束构造性预防 |
| **通信优化** | 静态通信成本建模 | 动态DMA重叠 + 双缓冲 |
| **局部优化** | 无 | KL/FM局部迁移 |
| **实现复杂度** | 中等 | 较高 |
| **性能提升** | 相比DNS +15% | 相比CABP预期 +8-12% |

### 5.3 建议实施路径

**第一阶段（当前）**：实现CABP基础版本
- 完成METIS图划分
- 实现HEFT调度器
- 验证makespan改善 >15%

**第二阶段（优化）**：升级为CCIS
- 增加凸性约束检查
- 实现插入式EFT
- 增加DMA重叠优化

**第三阶段（调优）**：针对昇腾NPU硬件特性
- 标定通信模型参数
- 优化L1/L2 Cache利用
- Bank冲突规避

---

## 六、不确定性与局限性

### 6.1 动态访存竞争模型偏差

**问题**：假设通信代价为确定性线性模型 $C_{ij} = \alpha + \beta \cdot d_{ij}$，但实际多核共享总线会引发**总线争用（Bus Contention）**。

**影响**：实测Makespan可能比静态评估高 **10%~25%**。

**缓解措施**（对应昇腾教程第11章）：
```python
def adjust_for_bus_contention(schedule, graph, hw_spec):
    """
    总线争用修正（基于msprof实测数据）
    """
    # 统计每个时刻的跨核通信数量
    timeline = []
    for u, v in graph.edges():
        if schedule[u]['core'] != schedule[v]['core']:
            data_size = graph.edges[u, v]['tensor_size']
            transfer_start = schedule[u]['finish_time']
            transfer_duration = data_size / hw_spec['DDR_bandwidth']
            timeline.append((transfer_start, transfer_duration, (u, v)))
    
    timeline.sort()
    
    # 检测重叠传输
    contention_penalty = 0
    for i in range(len(timeline)):
        overlapping = 0
        for j in range(i+1, len(timeline)):
            if timeline[j][0] < timeline[i][0] + timeline[i][1]:
                overlapping += 1
            else:
                break
        
        if overlapping > 0:
            # 争用惩罚：每多一个并发传输，延迟增加20%
            contention_penalty += timeline[i][1] * 0.2 * overlapping
    
    return contention_penalty
```

### 6.2 算子执行时长的动态抖动

**问题**：
- 缓存命中率波动
- DVFS动态调频
- Dynamic Shapes

**影响**：静态分析的 $w(v_i)$ 存在测量误差。

**缓解措施**（对应昇腾教程第7章）：
```python
def calibrate_operator_runtime(graph, hw_spec, num_runs=10):
    """
    算子运行时长校准（使用msprof多轮测量）
    """
    calibrated_times = {}
    
    for node in graph.nodes():
        runtimes = []
        
        for _ in range(num_runs):
            # 使用msprof测量实际运行时间
            runtime = measure_operator_runtime(node, hw_spec)
            runtimes.append(runtime)
        
        # 使用95百分位数作为保守估计
        calibrated_times[node] = np.percentile(runtimes, 95)
    
    return calibrated_times
```

---

## 七、参考文献

1. **HEFT经典启发式调度**：Topcuoglu et al., IEEE TPDS
2. **列表调度vs聚类调度**：IEEE Transactions on Parallel and Distributed Systems, 2018
3. **METIS图划分**：[Karypis METIS](https://karypis.github.io/glaros/software/metis/overview.html)
4. **KaHyPar超图划分**：[GitHub - KaHyPar](https://github.com/kahypar/kahypar)
5. **DAG学习调度**：[arXiv:2103.03412](https://arxiv.org/pdf/2103.03412)

---

## 八、快速开始指南

### 8.1 环境准备

```bash
# 安装依赖
pip install networkx numpy metis kahypar

# 配置昇腾工具链（参考03_CABP新方案/cabp-ascend-optimization-skill.md）
source /usr/local/Ascend/ascend-toolkit/set_env.sh
```

### 8.2 运行示例

```python
import networkx as nx
from ccis_scheduler import CCISScheduler

# 创建计算图
graph = nx.DiGraph()
graph.add_node(0, exec_time=10)
graph.add_node(1, exec_time=15)
graph.add_edge(0, 1, tensor_size=1024)

# 硬件配置
hw_spec = {
    'num_cores': 4,
    'DDR_bandwidth': 60,  # B/cycle
    'L1_size': 524 * 1024,
}

# 执行CCIS调度
scheduler = CCISScheduler(hw_spec)
schedule, makespan = scheduler.schedule(graph)

print(f"Makespan: {makespan}")
print(f"调度结果: {schedule}")
```

---

**最后更新**：2025年1月
**维护者**：2026 CPMCM A题算法组
**文档版本**：v1.0

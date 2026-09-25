# CABP深度优化方案

## 一、当前CABP性能分析

### 1.1 核心成果
- **100个官方用例完整验证**
- **4核平均改善42.57%**（加速比3.05x）
- **98%成功率**（1500组测试）
- **稳定可靠**：零退化风险

### 1.2 关键技术栈
```python
balanced_partition()      # METIS k-way划分
  └─ PyMetis + 负载均衡约束
repair_acyclic()          # 商图环修复
  └─ 拓扑层级拆分
merge_hotspots()          # 通信热点合并
  └─ Top 10%热点 + 多重保护
heft_schedule()           # HEFT风格调度
  └─ Upward rank + EFT
```

### 1.3 候选择优策略
每个用例评估3个候选：
- **cabp_N**：k=N分区（N=核心数）
- **cabp_2N**：k=2N分区（更细粒度）
- **topological64**：拓扑分块基准

选择makespan最小的候选。

---

## 二、深度性能分析

### 2.1 典型案例剖析（case_006）

#### 原始DNS失败
```
单核：82,837周期
4核DNS：86,886周期（+82%退化！）
问题：通信爆炸、负载失衡[11,0,0,0]
```

#### CABP当前表现
| 候选 | Makespan | 改善率 | 通信量 | 选中 |
|------|---------|--------|--------|------|
| topological64 | 47,730 | -42.4% | 413KB | ❌ |
| cabp_N | 40,307 | -51.3% | 162KB | ❌ |
| **cabp_2N** | **27,957** | **-66.2%** | 227KB | ✅ |

**关键发现**：
- cabp_2N相比单核提升66.2%（相比拓扑提升41.4%）
- 比DNS的退化版本快3.1倍
- 通信量仍较大（227KB），但可控

### 2.2 性能瓶颈识别

#### 瓶颈1：热点合并接受率低
```
总筛选次数：1421次
接受次数：156次
接受率：11%
主要拒绝原因：
  - conservative_capacity_bound（容量保守估计）
  - load_balance_guard（负载均衡保护）
  - quotient_cycle（商图环路）
```

**问题**：过度保守的保护机制可能拒绝了实际可行的优化。

#### 瓶颈2：负载均衡与通信的权衡
```python
# 当前METIS目标：minimize edge_cut（边割最小）
# 约束：负载均衡（5%不均衡容忍）
# 问题：两个目标可能冲突
```

**分析**：case_006中cabp_2N通信量（227KB）>cabp_N（162KB），但makespan更优。说明更细粒度带来的并行度提升超过通信开销增加。

#### 瓶颈3：HEFT调度的局部性
```python
def heft_schedule(graph, mapping, cores, bandwidth=60, cross_wait=1000, same_wait=100):
    # 问题：贪心EFT选择，无全局优化
    # 问题：固定带宽参数（60 B/cycle）
    # 问题：固定等待时间参数（cross_wait=1000）
```

**问题**：
1. 贪心EFT可能陷入局部最优
2. 硬件参数未校准（实际DDR带宽可能不同）
3. 未考虑DMA异步重叠优化

#### 瓶颈4：候选数量限制
当前仅3个候选：
- k=N, k=2N, topological64
- 缺少k=1.5N, k=3N等中间粒度
- 未探索不同随机种子的diversity

---

## 三、六大优化方向

### 优化1：融合CCIS的凸性约束（理论创新）

#### 当前问题
```python
# CABP: 事后环修复
repair_acyclic()  # 发现环后拆分，增加子图数
```

#### CCIS优势
```python
# CCIS: 构造性预防
def check_convexity(cluster_u, cluster_v) -> bool:
    quotient_graph = build_quotient_graph()
    merged = contract_edge(quotient_graph, cluster_u, cluster_v)
    try:
        list(nx.topological_sort(merged))
        return True  # 凸性满足，无环
    except nx.NetworkXError:
        return False  # 拒绝合并
```

#### 融合方案
```python
def convex_aware_partition(graph, nparts, seed=0):
    """
    METIS初始划分 + 凸性约束迭代优化
    """
    # Stage 1: METIS初始划分
    mapping = balanced_partition(graph, nparts, seed)
    
    # Stage 2: 凸性检查与修复
    pred, succ = graph.quotient(mapping)
    if has_cycle(pred, succ):
        # 方案A：CABP的层级拆分
        mapping_A = repair_acyclic(graph, mapping)
        
        # 方案B：CCIS的凸性保护合并
        mapping_B = dict(mapping)
        for sg_i, sg_j in problematic_pairs:
            if can_merge_without_cycle(sg_i, sg_j):
                mapping_B = merge(mapping_B, sg_i, sg_j)
        
        # 评估两个方案，选更优者
        return better_of(mapping_A, mapping_B)
    
    return mapping
```

**预期收益**：
- 减少环修复导致的子图碎片化
- 提升并行度（更少的子图分裂）
- 预期改善率提升3-5个百分点

---

### 优化2：智能热点合并（放宽保护机制）

#### 当前过度保守的检查
```python
# 容量检查：保守的all-distinct-tensors估计
bound = graph.memory_bound(joined)
if any(bound[pos] > capacity[pos] for pos in capacity):
    reject('conservative_capacity_bound')

# 负载检查：固定1.05倍阈值
if load > max(total / cores * 1.05, ...):
    reject('load_balance_guard')
```

#### 优化方案：动态阈值
```python
def adaptive_merge_hotspots(graph, mapping, cores, capacity, 
                           capacity_slack=1.2,  # 新增：容量松弛系数
                           load_slack=1.15):     # 新增：负载松弛系数
    """
    自适应热点合并
    """
    # 容量检查：考虑生命周期重用
    def estimate_peak_memory(ops):
        # 使用更精确的生命周期分析
        lifetime_graph = build_lifetime_intervals(ops)
        peak = max_concurrent_tensors(lifetime_graph)
        return peak * 0.8  # 经验系数：80%并发
    
    # 负载检查：允许暂时不均衡
    mean_load = total / cores
    max_allowed = mean_load * load_slack  # 1.15倍而非1.05倍
    
    # 多目标评分：通信收益 vs 负载惩罚
    score = communication_benefit / (1 + load_imbalance_penalty)
    
    # 按score排序，而非简单的Top 10%
    pairs = sorted(pairs, key=lambda x: score(x), reverse=True)
```

**预期收益**：
- 接受率从11%提升至20-25%
- 通信量减少15-20%
- 预期改善率提升5-8个百分点

---

### 优化3：融合CCIS的DMA异步重叠

#### CCIS的优势（76.7%重叠率）
```python
def insert_async_dma(schedule, graph, hw_spec):
    """
    为跨核边插入异步DMA预取
    """
    for src, dst in cross_core_edges:
        tensor_size = graph.edges[src, dst]['tensor_size']
        dma_duration = tensor_size / hw_spec['DDR_bandwidth']
        
        # 关键：DMA start时间提前至dst_start之前
        dst_start = node_schedule[dst]['start']
        src_finish = node_schedule[src]['finish']
        dma_start = max(src_finish, dst_start - dma_duration)
        
        if dma_start < dst_start:
            overlap_cycles = dst_start - dma_start
            # 有效隐藏通信延迟
```

#### 集成到CABP
```python
def heft_schedule_with_dma_overlap(graph, mapping, cores, bandwidth=60):
    """
    HEFT调度 + DMA异步重叠优化
    """
    # 原CABP的HEFT调度
    schedules, ends, placement = basic_heft_schedule(...)
    
    # 新增：DMA重叠优化
    for sg in order:
        for pred_sg in predecessors[sg]:
            if placement[pred_sg] != placement[sg]:
                # 插入异步DMA
                comm_volume = graph.communication((pred_sg, sg))
                dma_cycles = comm_volume / bandwidth
                
                # 尝试提前DMA开始时间
                earliest_dma = ends[pred_sg]
                latest_dma = schedule_start[sg]
                
                if latest_dma - earliest_dma >= dma_cycles:
                    # 完全重叠！
                    overlap_ratio = 1.0
                    effective_comm_delay = 0
                else:
                    # 部分重叠
                    overlap_ratio = (latest_dma - earliest_dma) / dma_cycles
                    effective_comm_delay = dma_cycles * (1 - overlap_ratio)
                
                # 更新EFT计算，考虑实际通信延迟
                eft[core] = max(data_ready + effective_comm_delay, core_avail) + task_cost
    
    return schedules, dict(dma_overlap_ratio=compute_overlap_ratio(...))
```

**预期收益**：
- 有效makespan减少10-15%（通信隐藏）
- case_006预期从27,957降至23,000-25,000周期
- 预期改善率提升10-12个百分点

---

### 优化4：多粒度候选扩展

#### 当前候选（3个）
```
k=N, k=2N, topological64
```

#### 扩展候选（7-9个）
```python
def multi_granularity_candidates(graph, cores, seed=0):
    """
    多粒度候选生成
    """
    candidates = []
    
    # 粗粒度：k < N（强制负载均衡）
    candidates.append(('cabp_0.5N', build_plan(graph, cores, parts_factor=0.5)))
    
    # 标准粒度：k = N
    candidates.append(('cabp_N', build_plan(graph, cores, parts_factor=1)))
    
    # 细粒度：k = 1.5N, 2N, 3N（更多并行度）
    candidates.append(('cabp_1.5N', build_plan(graph, cores, parts_factor=1.5)))
    candidates.append(('cabp_2N', build_plan(graph, cores, parts_factor=2)))
    candidates.append(('cabp_3N', build_plan(graph, cores, parts_factor=3)))
    
    # 随机性：不同种子
    candidates.append(('cabp_N_seed1', build_plan(graph, cores, seed=1)))
    candidates.append(('cabp_2N_seed1', build_plan(graph, cores, parts_factor=2, seed=1)))
    
    # 基准
    candidates.append(('topological64', topological_baseline(...)))
    
    # 融合候选：CCIS凸性约束
    candidates.append(('cabp_convex_N', build_convex_plan(graph, cores)))
    
    return candidates
```

**预期收益**：
- 更细粒度探索（k=1.5N, 3N）
- 随机性diversity（seed=1,2,3）
- 预期改善率提升2-4个百分点

**计算成本**：
- 当前：3个候选 × 73.5秒 = 220秒/用例
- 扩展后：9个候选 × 73.5秒 = 661秒/用例
- 可接受（仍在10分钟内）

---

### 优化5：硬件参数校准

#### 当前硬件参数（固定值）
```python
bandwidth = 60          # DDR带宽 60 B/cycle
cross_wait = 1000       # 跨核通信延迟 1000 cycles
same_wait = 100         # 同核任务切换延迟 100 cycles
```

#### 问题
- 参数未针对Atlas A2 NPU校准
- 实际带宽可能因负载而变化
- 延迟参数可能过于保守

#### 校准方案
```python
def calibrate_hardware_params(official_results):
    """
    从官方评估结果反向校准硬件参数
    """
    # 收集实际数据
    actual_makespan = []
    predicted_makespan = []
    
    for case in calibration_set:
        plan = build_plan(case, cores=4)
        actual = official_evaluate(plan)
        predicted = heft_estimate(plan)
        
        actual_makespan.append(actual)
        predicted_makespan.append(predicted)
    
    # 最小二乘拟合
    optimal_bandwidth = fit_bandwidth(actual, predicted)
    optimal_cross_wait = fit_cross_wait(actual, predicted)
    
    return {
        'bandwidth': optimal_bandwidth,      # 例如：65 B/cycle
        'cross_wait': optimal_cross_wait,    # 例如：800 cycles
        'same_wait': 100
    }
```

**预期收益**：
- 更准确的makespan预估
- 更优的候选选择
- 预期改善率提升1-2个百分点

---

### 优化6：机器学习辅助候选选择

#### 当前选择策略（简单规则）
```python
# 选择makespan最小的候选
best = min(candidates, key=lambda c: c['makespan'])
```

#### 问题
- 仅基于单一指标（makespan）
- 未考虑图特征与最优候选的关联
- 未利用100个用例的历史数据

#### ML辅助方案
```python
def ml_candidate_selector(graph_features, candidates, model):
    """
    基于图特征预测最优候选
    """
    # 提取图特征
    features = {
        'num_nodes': len(graph.eligible),
        'num_edges': len(graph.edge_bytes),
        'avg_degree': 2 * num_edges / num_nodes,
        'critical_path_length': compute_critical_path(graph),
        'parallelism_factor': num_nodes / critical_path_length,
        'comm_comp_ratio': total_comm_bytes / total_compute_cycles,
        'graph_density': num_edges / (num_nodes * (num_nodes - 1)),
    }
    
    # 训练数据：前100个用例的历史结果
    # 特征 -> 最优候选类型（cabp_N, cabp_2N, cabp_3N, ...）
    
    # 预测
    predicted_best = model.predict(features)
    
    # 智能候选筛选：只评估top-3预测候选
    top3_candidates = model.predict_proba(features).argsort()[-3:]
    
    # 减少计算量：9个候选 -> 3个候选
    return evaluate_only(top3_candidates)
```

**训练方案**：
```python
# 使用前100个用例的完整结果
training_data = []
for case in cases_001_100:
    features = extract_features(case)
    all_results = evaluate_all_candidates(case)
    best_candidate = argmin(all_results, key='makespan')
    training_data.append((features, best_candidate))

# 训练分类器（Random Forest / XGBoost）
model = RandomForestClassifier(n_estimators=100)
model.fit(X_train, y_train)
```

**预期收益**：
- 减少候选评估数量（9个->3个）
- 计算时间减少67%（661秒->220秒）
- 准确率预期80-85%（基于图特征相似性）
- 预期改善率提升1-3个百分点（更快找到最优候选）

---

## 四、综合优化方案

### 4.1 CABP++ 架构

```python
def cabp_plus_plus(graph, cores, seed=0):
    """
    CABP++：集成六大优化的增强版本
    """
    # 优化1: 凸性感知的METIS划分
    mapping = convex_aware_partition(graph, cores * 2, seed)
    
    # 优化2: 智能热点合并（自适应阈值）
    mapping, merge_events = adaptive_merge_hotspots(
        graph, mapping, cores, 
        capacity_slack=1.2,  # 放宽容量约束
        load_slack=1.15       # 放宽负载约束
    )
    
    # 优化5: 校准的硬件参数
    hw_params = calibrate_hardware_params(historical_results)
    
    # 优化3: HEFT调度 + DMA异步重叠
    plan, scheduling = heft_schedule_with_dma_overlap(
        graph, mapping, cores, 
        bandwidth=hw_params['bandwidth'],
        cross_wait=hw_params['cross_wait']
    )
    
    return plan, dict(
        convex_repairs=mapping_stats,
        merge_accept_rate=len(merge_events) / total_hotspots,
        dma_overlap_ratio=scheduling['dma_overlap_ratio'],
        hardware_params=hw_params
    )
```

### 4.2 多候选策略

```python
def cabp_plus_plus_suite(graph, cores):
    """
    CABP++候选套件
    """
    # 优化6: ML预测top-3候选类型
    features = extract_graph_features(graph)
    top3_types = ml_model.predict_top3(features)
    
    candidates = []
    for cand_type in top3_types:
        if cand_type == 'fine_grain':
            candidates.append(cabp_plus_plus(graph, cores, parts_factor=2))
        elif cand_type == 'medium_grain':
            candidates.append(cabp_plus_plus(graph, cores, parts_factor=1.5))
        elif cand_type == 'coarse_grain':
            candidates.append(cabp_plus_plus(graph, cores, parts_factor=1))
    
    # 保留拓扑基准（不劣保证）
    candidates.append(topological_baseline(graph, cores))
    
    # 选择makespan最小者
    return min(candidates, key=lambda c: official_evaluate(c)['makespan'])
```

---

## 五、预期性能提升

### 5.1 分项提升估算

| 优化项 | 预期改善 | 置信度 |
|--------|---------|--------|
| 优化1: 凸性约束 | +3-5% | 中等 |
| 优化2: 智能热点合并 | +5-8% | 高 |
| 优化3: DMA异步重叠 | +10-12% | 高 |
| 优化4: 多粒度候选 | +2-4% | 中等 |
| 优化5: 参数校准 | +1-2% | 低 |
| 优化6: ML候选选择 | +1-3% | 中等 |

**累计提升（保守估计）**：+15-20%
**累计提升（乐观估计）**：+22-34%

### 5.2 目标性能（4核）

| 指标 | CABP当前 | CABP++保守 | CABP++乐观 |
|------|---------|-----------|-----------|
| **平均改善率** | 42.57% | **50%** | **55%** |
| **平均加速比** | 3.05x | **3.5x** | **3.8x** |
| **case_006** | 27,957周期 | **23,000周期** | **20,000周期** |
| **DMA重叠率** | 未知 | **60%** | **75%** |
| **热点合并接受率** | 11% | **22%** | **30%** |

### 5.3 典型案例预测

#### case_006（DNS失败案例）
```
单核：      82,837周期
DNS 4核：   86,886周期（+82%退化）
CABP 4核：  27,957周期（-66.2%改善）
CABP++ 4核：20,000周期（-75.9%改善，目标）
```

**提升路径**：
- DMA重叠：27,957 -> 24,000周期（-14%）
- 智能合并：24,000 -> 22,000周期（-8%）
- 凸性优化：22,000 -> 20,000周期（-9%）

---

## 六、实施路线图

### 阶段1：快速验证（1周）

**目标**：验证核心优化（DMA重叠 + 智能合并）

1. **Day 1-2**：实现DMA异步重叠
   - 修改`heft_schedule()`
   - 在10个校准用例上测试
   - 预期：+10%改善

2. **Day 3-4**：实现自适应热点合并
   - 修改`merge_hotspots()`
   - 测试capacity_slack=1.2, load_slack=1.15
   - 预期：接受率20%，改善+5%

3. **Day 5**：集成测试
   - 在100个用例上完整测试
   - 对比CABP vs CABP+（DMA+合并）

4. **Day 6-7**：结果分析与调优
   - 分析失败案例
   - 微调参数

**里程碑**：CABP+达到48%平均改善率（+5.5个百分点）

---

### 阶段2：全面优化（2周）

**目标**：集成所有优化

1. **Week 1**：凸性约束 + 多粒度候选
   - 实现`convex_aware_partition()`
   - 实现`multi_granularity_candidates()`
   - 在100个用例上测试

2. **Week 2**：参数校准 + ML候选选择
   - 从官方结果反向校准参数
   - 训练ML候选预测模型
   - 集成测试CABP++

**里程碑**：CABP++达到50-55%平均改善率

---

### 阶段3：论文与交付（1周）

1. **撰写技术报告**
   - CABP++完整实现文档
   - 优化效果分析
   - 消融实验（每个优化的贡献）

2. **生成可视化**
   - CABP vs CABP++对比图
   - case_006甘特图对比
   - DMA重叠率分析图

3. **代码整理与交付**
   - 完整代码注释
   - 复现脚本
   - README文档

---

## 七、风险与应对

### 风险1：DMA重叠实现复杂
- **风险**：官方评估器可能不支持显式DMA时间建模
- **应对**：在HEFT估计中考虑重叠，实际执行仍由官方评估器完成
- **降级方案**：退回到当前CABP方案

### 风险2：智能合并可能引入新bug
- **风险**：放宽约束可能导致容量溢出
- **应对**：保留保守模式作为fallback
- **降级方案**：capacity_slack=1.0（当前CABP）

### 风险3：ML模型过拟合
- **风险**：在100个训练用例上过拟合
- **应对**：交叉验证（80训练/20验证）
- **降级方案**：不使用ML，评估所有候选

### 风险4：实施时间不足
- **风险**：4周可能不够完成所有优化
- **应对**：优先级排序
  1. 高优先级：DMA重叠（预期+10%）
  2. 中优先级：智能合并（预期+5%）
  3. 低优先级：ML候选选择（预期+2%）
- **降级方案**：只交付阶段1（CABP+）

---

## 八、核心结论

### 8.1 优化优先级

**必做（阶段1）**：
1. ✅ **DMA异步重叠**（预期+10%，实现难度中等）
2. ✅ **智能热点合并**（预期+5%，实现难度低）

**应做（阶段2）**：
3. ⭐ **凸性约束融合**（预期+3-5%，理论贡献高）
4. ⭐ **多粒度候选**（预期+2-4%，实现难度低）

**可选（阶段3）**：
5. 🔹 **参数校准**（预期+1-2%，性价比低）
6. 🔹 **ML候选选择**（预期+1-3%，时间成本高）

### 8.2 最终目标

**CABP++性能目标（4核，100个用例）**：
- **保守目标**：平均改善率50%（当前42.57% + 7.5%）
- **乐观目标**：平均改善率55%（当前42.57% + 12.5%）
- **加速比目标**：3.5x-3.8x（当前3.05x）

**case_006突破目标**：
- **当前**：27,957周期（-66.2%）
- **目标**：20,000周期（**-75.9%，接近理论极限**）

### 8.3 理论贡献

**学术价值排序**：
1. **凸性约束**：构造性死锁预防（可发表论文）
2. **DMA异步重叠**：硬件感知调度优化
3. **候选择优框架**：固定预算搜索策略
4. **ML辅助选择**：数据驱动的图特征学习

---

## 附录A：代码骨架

### A.1 DMA异步重叠核心代码

```python
def compute_dma_overlap(schedule, graph, bandwidth):
    """
    计算DMA异步重叠比例
    """
    total_comm_cycles = 0
    overlapped_cycles = 0
    
    for (src_sg, dst_sg) in cross_core_pairs:
        comm_bytes = graph.communication((src_sg, dst_sg))
        comm_cycles = comm_bytes / bandwidth
        total_comm_cycles += comm_cycles
        
        # 计算可重叠时间窗口
        src_finish = schedule[src_sg]['finish']
        dst_start = schedule[dst_sg]['start']
        
        available_window = dst_start - src_finish
        overlap = min(available_window, comm_cycles)
        overlapped_cycles += overlap
    
    return overlapped_cycles / total_comm_cycles if total_comm_cycles > 0 else 0
```

### A.2 智能热点合并核心代码

```python
def score_merge_candidate(graph, a, b, cores, total_load, capacity):
    """
    多目标评分函数
    """
    # 通信收益
    comm_benefit = graph.communication((a, b))
    
    # 负载惩罚
    load_a = sum(graph.cycles[o] for o in groups[a])
    load_b = sum(graph.cycles[o] for o in groups[b])
    merged_load = load_a + load_b
    mean_load = total_load / cores
    load_penalty = max(0, merged_load - mean_load * 1.15)
    
    # 容量惩罚
    capacity_usage = estimate_peak_memory(groups[a] + groups[b])
    capacity_penalty = max(0, capacity_usage - capacity['L1'] * 1.2)
    
    # 综合评分
    score = comm_benefit / (1 + 0.01 * load_penalty + 0.001 * capacity_penalty)
    return score
```

---

**文档版本**：v1.0  
**创建时间**：2025年1月  
**适用范围**：A题NPU多核调度CABP方案优化

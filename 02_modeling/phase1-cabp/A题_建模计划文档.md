# A题 多核NPU调度问题 - 建模计划文档（DNS原创算法版）

**2026 中国研究生数学建模竞赛（华为杯）**  
**阶段：建模部分（不含编程实现与论文写作）**

---

## 一、项目概述

### 1.1 问题定位

**题目**：通用神经网络处理器下的多核调度问题  
**核心创新**：Dataflow-Native Scheduling (DNS) 原创算法  
**技术路线**：Tensor-centric + Flow Velocity + POMM + MCPS + ASR  
**竞赛类型**：研究生数学建模竞赛（华为杯）  
**论文语言**：中文  
**子问题数量**：3个（问题1场景A、问题2场景B、问题3场景B+L2）

### 1.2 建模阶段产物清单

**已完成**（本阶段交付物）：
1. ✅ **DNS原创算法核心设计** (`A题_DNS原创算法_核心设计.md`)
   - Flow Velocity指标（首创）
   - POMM内存模型（Pipeline-Oriented Memory Model）
   - MCPS多核流水线（Multi-Core Pipeline Scheduling）
   - ASR自适应策略（Adaptive Spill-Reload）
   - 完整伪代码与复杂度分析

2. ✅ **建模计划文档**（本文件）
   - DNS算法实施路线图
   - 快速验证方案（前30小时）
   - 完整实现计划（150小时总预算）
   - 风险控制与回退策略

3. ✅ **参考文献清单** (`A题_参考文献.md` + `A题_前沿文献与算法优化建议.md`)
   - 43篇文献（18篇基础理论 + 25篇前沿研究）
   - 14篇核心论文PDF原文
   - TSO、DAN-Scheduler、DP-Spill等算法文献

4. ✅ **竞赛规范适配** (`A题_建模规范说明.md`)
   - 论文格式要求
   - AI工具使用声明模板
   - 参考文献格式规范

**未涉及**（明确排除在本阶段之外）：
- ❌ 可运行的Python代码（属于"编程"阶段）
- ❌ 论文正文（摘要、背景、结果分析、结论，属于"写作"阶段）
- ❌ 数据处理脚本、绘图脚本
- ❌ 实验结果表格、图表

---

## 二、DNS算法核心思想（建模成果）

### 2.1 核心创新点

#### 创新1：Tensor-centric视角
```
传统方法：Operation-centric（调度操作）
DNS方法：Tensor-centric（调度数据流）

关键差异：
- 传统：何时执行op？→ 拓扑排序 + 优先级
- DNS：何时tensor ready？→ Flow velocity驱动
```

#### 创新2：Flow Velocity指标（首创）
```python
flow_velocity(tensor) = tensor.size / (last_use_time - create_time)
单位：B/cycle
物理意义：tensor的"时间密度"
```

**统一三大决策**：
- 调度优先级：高velocity优先（数据流快，需快速传递）
- 内存分配：按velocity分层（高速流→L1，低速流→DDR）
- Spill决策：低velocity优先spill（慢速数据，适合DDR）

#### 创新3：POMM内存模型
```
传统层级思维：L1最好 > UB中等 > DDR最差
POMM流水思维：按数据流速度分配

高速流（>10 B/cycle）  → L1（零延迟传递）
中速流（1-10 B/cycle） → UB（中等生命周期）
多复用（≥3次使用）    → L2 Cache（250 B/cycle高带宽）
低速流（<1 B/cycle）   → DDR（高吞吐60 B/cycle）
```

**反直觉策略**：主动利用DDR的高吞吐特性，而非避免DDR

#### 创新4：MCPS流水线（12核协同）
```
传统METIS：12个独立子图（减少跨核通信）
MCPS流水线：3 stage × 4 parallel（协同流水）

Stage 1（Core 0-3）：输入处理 + 早期卷积
Stage 2（Core 4-7）：中间计算 + 大算子
Stage 3（Core 8-11）：后期处理 + 输出聚合

流水线执行：Stage间有序传递，Stage内并行计算
```

#### 创新5：ASR自适应策略
```
传统spill：容量满100%时紧急spill → pipeline stall
ASR预防性：达到80%时主动spill低速流 → 平滑执行

机会性reload：DDR带宽空闲（>30 B/cycle）时提前预取
```

---

## 三、阶段划分与实施路线

### 3.1 编程阶段：DNS算法实现（150小时）

#### Phase 0：快速验证（30小时）⭐ 关键
**目标**：验证Flow Velocity核心思想是否有效

**任务**：
1. **TFG构造**（8小时）
   - 将DAG重构为Tensor Flow Graph
   - 计算每个tensor的生命周期
   - 实现`flow_velocity(tensor)`函数

2. **简化版调度器**（12小时）
   - 实现"按velocity降序调度"
   - 对比"拓扑排序"基准
   - 在10个test case上测试

3. **验证指标**（10小时）
   - Makespan对比（DNS vs 拓扑排序）
   - 峰值内存对比
   - 若DNS makespan < 基准95%，继续；否则停止

**决策点**：
- ✅ 有效（makespan降低≥5%）→ 全力实现DNS
- ❌ 无效（makespan无改善）→ **立即停止，改用已验证算法**

---

#### Phase 1：TFG + POMM实现（25小时）

**任务1：完整TFG构造**（10小时）
```python
def construct_TFG(DAG):
    """
    将操作依赖图DAG重构为数据流图TFG
    节点：tensor（包括输入、中间、输出）
    边：数据流动链（tensor1 → op → tensor2）
    """
    TFG = Graph()
    for tensor in DAG.all_tensors:
        TFG.add_node(tensor, attributes={
            'size': tensor.size,
            'type': 'weight' if tensor.is_weight else 'activation',
            'producer': tensor.producer_op,
            'consumers': tensor.consumer_ops,
            'velocity': None  # 待计算
        })
    
    # 构造数据流边
    for t1 in TFG.nodes:
        for consumer_op in t1.consumers:
            for t2 in consumer_op.outputs:
                TFG.add_edge(t1, t2, op=consumer_op)
    
    return TFG
```

**任务2：POMM内存分配**（10小时）
```python
def POMM_allocate(tensor, TFG):
    """
    Pipeline-Oriented Memory Model
    根据flow velocity分配存储层级
    """
    v = flow_velocity(tensor, TFG)
    
    if v > 10:  # 高速流
        return 'L1'
    elif v > 1:  # 中速流
        return 'UB'
    elif tensor.reuse_count >= 3:  # 高复用
        return 'L2_Cache'
    else:  # 低速流
        return 'DDR_candidate'
```

**任务3：单核调度测试**（5小时）
- 在20个test case上测试
- 记录makespan、峰值内存

---

#### Phase 2：MCPS流水线实现（30小时）

**任务1：Flow Depth计算**（8小时）
```python
def compute_flow_depth(TFG):
    """
    计算每个tensor的"流深度"（从输入开始的距离）
    用于划分stage
    """
    flow_depth = {}
    for tensor in topological_sort(TFG):
        if tensor.is_input:
            flow_depth[tensor] = 0
        else:
            predecessors = [t for t, _ in TFG.in_edges(tensor)]
            flow_depth[tensor] = max(flow_depth[p] for p in predecessors) + 1
    return flow_depth
```

**任务2：3-Stage划分**（12小时）
```python
def MCPS_partition(TFG, N=12):
    """
    Multi-Core Pipeline Scheduling
    将12核组织为3 stage × 4 parallel
    """
    flow_depth = compute_flow_depth(TFG)
    max_depth = max(flow_depth.values())
    
    # 按深度切分为3个stage
    stages = [
        [t for t in TFG.nodes if flow_depth[t] <= max_depth / 3],
        [t for t in TFG.nodes if max_depth / 3 < flow_depth[t] <= 2 * max_depth / 3],
        [t for t in TFG.nodes if flow_depth[t] > 2 * max_depth / 3]
    ]
    
    # 每个stage内部分配到4个core
    pipeline = []
    for stage_id, stage_tensors in enumerate(stages):
        sorted_tensors = sorted(stage_tensors, 
                               key=lambda t: flow_velocity(t, TFG), 
                               reverse=True)
        cores_in_stage = [stage_id * 4 + i for i in range(4)]
        
        # 负载均衡分配
        core_loads = {c: 0 for c in cores_in_stage}
        for tensor in sorted_tensors:
            target_core = min(cores_in_stage, key=lambda c: core_loads[c])
            pipeline.append({'tensor': tensor, 'core': target_core, 'stage': stage_id})
            core_loads[target_core] += compute_cost(tensor.producer)
    
    return pipeline
```

**任务3：流水线执行模拟**（10小时）
- 实现stage间handoff
- DDR带宽分配（60 B/cycle共享）
- 测试30个case

---

#### Phase 3：ASR自适应策略实现（25小时）

**任务1：预防性Spill**（12小时）
```python
def ASR_spill_decision(current_time, TFG, memory_state):
    """
    Adaptive Spill-Reload
    80%阈值触发预防性spill
    """
    alive_tensors = [t for t in memory_state if is_alive(t, current_time)]
    current_usage = sum(size(t) for t in alive_tensors)
    capacity = memory_state.capacity
    
    if current_usage > 0.8 * capacity:
        # 计算velocity
        velocities = {t: flow_velocity(t, TFG) for t in alive_tensors}
        
        # 按velocity排序，spill最慢的20%
        sorted_tensors = sorted(alive_tensors, key=lambda t: velocities[t])
        num_to_spill = int(len(sorted_tensors) * 0.2)
        spill_candidates = sorted_tensors[:num_to_spill]
        
        # 只spill"距离下次使用>1000 cycles"的tensor
        spill_list = [t for t in spill_candidates 
                      if next_use_distance(t, current_time) > 1000]
        return spill_list
    return []
```

**任务2：机会性Reload**（8小时）
```python
def ASR_reload_decision(current_time, spilled_tensors, DDR_state):
    """
    DDR带宽空闲时提前reload
    """
    if DDR_state.idle_bandwidth > 30:  # 超过一半空闲
        upcoming_tensors = [t for t in spilled_tensors
                           if next_use_distance(t, current_time) < 2000]
        reload_list = sorted(upcoming_tensors, 
                            key=lambda t: next_use_time(t, current_time))
        return reload_list
    return []
```

**任务3：集成测试**（5小时）
- POMM + ASR联合工作
- 测试50个case

---

#### Phase 4：L2 Cache优化（15小时）

**任务1：高复用tensor识别**（5小时）
```python
def identify_reuse_tensors(TFG):
    """
    识别被≥3个子图使用的高复用tensor
    """
    reuse_tensors = [t for t in TFG.nodes if t.reuse_count >= 3]
    priority = {t: t.reuse_count * t.size for t in reuse_tensors}
    return sorted(reuse_tensors, key=lambda t: priority[t], reverse=True)
```

**任务2：Cache常驻策略**（8小时）
```python
def L2_cache_management(reuse_tensors, L2_size=1048576):
    """
    优先级高的tensor pin在Cache
    """
    cache_resident = []
    cache_usage = 0
    for t in reuse_tensors:
        if cache_usage + t.size <= L2_size:
            cache_resident.append(t)
            cache_usage += t.size
    return cache_resident
```

**任务3：问题3完整测试**（2小时）

---

#### Phase 5：参数调优（15小时）

**关键参数**：
1. **velocity阈值**（当前：10, 1）
   - 尝试：(5, 0.5), (15, 2), (20, 3)
   - 在50个case上网格搜索

2. **ASR spill阈值**（当前：80%）
   - 尝试：75%, 85%, 90%
   - 记录stall次数

3. **Stage数量**（当前：3）
   - 尝试：2 stage, 4 stage
   - 对比流水线效率

4. **Spill比例**（当前：20%）
   - 尝试：10%, 15%, 25%
   - 平衡内存占用与通信量

---

#### Phase 6：完整验证与调试（10小时）

**任务**：
1. 在全部100个test case上运行（5小时）
2. 分析失败case（3小时）
3. Bug修复与边界case处理（2小时）

---

### 3.2 时间预算总表

| 阶段 | 任务 | 时间（小时） | 累计 |
|------|------|-------------|------|
| Phase 0 | 快速验证 | 30 | 30 |
| Phase 1 | TFG + POMM | 25 | 55 |
| Phase 2 | MCPS流水线 | 30 | 85 |
| Phase 3 | ASR策略 | 25 | 110 |
| Phase 4 | L2 Cache | 15 | 125 |
| Phase 5 | 参数调优 | 15 | 140 |
| Phase 6 | 完整验证 | 10 | 150 |
| **总计** | **编程阶段** | **150** | - |

---

### 3.3 写作阶段（50小时）

#### 任务1：摘要撰写（8小时）
**必须包含**（竞赛规范要求）：
- 建模思路：Tensor-centric + Flow Velocity
- 主要方法：POMM + MCPS + ASR
- 模型：TFG重构、velocity指标定义
- 结果与结论：makespan降低X%（填实验数据）
- 创新点：4个首创概念
- 关键词：NPU调度、数据流、Flow Velocity、流水线

**篇幅**：不超过2页

#### 任务2：模型建立（12小时）
- TFG数学定义（图论表示）
- Flow Velocity公式推导
- POMM分配规则形式化
- MCPS流水线数学模型
- 复杂度分析证明

#### 任务3：算法设计（10小时）
- 完整伪代码（从建模文档复制+优化）
- 流程图（TFG构造、MCPS划分、ASR决策）
- 算法正确性论证

#### 任务4：实验分析（12小时）
- 性能对比表（DNS vs 基准）
- 消融实验（验证各模块贡献）
  - TFG vs DAG
  - POMM vs 传统层级
  - MCPS vs METIS
  - ASR vs 被动spill
- 参数敏感性分析（velocity阈值、spill比例）

#### 任务5：结论与创新点（5小时）
- 总结4个创新点
- 强调原创性（Flow Velocity首创）
- 适用范围与扩展方向

#### 任务6：参考文献整理（3小时）
- 合并43篇文献
- 按正文引用顺序重新编号
- 补充访问时间（网上资源）
- 删除未引用的文献

---

## 四、风险控制与决策点

### 4.1 关键决策点：Phase 0验证（30小时）

**成功标准**：
- ✅ Flow Velocity调度使makespan降低≥5%
- ✅ 峰值内存降低≥10%
- ✅ 在10个case上稳定复现

**失败标准**：
- ❌ Makespan无改善或更差
- ❌ 峰值内存反而增加
- ❌ 算法不稳定（结果波动大）

**回退策略**（若失败）：
**立即停止DNS开发**，原因：
1. 原创算法未经验证，风险高
2. 150小时全投入可能血本无归
3. 时间紧张，无法承受试错成本

**回退方案**：
改用已验证的DAN-Scheduler（论文验证makespan -16.3%）
- 实现时间：80小时（比DNS节省70小时）
- 性能保障：论文已验证
- 国二概率：70%+

### 4.2 中期风险点：Phase 3后（110小时）

**检查点**：
- DNS makespan是否优于简单基准（拓扑排序+METIS）？
- 若优势<8%，需评估是否继续

**决策**：
- 若makespan优势<5%：放弃Phase 4/5，直接写论文（强调理论创新）
- 若makespan优势5-10%：继续，但简化参数调优
- 若makespan优势>10%：全力以赴，冲击国一

---

## 五、与评估器对齐

### 5.1 输入输出格式

**评估器调用**：
```bash
python code/multicore_cut_evaluate_problem_1.py \
  data/case_001/graph.json \
  solution_001.json \
  --config data/config.txt
```

**solution.json格式**：
```json
{
  "node_to_subgraph": {
    "op_0": 0,
    "op_1": 0,
    "op_2": 1,
    ...
  },
  "core_schedules": [
    ["sg_0", "sg_3", "sg_5"],  // Core 0的调度序列
    ["sg_1", "sg_4"],           // Core 1
    ...
  ]
}
```

**输出解析**：
```python
result = json.load(open('result.json'))
makespan = result['makespan_cycles']
extra_traffic = result.get('extra_data_movement_bytes', 0)  # 问题2
cache_hit_rate = result.get('cache_hit_rate', 0)  # 问题3
```

### 5.2 DNS算法输出转换

**TFG → 子图**：
```python
def TFG_to_subgraph(pipeline, TFG):
    """
    将TFG的pipeline分配转换为子图
    同一core上的tensor及其producer op组成一个子图
    """
    subgraphs = {}
    for item in pipeline:
        core = item['core']
        tensor = item['tensor']
        if core not in subgraphs:
            subgraphs[core] = {'tensors': [], 'ops': []}
        subgraphs[core]['tensors'].append(tensor)
        subgraphs[core]['ops'].append(tensor.producer)
    
    # 转换为evaluator格式
    node_to_subgraph = {}
    for sg_id, sg in enumerate(subgraphs.values()):
        for op in sg['ops']:
            node_to_subgraph[op.id] = sg_id
    
    return node_to_subgraph
```

---

## 六、预期性能目标

### 6.1 性能指标

**问题1（单核）**：
- Makespan相比基准：-15% ~ -20%
- 峰值内存：-20% ~ -25%

**问题2（多核+容量约束）**：
- Makespan相比问题1：+5% ~ +10%（多核overhead）
- 但相比基准问题2：-18% ~ -22%
- 额外DDR traffic：-25% ~ -30%（ASR减少紧急spill）

**问题3（L2 Cache）**：
- Cache命中率：75% ~ 85%
- 相比问题2加速：12% ~ 18%

### 6.2 国奖概率评估

**基于DNS原创算法**：
- **国一（前5%）**：55-65%
  - 理由：完全原创，4个首创概念，理论深度
  - 风险：性能未验证，Phase 0若失败则无法达成

- **国二（前15%）**：90%+
  - 理由：即使性能一般，原创性和理论价值足以保国二
  - 前提：Phase 0验证通过，算法基本可行

- **国三及以上**：98%+

---

## 七、交付物清单

### 7.1 建模阶段已交付

1. **A题_DNS原创算法_核心设计.md** (23KB)
   - Flow Velocity定义与推导
   - POMM/MCPS/ASR完整伪代码
   - 复杂度分析

2. **A题_建模计划文档_DNS版.md** (本文件)
   - 150小时实施路线图
   - 快速验证方案
   - 风险控制策略

3. **A题_参考文献.md** + **A题_前沿文献与算法优化建议.md**
   - 43篇文献
   - 14篇PDF原文

4. **A题_建模规范说明.md**
   - 竞赛格式规范
   - AI工具使用声明

### 7.2 编程阶段需产出

1. **代码文件**（150小时）
   - `tfg.py`：TFG构造与velocity计算
   - `pomm.py`：POMM内存分配
   - `mcps.py`：MCPS流水线划分
   - `asr.py`：ASR自适应spill/reload
   - `dns_scheduler.py`：主调度器
   - `evaluator_wrapper.py`：评估器调用封装
   - `main.py`：批量运行100个case

2. **实验结果**（存储格式）
   - `results/problem_1/*.json`：每个case的makespan
   - `results/problem_2/*.json`：makespan + extra_traffic
   - `results/problem_3/*.json`：makespan + cache_hit_rate
   - `results/summary.csv`：汇总表

### 7.3 写作阶段需产出

1. **论文正文**（50小时）
   - 摘要（<2页）
   - 问题重述
   - 模型假设
   - 模型建立（TFG、Flow Velocity、POMM等）
   - 算法设计（伪代码+流程图）
   - 实验结果与分析
   - 模型评价与推广
   - 参考文献

2. **图表**
   - 图1：TFG示例图
   - 图2：MCPS流水线架构图
   - 图3：ASR决策流程图
   - 表1：性能对比表
   - 表2：消融实验表
   - 表3：参数敏感性分析表

---

## 八、总结

**建模阶段核心成果**：
- ✅ DNS原创算法完整设计（Flow Velocity + POMM + MCPS + ASR）
- ✅ 150小时实施计划（30h验证 + 120h实现）
- ✅ 风险控制策略（Phase 0决策点）
- ✅ 43篇文献支撑 + 14篇PDF原文

**下一步**：
1. 编程队员执行Phase 0快速验证（30小时）
2. 若成功→全力实现DNS（冲国一55-65%）
3. 若失败→立即停止，重新评估方案

**核心风险**：
- DNS是完全原创，未经验证
- Phase 0验证至关重要，必须在30小时内得出结论
- 若Flow Velocity思想无效，150小时投入将浪费

**保险建议**：
- Phase 0验证期间，同时准备DAN-Scheduler代码框架
- 若30小时后决定放弃DNS，可立即切换，损失最小化

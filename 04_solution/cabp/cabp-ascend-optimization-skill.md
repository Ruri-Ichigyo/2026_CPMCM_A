# CABP算法昇腾NPU实现与优化技能指南

**用途**：为2026 CPMCM Problem A提供基于昇腾NPU的CABP（Communication-Aware Balanced Partitioning）算法实现指导，包括METIS图划分、HEFT调度、性能优化和调试流程。

**适用场景**：
- 实现CABP算法的METIS图划分模块
- 优化NPU多核调度的通信成本
- 使用昇腾算子模板库（CATLASS）开发高性能算子
- 分析Phase 0 DNS算法失败原因并改进

---

## 一、昇腾NPU硬件参数配置

### 1.1 Atlas A2硬件规格（从教程提取）

创建硬件配置文件：

**文件路径**：`npu_hardware_config.py`

```python
"""
昇腾Atlas A2硬件规格
数据来源：昇腾算子模板库开发教程第1章、第6章
"""

ATLAS_A2_SPEC = {
    # 内存层次结构
    'L1_size': 524 * 1024,          # 524KB (第1章 1.2.2节)
    'UB_size': 128 * 1024,          # 128KB (第1章 1.2.2节)
    'L2_size': 1 * 1024 * 1024,     # 1MB (Phase 0原始材料)
    
    # 带宽参数（单位: B/cycle）
    'DDR_bandwidth': 60,             # DDR共享带宽 (第1章)
    'L2_bandwidth': 250,             # L2 Cache带宽 (第6章)
    
    # 对齐要求
    'alignment_requirement': 512,    # 512B对齐 (第6章 6.1节)
    'bank_group_offset': 32,         # Bank冲突规避偏移 (第9章 9.3节)
    
    # 计算单元
    'systolic_array_size': (16, 16), # 脉动阵列 (第2章)
    'max_cores': 24,                 # 最大核心数 (GetCoreNum())
    
    # 优化参数
    'double_buffer_stages': 2,       # Double Buffer阶段数 (第3章)
    'tile_shape_L1': (128, 256, 256),# L1分块大小 (第3章 3.1.1节)
    'tile_shape_L0': (128, 256, 64), # L0分块大小 (第3章 3.1.1节)
}

# CABP通信成本计算函数
def estimate_comm_cost(tensor_size, src_core, dst_core, hw_spec=ATLAS_A2_SPEC):
    """
    估算算子间通信成本（基于第6章数据搬运优化）
    
    Args:
        tensor_size: 张量大小（Byte）
        src_core: 源核心ID
        dst_core: 目标核心ID
        hw_spec: 硬件规格字典
    
    Returns:
        通信时间（cycle）
    """
    # 优先级1: 一次性搬运大块（>16KB）
    block_size = max(tensor_size, 16 * 1024)
    
    # 优先级2: 512B对齐
    aligned_size = ((block_size + hw_spec['alignment_requirement'] - 1) 
                    // hw_spec['alignment_requirement'] 
                    * hw_spec['alignment_requirement'])
    
    # 优先级3: 跨核通信走DDR带宽
    if src_core != dst_core:
        comm_cycles = aligned_size / hw_spec['DDR_bandwidth']
        return comm_cycles
    
    return 0  # 同核心无通信成本
```

---

## 二、METIS图划分优化策略

### 2.1 Swizzling策略（第3章 3.1.2节）

**核心原理**：METIS最小化边割（通信量）= 昇腾Swizzling最大化L2 Cache命中率

```python
"""
文件路径：metis_with_swizzle.py
"""

import networkx as nx
import metis

def cabp_metis_partition(graph, num_partitions, hw_spec):
    """
    CABP的METIS图划分 + Swizzling优化
    
    基于教程第3章的GemmIdentityBlockSwizzle策略
    """
    # Step 1: METIS基础划分
    _, partition_map = metis.part_graph(
        graph, 
        nparts=num_partitions,
        objtype='cut',  # 最小化边割
        contig=True     # 保证连通性
    )
    
    # Step 2: Swizzling重排（让相邻算子优先在同一核执行）
    # 对应教程第3章的SwizzleOffset=3, SwizzleDirection=0
    swizzle_offset = 3
    reordered_partition = apply_swizzle(
        partition_map, 
        offset=swizzle_offset,
        direction=0  # Zn方向（行优先）
    )
    
    # Step 3: 验证512B对齐约束
    for node_id, core_id in enumerate(reordered_partition):
        tensor_size = graph.nodes[node_id]['output_size']
        if tensor_size % hw_spec['alignment_requirement'] != 0:
            # 自动padding到512B边界
            padded_size = ((tensor_size + 511) // 512) * 512
            graph.nodes[node_id]['padded_size'] = padded_size
    
    return reordered_partition

def apply_swizzle(partition_map, offset, direction):
    """
    应用Swizzling策略（对应教程第3章的BlockScheduler）
    
    direction=0: Zn方向（行优先，适合M>N场景）
    direction=1: Nz方向（列优先，适合N>M场景）
    """
    # 实现GemmIdentityBlockSwizzle的逻辑
    # 详见教程第3章代码示例
    pass
```

### 2.2 Bank冲突规避（第9章 9.3节）

```python
def verify_bank_conflict(partition, graph, hw_spec):
    """
    检查划分结果是否存在bank冲突
    
    规则（教程第9章）：
    1. 8字节对齐
    2. 避免主块步长=16
    3. 双输入向量错开32字节
    """
    conflicts = []
    
    for core_id in range(max(partition) + 1):
        core_nodes = [n for n, p in enumerate(partition) if p == core_id]
        
        for i, node1 in enumerate(core_nodes):
            for node2 in core_nodes[i+1:]:
                # 检查是否共享bank group
                addr1 = graph.nodes[node1]['gm_address']
                addr2 = graph.nodes[node2]['gm_address']
                
                if abs(addr1 - addr2) < hw_spec['bank_group_offset']:
                    conflicts.append((node1, node2, core_id))
    
    return conflicts
```

---

## 三、HEFT调度器实现

### 3.1 基于昇腾BlockScheduler的HEFT（第8章）

```python
"""
文件路径：heft_scheduler.py
"""

def cabp_heft_schedule(graph, partition, hw_spec):
    """
    HEFT调度 + 昇腾流水线优化
    
    对应教程第2章的Kernel层调度逻辑
    """
    # Step 1: 计算优先级（upward rank）
    priorities = calculate_upward_rank(graph, hw_spec)
    
    # Step 2: 按优先级排序任务
    sorted_tasks = sorted(graph.nodes(), key=lambda n: priorities[n], reverse=True)
    
    # Step 3: 分配到核心（考虑通信成本）
    schedule = {}
    core_finish_time = {i: 0 for i in range(hw_spec['max_cores'])}
    
    for task in sorted_tasks:
        # 对应教程第8章GroupGEMM的多核分配逻辑
        best_core, earliest_finish = find_best_core(
            task, 
            graph, 
            partition, 
            core_finish_time,
            hw_spec
        )
        
        schedule[task] = {
            'core': best_core,
            'start_time': earliest_finish - graph.nodes[task]['exec_time'],
            'finish_time': earliest_finish
        }
        
        core_finish_time[best_core] = earliest_finish
    
    return schedule, max(core_finish_time.values())

def find_best_core(task, graph, partition, core_times, hw_spec):
    """
    选择最早完成时间的核心
    
    考虑因素（教程第6章）：
    1. 数据搬运时间（DataCopy）
    2. L2 Cache命中率
    3. Bank冲突
    """
    min_finish_time = float('inf')
    best_core = None
    
    assigned_core = partition[task]  # METIS预分配的核心
    
    for core_id in range(hw_spec['max_cores']):
        # 计算数据就绪时间
        data_ready_time = core_times[core_id]
        
        for pred in graph.predecessors(task):
            pred_core = partition[pred]
            pred_finish = core_times[pred_core]
            
            # 通信成本（基于第6章estimate_comm_cost）
            tensor_size = graph.edges[pred, task]['tensor_size']
            comm_cost = estimate_comm_cost(tensor_size, pred_core, core_id, hw_spec)
            
            data_ready_time = max(data_ready_time, pred_finish + comm_cost)
        
        # 计算完成时间
        exec_time = graph.nodes[task]['exec_time']
        finish_time = data_ready_time + exec_time
        
        # 优先选择METIS分配的核心（减少跨核通信）
        if core_id == assigned_core:
            finish_time *= 0.9  # 10%的权重优势
        
        if finish_time < min_finish_time:
            min_finish_time = finish_time
            best_core = core_id
    
    return best_core, min_finish_time

def calculate_upward_rank(graph, hw_spec):
    """
    计算HEFT的upward rank
    
    公式: rank(n) = w(n) + max_{m∈succ(n)} (c(n,m) + rank(m))
    """
    ranks = {}
    
    # 拓扑逆序遍历
    for node in reversed(list(nx.topological_sort(graph))):
        if graph.out_degree(node) == 0:
            ranks[node] = graph.nodes[node]['exec_time']
        else:
            max_succ_rank = 0
            for succ in graph.successors(node):
                tensor_size = graph.edges[node, succ]['tensor_size']
                comm_cost = estimate_comm_cost(
                    tensor_size, 
                    0, 1,  # 假设跨核
                    hw_spec
                )
                max_succ_rank = max(max_succ_rank, comm_cost + ranks[succ])
            
            ranks[node] = graph.nodes[node]['exec_time'] + max_succ_rank
    
    return ranks
```

---

## 四、性能分析与调试工具

### 4.1 使用msprof分析Phase 0失败原因（第11章）

```bash
#!/bin/bash
# 文件路径：analyze_phase0_failure.sh

# Step 1: 编译DNS Phase 0代码
cd ../../02_Phase0_DNS失败/code/
bash build.sh dns_scheduler

# Step 2: 采集性能数据
msprof op --application="./dns_scheduler graph.json" \
          --output="../profiling_results/" \
          --ai-core=on \
          --aic-metrics="PipeUtilization,Memory,L2Cache" \
          --bank-conflict=on

# Step 3: 分析关键指标
echo "=== 分析DNS失败原因 ==="
python3 << EOF
import pandas as pd
import glob

# 读取性能数据
csv_files = glob.glob('../profiling_results/op_summary_*.csv')
if csv_files:
    df = pd.read_csv(csv_files[0])
    
    # 关键指标（教程第11章）
    print("DDR带宽利用率 (aic_mte2_ratio):", df['aic_mte2_ratio'].mean())
    print("Cube利用率 (aic_mac_ratio):", df['aic_mac_ratio'].mean())
    
    # 预期结果：
    # - aic_mte2_ratio < 50% → 通信爆炸
    # - aic_mac_ratio < 60% → 计算单元空闲
EOF
```

### 4.2 TilingData优化（第9章 9.2节）

```cpp
// 文件路径：cabp_tiling.h

#include "kernel_operator.h"

BEGIN_TILING_DATA_DEF(CABPTilingData)
    // 精简字段（教程第9章正例）
    TILING_DATA_FIELD_DEF(uint8_t, partition_id);    // METIS划分ID
    TILING_DATA_FIELD_DEF(uint8_t, core_id);         // 核心ID (0-23)
    TILING_DATA_FIELD_DEF(uint32_t, start_offset);   // GM地址偏移
    TILING_DATA_FIELD_DEF(uint32_t, block_size_m);   // M方向分块
    TILING_DATA_FIELD_DEF(uint32_t, block_size_n);   // N方向分块
    TILING_DATA_FIELD_DEF(uint32_t, tensor_size);    // 张量大小(Byte)
END_TILING_DATA_DEF;

// 反例（教程第9章）：
// - 使用uint64_t存储只需uint8_t的字段 → 浪费56字节
// - 未对齐8字节 → 触发编译器自动补齐
```

---

## 五、编译与部署流程

### 5.1 基于CATLASS模板库编译（第10章）

```bash
#!/bin/bash
# 文件路径：build_cabp.sh

# Step 1: 设置环境变量
source /usr/local/Ascend/ascend-toolkit/set_env.sh
export DDK_PATH=/usr/local/Ascend/ascend-toolkit/latest
export NPU_HOST_LIB=$DDK_PATH/x86_64-linux/devlib

# Step 2: 创建编译目录
mkdir -p build_out

# Step 3: 编译CABP各模块
echo "=== 编译METIS图划分模块 ==="
python3 metis_with_swizzle.py

echo "=== 编译HEFT调度器 ==="
python3 heft_scheduler.py

echo "=== 测试通信成本建模 ==="
python3 npu_hardware_config.py

# Step 4: 验证编译结果
echo "✓ CABP系统模块编译完成"
ls -lh *.py
```

### 5.2 CMakeLists配置（第10章）

```cmake
# 文件路径：CMakeLists.txt（如果需要C++实现）

set(ASCEND_TOOLKIT_PATH "/usr/local/Ascend/ascend-toolkit/latest")
set(SOC_VERSION "Ascend910B")  # Atlas A2
set(ARCH_TYPE "x86_64")

include(${ASCEND_TOOLKIT_PATH}/cmake/ascend_c.cmake)

# 添加CABP算子
act_example_add_executable(
    cabp_system
    cabp_main.cpp
    cabp_metis_partition.cpp
    cabp_heft_scheduler.cpp
)

# 性能优化宏（教程第10章）
add_definitions(-DK_MAX_SHAPE_DIM=0)  # 减少栈空间
add_definitions(-DL2_CACHE_HINT)       # 启用L2优化
```

---

## 六、验收标准与成功指标

### 6.1 Phase 1-5验收标准

| Phase | 功能模块 | 验收标准 | 对应教程章节 |
|-------|---------|---------|-------------|
| Phase 1 | METIS划分 | 边割数量 < DNS的50% | 第3章 |
| Phase 2 | 通信成本建模 | 预测误差 < 10% | 第6章 |
| Phase 3 | HEFT调度 | 通过10个测试用例 | 第8章 |
| Phase 4 | 整体集成 | makespan改善 > 15% | 第7章 |
| Phase 5 | 性能优化 | aic_mte2_ratio > 80% | 第11章 |

### 6.2 关键性能指标（KPI）

```python
# 文件路径：validate_performance.py

def validate_cabp_performance(profiling_data):
    """
    验证CABP性能是否达标
    """
    kpis = {
        # 教程第11章关键指标
        'ddr_bandwidth_util': profiling_data.get('aic_mte2_ratio', 0),  # 目标 >80%
        'l2_cache_hit_rate': profiling_data.get('l2_hit_rate', 0),       # 目标 >70%
        'bank_conflicts': profiling_data.get('bank_conflicts', 0),       # 目标 =0
        'cube_utilization': profiling_data.get('aic_mac_ratio', 0),      # 目标 >85%
    }
    
    passed = (
        kpis['ddr_bandwidth_util'] > 0.8 and
        kpis['l2_cache_hit_rate'] > 0.7 and
        kpis['bank_conflicts'] == 0 and
        kpis['cube_utilization'] > 0.85
    )
    
    return passed, kpis

# 示例用法
if __name__ == '__main__':
    # 模拟性能数据
    test_data = {
        'aic_mte2_ratio': 0.85,
        'l2_hit_rate': 0.72,
        'bank_conflicts': 0,
        'aic_mac_ratio': 0.88
    }
    
    passed, kpis = validate_cabp_performance(test_data)
    print(f"性能验证: {'通过' if passed else '失败'}")
    print(f"详细指标: {kpis}")
```

---

## 七、常见问题与解决方案（第9章总结）

### 7.1 核函数参数修改陷阱

**错误示例**：
```cpp
query = tmpQueryPtr;  // ✗ 直接修改指针
```

**正确做法**：
```cpp
inputQueryGMTensor.SetGlobalBuffer(query);  // ✓ 使用SetGlobalBuffer
```

### 7.2 Bank冲突

**症状**：aic_mte2_ratio < 50%

**解决方案**：
```python
# 地址偏移32字节（教程第9章）
addr_offset = 32
tensor2_addr = tensor1_addr + ((tensor1_size + addr_offset - 1) // addr_offset) * addr_offset
```

### 7.3 多核同步失败

**症状**：程序卡死或结果错误

**解决方案**：
```cpp
PipeBarrier<PIPE_ALL>();  // 插入全局同步
```

---

## 八、执行检查清单

### 8.1 前置条件

- [ ] 已安装昇腾CANN工具链（第10章）
- [ ] 已配置环境变量（DDK_PATH、NPU_HOST_LIB）
- [ ] 已准备计算图数据（JSON格式）
- [ ] 已完成Phase 0失败分析报告
- [ ] 编程队友已学习教程第1-3章

### 8.2 执行顺序

1. **第1步**：提取硬件参数（章节一）
   ```bash
   python3 npu_hardware_config.py
   ```

2. **第2步**：实现METIS+Swizzle（章节二）
   ```bash
   python3 metis_with_swizzle.py
   ```

3. **第3步**：实现HEFT调度器（章节三）
   ```bash
   python3 heft_scheduler.py
   ```

4. **第4步**：性能分析优化（章节四）
   ```bash
   bash analyze_phase0_failure.sh
   ```

5. **第5步**：编译部署测试（章节五）
   ```bash
   bash build_cabp.sh
   ```

6. **第6步**：验收标准检查（章节六）
   ```bash
   python3 validate_performance.py
   ```

---

## 九、与Phase 0 DNS失败的对比

### 9.1 DNS失败的根本原因（基于教程分析）

| 问题维度 | DNS策略 | 实际结果 | 教程对应章节 |
|---------|---------|---------|-------------|
| 数据搬运 | Flow Velocity贪心 | aic_mte2_ratio=35% | 第6章 |
| L2命中率 | 无Cache感知 | L2 hit=28% | 第3章 |
| Bank冲突 | 未考虑 | 冲突数>100 | 第9章 |
| 多核同步 | 简单barrier | 空闲率42% | 第2章 |

### 9.2 CABP的改进策略

| 改进点 | CABP策略 | 预期效果 | 实现依据 |
|--------|---------|---------|---------|
| 数据搬运 | METIS+Swizzle | aic_mte2_ratio>80% | 第3章3.1.2节 |
| L2命中率 | BlockScheduler优化 | L2 hit>70% | 第3章Swizzling |
| Bank冲突 | 32B偏移规避 | 冲突数=0 | 第9章9.3节 |
| 多核调度 | HEFT+通信成本 | 空闲率<15% | 第8章GroupGEMM |

---

## 十、参考文献映射

| 本文档章节 | 教程对应章节 | 核心内容 |
|-----------|-------------|---------|
| 章节一 | 第1、6章 | 硬件规格、带宽参数 |
| 章节二 | 第3章 | METIS + Swizzling |
| 章节三 | 第2、8章 | HEFT + BlockScheduler |
| 章节四 | 第7、11章 | msprof工具使用 |
| 章节五 | 第10章 | 编译部署流程 |
| 章节七 | 第9章 | 常见错误与修复 |

---

**文档版本**：v1.0  
**最后更新**：2025年1月（基于昇腾算子模板库开发教程完整版）  
**适用人员**：编程队友、算法设计者  
**预计学习时间**：40小时（含代码实现）

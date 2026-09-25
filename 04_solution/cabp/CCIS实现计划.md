# CCIS方案实现计划

**目标**：实现CCIS（Convex Clustering and Insertion Scheduling）联合优化方法，并与CABP结果对比。

**实施时间**：预计40-60小时

---

## 一、项目目录结构

```
03_CABP新方案/
├── CCIS实现计划.md                    # 本文档
├── CCIS联合优化方法.md                # 技术方案文档
├── ccis_implementation/               # CCIS实现代码
│   ├── __init__.py
│   ├── graph_analysis.py             # 阶段1：图拓扑剖析
│   ├── convex_clustering.py          # 阶段2：凸性约束聚类
│   ├── insertion_mapping.py          # 阶段3：插入式EFT映射
│   ├── scheduling_finalization.py    # 阶段4：时序固化与DMA
│   ├── ccis_scheduler.py             # 主调度器
│   ├── utils.py                      # 工具函数
│   └── visualization.py              # 可视化工具
├── tests/                            # 测试用例
│   ├── test_graph_analysis.py
│   ├── test_convex_clustering.py
│   ├── test_insertion_mapping.py
│   └── test_ccis_scheduler.py
├── benchmarks/                       # 基准测试数据
│   ├── dag_generator.py              # DAG生成器
│   ├── test_cases/                   # 测试用例
│   │   ├── small_dag.json           # 10-20节点
│   │   ├── medium_dag.json          # 50-100节点
│   │   └── large_dag.json           # 200+节点
│   └── npu_hardware_config.py        # 昇腾NPU配置
├── results/                          # 实验结果
│   ├── ccis_results/                 # CCIS结果
│   ├── cabp_results/                 # CABP结果（对比）
│   └── comparison/                   # 对比分析
│       ├── makespan_comparison.csv
│       ├── communication_comparison.csv
│       └── visualization/
└── docs/                             # 文档
    ├── api_reference.md              # API文档
    └── usage_examples.md             # 使用示例
```

---

## 二、实现阶段与时间分配

### 阶段0：环境准备与基础设施（8小时）

**任务**：
- [x] 创建项目目录结构
- [ ] 安装依赖包（networkx, numpy, metis, matplotlib）
- [ ] 配置昇腾NPU硬件参数
- [ ] 创建DAG生成器（生成测试用例）
- [ ] 编写基础工具函数（图操作、可视化等）

**交付物**：
- `benchmarks/dag_generator.py`
- `benchmarks/npu_hardware_config.py`
- `ccis_implementation/utils.py`

**验收标准**：
- 能生成10个不同规模的测试DAG
- 能可视化DAG结构
- 硬件配置参数与昇腾教程一致

---

### 阶段1：图拓扑剖析与关键路径标注（12小时）

**任务**：
- [ ] 实现upward rank计算（向上排序值）
- [ ] 实现downward rank计算（向下排序值）
- [ ] 实现关键路径识别（Slack计算）
- [ ] 实现通信成本建模函数
- [ ] 单元测试与验证

**核心函数**：
```python
def calculate_upward_rank(graph, comm_cost_fn)
def calculate_downward_rank(graph, comm_cost_fn)
def identify_critical_path(graph, upward_ranks, downward_ranks)
def estimate_comm_cost(tensor_size, src_core, dst_core, hw_spec)
```

**交付物**：
- `ccis_implementation/graph_analysis.py`
- `tests/test_graph_analysis.py`

**验收标准**：
- 关键路径长度与手工计算一致
- upward/downward rank满足递归定义
- 通过10个测试用例

---

### 阶段2：凸性约束聚类（16小时）

**任务**：
- [ ] 实现边优先级评分（结合数据量+关键路径权重）
- [ ] 实现凸性检查（商图无环检测）
- [ ] 实现边收缩算法
- [ ] 实现负载均衡约束
- [ ] 单元测试与验证

**核心函数**：
```python
def edge_priority_score(edge, graph, upward_ranks, lambda_param)
def check_convexity(cluster_u, cluster_v, graph, clusters)
def convex_edge_contraction(graph, max_clusters, load_threshold, lambda_param)
def build_quotient_graph(graph, clusters)
```

**交付物**：
- `ccis_implementation/convex_clustering.py`
- `tests/test_convex_clustering.py`

**验收标准**：
- 商图始终无环（拓扑排序通过）
- 聚类数量在合理范围（K ≈ 0.5P ~ 2P）
- 负载方差 < 理论平均值的30%

---

### 阶段3：插入式EFT映射（16小时）

**任务**：
- [ ] 实现空闲时隙查找算法
- [ ] 实现数据就绪时间计算
- [ ] 实现插入式EFT核心分配
- [ ] 实现局部迁移优化（KL/FM）
- [ ] 单元测试与验证

**核心函数**：
```python
def find_idle_slots(core_schedule)
def compute_data_ready_time(cluster, schedule, core_id, graph, comm_cost_fn)
def insertion_based_mapping(clusters, num_cores, graph, upward_ranks, comm_cost_fn)
def local_migration_optimization(schedule, graph, max_iterations)
```

**交付物**：
- `ccis_implementation/insertion_mapping.py`
- `tests/test_insertion_mapping.py`

**验收标准**：
- 空闲时隙插入率 > 20%（相比尾部追加）
- Makespan比纯HEFT降低 > 5%
- 所有依赖约束满足

---

### 阶段4：时序固化与DMA重叠（12小时）

**任务**：
- [ ] 实现核心内拓扑排序
- [ ] 实现异步DMA插入
- [ ] 实现双缓冲标记
- [ ] 实现最终调度表生成
- [ ] 单元测试与验证

**核心函数**：
```python
def finalize_core_ordering(schedule, graph)
def insert_async_dma(schedule, graph, hw_spec)
def generate_execution_timeline(schedule, dma_schedule, graph)
def visualize_schedule(schedule, dma_schedule, graph)
```

**交付物**：
- `ccis_implementation/scheduling_finalization.py`
- `tests/test_scheduling_finalization.py`

**验收标准**：
- 核心内执行顺序满足拓扑约束
- DMA传输与计算重叠 > 30%
- 生成甘特图可视化

---

### 阶段5：主调度器集成（8小时）

**任务**：
- [ ] 集成四个阶段的模块
- [ ] 实现端到端调度流程
- [ ] 添加日志与调试信息
- [ ] 编写使用文档
- [ ] 集成测试

**核心类**：
```python
class CCISScheduler:
    def __init__(self, hw_spec, lambda_param=0.5, load_threshold=1.5)
    def schedule(self, graph)
    def get_makespan(self)
    def get_communication_volume(self)
    def export_schedule(self, output_path)
```

**交付物**：
- `ccis_implementation/ccis_scheduler.py`
- `docs/api_reference.md`
- `docs/usage_examples.md`

**验收标准**：
- 端到端调度10个测试用例无错误
- 生成完整的调度报告
- API文档完整

---

### 阶段6：对比实验与分析（8小时）

**任务**：
- [ ] 运行CCIS调度器（10个测试用例）
- [ ] 运行CABP调度器（相同测试用例）
- [ ] 收集性能指标（Makespan、通信量、负载均衡度）
- [ ] 生成对比报告与可视化
- [ ] 撰写结论与建议

**对比指标**：
1. **Makespan**（主要指标）
2. **跨核通信总量**
3. **核心负载均衡度**（方差）
4. **空闲时隙利用率**
5. **关键路径长度**

**交付物**：
- `results/comparison/makespan_comparison.csv`
- `results/comparison/communication_comparison.csv`
- `results/comparison/analysis_report.md`
- `results/comparison/visualization/*.png`

**验收标准**：
- CCIS相比CABP的Makespan改善 > 8%
- 通信量减少 > 10%
- 负载均衡度提升 > 15%

---

## 三、依赖包安装

```bash
# 创建虚拟环境
cd 03_CABP新方案/
python3 -m venv ccis_env
source ccis_env/bin/activate

# 安装依赖
pip install networkx>=3.0
pip install numpy>=1.24
pip install matplotlib>=3.7
pip install pandas>=2.0
pip install metis  # 图划分库
pip install pytest  # 测试框架
pip install tqdm  # 进度条

# 安装昇腾工具链（如果需要实际硬件测试）
# source /usr/local/Ascend/ascend-toolkit/set_env.sh
```

---

## 四、开发规范

### 4.1 代码风格

- 遵循PEP 8规范
- 使用类型注解（Type Hints）
- 每个函数添加Docstring（参数、返回值、示例）
- 复杂逻辑添加行内注释

**示例**：
```python
def calculate_upward_rank(
    graph: nx.DiGraph,
    comm_cost_fn: Callable[[int], float]
) -> Dict[int, float]:
    """
    计算图中所有节点的upward rank（向上排序值）
    
    Args:
        graph: 输入的有向无环图（DAG）
        comm_cost_fn: 通信成本计算函数，输入tensor_size，返回通信时间
    
    Returns:
        Dict[int, float]: 节点ID到upward rank的映射
    
    Example:
        >>> ranks = calculate_upward_rank(graph, lambda size: size / 60)
        >>> print(ranks[0])  # 节点0的upward rank
        125.5
    """
    # 实现代码...
```

### 4.2 测试规范

- 每个模块至少3个单元测试
- 测试覆盖率 > 80%
- 使用pytest框架
- 测试数据与生产代码分离

**示例**：
```python
# tests/test_graph_analysis.py
import pytest
import networkx as nx
from ccis_implementation.graph_analysis import calculate_upward_rank

def test_upward_rank_simple_chain():
    """测试简单链式图的upward rank计算"""
    graph = nx.DiGraph()
    graph.add_node(0, exec_time=10)
    graph.add_node(1, exec_time=20)
    graph.add_edge(0, 1, tensor_size=100)
    
    comm_fn = lambda size: size / 60  # DDR带宽60 B/cycle
    ranks = calculate_upward_rank(graph, comm_fn)
    
    # 节点1的rank = 20（自身计算时间）
    assert abs(ranks[1] - 20) < 1e-6
    
    # 节点0的rank = 10 + (100/60 + 20) ≈ 31.67
    expected = 10 + (100/60 + 20)
    assert abs(ranks[0] - expected) < 1e-6
```

### 4.3 文档规范

- 每个模块添加模块级Docstring
- API文档使用Markdown格式
- 关键算法添加伪代码或数学公式
- 提供使用示例

---

## 五、进度跟踪

### 当前状态：阶段0（环境准备）

- [x] 创建项目目录结构
- [ ] 安装依赖包
- [ ] 配置硬件参数
- [ ] 创建DAG生成器

### 下一步行动

1. **立即执行**：创建项目目录和基础文件
2. **今天完成**：DAG生成器 + 硬件配置
3. **明天开始**：阶段1（图拓扑剖析）

---

## 六、风险与缓解措施

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| 凸性检查算法复杂度过高 | 大图性能差 | 使用增量拓扑排序优化 |
| 空闲时隙查找效率低 | 调度耗时长 | 使用二分查找+区间树 |
| METIS库依赖问题 | 环境配置困难 | 提供纯Python备选实现 |
| 测试用例覆盖不足 | 边界情况错误 | 自动生成随机DAG测试 |

---

## 七、成功标准

### 最低标准（Must Have）
- [ ] 四个阶段模块全部实现并通过测试
- [ ] 端到端调度至少5个测试用例成功
- [ ] CCIS相比CABP的Makespan改善 > 5%

### 期望标准（Should Have）
- [ ] 单元测试覆盖率 > 80%
- [ ] CCIS相比CABP的Makespan改善 > 8%
- [ ] 通信量减少 > 10%
- [ ] 完整的可视化工具

### 理想标准（Nice to Have）
- [ ] 集成到昇腾NPU实际硬件测试
- [ ] 实现自适应参数调优（λ、load_threshold）
- [ ] 与Phase 0 DNS结果三方对比
- [ ] 发表技术报告/论文

---

## 八、联系方式与协作

**负责人**：算法组
**协作方式**：GitHub/本地Git
**沟通渠道**：项目文档 + 代码注释
**Code Review**：每个阶段完成后进行

---

**文档版本**：v1.0  
**创建日期**：2025年1月  
**最后更新**：2025年1月

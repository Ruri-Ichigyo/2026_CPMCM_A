"""
CCIS (Convex Clustering and Insertion Scheduling) 实现包

这是一个面向多核NPU的联合优化调度框架，包含：
- 图拓扑剖析与关键路径标注
- 凸性约束的子图聚类
- 插入式最早完成时间映射
- 时序固化与DMA通信重叠

作者：2026 CPMCM A题算法组
版本：v1.0
"""

__version__ = '1.0.0'
__author__ = 'CPMCM A题算法组'

# 导出主要类和函数
from .utils import (
    validate_dag,
    compute_graph_statistics,
    compute_makespan,
    compute_communication_volume,
    compute_load_balance_metric,
)

from .visualization import (
    ScheduleVisualizer,
    plot_critical_path,
)

__all__ = [
    # 工具函数
    'validate_dag',
    'compute_graph_statistics',
    'compute_makespan',
    'compute_communication_volume',
    'compute_load_balance_metric',

    # 可视化
    'ScheduleVisualizer',
    'plot_critical_path',
]

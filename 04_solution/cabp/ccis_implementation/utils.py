"""
CCIS调度器工具函数模块

提供图操作、数据验证、性能计算等辅助功能
"""

import networkx as nx
from typing import Dict, List, Set, Tuple, Optional, Callable
import numpy as np


def validate_dag(graph: nx.DiGraph) -> Tuple[bool, str]:
    """
    验证输入图是否为有效的DAG

    Args:
        graph: 输入图

    Returns:
        (是否有效, 错误信息)
    """
    # 检查1：是否为有向图
    if not isinstance(graph, nx.DiGraph):
        return False, "输入必须是有向图(DiGraph)"

    # 检查2：是否为DAG（无环）
    if not nx.is_directed_acyclic_graph(graph):
        return False, "图中存在环，不是DAG"

    # 检查3：节点是否有必需属性
    for node in graph.nodes():
        if 'exec_time' not in graph.nodes[node]:
            return False, f"节点 {node} 缺少 exec_time 属性"
        if graph.nodes[node]['exec_time'] <= 0:
            return False, f"节点 {node} 的 exec_time 必须为正数"

    # 检查4：边是否有必需属性
    for src, dst in graph.edges():
        if 'tensor_size' not in graph.edges[src, dst]:
            return False, f"边 ({src}, {dst}) 缺少 tensor_size 属性"
        if graph.edges[src, dst]['tensor_size'] < 0:
            return False, f"边 ({src}, {dst}) 的 tensor_size 不能为负数"

    return True, "验证通过"


def compute_graph_statistics(graph: nx.DiGraph) -> Dict:
    """
    计算图的统计信息

    Returns:
        统计信息字典
    """
    stats = {
        'num_nodes': graph.number_of_nodes(),
        'num_edges': graph.number_of_edges(),
        'avg_degree': graph.number_of_edges() / max(graph.number_of_nodes(), 1),
        'max_in_degree': max(dict(graph.in_degree()).values()) if graph.number_of_nodes() > 0 else 0,
        'max_out_degree': max(dict(graph.out_degree()).values()) if graph.number_of_nodes() > 0 else 0,
        'total_exec_time': sum(graph.nodes[n]['exec_time'] for n in graph.nodes()),
        'total_data_volume': sum(graph.edges[e]['tensor_size'] for e in graph.edges()),
    }

    # 计算图的宽度（最大并行度）
    if graph.number_of_nodes() > 0:
        levels = compute_graph_levels(graph)
        level_counts = {}
        for node, level in levels.items():
            level_counts[level] = level_counts.get(level, 0) + 1
        stats['max_width'] = max(level_counts.values()) if level_counts else 0
        stats['num_levels'] = len(level_counts)
    else:
        stats['max_width'] = 0
        stats['num_levels'] = 0

    return stats


def compute_graph_levels(graph: nx.DiGraph) -> Dict[int, int]:
    """
    计算每个节点所在的层级（拓扑层）

    Returns:
        节点ID到层级的映射
    """
    levels = {}
    for node in nx.topological_sort(graph):
        if graph.in_degree(node) == 0:
            levels[node] = 0
        else:
            levels[node] = max(levels[pred] for pred in graph.predecessors(node)) + 1
    return levels


def find_source_nodes(graph: nx.DiGraph) -> List[int]:
    """查找所有入度为0的源节点"""
    return [node for node in graph.nodes() if graph.in_degree(node) == 0]


def find_sink_nodes(graph: nx.DiGraph) -> List[int]:
    """查找所有出度为0的汇聚节点"""
    return [node for node in graph.nodes() if graph.out_degree(node) == 0]


def compute_load_balance_metric(core_loads: Dict[int, float]) -> float:
    """
    计算负载均衡度指标（变异系数）

    Args:
        core_loads: 核心ID到负载的映射

    Returns:
        变异系数 (CV = std / mean)，越小越均衡
    """
    if not core_loads:
        return 0.0

    loads = list(core_loads.values())
    mean_load = np.mean(loads)
    std_load = np.std(loads)

    if mean_load == 0:
        return 0.0

    return std_load / mean_load


def compute_communication_volume(
    graph: nx.DiGraph,
    node_to_core: Dict[int, int]
) -> Tuple[int, int]:
    """
    计算跨核通信总量

    Args:
        graph: 计算图
        node_to_core: 节点到核心的映射

    Returns:
        (跨核边数, 跨核数据总量)
    """
    cross_core_edges = 0
    cross_core_volume = 0

    for src, dst in graph.edges():
        if node_to_core[src] != node_to_core[dst]:
            cross_core_edges += 1
            cross_core_volume += graph.edges[src, dst]['tensor_size']

    return cross_core_edges, cross_core_volume


def compute_makespan(
    graph: nx.DiGraph,
    schedule: Dict,
    comm_cost_fn: Callable[[int, int, int], float]
) -> float:
    """
    计算调度方案的Makespan（最大完成时间）

    Args:
        graph: 计算图
        schedule: 调度方案，格式 {node: {'core': int, 'start_time': float, 'finish_time': float}}
        comm_cost_fn: 通信成本函数 (tensor_size, src_core, dst_core) -> float

    Returns:
        Makespan值
    """
    if not schedule:
        return 0.0

    # 计算每个节点的实际完成时间
    finish_times = {}

    for node in nx.topological_sort(graph):
        node_schedule = schedule[node]
        core_id = node_schedule['core']

        # 计算数据就绪时间
        data_ready_time = 0.0
        for pred in graph.predecessors(node):
            pred_core = schedule[pred]['core']
            pred_finish = finish_times[pred]

            # 加上通信时间
            if pred_core != core_id:
                tensor_size = graph.edges[pred, node]['tensor_size']
                comm_time = comm_cost_fn(tensor_size, pred_core, core_id)
                data_ready_time = max(data_ready_time, pred_finish + comm_time)
            else:
                data_ready_time = max(data_ready_time, pred_finish)

        # 实际开始时间不能早于数据就绪时间
        actual_start = max(node_schedule['start_time'], data_ready_time)
        exec_time = graph.nodes[node]['exec_time']
        finish_times[node] = actual_start + exec_time

    return max(finish_times.values())


def compute_critical_path_length(
    graph: nx.DiGraph,
    comm_cost_fn: Callable[[int], float]
) -> float:
    """
    计算图的关键路径长度（不考虑核心分配）

    Args:
        graph: 计算图
        comm_cost_fn: 通信成本函数 (tensor_size) -> float

    Returns:
        关键路径长度
    """
    # 计算每个节点的最长路径长度
    longest_path = {}

    for node in nx.topological_sort(graph):
        if graph.in_degree(node) == 0:
            longest_path[node] = graph.nodes[node]['exec_time']
        else:
            max_pred_path = 0
            for pred in graph.predecessors(node):
                tensor_size = graph.edges[pred, node]['tensor_size']
                comm_time = comm_cost_fn(tensor_size)
                pred_path = longest_path[pred] + comm_time
                max_pred_path = max(max_pred_path, pred_path)

            longest_path[node] = max_pred_path + graph.nodes[node]['exec_time']

    return max(longest_path.values()) if longest_path else 0.0


def compute_average_parallelism(graph: nx.DiGraph) -> float:
    """
    计算图的平均并行度

    Returns:
        平均并行度（总计算时间 / 关键路径长度）
    """
    total_exec_time = sum(graph.nodes[n]['exec_time'] for n in graph.nodes())

    # 使用零通信成本计算理论关键路径
    cp_length = compute_critical_path_length(graph, lambda size: 0)

    if cp_length == 0:
        return 0.0

    return total_exec_time / cp_length


def merge_clusters(cluster_a: Set[int], cluster_b: Set[int]) -> Set[int]:
    """合并两个子图集合"""
    return cluster_a.union(cluster_b)


def compute_cluster_load(cluster: Set[int], graph: nx.DiGraph) -> float:
    """计算子图的总计算负载"""
    return sum(graph.nodes[node]['exec_time'] for node in cluster)


def is_ancestor(graph: nx.DiGraph, ancestor: int, descendant: int) -> bool:
    """
    检查ancestor是否是descendant的祖先节点

    Args:
        graph: 有向图
        ancestor: 祖先节点候选
        descendant: 后代节点

    Returns:
        True如果存在路径 ancestor -> ... -> descendant
    """
    try:
        return nx.has_path(graph, ancestor, descendant)
    except nx.NodeNotFound:
        return False


def topological_sort_with_priority(
    graph: nx.DiGraph,
    priority: Dict[int, float]
) -> List[int]:
    """
    带优先级的拓扑排序

    在满足拓扑约束的前提下，优先处理高优先级节点

    Args:
        graph: 有向无环图
        priority: 节点优先级（值越大优先级越高）

    Returns:
        排序后的节点列表
    """
    import heapq

    in_degree = dict(graph.in_degree())
    ready_queue = []

    # 初始化：入度为0的节点进入就绪队列
    for node in graph.nodes():
        if in_degree[node] == 0:
            # 使用负优先级实现最大堆
            heapq.heappush(ready_queue, (-priority.get(node, 0), node))

    result = []

    while ready_queue:
        _, node = heapq.heappop(ready_queue)
        result.append(node)

        # 更新后继节点的入度
        for succ in graph.successors(node):
            in_degree[succ] -= 1
            if in_degree[succ] == 0:
                heapq.heappush(ready_queue, (-priority.get(succ, 0), succ))

    return result


def compute_speedup(sequential_time: float, parallel_time: float) -> float:
    """
    计算加速比

    Args:
        sequential_time: 串行执行时间
        parallel_time: 并行执行时间

    Returns:
        加速比
    """
    if parallel_time == 0:
        return float('inf')
    return sequential_time / parallel_time


def compute_efficiency(speedup: float, num_cores: int) -> float:
    """
    计算并行效率

    Args:
        speedup: 加速比
        num_cores: 使用的核心数

    Returns:
        并行效率 (0-1之间)
    """
    if num_cores == 0:
        return 0.0
    return speedup / num_cores


def format_time(time_value: float, unit: str = 'cycle') -> str:
    """
    格式化时间值为可读字符串

    Args:
        time_value: 时间值
        unit: 时间单位

    Returns:
        格式化后的字符串
    """
    if time_value < 1000:
        return f"{time_value:.2f} {unit}"
    elif time_value < 1000000:
        return f"{time_value/1000:.2f} K{unit}"
    else:
        return f"{time_value/1000000:.2f} M{unit}"


def format_size(size_bytes: int) -> str:
    """
    格式化字节大小为可读字符串

    Args:
        size_bytes: 字节数

    Returns:
        格式化后的字符串
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes/1024:.2f} KB"
    else:
        return f"{size_bytes/(1024*1024):.2f} MB"

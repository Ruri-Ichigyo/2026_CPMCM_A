"""
阶段3：插入式最早完成时间（Insertion EFT）核心分配

核心创新：空闲时隙插入机制，减少核心等待时间
"""

import networkx as nx
from typing import Dict, List, Set, Tuple, Callable, Optional
import sys
sys.path.append('..')
from benchmarks.npu_hardware_config import ATLAS_A2_SPEC


def find_idle_slots(core_schedule: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """
    查找核心调度表中的空闲时隙

    Args:
        core_schedule: 核心上已调度任务的时间区间列表 [(start, end), ...]

    Returns:
        空闲时隙列表 [(start, end), ...]
    """
    if not core_schedule:
        return [(0, float('inf'))]

    # 按开始时间排序
    sorted_schedule = sorted(core_schedule)

    slots = []

    # 开头的空闲时隙
    if sorted_schedule[0][0] > 0:
        slots.append((0, sorted_schedule[0][0]))

    # 中间的空闲时隙
    for i in range(len(sorted_schedule) - 1):
        gap_start = sorted_schedule[i][1]
        gap_end = sorted_schedule[i + 1][0]
        if gap_end > gap_start:
            slots.append((gap_start, gap_end))

    # 尾部的无限空闲时隙
    slots.append((sorted_schedule[-1][1], float('inf')))

    return slots


def compute_data_ready_time(
    cluster_nodes: Set[int],
    graph: nx.DiGraph,
    schedule: Dict,
    target_core: int,
    comm_cost_fn: Callable[[int, int, int], float]
) -> float:
    """
    计算簇在目标核心上的数据就绪时间

    Args:
        cluster_nodes: 簇包含的节点
        graph: 计算图
        schedule: 已分配簇的调度信息
        target_core: 目标核心ID
        comm_cost_fn: 通信成本函数 (tensor_size, src_core, dst_core) -> float

    Returns:
        数据就绪时间
    """
    data_ready = 0.0

    for node in cluster_nodes:
        for pred in graph.predecessors(node):
            # 检查前驱节点是否已调度
            pred_cluster = None
            for cluster_id, info in schedule.items():
                if pred in info['nodes']:
                    pred_cluster = cluster_id
                    break

            if pred_cluster is not None:
                pred_finish = schedule[pred_cluster]['finish_time']
                pred_core = schedule[pred_cluster]['core']

                # 计算通信时间
                if pred_core != target_core:
                    tensor_size = graph.edges[pred, node]['tensor_size']
                    comm_time = comm_cost_fn(tensor_size, pred_core, target_core)
                    data_ready = max(data_ready, pred_finish + comm_time)
                else:
                    data_ready = max(data_ready, pred_finish)

    return data_ready


def compute_cluster_duration(cluster_nodes: Set[int], graph: nx.DiGraph) -> float:
    """
    计算簇的执行时长（簇内节点按拓扑顺序串行执行）

    Args:
        cluster_nodes: 簇包含的节点
        graph: 计算图

    Returns:
        执行时长
    """
    # 提取子图
    subgraph = graph.subgraph(cluster_nodes)

    # 计算子图内的关键路径（忽略通信）
    if len(cluster_nodes) == 0:
        return 0.0

    # 使用动态规划计算子图内最长路径
    longest_path = {}
    for node in nx.topological_sort(subgraph):
        exec_time = graph.nodes[node]['exec_time']

        if subgraph.in_degree(node) == 0:
            longest_path[node] = exec_time
        else:
            max_pred = max(longest_path[pred] for pred in subgraph.predecessors(node))
            longest_path[node] = max_pred + exec_time

    return max(longest_path.values())


def insertion_based_mapping(
    clusters: Dict[int, Set[int]],
    graph: nx.DiGraph,
    num_cores: int,
    upward_ranks: Dict[int, float],
    hw_spec: Dict = None
) -> Tuple[Dict, float]:
    """
    基于插入式EFT的核心分配（阶段3主接口）

    Args:
        clusters: 簇字典 {cluster_id: {node_ids}}
        graph: 计算图
        num_cores: 核心数量
        upward_ranks: 节点的upward rank
        hw_spec: 硬件规格

    Returns:
        (调度方案, makespan)
        调度方案格式: {cluster_id: {'core': int, 'start_time': float, 'finish_time': float, 'nodes': set}}
    """
    if hw_spec is None:
        hw_spec = ATLAS_A2_SPEC

    # 定义通信成本函数
    def comm_cost_fn(tensor_size, src_core, dst_core):
        if src_core == dst_core:
            return 0
        alpha = 10
        beta = 1.0 / hw_spec['DDR_bandwidth']
        return alpha + beta * tensor_size

    # 按簇的最高upward rank排序（优先级）
    cluster_priority = {}
    for cluster_id, nodes in clusters.items():
        max_rank = max(upward_ranks[n] for n in nodes)
        cluster_priority[cluster_id] = max_rank

    sorted_clusters = sorted(
        clusters.keys(),
        key=lambda c: cluster_priority[c],
        reverse=True
    )

    # 核心状态
    core_schedule = {core_id: [] for core_id in range(num_cores)}
    core_finish_time = {core_id: 0.0 for core_id in range(num_cores)}

    schedule = {}

    print(f"\n开始插入式EFT映射...")
    print(f"  簇数量: {len(clusters)}")
    print(f"  核心数量: {num_cores}")

    for cluster_id in sorted_clusters:
        cluster_nodes = clusters[cluster_id]
        cluster_duration = compute_cluster_duration(cluster_nodes, graph)

        best_core = None
        min_eft = float('inf')
        best_slot = None

        # 尝试每个核心
        for core_id in range(num_cores):
            # 计算数据就绪时间
            data_ready = compute_data_ready_time(
                cluster_nodes,
                graph,
                schedule,
                core_id,
                comm_cost_fn
            )

            # 查找空闲时隙
            idle_slots = find_idle_slots(core_schedule[core_id])

            for slot_start, slot_end in idle_slots:
                # 实际开始时间
                actual_start = max(slot_start, data_ready)
                actual_end = actual_start + cluster_duration

                # 检查时隙是否足够
                if actual_end <= slot_end:
                    if actual_end < min_eft:
                        min_eft = actual_end
                        best_core = core_id
                        best_slot = (actual_start, actual_end)
                        break

            # 如果没有合适的空闲时隙，追加到核心尾部
            if best_core != core_id or best_slot is None:
                tail_start = max(core_finish_time[core_id], data_ready)
                tail_end = tail_start + cluster_duration

                if tail_end < min_eft:
                    min_eft = tail_end
                    best_core = core_id
                    best_slot = (tail_start, tail_end)

        # 分配到最佳核心
        schedule[cluster_id] = {
            'core': best_core,
            'start_time': best_slot[0],
            'finish_time': best_slot[1],
            'nodes': cluster_nodes
        }

        # 更新核心调度表
        core_schedule[best_core].append(best_slot)
        core_schedule[best_core].sort()
        core_finish_time[best_core] = max(core_finish_time[best_core], best_slot[1])

    makespan = max(core_finish_time.values())

    print(f"\n映射完成:")
    print(f"  Makespan: {makespan:.2f} cycles")
    print(f"  核心利用率:")
    for core_id in range(num_cores):
        total_busy = sum(end - start for start, end in core_schedule[core_id])
        utilization = total_busy / makespan if makespan > 0 else 0
        print(f"    Core {core_id}: {utilization*100:.1f}%")

    return schedule, makespan


def compute_schedule_statistics(
    schedule: Dict,
    graph: nx.DiGraph,
    num_cores: int
) -> Dict:
    """
    计算调度方案的统计信息

    Args:
        schedule: 调度方案
        graph: 计算图
        num_cores: 核心数量

    Returns:
        统计信息字典
    """
    # 核心负载
    core_loads = {core_id: 0.0 for core_id in range(num_cores)}
    for info in schedule.values():
        core_id = info['core']
        duration = info['finish_time'] - info['start_time']
        core_loads[core_id] += duration

    # Makespan
    makespan = max(info['finish_time'] for info in schedule.values())

    # 负载均衡度（变异系数）
    loads = list(core_loads.values())
    import numpy as np
    mean_load = np.mean(loads)
    std_load = np.std(loads)
    cv = std_load / mean_load if mean_load > 0 else 0

    # 跨核通信量
    node_to_core = {}
    for cluster_id, info in schedule.items():
        for node in info['nodes']:
            node_to_core[node] = info['core']

    cross_core_edges = 0
    cross_core_volume = 0
    for src, dst in graph.edges():
        if node_to_core[src] != node_to_core[dst]:
            cross_core_edges += 1
            cross_core_volume += graph.edges[src, dst]['tensor_size']

    # 空闲时隙利用
    total_busy = sum(core_loads.values())
    total_capacity = makespan * num_cores
    overall_utilization = total_busy / total_capacity if total_capacity > 0 else 0

    return {
        'makespan': makespan,
        'core_loads': core_loads,
        'load_balance_cv': cv,
        'cross_core_edges': cross_core_edges,
        'cross_core_volume': cross_core_volume,
        'overall_utilization': overall_utilization,
    }


if __name__ == '__main__':
    """测试阶段3功能"""
    import json
    from graph_analysis import analyze_graph_topology
    from convex_clustering import convex_clustering

    # 加载测试用例
    test_case = '../benchmarks/test_cases/small_random.json'
    print(f"加载测试用例: {test_case}")

    with open(test_case, 'r') as f:
        data = json.load(f)

    # 重建图
    graph = nx.DiGraph()
    for node_data in data['nodes']:
        node_id = node_data['id']
        graph.add_node(node_id, **{k: v for k, v in node_data.items() if k != 'id'})

    for edge_data in data['edges']:
        src = edge_data['source']
        dst = edge_data['target']
        graph.add_edge(src, dst, **{k: v for k, v in edge_data.items() if k not in ['source', 'target']})

    # 执行阶段1和阶段2
    print("\n执行阶段1分析...")
    analysis = analyze_graph_topology(graph)

    print("\n执行阶段2聚类...")
    num_cores = 4
    clusters, node_to_cluster = convex_clustering(
        graph,
        analysis['upward_ranks'],
        num_cores
    )

    # 执行阶段3映射
    print("\n执行阶段3映射...")
    schedule, makespan = insertion_based_mapping(
        clusters,
        graph,
        num_cores,
        analysis['upward_ranks']
    )

    # 计算统计信息
    print("\n计算统计信息...")
    stats = compute_schedule_statistics(schedule, graph, num_cores)

    print(f"\n调度统计:")
    print(f"  Makespan: {stats['makespan']:.2f} cycles")
    print(f"  负载均衡CV: {stats['load_balance_cv']:.3f}")
    print(f"  跨核边数: {stats['cross_core_edges']}")
    print(f"  跨核通信量: {stats['cross_core_volume']} bytes")
    print(f"  整体利用率: {stats['overall_utilization']*100:.1f}%")

    print("\n✓ 阶段3测试完成")

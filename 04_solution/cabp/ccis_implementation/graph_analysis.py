"""
阶段1：图拓扑剖析与关键路径标注

实现upward rank、downward rank和关键路径识别算法
"""

import networkx as nx
from typing import Dict, List, Callable, Tuple, Set
import sys
sys.path.append('..')
from benchmarks.npu_hardware_config import ATLAS_A2_SPEC


def calculate_upward_rank(
    graph: nx.DiGraph,
    comm_cost_fn: Callable[[int], float]
) -> Dict[int, float]:
    """
    计算upward rank (b-level)：节点到出口节点的最长路径

    公式：rank_u(v) = w(v) + max_{succ} (comm_cost + rank_u(succ))

    Args:
        graph: 有向无环图
        comm_cost_fn: 通信成本函数 (tensor_size) -> float

    Returns:
        节点ID到upward rank的映射
    """
    ranks = {}

    # 反向拓扑排序（从sink到source）
    for node in reversed(list(nx.topological_sort(graph))):
        exec_time = graph.nodes[node]['exec_time']

        if graph.out_degree(node) == 0:
            # 出口节点：rank = 执行时间
            ranks[node] = exec_time
        else:
            # 中间节点：rank = 执行时间 + max(通信成本 + 后继rank)
            max_succ_rank = 0
            for succ in graph.successors(node):
                tensor_size = graph.edges[node, succ]['tensor_size']
                comm_cost = comm_cost_fn(tensor_size)
                succ_rank = comm_cost + ranks[succ]
                max_succ_rank = max(max_succ_rank, succ_rank)

            ranks[node] = exec_time + max_succ_rank

    return ranks


def calculate_downward_rank(
    graph: nx.DiGraph,
    comm_cost_fn: Callable[[int], float]
) -> Dict[int, float]:
    """
    计算downward rank (t-level)：从入口节点到当前节点的最长路径

    公式：rank_d(v) = max_{pred} (rank_d(pred) + w(pred) + comm_cost)

    Args:
        graph: 有向无环图
        comm_cost_fn: 通信成本函数 (tensor_size) -> float

    Returns:
        节点ID到downward rank的映射
    """
    ranks = {}

    # 正向拓扑排序（从source到sink）
    for node in nx.topological_sort(graph):
        if graph.in_degree(node) == 0:
            # 入口节点：rank = 0
            ranks[node] = 0
        else:
            # 中间节点：rank = max(前驱rank + 前驱执行时间 + 通信成本)
            max_pred_rank = 0
            for pred in graph.predecessors(node):
                pred_exec_time = graph.nodes[pred]['exec_time']
                tensor_size = graph.edges[pred, node]['tensor_size']
                comm_cost = comm_cost_fn(tensor_size)
                pred_rank = ranks[pred] + pred_exec_time + comm_cost
                max_pred_rank = max(max_pred_rank, pred_rank)

            ranks[node] = max_pred_rank

    return ranks


def calculate_critical_path_length(
    graph: nx.DiGraph,
    comm_cost_fn: Callable[[int], float]
) -> float:
    """
    计算图的关键路径长度（理论最小makespan）

    Args:
        graph: 有向无环图
        comm_cost_fn: 通信成本函数

    Returns:
        关键路径长度
    """
    upward_ranks = calculate_upward_rank(graph, comm_cost_fn)

    # 关键路径长度 = 入口节点中最大的upward rank
    source_nodes = [n for n in graph.nodes() if graph.in_degree(n) == 0]

    if not source_nodes:
        return 0.0

    return max(upward_ranks[n] for n in source_nodes)


def identify_critical_path(
    graph: nx.DiGraph,
    upward_ranks: Dict[int, float],
    downward_ranks: Dict[int, float]
) -> List[int]:
    """
    识别关键路径上的节点

    关键路径：Slack = 0 的节点序列
    Slack(v) = CPL - (rank_u(v) + rank_d(v))

    Args:
        graph: 有向无环图
        upward_ranks: upward rank字典
        downward_ranks: downward rank字典

    Returns:
        关键路径节点列表
    """
    # 计算关键路径长度
    cpl = max(downward_ranks[n] + graph.nodes[n]['exec_time'] + upward_ranks[n]
              for n in graph.nodes()
              if graph.out_degree(n) == 0)

    # 找到Slack为0的节点
    critical_nodes = []
    for node in graph.nodes():
        exec_time = graph.nodes[node]['exec_time']
        slack = cpl - (downward_ranks[node] + exec_time + upward_ranks[node])

        # 使用小的容差来处理浮点误差
        if abs(slack) < 1e-6:
            critical_nodes.append(node)

    # 按拓扑顺序排序
    topo_order = list(nx.topological_sort(graph))
    critical_nodes.sort(key=lambda n: topo_order.index(n))

    return critical_nodes


def compute_node_priorities(
    graph: nx.DiGraph,
    upward_ranks: Dict[int, float],
    downward_ranks: Dict[int, float]
) -> Dict[int, float]:
    """
    计算节点优先级（用于调度排序）

    策略：优先级 = upward_rank（关键路径优先）

    Args:
        graph: 有向无环图
        upward_ranks: upward rank字典
        downward_ranks: downward rank字典

    Returns:
        节点优先级字典（值越大优先级越高）
    """
    return upward_ranks.copy()


def analyze_graph_topology(
    graph: nx.DiGraph,
    hw_spec: Dict = None
) -> Dict:
    """
    完整的图拓扑分析（阶段1主接口）

    Args:
        graph: 有向无环图
        hw_spec: 硬件规格（用于通信成本建模）

    Returns:
        分析结果字典，包含：
        - upward_ranks: upward rank
        - downward_ranks: downward rank
        - critical_path: 关键路径节点列表
        - critical_path_length: 关键路径长度
        - node_priorities: 节点优先级
    """
    if hw_spec is None:
        hw_spec = ATLAS_A2_SPEC

    # 定义通信成本函数（跨核通信）
    def comm_cost_fn(tensor_size):
        alpha = 10  # 链路握手时延
        beta = 1.0 / hw_spec['DDR_bandwidth']
        return alpha + beta * tensor_size

    # 计算各项指标
    upward_ranks = calculate_upward_rank(graph, comm_cost_fn)
    downward_ranks = calculate_downward_rank(graph, comm_cost_fn)
    critical_path = identify_critical_path(graph, upward_ranks, downward_ranks)
    critical_path_length = calculate_critical_path_length(graph, comm_cost_fn)
    node_priorities = compute_node_priorities(graph, upward_ranks, downward_ranks)

    return {
        'upward_ranks': upward_ranks,
        'downward_ranks': downward_ranks,
        'critical_path': critical_path,
        'critical_path_length': critical_path_length,
        'node_priorities': node_priorities,
        'comm_cost_fn': comm_cost_fn,
    }


def print_analysis_summary(analysis_result: Dict, graph: nx.DiGraph):
    """
    打印分析结果摘要

    Args:
        analysis_result: analyze_graph_topology的返回值
        graph: 计算图
    """
    print("\n" + "=" * 60)
    print("图拓扑分析结果")
    print("=" * 60)

    print(f"\n基本信息:")
    print(f"  节点数量: {graph.number_of_nodes()}")
    print(f"  边数量: {graph.number_of_edges()}")
    print(f"  平均度: {graph.number_of_edges() / max(graph.number_of_nodes(), 1):.2f}")

    print(f"\n关键路径:")
    print(f"  长度: {analysis_result['critical_path_length']:.2f} cycles")
    print(f"  节点数: {len(analysis_result['critical_path'])}")
    print(f"  路径: {analysis_result['critical_path']}")

    print(f"\nTop 5 优先级最高的节点:")
    priorities = analysis_result['node_priorities']
    top5 = sorted(priorities.items(), key=lambda x: x[1], reverse=True)[:5]
    for node, priority in top5:
        exec_time = graph.nodes[node]['exec_time']
        print(f"  节点 {node}: priority={priority:.2f}, exec_time={exec_time}")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    """测试阶段1功能"""
    import json
    import sys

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

    # 执行分析
    print("\n开始图拓扑分析...")
    result = analyze_graph_topology(graph)

    # 打印结果
    print_analysis_summary(result, graph)

    print("\n✓ 阶段1测试完成")

"""
阶段2：凸性约束的子图聚类（Convex Clustering）

核心创新：通过严格凸性约束保证多核调度天然无环、杜绝死锁
"""

import networkx as nx
from typing import Dict, List, Set, Tuple, Callable, Optional
import sys
sys.path.append('..')
from benchmarks.npu_hardware_config import ATLAS_A2_SPEC


class ConvexClusterer:
    """凸性约束的子图聚类器"""

    def __init__(
        self,
        graph: nx.DiGraph,
        upward_ranks: Dict[int, float],
        max_clusters: int,
        load_threshold: float = 1.5,
        lambda_param: float = 0.5
    ):
        """
        初始化聚类器

        Args:
            graph: 有向无环图
            upward_ranks: 节点的upward rank
            max_clusters: 最大聚类数量（通常 ≈ 核心数）
            load_threshold: 负载均衡阈值（允许超过平均负载的倍数）
            lambda_param: 边评分权重参数（0-1之间）
                         λ=0.7: 优先考虑通信量（通信密集型）
                         λ=0.3: 优先考虑关键路径（计算密集型）
        """
        self.graph = graph
        self.upward_ranks = upward_ranks
        self.max_clusters = max_clusters
        self.load_threshold = load_threshold
        self.lambda_param = lambda_param

        # 初始化：每个节点自成一个簇
        self.clusters = {i: {i} for i in graph.nodes()}
        self.node_to_cluster = {i: i for i in graph.nodes()}

    def compute_edge_priority(self, src: int, dst: int) -> float:
        """
        计算边的优先级评分

        Score(e_ij) = λ * data_size + (1-λ) * (rank_u(i) + rank_u(j))

        Args:
            src: 源节点
            dst: 目标节点

        Returns:
            边的优先级评分（越大越优先合并）
        """
        data_size = self.graph.edges[src, dst]['tensor_size']
        rank_sum = self.upward_ranks[src] + self.upward_ranks[dst]

        score = self.lambda_param * data_size + (1 - self.lambda_param) * rank_sum
        return score

    def find_cluster(self, node: int) -> int:
        """查找节点所属的簇ID（带路径压缩）"""
        if self.node_to_cluster[node] != node:
            # 路径压缩
            self.node_to_cluster[node] = self.find_cluster(self.node_to_cluster[node])
        return self.node_to_cluster[node]

    def get_cluster_nodes(self, cluster_id: int) -> Set[int]:
        """获取簇包含的所有节点"""
        return self.clusters.get(cluster_id, set())

    def compute_cluster_load(self, cluster_id: int) -> float:
        """计算簇的总计算负载"""
        cluster_nodes = self.get_cluster_nodes(cluster_id)
        return sum(self.graph.nodes[n]['exec_time'] for n in cluster_nodes)

    def check_convexity(self, cluster_u: int, cluster_v: int) -> bool:
        """
        检查合并两个簇是否违反凸性约束

        凸性约束：合并后商图（Quotient Graph）必须无环

        实现方法：
        1. 构造当前的商图
        2. 尝试合并cluster_u和cluster_v
        3. 检测合并后是否有环

        Args:
            cluster_u: 簇ID
            cluster_v: 簇ID

        Returns:
            True如果满足凸性约束，False如果违反
        """
        # 构造商图
        quotient_graph = self._build_quotient_graph()

        # 尝试合并：将cluster_v的所有边重定向到cluster_u
        merged_graph = quotient_graph.copy()

        # 如果两个簇之间有边，删除它
        if merged_graph.has_edge(cluster_u, cluster_v):
            merged_graph.remove_edge(cluster_u, cluster_v)
        if merged_graph.has_edge(cluster_v, cluster_u):
            merged_graph.remove_edge(cluster_v, cluster_u)

        # 将cluster_v的所有入边和出边重定向到cluster_u
        for pred in list(merged_graph.predecessors(cluster_v)):
            if pred != cluster_u and pred != cluster_v:
                merged_graph.add_edge(pred, cluster_u)
        for succ in list(merged_graph.successors(cluster_v)):
            if succ != cluster_u and succ != cluster_v:
                merged_graph.add_edge(cluster_u, succ)

        # 删除cluster_v节点
        merged_graph.remove_node(cluster_v)

        # 检测是否有环
        try:
            list(nx.topological_sort(merged_graph))
            return True  # 无环，满足凸性
        except (nx.NetworkXError, nx.NetworkXUnfeasible):
            return False  # 有环，违反凸性

    def _build_quotient_graph(self) -> nx.DiGraph:
        """构造商图（每个簇作为一个节点）"""
        quotient = nx.DiGraph()

        # 获取所有活跃的簇ID
        active_clusters = set(self.find_cluster(n) for n in self.graph.nodes())

        # 添加簇节点
        for cluster_id in active_clusters:
            quotient.add_node(cluster_id)

        # 添加簇间边
        for src, dst in self.graph.edges():
            cluster_src = self.find_cluster(src)
            cluster_dst = self.find_cluster(dst)

            if cluster_src != cluster_dst:
                quotient.add_edge(cluster_src, cluster_dst)

        return quotient

    def merge_clusters(self, cluster_u: int, cluster_v: int):
        """
        合并两个簇

        Args:
            cluster_u: 簇ID
            cluster_v: 簇ID
        """
        # 将cluster_v的所有节点归并到cluster_u
        nodes_v = self.clusters[cluster_v]

        for node in nodes_v:
            self.node_to_cluster[node] = cluster_u

        self.clusters[cluster_u] = self.clusters[cluster_u].union(nodes_v)
        del self.clusters[cluster_v]

    def cluster(self) -> Dict[int, Set[int]]:
        """
        执行凸性约束的边收缩聚类

        Returns:
            簇ID到节点集合的映射
        """
        # 计算平均负载
        total_load = sum(self.graph.nodes[n]['exec_time'] for n in self.graph.nodes())
        avg_load = total_load / self.max_clusters

        # 按边优先级排序
        edges = list(self.graph.edges())
        edge_scores = [(self.compute_edge_priority(u, v), u, v) for u, v in edges]
        edge_scores.sort(reverse=True)  # 从高到低

        merge_count = 0
        reject_convexity = 0
        reject_load = 0

        print(f"\n开始凸性约束聚类...")
        print(f"  初始节点数: {self.graph.number_of_nodes()}")
        print(f"  目标簇数: {self.max_clusters}")
        print(f"  平均负载阈值: {avg_load * self.load_threshold:.2f}")

        for score, u, v in edge_scores:
            # 检查是否还需要继续合并
            active_clusters = len(set(self.find_cluster(n) for n in self.graph.nodes()))
            if active_clusters <= self.max_clusters:
                break

            cluster_u = self.find_cluster(u)
            cluster_v = self.find_cluster(v)

            # 已经在同一个簇中
            if cluster_u == cluster_v:
                continue

            # 检查1：凸性约束
            if not self.check_convexity(cluster_u, cluster_v):
                reject_convexity += 1
                continue

            # 检查2：负载均衡约束
            merged_load = self.compute_cluster_load(cluster_u) + self.compute_cluster_load(cluster_v)
            if merged_load > avg_load * self.load_threshold:
                reject_load += 1
                continue

            # 执行合并
            self.merge_clusters(cluster_u, cluster_v)
            merge_count += 1

        final_clusters = len(set(self.find_cluster(n) for n in self.graph.nodes()))

        print(f"\n聚类完成:")
        print(f"  最终簇数: {final_clusters}")
        print(f"  合并次数: {merge_count}")
        print(f"  拒绝次数: {reject_convexity + reject_load}")
        print(f"    - 凸性约束拒绝: {reject_convexity}")
        print(f"    - 负载约束拒绝: {reject_load}")

        # 返回活跃的簇
        result = {}
        for cluster_id in set(self.find_cluster(n) for n in self.graph.nodes()):
            result[cluster_id] = self.get_cluster_nodes(cluster_id)

        return result


def convex_clustering(
    graph: nx.DiGraph,
    upward_ranks: Dict[int, float],
    num_cores: int,
    load_threshold: float = 1.5,
    lambda_param: float = 0.5
) -> Tuple[Dict[int, Set[int]], Dict[int, int]]:
    """
    执行凸性约束聚类（阶段2主接口）

    Args:
        graph: 有向无环图
        upward_ranks: 节点的upward rank
        num_cores: 核心数量
        load_threshold: 负载均衡阈值
        lambda_param: 边评分权重参数

    Returns:
        (簇字典, 节点到簇的映射)
    """
    # 目标簇数：略多于核心数（为后续映射留出灵活性）
    max_clusters = int(num_cores * 1.5)

    # FastConvexClusterer 与 ConvexClusterer 的合并决策逐边等价
    # （增量商图 + 长度≥2路径凸性判据），仅在真实用例上快 20-190 倍；
    # ConvexClusterer 保留为参考实现。等价性验证见 code/ccis_official.py 同目录测试。
    from convex_clustering_fast import FastConvexClusterer

    clusterer = FastConvexClusterer(
        graph,
        upward_ranks,
        max_clusters,
        load_threshold,
        lambda_param
    )

    clusters = clusterer.cluster()

    # 构造节点到簇的映射
    node_to_cluster = {}
    for cluster_id, nodes in clusters.items():
        for node in nodes:
            node_to_cluster[node] = cluster_id

    return clusters, node_to_cluster


def verify_clustering_validity(
    graph: nx.DiGraph,
    clusters: Dict[int, Set[int]]
) -> Tuple[bool, str]:
    """
    验证聚类结果的有效性

    检查项：
    1. 所有节点都被分配到某个簇
    2. 没有节点被分配到多个簇
    3. 簇间依赖无环（凸性保证）

    Args:
        graph: 原始图
        clusters: 聚类结果

    Returns:
        (是否有效, 错误信息)
    """
    # 检查1：所有节点都被分配
    all_clustered_nodes = set()
    for nodes in clusters.values():
        all_clustered_nodes.update(nodes)

    if all_clustered_nodes != set(graph.nodes()):
        return False, "部分节点未被分配到簇"

    # 检查2：没有节点被分配到多个簇
    total_count = sum(len(nodes) for nodes in clusters.values())
    if total_count != graph.number_of_nodes():
        return False, "存在节点被分配到多个簇"

    # 检查3：构造商图并检测是否有环
    quotient = nx.DiGraph()
    quotient.add_nodes_from(clusters.keys())

    node_to_cluster = {}
    for cluster_id, nodes in clusters.items():
        for node in nodes:
            node_to_cluster[node] = cluster_id

    for src, dst in graph.edges():
        cluster_src = node_to_cluster[src]
        cluster_dst = node_to_cluster[dst]
        if cluster_src != cluster_dst:
            quotient.add_edge(cluster_src, cluster_dst)

    # 检测环
    try:
        list(nx.topological_sort(quotient))
    except nx.NetworkXError:
        return False, "簇间存在循环依赖（违反凸性约束）"

    return True, "聚类有效"


if __name__ == '__main__':
    """测试阶段2功能"""
    import json
    from graph_analysis import analyze_graph_topology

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

    # 先执行阶段1分析
    print("\n执行阶段1分析...")
    analysis = analyze_graph_topology(graph)

    # 执行阶段2聚类
    print("\n执行阶段2聚类...")
    num_cores = 4
    clusters, node_to_cluster = convex_clustering(
        graph,
        analysis['upward_ranks'],
        num_cores,
        load_threshold=1.5,
        lambda_param=0.5
    )

    # 验证聚类有效性
    print("\n验证聚类有效性...")
    valid, message = verify_clustering_validity(graph, clusters)
    print(f"  结果: {'✓ 有效' if valid else '✗ 无效'}")
    print(f"  信息: {message}")

    # 打印聚类结果
    print(f"\n聚类详情:")
    for cluster_id, nodes in sorted(clusters.items()):
        load = sum(graph.nodes[n]['exec_time'] for n in nodes)
        print(f"  簇 {cluster_id}: {len(nodes)} 节点, 负载 {load:.2f}")
        print(f"    节点: {sorted(nodes)}")

    print("\n✓ 阶段2测试完成")

"""
DAG生成器 - 用于生成测试用例

支持生成不同规模和特性的有向无环图（DAG）用于调度算法测试
"""

import networkx as nx
import numpy as np
import json
from typing import Dict, Tuple, Optional
import random


class DAGGenerator:
    """DAG生成器类"""

    def __init__(self, seed: Optional[int] = None):
        """
        初始化DAG生成器

        Args:
            seed: 随机种子，用于复现测试用例
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

    def generate_random_dag(
        self,
        num_nodes: int,
        edge_probability: float = 0.3,
        exec_time_range: Tuple[int, int] = (10, 100),
        tensor_size_range: Tuple[int, int] = (1024, 10240)
    ) -> nx.DiGraph:
        """
        生成随机DAG

        Args:
            num_nodes: 节点数量
            edge_probability: 边的生成概率
            exec_time_range: 执行时间范围 (min, max)
            tensor_size_range: 张量大小范围 (min, max)

        Returns:
            nx.DiGraph: 生成的DAG
        """
        graph = nx.DiGraph()

        # 添加节点
        for i in range(num_nodes):
            exec_time = np.random.randint(exec_time_range[0], exec_time_range[1])
            output_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
            graph.add_node(
                i,
                exec_time=exec_time,
                output_size=output_size,
                name=f"op_{i}"
            )

        # 添加边（确保DAG特性：只能从小编号指向大编号）
        for i in range(num_nodes):
            for j in range(i + 1, num_nodes):
                if random.random() < edge_probability:
                    tensor_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
                    graph.add_edge(
                        i, j,
                        tensor_size=tensor_size,
                        tensor_name=f"tensor_{i}_to_{j}"
                    )

        # 确保至少是弱连通的
        if not nx.is_weakly_connected(graph):
            # 连接孤立节点
            components = list(nx.weakly_connected_components(graph))
            for i in range(len(components) - 1):
                src = max(components[i])
                dst = min(components[i + 1])
                tensor_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
                graph.add_edge(
                    src, dst,
                    tensor_size=tensor_size,
                    tensor_name=f"tensor_{src}_to_{dst}"
                )

        return graph

    def generate_chain_dag(
        self,
        num_nodes: int,
        exec_time_range: Tuple[int, int] = (10, 100),
        tensor_size_range: Tuple[int, int] = (1024, 10240)
    ) -> nx.DiGraph:
        """
        生成链式DAG（线性依赖）

        适用于测试关键路径优化
        """
        graph = nx.DiGraph()

        for i in range(num_nodes):
            exec_time = np.random.randint(exec_time_range[0], exec_time_range[1])
            output_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
            graph.add_node(
                i,
                exec_time=exec_time,
                output_size=output_size,
                name=f"op_{i}"
            )

            if i > 0:
                tensor_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
                graph.add_edge(
                    i - 1, i,
                    tensor_size=tensor_size,
                    tensor_name=f"tensor_{i-1}_to_{i}"
                )

        return graph

    def generate_fork_join_dag(
        self,
        num_branches: int,
        branch_length: int,
        exec_time_range: Tuple[int, int] = (10, 100),
        tensor_size_range: Tuple[int, int] = (1024, 10240)
    ) -> nx.DiGraph:
        """
        生成fork-join结构的DAG

        适用于测试并行性优化

        Args:
            num_branches: 分支数量
            branch_length: 每个分支的长度
        """
        graph = nx.DiGraph()
        node_id = 0

        # 创建根节点（fork点）
        graph.add_node(
            node_id,
            exec_time=np.random.randint(exec_time_range[0], exec_time_range[1]),
            output_size=np.random.randint(tensor_size_range[0], tensor_size_range[1]),
            name=f"op_{node_id}"
        )
        root = node_id
        node_id += 1

        # 创建分支
        branch_ends = []
        for branch in range(num_branches):
            prev_node = root
            for step in range(branch_length):
                graph.add_node(
                    node_id,
                    exec_time=np.random.randint(exec_time_range[0], exec_time_range[1]),
                    output_size=np.random.randint(tensor_size_range[0], tensor_size_range[1]),
                    name=f"op_{node_id}"
                )

                tensor_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
                graph.add_edge(
                    prev_node, node_id,
                    tensor_size=tensor_size,
                    tensor_name=f"tensor_{prev_node}_to_{node_id}"
                )

                prev_node = node_id
                node_id += 1

            branch_ends.append(prev_node)

        # 创建汇聚节点（join点）
        graph.add_node(
            node_id,
            exec_time=np.random.randint(exec_time_range[0], exec_time_range[1]),
            output_size=np.random.randint(tensor_size_range[0], tensor_size_range[1]),
            name=f"op_{node_id}"
        )
        join_node = node_id

        for branch_end in branch_ends:
            tensor_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
            graph.add_edge(
                branch_end, join_node,
                tensor_size=tensor_size,
                tensor_name=f"tensor_{branch_end}_to_{join_node}"
            )

        return graph

    def generate_layered_dag(
        self,
        num_layers: int,
        nodes_per_layer: int,
        inter_layer_connectivity: float = 0.5,
        exec_time_range: Tuple[int, int] = (10, 100),
        tensor_size_range: Tuple[int, int] = (1024, 10240)
    ) -> nx.DiGraph:
        """
        生成分层DAG（类似神经网络结构）

        适用于测试真实场景

        Args:
            num_layers: 层数
            nodes_per_layer: 每层节点数
            inter_layer_connectivity: 层间连接密度
        """
        graph = nx.DiGraph()
        layers = []
        node_id = 0

        # 创建各层节点
        for layer in range(num_layers):
            layer_nodes = []
            for i in range(nodes_per_layer):
                graph.add_node(
                    node_id,
                    exec_time=np.random.randint(exec_time_range[0], exec_time_range[1]),
                    output_size=np.random.randint(tensor_size_range[0], tensor_size_range[1]),
                    name=f"op_L{layer}_N{i}",
                    layer=layer
                )
                layer_nodes.append(node_id)
                node_id += 1
            layers.append(layer_nodes)

        # 添加层间边
        for layer_idx in range(num_layers - 1):
            src_layer = layers[layer_idx]
            dst_layer = layers[layer_idx + 1]

            for src in src_layer:
                for dst in dst_layer:
                    if random.random() < inter_layer_connectivity:
                        tensor_size = np.random.randint(tensor_size_range[0], tensor_size_range[1])
                        graph.add_edge(
                            src, dst,
                            tensor_size=tensor_size,
                            tensor_name=f"tensor_{src}_to_{dst}"
                        )

        return graph

    def save_dag_to_json(self, graph: nx.DiGraph, filepath: str):
        """
        将DAG保存为JSON格式

        Args:
            graph: 要保存的DAG
            filepath: 输出文件路径
        """
        data = {
            'nodes': [],
            'edges': []
        }

        # 保存节点
        for node in graph.nodes():
            node_data = {
                'id': int(node),
                **graph.nodes[node]
            }
            data['nodes'].append(node_data)

        # 保存边
        for src, dst in graph.edges():
            edge_data = {
                'source': int(src),
                'target': int(dst),
                **graph.edges[src, dst]
            }
            data['edges'].append(edge_data)

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def load_dag_from_json(self, filepath: str) -> nx.DiGraph:
        """
        从JSON文件加载DAG

        Args:
            filepath: 输入文件路径

        Returns:
            加载的DAG
        """
        with open(filepath, 'r') as f:
            data = json.load(f)

        graph = nx.DiGraph()

        # 加载节点
        for node_data in data['nodes']:
            node_id = node_data.pop('id')
            graph.add_node(node_id, **node_data)

        # 加载边
        for edge_data in data['edges']:
            src = edge_data.pop('source')
            dst = edge_data.pop('target')
            graph.add_edge(src, dst, **edge_data)

        return graph


def generate_standard_test_cases():
    """生成标准测试用例集"""
    generator = DAGGenerator(seed=42)

    test_cases = [
        # 小规模测试
        {
            'name': 'small_random',
            'generator': lambda: generator.generate_random_dag(10, 0.3),
            'description': '小规模随机DAG（10节点）'
        },
        {
            'name': 'small_chain',
            'generator': lambda: generator.generate_chain_dag(10),
            'description': '小规模链式DAG（10节点）'
        },
        {
            'name': 'small_fork_join',
            'generator': lambda: generator.generate_fork_join_dag(4, 3),
            'description': '小规模fork-join（4分支×3步）'
        },

        # 中规模测试
        {
            'name': 'medium_random',
            'generator': lambda: generator.generate_random_dag(50, 0.2),
            'description': '中规模随机DAG（50节点）'
        },
        {
            'name': 'medium_layered',
            'generator': lambda: generator.generate_layered_dag(5, 10, 0.3),
            'description': '中规模分层DAG（5层×10节点）'
        },

        # 大规模测试
        {
            'name': 'large_random',
            'generator': lambda: generator.generate_random_dag(100, 0.15),
            'description': '大规模随机DAG（100节点）'
        },
        {
            'name': 'large_layered',
            'generator': lambda: generator.generate_layered_dag(10, 20, 0.2),
            'description': '大规模分层DAG（10层×20节点）'
        },

        # 极端情况测试
        {
            'name': 'long_chain',
            'generator': lambda: generator.generate_chain_dag(50),
            'description': '长链式DAG（50节点，测试关键路径）'
        },
        {
            'name': 'wide_fork_join',
            'generator': lambda: generator.generate_fork_join_dag(20, 2),
            'description': '宽fork-join（20分支，测试并行度）'
        },
        {
            'name': 'dense_graph',
            'generator': lambda: generator.generate_random_dag(30, 0.5),
            'description': '密集DAG（30节点，边密度50%）'
        },
    ]

    return test_cases


if __name__ == '__main__':
    """生成所有测试用例"""
    import os

    # 创建输出目录
    output_dir = 'test_cases'
    os.makedirs(output_dir, exist_ok=True)

    # 生成测试用例
    generator = DAGGenerator(seed=42)
    test_cases = generate_standard_test_cases()

    print("正在生成测试用例...")
    for case in test_cases:
        print(f"  生成 {case['name']}: {case['description']}")
        graph = case['generator']()
        filepath = os.path.join(output_dir, f"{case['name']}.json")
        generator.save_dag_to_json(graph, filepath)

        # 打印统计信息
        print(f"    节点数: {graph.number_of_nodes()}")
        print(f"    边数: {graph.number_of_edges()}")
        print(f"    平均度: {graph.number_of_edges() / graph.number_of_nodes():.2f}")

    print(f"\n✓ 已生成 {len(test_cases)} 个测试用例到 {output_dir}/ 目录")

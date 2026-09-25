"""
CCIS主调度器

整合四个阶段，提供端到端的调度接口
"""

import networkx as nx
from typing import Dict, List, Set, Tuple, Optional
import time
import sys
sys.path.append('..')
from benchmarks.npu_hardware_config import ATLAS_A2_SPEC

from graph_analysis import analyze_graph_topology
from convex_clustering import convex_clustering, verify_clustering_validity
from insertion_mapping import insertion_based_mapping, compute_schedule_statistics
from scheduling_finalization import finalize_scheduling


class CCISScheduler:
    """CCIS联合优化调度器"""

    def __init__(
        self,
        num_cores: int = 4,
        hw_spec: Dict = None,
        lambda_param: float = 0.5,
        load_threshold: float = 1.5,
        verbose: bool = True
    ):
        """
        初始化CCIS调度器

        Args:
            num_cores: 核心数量
            hw_spec: 硬件规格
            lambda_param: 聚类边评分权重（0-1）
            load_threshold: 负载均衡阈值
            verbose: 是否打印详细信息
        """
        self.num_cores = num_cores
        self.hw_spec = hw_spec if hw_spec is not None else ATLAS_A2_SPEC
        self.lambda_param = lambda_param
        self.load_threshold = load_threshold
        self.verbose = verbose

        # 调度结果
        self.timeline = None
        self.analysis = None
        self.clusters = None
        self.schedule_result = None

    def schedule(self, graph: nx.DiGraph) -> Dict:
        """
        执行端到端调度

        Args:
            graph: 计算图（DAG）

        Returns:
            完整的执行时间线
        """
        start_time = time.time()

        if self.verbose:
            print("\n" + "="*70)
            print(" "*20 + "CCIS调度器")
            print("  Convex Clustering and Insertion Scheduling")
            print("="*70)
            print(f"\n配置:")
            print(f"  核心数量: {self.num_cores}")
            print(f"  λ参数: {self.lambda_param}")
            print(f"  负载阈值: {self.load_threshold}x")
            print(f"\n图信息:")
            print(f"  节点数: {graph.number_of_nodes()}")
            print(f"  边数: {graph.number_of_edges()}")

        # ============================================================
        # 阶段1：图拓扑剖析与关键路径标注
        # ============================================================
        if self.verbose:
            print("\n" + "-"*70)
            print("阶段1: 图拓扑剖析与关键路径标注")
            print("-"*70)

        phase1_start = time.time()
        self.analysis = analyze_graph_topology(graph, self.hw_spec)
        phase1_time = time.time() - phase1_start

        if self.verbose:
            print(f"\n✓ 完成 (耗时 {phase1_time:.3f}s)")
            print(f"  关键路径长度: {self.analysis['critical_path_length']:.2f} cycles")
            print(f"  关键路径节点数: {len(self.analysis['critical_path'])}")

        # ============================================================
        # 阶段2：凸性约束的子图聚类
        # ============================================================
        if self.verbose:
            print("\n" + "-"*70)
            print("阶段2: 凸性约束的子图聚类")
            print("-"*70)

        phase2_start = time.time()
        self.clusters, node_to_cluster = convex_clustering(
            graph,
            self.analysis['upward_ranks'],
            self.num_cores,
            self.load_threshold,
            self.lambda_param
        )
        phase2_time = time.time() - phase2_start

        # 验证凸性
        valid, message = verify_clustering_validity(graph, self.clusters)
        if not valid:
            raise ValueError(f"聚类验证失败: {message}")

        if self.verbose:
            print(f"\n✓ 完成 (耗时 {phase2_time:.3f}s)")
            print(f"  最终簇数: {len(self.clusters)}")
            print(f"  凸性验证: {message}")

        # ============================================================
        # 阶段3：插入式EFT映射
        # ============================================================
        if self.verbose:
            print("\n" + "-"*70)
            print("阶段3: 插入式最早完成时间映射")
            print("-"*70)

        phase3_start = time.time()
        self.schedule_result, makespan = insertion_based_mapping(
            self.clusters,
            graph,
            self.num_cores,
            self.analysis['upward_ranks'],
            self.hw_spec
        )
        phase3_time = time.time() - phase3_start

        # 计算统计信息
        stats = compute_schedule_statistics(self.schedule_result, graph, self.num_cores)

        if self.verbose:
            print(f"\n✓ 完成 (耗时 {phase3_time:.3f}s)")
            print(f"  Makespan: {stats['makespan']:.2f} cycles")
            print(f"  负载均衡CV: {stats['load_balance_cv']:.3f}")
            print(f"  跨核通信量: {stats['cross_core_volume']/1024:.2f} KB")

        # ============================================================
        # 阶段4：时序固化与DMA通信重叠
        # ============================================================
        if self.verbose:
            print("\n" + "-"*70)
            print("阶段4: 时序固化与DMA通信重叠")
            print("-"*70)

        phase4_start = time.time()
        self.timeline = finalize_scheduling(self.schedule_result, graph, self.hw_spec)
        phase4_time = time.time() - phase4_start

        if self.verbose:
            print(f"\n✓ 完成 (耗时 {phase4_time:.3f}s)")

        # ============================================================
        # 汇总结果
        # ============================================================
        total_time = time.time() - start_time

        if self.verbose:
            print("\n" + "="*70)
            print("调度完成")
            print("="*70)
            print(f"\n总耗时: {total_time:.3f}s")
            print(f"  阶段1: {phase1_time:.3f}s")
            print(f"  阶段2: {phase2_time:.3f}s")
            print(f"  阶段3: {phase3_time:.3f}s")
            print(f"  阶段4: {phase4_time:.3f}s")
            print(f"\n最终Makespan: {self.timeline['makespan']:.2f} cycles")
            print(f"关键路径长度: {self.analysis['critical_path_length']:.2f} cycles")
            print(f"加速比: {self.analysis['critical_path_length']/self.timeline['makespan']:.2f}x")

        # 添加额外信息到timeline
        self.timeline['execution_time'] = total_time
        self.timeline['statistics'] = stats
        self.timeline['critical_path_length'] = self.analysis['critical_path_length']

        return self.timeline

    def get_makespan(self) -> float:
        """获取makespan"""
        if self.timeline is None:
            raise ValueError("尚未执行调度")
        return self.timeline['makespan']

    def get_statistics(self) -> Dict:
        """获取详细统计信息"""
        if self.timeline is None:
            raise ValueError("尚未执行调度")
        return self.timeline['statistics']

    def export_schedule(self, output_path: str):
        """
        导出调度结果

        Args:
            output_path: 输出文件路径
        """
        if self.timeline is None:
            raise ValueError("尚未执行调度")

        import json

        # 准备可序列化的数据
        export_data = {
            'makespan': self.timeline['makespan'],
            'critical_path_length': self.timeline['critical_path_length'],
            'execution_time': self.timeline['execution_time'],
            'statistics': {
                'makespan': self.timeline['statistics']['makespan'],
                'load_balance_cv': self.timeline['statistics']['load_balance_cv'],
                'cross_core_edges': self.timeline['statistics']['cross_core_edges'],
                'cross_core_volume': self.timeline['statistics']['cross_core_volume'],
                'overall_utilization': self.timeline['statistics']['overall_utilization'],
            },
            'num_clusters': len(self.clusters),
            'num_cores': self.num_cores,
        }

        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2)

        if self.verbose:
            print(f"\n✓ 调度结果已导出到: {output_path}")


if __name__ == '__main__':
    """测试CCIS主调度器"""
    import json

    # 测试多个用例
    test_cases = [
        'small_random',
        'small_chain',
        'medium_random',
    ]

    for test_name in test_cases:
        print("\n" + "="*80)
        print(f"测试用例: {test_name}")
        print("="*80)

        # 加载测试用例
        test_file = f'../benchmarks/test_cases/{test_name}.json'

        with open(test_file, 'r') as f:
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

        # 执行调度
        scheduler = CCISScheduler(num_cores=4, verbose=True)
        timeline = scheduler.schedule(graph)

        # 导出结果
        output_path = f'../results/ccis_results/{test_name}_result.json'
        import os
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        scheduler.export_schedule(output_path)

    print("\n" + "="*80)
    print("✓ 所有测试完成")
    print("="*80)

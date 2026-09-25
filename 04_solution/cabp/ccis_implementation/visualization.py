"""
可视化工具模块

提供DAG结构、调度结果、性能指标的可视化功能
"""

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import Dict, List, Optional, Tuple
import numpy as np


class ScheduleVisualizer:
    """调度结果可视化类"""

    def __init__(self, figsize: Tuple[int, int] = (12, 8)):
        """
        初始化可视化器

        Args:
            figsize: 图形大小
        """
        self.figsize = figsize
        self.colors = plt.cm.Set3.colors  # 使用Set3配色方案

    def plot_dag(
        self,
        graph: nx.DiGraph,
        node_colors: Optional[Dict[int, int]] = None,
        title: str = "Computation Graph (DAG)",
        save_path: Optional[str] = None
    ):
        """
        绘制DAG结构图

        Args:
            graph: 计算图
            node_colors: 节点颜色映射（核心ID）
            title: 图标题
            save_path: 保存路径
        """
        plt.figure(figsize=self.figsize)

        # 使用层次化布局
        pos = self._hierarchical_layout(graph)

        # 准备节点颜色
        if node_colors is None:
            node_color_list = ['lightblue'] * graph.number_of_nodes()
        else:
            node_color_list = [
                self.colors[node_colors.get(node, 0) % len(self.colors)]
                for node in graph.nodes()
            ]

        # 准备节点标签
        labels = {}
        for node in graph.nodes():
            exec_time = graph.nodes[node].get('exec_time', 0)
            labels[node] = f"{node}\n({exec_time})"

        # 绘制节点和边
        nx.draw_networkx_nodes(
            graph, pos,
            node_color=node_color_list,
            node_size=800,
            alpha=0.9
        )
        nx.draw_networkx_labels(graph, pos, labels, font_size=8)
        nx.draw_networkx_edges(
            graph, pos,
            edge_color='gray',
            arrows=True,
            arrowsize=20,
            width=2,
            alpha=0.6
        )

        # 添加边标签（通信量）
        edge_labels = {}
        for src, dst in graph.edges():
            tensor_size = graph.edges[src, dst].get('tensor_size', 0)
            if tensor_size >= 1024:
                edge_labels[(src, dst)] = f"{tensor_size/1024:.1f}K"
            else:
                edge_labels[(src, dst)] = f"{tensor_size}"

        nx.draw_networkx_edge_labels(
            graph, pos, edge_labels,
            font_size=7,
            font_color='red'
        )

        plt.title(title, fontsize=14, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def plot_gantt_chart(
        self,
        schedule: Dict,
        graph: nx.DiGraph,
        num_cores: int,
        title: str = "Gantt Chart - Schedule Timeline",
        save_path: Optional[str] = None
    ):
        """
        绘制甘特图

        Args:
            schedule: 调度方案
            graph: 计算图
            num_cores: 核心数量
            title: 图标题
            save_path: 保存路径
        """
        fig, ax = plt.subplots(figsize=(self.figsize[0], max(6, num_cores * 0.8)))

        # 为每个核心绘制时间线
        for core_id in range(num_cores):
            core_tasks = [
                (node, info) for node, info in schedule.items()
                if info['core'] == core_id
            ]

            # 按开始时间排序
            core_tasks.sort(key=lambda x: x[1]['start_time'])

            for node, info in core_tasks:
                start = info['start_time']
                duration = info['finish_time'] - info['start_time']
                exec_time = graph.nodes[node]['exec_time']

                # 使用不同颜色区分不同节点
                color = self.colors[node % len(self.colors)]

                # 绘制任务矩形
                rect = mpatches.Rectangle(
                    (start, core_id - 0.4),
                    duration,
                    0.8,
                    facecolor=color,
                    edgecolor='black',
                    linewidth=1.5,
                    alpha=0.8
                )
                ax.add_patch(rect)

                # 添加任务标签
                ax.text(
                    start + duration / 2,
                    core_id,
                    f"N{node}\n({exec_time})",
                    ha='center',
                    va='center',
                    fontsize=8,
                    fontweight='bold'
                )

        # 设置坐标轴
        ax.set_ylim(-0.5, num_cores - 0.5)
        ax.set_yticks(range(num_cores))
        ax.set_yticklabels([f"Core {i}" for i in range(num_cores)])
        ax.set_xlabel("Time (cycles)", fontsize=12)
        ax.set_ylabel("Processing Core", fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)

        # 计算makespan并标注
        makespan = max(info['finish_time'] for info in schedule.values())
        ax.axvline(x=makespan, color='red', linestyle='--', linewidth=2, alpha=0.7)
        ax.text(
            makespan,
            num_cores - 0.8,
            f"Makespan: {makespan:.1f}",
            ha='right',
            va='top',
            fontsize=10,
            color='red',
            fontweight='bold',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
        )

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def plot_load_distribution(
        self,
        core_loads: Dict[int, float],
        title: str = "Core Load Distribution",
        save_path: Optional[str] = None
    ):
        """
        绘制核心负载分布图

        Args:
            core_loads: 核心负载字典
            title: 图标题
            save_path: 保存路径
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=self.figsize)

        cores = list(core_loads.keys())
        loads = list(core_loads.values())

        # 左图：柱状图
        colors = [self.colors[i % len(self.colors)] for i in range(len(cores))]
        bars = ax1.bar(cores, loads, color=colors, alpha=0.8, edgecolor='black')

        # 添加数值标签
        for bar, load in zip(bars, loads):
            height = bar.get_height()
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f'{load:.1f}',
                ha='center',
                va='bottom',
                fontsize=9
            )

        # 添加平均值线
        avg_load = np.mean(loads)
        ax1.axhline(y=avg_load, color='red', linestyle='--', linewidth=2, alpha=0.7)
        ax1.text(
            len(cores) - 0.5,
            avg_load,
            f'Avg: {avg_load:.1f}',
            ha='right',
            va='bottom',
            color='red',
            fontweight='bold'
        )

        ax1.set_xlabel('Core ID', fontsize=12)
        ax1.set_ylabel('Load (cycles)', fontsize=12)
        ax1.set_title('Load per Core', fontsize=12, fontweight='bold')
        ax1.set_xticks(cores)
        ax1.grid(True, axis='y', alpha=0.3)

        # 右图：箱线图
        ax2.boxplot(loads, vert=True, patch_artist=True,
                    boxprops=dict(facecolor='lightblue', alpha=0.7))
        ax2.set_ylabel('Load (cycles)', fontsize=12)
        ax2.set_title('Load Distribution Statistics', fontsize=12, fontweight='bold')
        ax2.grid(True, axis='y', alpha=0.3)

        # 添加统计信息
        stats_text = f"Mean: {np.mean(loads):.1f}\n"
        stats_text += f"Std: {np.std(loads):.1f}\n"
        stats_text += f"CV: {np.std(loads)/np.mean(loads):.3f}"
        ax2.text(
            1.3, np.max(loads) * 0.95,
            stats_text,
            fontsize=10,
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
        )

        fig.suptitle(title, fontsize=14, fontweight='bold')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def plot_communication_matrix(
        self,
        graph: nx.DiGraph,
        node_to_core: Dict[int, int],
        num_cores: int,
        title: str = "Inter-Core Communication Matrix",
        save_path: Optional[str] = None
    ):
        """
        绘制核心间通信矩阵热力图

        Args:
            graph: 计算图
            node_to_core: 节点到核心的映射
            num_cores: 核心数量
            title: 图标题
            save_path: 保存路径
        """
        # 构建通信矩阵
        comm_matrix = np.zeros((num_cores, num_cores))

        for src, dst in graph.edges():
            src_core = node_to_core[src]
            dst_core = node_to_core[dst]
            if src_core != dst_core:
                tensor_size = graph.edges[src, dst]['tensor_size']
                comm_matrix[src_core, dst_core] += tensor_size

        # 绘制热力图
        fig, ax = plt.subplots(figsize=(10, 8))

        im = ax.imshow(comm_matrix, cmap='YlOrRd', aspect='auto')

        # 添加颜色条
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Communication Volume (Bytes)', fontsize=12)

        # 设置坐标轴
        ax.set_xticks(range(num_cores))
        ax.set_yticks(range(num_cores))
        ax.set_xticklabels([f"Core {i}" for i in range(num_cores)])
        ax.set_yticklabels([f"Core {i}" for i in range(num_cores)])
        ax.set_xlabel('Destination Core', fontsize=12)
        ax.set_ylabel('Source Core', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')

        # 添加数值标注
        for i in range(num_cores):
            for j in range(num_cores):
                if comm_matrix[i, j] > 0:
                    text = ax.text(
                        j, i, f'{comm_matrix[i, j]/1024:.1f}K',
                        ha="center", va="center",
                        color="black" if comm_matrix[i, j] < np.max(comm_matrix) / 2 else "white",
                        fontsize=8
                    )

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def _hierarchical_layout(self, graph: nx.DiGraph) -> Dict[int, Tuple[float, float]]:
        """
        计算层次化布局

        Args:
            graph: 有向无环图

        Returns:
            节点位置字典
        """
        # 计算每个节点的层级
        levels = {}
        for node in nx.topological_sort(graph):
            if graph.in_degree(node) == 0:
                levels[node] = 0
            else:
                levels[node] = max(levels[pred] for pred in graph.predecessors(node)) + 1

        # 按层级分组
        level_nodes = {}
        for node, level in levels.items():
            if level not in level_nodes:
                level_nodes[level] = []
            level_nodes[level].append(node)

        # 计算位置
        pos = {}
        max_level = max(levels.values())

        for level, nodes in level_nodes.items():
            x = level
            num_nodes = len(nodes)

            for i, node in enumerate(nodes):
                y = (i - (num_nodes - 1) / 2) * 1.5
                pos[node] = (x, y)

        return pos

    def plot_comparison(
        self,
        results: Dict[str, Dict],
        metrics: List[str] = ['makespan', 'communication', 'load_balance'],
        title: str = "Algorithm Comparison",
        save_path: Optional[str] = None
    ):
        """
        绘制多个算法的对比图

        Args:
            results: 算法结果字典，格式 {算法名: {指标名: 值}}
            metrics: 要比较的指标列表
            title: 图标题
            save_path: 保存路径
        """
        num_metrics = len(metrics)
        fig, axes = plt.subplots(1, num_metrics, figsize=(6 * num_metrics, 5))

        if num_metrics == 1:
            axes = [axes]

        algo_names = list(results.keys())
        colors = [self.colors[i % len(self.colors)] for i in range(len(algo_names))]

        for idx, metric in enumerate(metrics):
            values = [results[algo].get(metric, 0) for algo in algo_names]

            bars = axes[idx].bar(algo_names, values, color=colors, alpha=0.8, edgecolor='black')

            # 添加数值标签
            for bar, value in zip(bars, values):
                height = bar.get_height()
                axes[idx].text(
                    bar.get_x() + bar.get_width() / 2,
                    height,
                    f'{value:.2f}',
                    ha='center',
                    va='bottom',
                    fontsize=10,
                    fontweight='bold'
                )

            axes[idx].set_ylabel(metric.replace('_', ' ').title(), fontsize=12)
            axes[idx].set_title(f'{metric.replace("_", " ").title()} Comparison',
                              fontsize=12, fontweight='bold')
            axes[idx].grid(True, axis='y', alpha=0.3)

        fig.suptitle(title, fontsize=14, fontweight='bold')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()


def plot_critical_path(
    graph: nx.DiGraph,
    critical_path: List[int],
    title: str = "Critical Path Visualization",
    save_path: Optional[str] = None
):
    """
    高亮显示关键路径

    Args:
        graph: 计算图
        critical_path: 关键路径节点列表
        title: 图标题
        save_path: 保存路径
    """
    visualizer = ScheduleVisualizer()

    # 为关键路径节点设置特殊颜色
    node_colors = {}
    for node in graph.nodes():
        if node in critical_path:
            node_colors[node] = 0  # 红色
        else:
            node_colors[node] = 1  # 蓝色

    visualizer.plot_dag(graph, node_colors, title, save_path)

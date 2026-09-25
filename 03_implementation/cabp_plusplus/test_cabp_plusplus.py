"""Unit tests for CABP++ modules

Tests cover:
1. DMA overlap calculation
2. Adaptive merge scoring
3. Convexity checking
4. Integration pipeline

Run with: python -m pytest test_cabp_plusplus.py -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'cabp', 'code'))

import pytest
from cabp import Graph, balanced_partition
from dma_overlap import compute_dma_overlap_stats, heft_schedule_with_dma_overlap
from adaptive_merge import (
    estimate_peak_memory_with_lifetime,
    score_merge_candidate,
    adaptive_merge_hotspots
)
from convex_partition import check_convexity, convex_aware_partition
from cabp_plusplus import build_cabp_plusplus_plan


def create_simple_dag():
    """Create a simple test DAG for unit testing."""
    graph_dict = {
        'ops': [
            {'id': 'op1', 'op': 'COMPUTE', 'cycles': 1000, 'pipe': 'CUBE'},
            {'id': 'op2', 'op': 'COMPUTE', 'cycles': 1500, 'pipe': 'CUBE'},
            {'id': 'op3', 'op': 'COMPUTE', 'cycles': 2000, 'pipe': 'CUBE'},
            {'id': 'op4', 'op': 'COMPUTE', 'cycles': 1200, 'pipe': 'CUBE'},
        ],
        'tensors': [
            {'id': 't1', 'size': 10240, 'pos': 'L1'},
            {'id': 't2', 'size': 20480, 'pos': 'L1'},
            {'id': 't3', 'size': 15360, 'pos': 'L1'},
        ],
        'edges': [
            {'source': 'op1', 'target': 't1'},
            {'source': 't1', 'target': 'op2'},
            {'source': 'op2', 'target': 't2'},
            {'source': 't2', 'target': 'op3'},
            {'source': 'op1', 'target': 't3'},
            {'source': 't3', 'target': 'op4'},
        ]
    }
    return Graph(graph_dict)


class TestDMAOverlap:
    """Test DMA async overlap functionality."""

    def test_overlap_calculation_basic(self):
        """Test basic overlap calculation."""
        graph = create_simple_dag()
        mapping = {'op1': 0, 'op2': 0, 'op3': 1, 'op4': 1}

        from cabp import heft_schedule
        plan, stats = heft_schedule(graph, mapping, cores=2, bandwidth=60)

        schedule_info = {
            'schedules': plan['core_schedules'],
            'ends': stats.get('ends', {}),
            'placement': stats.get('placement', {})
        }

        # Should be able to compute overlap stats
        overlap_stats = compute_dma_overlap_stats(schedule_info, graph, mapping, bandwidth=60)

        assert 'total_comm_cycles' in overlap_stats
        assert 'overlapped_cycles' in overlap_stats
        assert 'overlap_ratio' in overlap_stats
        assert 0 <= overlap_stats['overlap_ratio'] <= 1

    def test_dma_vs_standard_heft(self):
        """Test that DMA-aware HEFT produces valid schedules."""
        graph = create_simple_dag()
        mapping = {'op1': 0, 'op2': 0, 'op3': 1, 'op4': 1}

        plan, stats = heft_schedule_with_dma_overlap(graph, mapping, cores=2, bandwidth=60)

        assert 'core_schedules' in plan
        assert len(plan['core_schedules']) == 2
        assert 'dma_overlap' in stats
        assert 'overlap_ratio' in stats['dma_overlap']


class TestAdaptiveMerge:
    """Test adaptive hotspot merging functionality."""

    def test_lifetime_memory_estimation(self):
        """Test lifetime-aware memory estimation."""
        graph = create_simple_dag()
        ops_list = ['op1', 'op2']

        peak_memory = estimate_peak_memory_with_lifetime(graph, ops_list)

        assert isinstance(peak_memory, dict)
        assert 'L1' in peak_memory
        assert peak_memory['L1'] > 0

    def test_merge_scoring(self):
        """Test multi-objective merge scoring."""
        graph = create_simple_dag()
        mapping = {'op1': 0, 'op2': 1, 'op3': 2, 'op4': 3}
        capacity = {'L1': 524288, 'UB': 131072}

        score = score_merge_candidate(graph, 0, 1, mapping, cores=4, capacity=capacity)

        assert isinstance(score, float)
        assert score >= 0  # Scores should be non-negative

    def test_adaptive_merge_accepts_more(self):
        """Test that adaptive merge accepts more candidates than conservative."""
        graph = create_simple_dag()
        mapping, _ = balanced_partition(graph, nparts=4, seed=0)
        capacity = {'L1': 524288, 'UB': 131072}

        # Conservative merge (using CABP defaults)
        from cabp import merge_hotspots
        _, events_conservative = merge_hotspots(graph, dict(mapping), cores=2, capacity=capacity)

        # Adaptive merge
        _, events_adaptive = adaptive_merge_hotspots(
            graph, dict(mapping), cores=2, capacity=capacity,
            capacity_slack=1.2, load_slack=1.15
        )

        conservative_accepts = sum(1 for e in events_conservative if e['accepted'])
        adaptive_accepts = sum(1 for e in events_adaptive if e['accepted'])

        # Adaptive should accept at least as many as conservative
        assert adaptive_accepts >= conservative_accepts


class TestConvexPartition:
    """Test convexity-aware partitioning functionality."""

    def test_convexity_check(self):
        """Test convexity checking for merge safety."""
        graph = create_simple_dag()
        # Linear chain: op1 -> op2 -> op3 -> op4
        mapping = {'op1': 0, 'op2': 1, 'op3': 2, 'op4': 3}

        # Merging adjacent nodes in chain should be safe
        assert check_convexity(graph, mapping, 0, 1) == True
        assert check_convexity(graph, mapping, 1, 2) == True

    def test_convex_aware_partition_no_cycles(self):
        """Test that convex-aware partition produces acyclic quotient."""
        graph = create_simple_dag()

        mapping, stats = convex_aware_partition(graph, nparts=2, seed=0)

        # Verify acyclicity
        from cabp import topo
        pred, succ = graph.quotient(mapping)
        try:
            topo(pred, succ)
            acyclic = True
        except ValueError:
            acyclic = False

        assert acyclic == True
        assert 'partition' in stats


class TestCABPPlusPlusIntegration:
    """Test full CABP++ pipeline integration."""

    def test_build_plan_basic(self):
        """Test basic CABP++ plan building."""
        graph = create_simple_dag()

        plan, stats = build_cabp_plusplus_plan(
            graph, cores=2, seed=0, parts_factor=1.0,
            use_dma_overlap=True,
            use_adaptive_merge=True,
            use_convex_partition=True
        )

        assert 'core_schedules' in plan
        assert len(plan['core_schedules']) == 2
        assert 'config' in stats
        assert 'partition' in stats
        assert 'merge_events' in stats
        assert 'scheduling' in stats

    def test_optimization_toggles(self):
        """Test that optimization toggles work correctly."""
        graph = create_simple_dag()

        # All optimizations enabled
        plan1, stats1 = build_cabp_plusplus_plan(
            graph, cores=2, seed=0,
            use_dma_overlap=True,
            use_adaptive_merge=True,
            use_convex_partition=True
        )

        # All optimizations disabled
        plan2, stats2 = build_cabp_plusplus_plan(
            graph, cores=2, seed=0,
            use_dma_overlap=False,
            use_adaptive_merge=False,
            use_convex_partition=False
        )

        # Both should produce valid plans
        assert 'core_schedules' in plan1
        assert 'core_schedules' in plan2

        # Stats should reflect toggle states
        assert stats1['config']['use_dma_overlap'] == True
        assert stats2['config']['use_dma_overlap'] == False

    def test_multi_granularity(self):
        """Test multi-granularity candidate generation."""
        from cabp_plusplus import multi_granularity_candidates

        graph = create_simple_dag()

        candidates = multi_granularity_candidates(
            graph, cores=2, seed=0,
            include_baseline=False  # Skip baseline for speed
        )

        # Should generate multiple candidates
        assert len(candidates) >= 5

        # Each candidate should have name, plan, stats
        for name, plan, stats in candidates:
            assert isinstance(name, str)
            assert 'core_schedules' in plan


class TestAblationStudies:
    """Test ablation study functions."""

    def test_dma_ablation(self):
        """Test DMA overlap ablation study."""
        from cabp_plusplus import ablation_study_dma_overlap

        graph = create_simple_dag()

        result = ablation_study_dma_overlap(graph, cores=2, seed=0)

        assert 'makespan_with_dma' in result
        assert 'makespan_no_dma' in result
        assert 'dma_speedup' in result
        assert 'dma_improvement_pct' in result

        # With DMA should be at least as good as without
        assert result['dma_speedup'] >= 1.0

    def test_merge_ablation(self):
        """Test adaptive merge ablation study."""
        from cabp_plusplus import ablation_study_adaptive_merge

        graph = create_simple_dag()

        result = ablation_study_adaptive_merge(graph, cores=2, seed=0)

        assert 'makespan_conservative' in result
        assert 'makespan_adaptive' in result
        assert 'conservative_accept_rate' in result
        assert 'adaptive_accept_rate' in result

        # Adaptive should have higher accept rate
        assert result['adaptive_accept_rate'] >= result['conservative_accept_rate']

    def test_convexity_ablation(self):
        """Test convexity ablation study."""
        from cabp_plusplus import ablation_study_convex_partition

        graph = create_simple_dag()

        result = ablation_study_convex_partition(graph, cores=2, seed=0)

        assert 'makespan_layer' in result
        assert 'makespan_convex' in result
        assert 'parts_layer' in result
        assert 'parts_convex' in result


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])

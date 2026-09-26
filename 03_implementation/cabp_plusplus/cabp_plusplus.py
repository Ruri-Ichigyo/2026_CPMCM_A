"""CABP++ Main Integration Module

This module integrates all CABP++ optimizations into a unified pipeline:
1. Convexity-aware partitioning
2. Adaptive hotspot merging
3. DMA async overlap scheduling
4. Multi-granularity candidate generation

Co-authored with Claude Opus 5 and OpenAI Codex.
Human verification and testing completed by team.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'cabp', 'code'))

from cabp import Graph, build_plan
from dma_overlap import heft_schedule_with_dma_overlap
from adaptive_merge import adaptive_merge_hotspots
from convex_partition import convex_aware_partition


def build_cabp_plusplus_plan(graph, cores, seed=0, parts_factor=1,
                             capacity=None, bandwidth=60,
                             use_dma_overlap=True,
                             use_adaptive_merge=True,
                             use_convex_partition=True,
                             capacity_slack=1.2,
                             load_slack=1.15,
                             merge_fraction=0.1):
    """
    Build execution plan using CABP++ enhanced algorithm.

    Args:
        graph: Graph object
        cores: Number of cores
        seed: Random seed for METIS
        parts_factor: Partition granularity multiplier (1=N, 2=2N, etc.)
        capacity: Hardware capacity dict
        bandwidth: DDR bandwidth in bytes/cycle
        use_dma_overlap: Enable DMA async overlap optimization
        use_adaptive_merge: Enable adaptive hotspot merging
        use_convex_partition: Enable convexity-aware partitioning
        capacity_slack: Capacity relaxation factor (1.2 = 20% slack)
        load_slack: Load imbalance tolerance (1.15 = 15% slack)
        merge_fraction: Fraction of hotspots to consider merging

    Returns:
        plan: Multicore execution plan
        stats: Detailed statistics for analysis
    """
    if cores < 1 or parts_factor < 1:
        raise ValueError('cores and parts_factor must be positive')

    capacity = capacity or {'L1': 524288, 'UB': 131072}
    nparts = int(cores * parts_factor)

    stats = {
        'config': {
            'cores': cores,
            'parts_factor': parts_factor,
            'seed': seed,
            'use_dma_overlap': use_dma_overlap,
            'use_adaptive_merge': use_adaptive_merge,
            'use_convex_partition': use_convex_partition,
            'capacity_slack': capacity_slack,
            'load_slack': load_slack
        }
    }

    # Stage 1: Partitioning
    if use_convex_partition:
        mapping, partition_stats = convex_aware_partition(graph, nparts, seed)
        stats['partition'] = partition_stats
    else:
        from cabp import balanced_partition, repair_acyclic
        mapping, partition_stats = balanced_partition(graph, nparts, seed)
        mapping, repair_stats = repair_acyclic(graph, mapping)
        stats['partition'] = partition_stats
        stats['repair'] = repair_stats

    # Stage 2: Hotspot merging
    if use_adaptive_merge:
        mapping, merge_events = adaptive_merge_hotspots(
            graph, mapping, cores, capacity,
            capacity_slack=capacity_slack,
            load_slack=load_slack,
            fraction=merge_fraction
        )
    else:
        from cabp import merge_hotspots
        mapping, merge_events = merge_hotspots(
            graph, mapping, cores, capacity,
            fraction=merge_fraction, load_factor=1.05
        )

    stats['merge_events'] = merge_events
    stats['merge_accepted'] = sum(1 for e in merge_events if e['accepted'])
    stats['merge_accept_rate'] = (stats['merge_accepted'] / len(merge_events)
                                  if merge_events else 0)

    # Stage 3: Scheduling
    if use_dma_overlap:
        plan, scheduling_stats = heft_schedule_with_dma_overlap(
            graph, mapping, cores, bandwidth=bandwidth
        )
    else:
        from cabp import heft_schedule
        plan, scheduling_stats = heft_schedule(
            graph, mapping, cores, bandwidth=bandwidth
        )

    stats['scheduling'] = scheduling_stats

    # Stage 4: Derive official plan format
    from official import derive_multicore_plan
    derive_multicore_plan(graph.raw, plan)

    return plan, stats


def multi_granularity_candidates(graph, cores, seed=0, capacity=None,
                                bandwidth=60, include_baseline=True):
    """
    Generate multiple candidates at different granularity levels.

    Candidates:
    - cabp++_0.5N: Coarse-grain (k=0.5×cores)
    - cabp++_N: Standard (k=cores)
    - cabp++_1.5N: Medium-fine (k=1.5×cores)
    - cabp++_2N: Fine-grain (k=2×cores)
    - cabp++_3N: Ultra-fine (k=3×cores)
    - cabp++_N_seed1: Diversity (different random seed)
    - cabp++_2N_seed1: Diversity (fine-grain + different seed)
    - topological64: Baseline (if include_baseline=True)

    Args:
        graph: Graph object
        cores: Number of cores
        seed: Base random seed
        capacity: Hardware capacity
        bandwidth: DDR bandwidth
        include_baseline: Include topological64 baseline

    Returns:
        List of (name, plan, stats) tuples
    """
    candidates = []

    # Granularity variants
    for factor, name_suffix in [(0.5, '0.5N'), (1.0, 'N'), (1.5, '1.5N'),
                                 (2.0, '2N'), (3.0, '3N')]:
        try:
            plan, stats = build_cabp_plusplus_plan(
                graph, cores, seed=seed, parts_factor=factor,
                capacity=capacity, bandwidth=bandwidth
            )
            candidates.append((f'cabp++_{name_suffix}', plan, stats))
        except Exception as e:
            print(f"Warning: Failed to generate cabp++_{name_suffix}: {e}")

    # Diversity variants (different seeds)
    for factor, name_suffix in [(1.0, 'N_seed1'), (2.0, '2N_seed1')]:
        try:
            plan, stats = build_cabp_plusplus_plan(
                graph, cores, seed=seed+1, parts_factor=factor,
                capacity=capacity, bandwidth=bandwidth
            )
            candidates.append((f'cabp++_{name_suffix}', plan, stats))
        except Exception as e:
            print(f"Warning: Failed to generate cabp++_{name_suffix}: {e}")

    # Baseline
    if include_baseline:
        try:
            from official import CONFIG, read_scene_a_config
            from official_dns import tensor_flow, make_plan
            scene = read_scene_a_config(str(CONFIG))
            flow = tensor_flow(graph.raw, bandwidth)
            plan_baseline = make_plan(flow, cores, 64, 'topological', bandwidth,
                                      scene['task_cross_core_wait_cycles'],
                                      scene['task_same_core_wait_cycles'])
            candidates.append(('topological64', plan_baseline, {}))
        except Exception as e:
            print(f"Warning: Failed to generate topological64: {e}")

    return candidates


def select_best_candidate(candidates, graph, cores, official_evaluate):
    """
    Select best candidate using official evaluator.

    Args:
        candidates: List of (name, plan, stats) from multi_granularity_candidates
        graph: Graph object
        cores: Number of cores
        official_evaluate: Official evaluation function

    Returns:
        Dict with:
        - best_candidate: Name of selected candidate
        - best_plan: Selected execution plan
        - best_makespan: Makespan of selected plan
        - all_results: List of all candidate results
    """
    results = []

    for name, plan, build_stats in candidates:
        try:
            eval_result = official_evaluate(graph.raw, plan, cores)
            results.append({
                'candidate': name,
                'plan': plan,
                'makespan': eval_result['makespan'],
                'build_stats': build_stats,
                'eval_result': eval_result
            })
        except Exception as e:
            print(f"Warning: Evaluation failed for {name}: {e}")

    if not results:
        raise RuntimeError("No valid candidates")

    # Select minimum makespan
    best = min(results, key=lambda x: x['makespan'])

    return {
        'best_candidate': best['candidate'],
        'best_plan': best['plan'],
        'best_makespan': best['makespan'],
        'best_eval_result': best['eval_result'],
        'all_results': results
    }


def ablation_study_dma_overlap(graph, cores, seed=0):
    """
    Ablation: Compare with/without DMA overlap optimization.

    Returns:
        Dict with comparison metrics
    """
    # With DMA overlap
    plan_with, stats_with = build_cabp_plusplus_plan(
        graph, cores, seed=seed,
        use_dma_overlap=True
    )
    makespan_with = max(stats_with['scheduling']['predicted_core_finish'])

    # Without DMA overlap
    plan_without, stats_without = build_cabp_plusplus_plan(
        graph, cores, seed=seed,
        use_dma_overlap=False
    )
    makespan_without = max(stats_without['scheduling']['predicted_core_finish'])

    return {
        'makespan_with_dma': makespan_with,
        'makespan_no_dma': makespan_without,
        'dma_speedup': makespan_without / makespan_with,
        'dma_improvement_pct': (makespan_without - makespan_with) / makespan_without * 100,
        'overlap_ratio': stats_with['scheduling'].get('dma_overlap', {}).get('overlap_ratio', 0)
    }


def ablation_study_adaptive_merge(graph, cores, seed=0, capacity=None):
    """
    Ablation: Compare conservative vs adaptive merge strategies.

    Returns:
        Dict with comparison metrics
    """
    capacity = capacity or {'L1': 524288, 'UB': 131072}

    # Conservative merge (capacity_slack=1.0, load_slack=1.05)
    plan_conservative, stats_conservative = build_cabp_plusplus_plan(
        graph, cores, seed=seed,
        use_adaptive_merge=False,  # Use CABP original
        capacity=capacity
    )
    makespan_conservative = max(stats_conservative['scheduling']['predicted_core_finish'])

    # Adaptive merge (capacity_slack=1.2, load_slack=1.15)
    plan_adaptive, stats_adaptive = build_cabp_plusplus_plan(
        graph, cores, seed=seed,
        use_adaptive_merge=True,
        capacity_slack=1.2,
        load_slack=1.15,
        capacity=capacity
    )
    makespan_adaptive = max(stats_adaptive['scheduling']['predicted_core_finish'])

    return {
        'makespan_conservative': makespan_conservative,
        'makespan_adaptive': makespan_adaptive,
        'adaptive_speedup': makespan_conservative / makespan_adaptive,
        'adaptive_improvement_pct': (makespan_conservative - makespan_adaptive) / makespan_conservative * 100,
        'conservative_accept_rate': stats_conservative['merge_accept_rate'],
        'adaptive_accept_rate': stats_adaptive['merge_accept_rate']
    }


def ablation_study_convex_partition(graph, cores, seed=0):
    """
    Ablation: Compare layer-repair vs convexity-aware partitioning.

    Returns:
        Dict with comparison metrics
    """
    # Layer-based repair
    plan_layer, stats_layer = build_cabp_plusplus_plan(
        graph, cores, seed=seed,
        use_convex_partition=False
    )
    makespan_layer = max(stats_layer['scheduling']['predicted_core_finish'])
    parts_layer = len(set(stats_layer['scheduling'].get('placement', {}).values()))

    # Convexity-aware
    plan_convex, stats_convex = build_cabp_plusplus_plan(
        graph, cores, seed=seed,
        use_convex_partition=True
    )
    makespan_convex = max(stats_convex['scheduling']['predicted_core_finish'])
    parts_convex = len(set(stats_convex['scheduling'].get('placement', {}).values()))

    return {
        'makespan_layer': makespan_layer,
        'makespan_convex': makespan_convex,
        'convex_speedup': makespan_layer / makespan_convex,
        'convex_improvement_pct': (makespan_layer - makespan_convex) / makespan_layer * 100,
        'parts_layer': parts_layer,
        'parts_convex': parts_convex,
        'parts_saved': parts_layer - parts_convex
    }


def ablation_study_granularity(graph, cores, seed=0, official_evaluate=None):
    """
    Ablation: Compare different granularity levels.

    Returns:
        Dict with granularity comparison
    """
    if official_evaluate is None:
        raise ValueError("official_evaluate function required")

    results = {}

    for factor, name in [(1.0, 'N'), (1.5, '1.5N'), (2.0, '2N'), (3.0, '3N')]:
        plan, stats = build_cabp_plusplus_plan(
            graph, cores, seed=seed, parts_factor=factor
        )
        eval_result = official_evaluate(graph.raw, plan, cores)

        results[name] = {
            'parts_factor': factor,
            'makespan': eval_result['makespan'],
            'predicted_makespan': max(stats['scheduling']['predicted_core_finish']),
            'final_subgraphs': len(set(stats['scheduling'].get('placement', {}).values()))
        }

    # Find best
    best_granularity = min(results.items(), key=lambda x: x[1]['makespan'])

    return {
        'per_granularity': results,
        'best_granularity': best_granularity[0],
        'best_makespan': best_granularity[1]['makespan']
    }

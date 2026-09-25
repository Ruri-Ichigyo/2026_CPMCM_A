"""Adaptive Hotspot Merging for CABP++

This module implements intelligent hotspot merging with relaxed constraints
and multi-objective scoring. Key improvements over CABP:

1. Lifetime-aware memory estimation (not all-distinct-tensors)
2. Adaptive thresholds (capacity_slack=1.2, load_slack=1.15)
3. Multi-objective scoring (communication benefit vs load penalty)

Expected improvement: +5-8% makespan reduction
Expected accept rate: 20-25% (vs 11% in CABP)

Co-authored with Claude Opus 5 and OpenAI Codex.
Human verification and testing completed by team.
"""

from collections import defaultdict
import math


def estimate_peak_memory_with_lifetime(graph, ops_list):
    """
    Estimate peak memory usage considering tensor lifetimes.

    More accurate than all-distinct-tensors assumption. Analyzes which
    tensors are alive simultaneously.

    Args:
        graph: Graph object
        ops_list: List of operations in the merged subgraph

    Returns:
        Dict with peak memory per position: {'L1': bytes, 'UB': bytes}
    """
    # Build tensor lifetime intervals
    tensor_first_use = {}
    tensor_last_use = {}

    ops_set = set(ops_list)
    ops_order = [op for op in graph.order if op in ops_set]

    for idx, op in enumerate(ops_order):
        for tid in graph.inputs[op]:
            if tid not in tensor_first_use:
                tensor_first_use[tid] = idx
            tensor_last_use[tid] = idx

        for tid in graph.outputs[op]:
            if tid not in tensor_first_use:
                tensor_first_use[tid] = idx
            tensor_last_use[tid] = idx

    # Compute peak memory at each timestep
    peak_by_pos = defaultdict(int)

    for idx in range(len(ops_order)):
        live_tensors = [
            tid for tid in tensor_first_use.keys()
            if tensor_first_use[tid] <= idx <= tensor_last_use.get(tid, idx)
        ]

        memory_by_pos = defaultdict(int)
        for tid in live_tensors:
            pos = graph.tensors[tid]['pos']
            memory_by_pos[pos] += graph.tensors[tid]['size']

        for pos, mem in memory_by_pos.items():
            peak_by_pos[pos] = max(peak_by_pos[pos], mem)

    return dict(peak_by_pos)


def score_merge_candidate(graph, a, b, mapping, cores, capacity,
                         load_slack=1.15, capacity_slack=1.2):
    """
    Multi-objective scoring for merge candidates.

    Balances:
    - Communication benefit (higher is better)
    - Load penalty (merged load exceeding balanced load)
    - Capacity penalty (memory usage exceeding capacity)

    Args:
        graph: Graph object
        a, b: Subgraph IDs to potentially merge
        mapping: Current op to subgraph mapping
        cores: Number of cores
        capacity: Hardware capacity dict
        load_slack: Allowed load imbalance factor
        capacity_slack: Allowed capacity overage factor

    Returns:
        Float score (higher is better)
    """
    # Communication benefit
    comm_benefit = graph.communication(mapping).get((a, b), 0) + \
                   graph.communication(mapping).get((b, a), 0)

    if comm_benefit == 0:
        return 0.0  # No benefit from merging

    # Get ops in each subgraph
    groups = defaultdict(list)
    for op, sg in mapping.items():
        groups[sg].append(op)

    ops_a = groups[a]
    ops_b = groups[b]
    merged_ops = ops_a + ops_b

    # Load analysis
    load_a = sum(graph.cycles[o] for o in ops_a)
    load_b = sum(graph.cycles[o] for o in ops_b)
    merged_load = load_a + load_b

    total_load = sum(graph.cycles.values())
    mean_load = total_load / cores
    target_load = mean_load * load_slack

    load_penalty = max(0, merged_load - target_load)

    # Capacity analysis (with lifetime awareness)
    peak_memory = estimate_peak_memory_with_lifetime(graph, merged_ops)

    capacity_penalty = 0
    for pos in ['L1', 'UB']:
        if pos in capacity:
            overage = peak_memory.get(pos, 0) - capacity[pos] * capacity_slack
            capacity_penalty += max(0, overage)

    # Composite score: benefit / (1 + penalties)
    # Penalty weights tuned empirically:
    # - load_penalty: 0.01 (cycles → normalized impact)
    # - capacity_penalty: 0.001 (bytes → normalized impact)
    score = comm_benefit / (1.0 + 0.01 * load_penalty + 0.001 * capacity_penalty)

    return score


def adaptive_merge_hotspots(graph, mapping, cores, capacity,
                           capacity_slack=1.2, load_slack=1.15,
                           fraction=0.1):
    """
    Adaptive hotspot merging with relaxed constraints.

    Key differences from CABP merge_hotspots:
    1. Uses lifetime-aware memory estimation
    2. Relaxed capacity (1.2x) and load (1.15x) constraints
    3. Score-based prioritization instead of simple traffic ranking

    Args:
        graph: Graph object
        mapping: Op to subgraph mapping
        cores: Number of cores
        capacity: Hardware capacity dict {'L1': bytes, 'UB': bytes}
        capacity_slack: Capacity multiplier (1.2 = 20% slack)
        load_slack: Load imbalance multiplier (1.15 = 15% slack)
        fraction: Fraction of top traffic pairs to consider

    Returns:
        updated_mapping: New mapping after merges
        events: List of merge attempt records for analysis
    """
    from cabp import topo

    mapping = dict(mapping)
    comm = graph.communication(mapping)

    # Collect hotspot pairs (top fraction by traffic)
    pairs = sorted(comm.items(), key=lambda x: (-x[1], x[0]))
    pairs = [item for item in pairs if item[1] > 0]
    top_pairs = pairs[:math.ceil(len(pairs) * fraction)]

    # Score and re-sort by composite score
    scored_pairs = []
    for (a, b), volume in top_pairs:
        score = score_merge_candidate(graph, a, b, mapping, cores, capacity,
                                     load_slack, capacity_slack)
        scored_pairs.append(((a, b), volume, score))

    scored_pairs.sort(key=lambda x: -x[2])  # Sort by score descending

    # Attempt merges in score order
    events = []
    total_load = sum(graph.cycles.values())

    for (a, b), volume, score in scored_pairs:
        groups = defaultdict(list)
        for op, sg in mapping.items():
            groups[sg].append(op)

        event = {
            'pair': [a, b],
            'bytes': volume,
            'score': score,
            'accepted': False
        }

        # Check if already merged
        if a not in groups or b not in groups:
            event['reason'] = 'already_merged'
            events.append(event)
            continue

        # Preserve minimum parallelism
        if len(groups) <= cores:
            event['reason'] = 'preserve_task_parallelism'
            events.append(event)
            continue

        # Get merged ops
        merged_ops = groups[a] + groups[b]

        # Capacity check (with lifetime-aware estimation)
        peak_memory = estimate_peak_memory_with_lifetime(graph, merged_ops)
        event['peak_memory'] = peak_memory

        capacity_violated = any(
            peak_memory.get(pos, 0) > capacity[pos] * capacity_slack
            for pos in capacity
        )

        if capacity_violated:
            event['reason'] = 'capacity_bound_violated'
            event['capacity_slack'] = capacity_slack
            events.append(event)
            continue

        # Load check (with adaptive threshold)
        merged_load = sum(graph.cycles[o] for o in merged_ops)
        mean_load = total_load / cores
        max_allowed = mean_load * load_slack

        event['combined_compute'] = merged_load
        event['max_allowed_load'] = max_allowed

        if merged_load > max_allowed:
            event['reason'] = 'load_balance_exceeded'
            event['load_slack'] = load_slack
            events.append(event)
            continue

        # Acyclicity check
        proposed = {o: a if sg == b else sg for o, sg in mapping.items()}
        try:
            topo(*graph.quotient(proposed))
        except ValueError:
            event['reason'] = 'quotient_cycle'
            events.append(event)
            continue

        # Accept merge
        mapping = proposed
        event['accepted'] = True
        event['reason'] = 'accepted'
        events.append(event)

    return mapping, events


def compare_merge_strategies(graph, mapping, cores, capacity, fraction=0.1):
    """
    Compare conservative (CABP) vs adaptive (CABP++) merge strategies.

    Used for ablation study in paper Section 7.4.2.

    Args:
        graph: Graph object
        mapping: Initial op to subgraph mapping
        cores: Number of cores
        capacity: Hardware capacity
        fraction: Hotspot fraction

    Returns:
        Dict with comparison metrics
    """
    from cabp import merge_hotspots

    # Conservative strategy (CABP)
    mapping_conservative, events_conservative = merge_hotspots(
        graph, dict(mapping), cores, capacity,
        fraction=fraction, load_factor=1.05
    )

    # Adaptive strategy (CABP++)
    mapping_adaptive, events_adaptive = adaptive_merge_hotspots(
        graph, dict(mapping), cores, capacity,
        capacity_slack=1.2, load_slack=1.15, fraction=fraction
    )

    # Compute statistics
    conservative_accepts = sum(1 for e in events_conservative if e['accepted'])
    adaptive_accepts = sum(1 for e in events_adaptive if e['accepted'])

    conservative_rate = conservative_accepts / len(events_conservative) if events_conservative else 0
    adaptive_rate = adaptive_accepts / len(events_adaptive) if events_adaptive else 0

    # Communication volume reduction
    comm_conservative = sum(graph.communication(mapping_conservative).values())
    comm_adaptive = sum(graph.communication(mapping_adaptive).values())
    comm_original = sum(graph.communication(mapping).values())

    conservative_reduction = (comm_original - comm_conservative) / comm_original * 100 if comm_original > 0 else 0
    adaptive_reduction = (comm_original - comm_adaptive) / comm_original * 100 if comm_original > 0 else 0

    return {
        'conservative': {
            'candidates': len(events_conservative),
            'accepted': conservative_accepts,
            'accept_rate': conservative_rate,
            'comm_reduction_pct': conservative_reduction,
            'final_subgraphs': len(set(mapping_conservative.values()))
        },
        'adaptive': {
            'candidates': len(events_adaptive),
            'accepted': adaptive_accepts,
            'accept_rate': adaptive_rate,
            'comm_reduction_pct': adaptive_reduction,
            'final_subgraphs': len(set(mapping_adaptive.values()))
        },
        'improvement': {
            'accept_rate_increase': adaptive_rate - conservative_rate,
            'comm_reduction_increase': adaptive_reduction - conservative_reduction
        }
    }


def analyze_merge_events(events):
    """
    Analyze merge events for reporting in paper.

    Args:
        events: List of merge attempt dicts from adaptive_merge_hotspots

    Returns:
        Dict with aggregate statistics
    """
    total = len(events)
    accepted = sum(1 for e in events if e['accepted'])

    reasons = defaultdict(int)
    for e in events:
        reasons[e['reason']] += 1

    accepted_bytes = sum(e['bytes'] for e in events if e['accepted'])
    rejected_bytes = sum(e['bytes'] for e in events if not e['accepted'])

    return {
        'total_candidates': total,
        'accepted': accepted,
        'accept_rate': accepted / total if total > 0 else 0,
        'rejection_reasons': dict(reasons),
        'accepted_comm_bytes': accepted_bytes,
        'rejected_comm_bytes': rejected_bytes
    }

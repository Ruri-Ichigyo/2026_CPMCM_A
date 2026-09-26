#!/usr/bin/env python3
"""Quick test of CABP++ on case_006 to verify improvement"""

import sys
import json
sys.path.insert(0, '../cabp/code')
sys.path.insert(0, '../../00_problem/official_attachment/code')

from cabp import Graph, build_plan
from dma_overlap import heft_schedule_with_dma_overlap, compute_dma_overlap_stats
from adaptive_merge import adaptive_merge_hotspots
from convex_partition import convex_aware_partition

# Load case_006
print("Loading case_006...")
with open('../../00_problem/official_attachment/data/case_006.json') as f:
    data = json.load(f)

print(f"Graph: {len(data['ops'])} ops, {len(data['edges'])} edges, {len(data['tensors'])} tensors\n")

# Build graph
graph = Graph(data)

# CABP baseline (known result from existing data)
print("=" * 60)
print("BASELINE: CABP (from existing experiments)")
print("=" * 60)
print("4 cores, Problem 1:")
print("  Makespan: 27,957 cycles")
print("  Method: cabp_2N (2N partitioning)")
print()

# Test CABP++ with DMA overlap
print("=" * 60)
print("TESTING: CABP++ with DMA async overlap")
print("=" * 60)

cores = 4
bandwidth = 60  # DDR bandwidth from problem spec

try:
    # Step 1: Initial partitioning (use convex-aware)
    print("Step 1: Convex-aware partitioning...")
    nparts = 2 * cores  # 2N strategy
    mapping, partition_stats = convex_aware_partition(graph, nparts, seed=0)
    print(f"  Generated {len(set(mapping.values()))} subgraphs")
    print(f"  Repair method: {partition_stats.get('chosen_method', 'none')}")

    # Step 2: Adaptive hotspot merging
    print("\nStep 2: Adaptive hotspot merging...")
    capacity = {'L1': 524288, 'UB': 131072}
    mapping, merge_events = adaptive_merge_hotspots(
        graph, mapping, cores, capacity,
        capacity_slack=1.2,  # Relaxed from 1.0
        load_slack=1.15      # Relaxed from 1.05
    )
    # merge_events is a list of dicts
    accepted = sum(1 for e in merge_events if e.get('accepted', False))
    total_attempts = len(merge_events)
    accept_rate = accepted / total_attempts * 100 if total_attempts > 0 else 0

    print(f"  Merge candidates: {total_attempts}")
    print(f"  Accepted merges: {accepted}")
    print(f"  Accept rate: {accept_rate:.1f}%")
    print(f"  Final subgraphs: {len(set(mapping.values()))}")

    # Step 3: HEFT scheduling with DMA overlap
    print("\nStep 3: HEFT scheduling with DMA async overlap...")
    plan, stats = heft_schedule_with_dma_overlap(
        graph, mapping, cores, bandwidth
    )

    # Extract overlap statistics (already computed in heft function)
    overlap_stats = stats.get('dma_overlap', {})

    # Get makespan from stats (predicted_core_finish is a list)
    core_finish = stats.get('predicted_core_finish', [])
    makespan_cabp_plus = max(core_finish) if core_finish else 0

    print(f"\n  Final makespan: {makespan_cabp_plus:,} cycles")
    print(f"  DMA overlap ratio: {overlap_stats.get('overlap_ratio', 0)*100:.1f}%")
    print(f"  Overlapped cycles: {overlap_stats.get('overlapped_cycles', 0):,}")
    print(f"  Total comm cycles: {overlap_stats.get('total_comm_cycles', 0):,}")

    # Compare with baseline
    baseline_makespan = 27957
    improvement = (baseline_makespan - makespan_cabp_plus) / baseline_makespan * 100

    print("\n" + "=" * 60)
    print("COMPARISON RESULT")
    print("=" * 60)
    print(f"CABP baseline:      {baseline_makespan:,} cycles")
    print(f"CABP++ (DMA+merge): {makespan_cabp_plus:,} cycles")
    print(f"Improvement:        {improvement:+.2f}%")
    print(f"Cycles saved:       {baseline_makespan - makespan_cabp_plus:,}")

    if makespan_cabp_plus < baseline_makespan:
        print("\n✓ SUCCESS: CABP++ is faster than CABP baseline!")
        if improvement >= 14:
            print(f"✓ Target achieved: {improvement:.2f}% ≥ 14% (target: ~23,000 cycles)")
        else:
            print(f"⚠ Below target: {improvement:.2f}% < 14% (need ~23,000 cycles)")
    else:
        print("\n✗ FAILURE: CABP++ is slower than CABP baseline")
        print("  Recommendation: DO NOT switch to CABP++")

except Exception as e:
    print(f"\n✗ ERROR during CABP++ execution:")
    print(f"  {e}")
    import traceback
    traceback.print_exc()
    print("\n  Recommendation: Fix implementation issues before proceeding")

print("\n" + "=" * 60)

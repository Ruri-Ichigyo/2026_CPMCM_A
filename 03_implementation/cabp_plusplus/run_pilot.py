"""Pilot run script for CABP++ validation

Tests CABP++ on first 10 cases to validate implementation before full run.

Usage:
    python run_pilot.py --cases 1-10 --cores 4 --problem 1
    python run_pilot.py --all-configs  # Test all configurations

Expected outcomes:
- case_006: 27,957 → ~23,000 cycles (key validation)
- Average improvement: 42.57% → ~48%
- DMA overlap ratio: >60%
- Merge accept rate: >20%
"""

import sys
import os
import json
import time
import argparse
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'cabp', 'code'))

from cabp import Graph
from cabp_plusplus import build_cabp_plusplus_plan, multi_granularity_candidates
from official import load_graph, evaluate_multicore_plan


def run_single_case(case_id, cores, problem, output_dir):
    """
    Run CABP++ on a single case.

    Args:
        case_id: Case number (1-100)
        cores: Number of cores (1-5)
        problem: Problem number (1, 2, or 3)
        output_dir: Directory to save results

    Returns:
        Dict with results
    """
    print(f"Running case_{case_id:03d}, {cores}-core, problem {problem}...")

    # Load graph
    graph_path = f"../../../01_data/official_cases/case_{case_id:03d}.json"
    graph_dict = load_graph(graph_path)
    graph = Graph(graph_dict)

    # Generate candidates
    candidates = multi_granularity_candidates(
        graph, cores=cores, seed=0,
        include_baseline=True
    )

    print(f"  Generated {len(candidates)} candidates")

    # Evaluate each candidate
    results = []
    for name, plan, build_stats in candidates:
        try:
            eval_result = evaluate_multicore_plan(graph_dict, plan, cores, problem)

            results.append({
                'candidate': name,
                'makespan': eval_result['makespan'],
                'build_stats': build_stats,
                'eval_result': eval_result
            })

            print(f"    {name}: {eval_result['makespan']:.0f} cycles")

        except Exception as e:
            print(f"    {name}: FAILED - {e}")

    # Select best
    if not results:
        raise RuntimeError(f"All candidates failed for case_{case_id:03d}")

    best = min(results, key=lambda x: x['makespan'])

    result_summary = {
        'case_id': case_id,
        'cores': cores,
        'problem': problem,
        'best_candidate': best['candidate'],
        'best_makespan': best['makespan'],
        'all_candidates': results,
        'dma_overlap_ratio': best['build_stats'].get('scheduling', {}).get('dma_overlap', {}).get('overlap_ratio', 0),
        'merge_accept_rate': best['build_stats'].get('merge_accept_rate', 0)
    }

    # Save result
    output_path = Path(output_dir) / f"case_{case_id:03d}_{cores}core_p{problem}.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(result_summary, f, indent=2)

    return result_summary


def run_pilot(case_range, cores_list, problems, output_dir):
    """
    Run pilot experiment on subset of cases.

    Args:
        case_range: Tuple (start, end) for case IDs
        cores_list: List of core counts to test
        problems: List of problem numbers
        output_dir: Output directory

    Returns:
        Summary statistics
    """
    results = []
    start_time = time.time()

    for case_id in range(case_range[0], case_range[1] + 1):
        for cores in cores_list:
            for problem in problems:
                try:
                    result = run_single_case(case_id, cores, problem, output_dir)
                    results.append(result)
                except Exception as e:
                    print(f"ERROR: case_{case_id:03d} {cores}-core p{problem} failed: {e}")

    elapsed = time.time() - start_time

    # Compute summary statistics
    if results:
        avg_makespan = sum(r['best_makespan'] for r in results) / len(results)
        avg_dma_overlap = sum(r['dma_overlap_ratio'] for r in results) / len(results)
        avg_merge_rate = sum(r['merge_accept_rate'] for r in results) / len(results)

        # Find case_006 result if present
        case_006_results = [r for r in results if r['case_id'] == 6]

        summary = {
            'total_runs': len(results),
            'elapsed_seconds': elapsed,
            'avg_makespan': avg_makespan,
            'avg_dma_overlap_ratio': avg_dma_overlap,
            'avg_merge_accept_rate': avg_merge_rate,
            'case_006_results': case_006_results,
            'results': results
        }

        # Save summary
        summary_path = Path(output_dir) / 'pilot_summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)

        # Print summary
        print("\n" + "="*60)
        print("PILOT RUN SUMMARY")
        print("="*60)
        print(f"Total runs: {len(results)}")
        print(f"Elapsed time: {elapsed/60:.1f} minutes")
        print(f"Average makespan: {avg_makespan:.0f} cycles")
        print(f"Average DMA overlap ratio: {avg_dma_overlap*100:.1f}%")
        print(f"Average merge accept rate: {avg_merge_rate*100:.1f}%")

        if case_006_results:
            print("\ncase_006 results (DNS failure case):")
            for r in case_006_results:
                print(f"  {r['cores']}-core, problem {r['problem']}: {r['best_makespan']:.0f} cycles")
                print(f"    Selected: {r['best_candidate']}")

        print("\nValidation targets:")
        print(f"  {'✓' if avg_dma_overlap >= 0.60 else '✗'} DMA overlap ≥60% (actual: {avg_dma_overlap*100:.1f}%)")
        print(f"  {'✓' if avg_merge_rate >= 0.20 else '✗'} Merge accept ≥20% (actual: {avg_merge_rate*100:.1f}%)")

        if case_006_results:
            case_006_4core = next((r for r in case_006_results if r['cores'] == 4 and r['problem'] == 1), None)
            if case_006_4core:
                target_met = case_006_4core['best_makespan'] <= 24000
                print(f"  {'✓' if target_met else '✗'} case_006 4-core ≤24,000 (actual: {case_006_4core['best_makespan']:.0f})")

        print("="*60)

        return summary
    else:
        print("No results collected")
        return None


def main():
    parser = argparse.ArgumentParser(description='CABP++ pilot run')
    parser.add_argument('--cases', default='1-10', help='Case range (e.g., 1-10)')
    parser.add_argument('--cores', default='4', help='Core counts (e.g., 1,2,3,4,5)')
    parser.add_argument('--problem', default='1', help='Problem numbers (e.g., 1,2,3)')
    parser.add_argument('--output', default='pilot_output', help='Output directory')
    parser.add_argument('--all-configs', action='store_true',
                       help='Run all configurations (cases 1-10, cores 1-5, problems 1-3)')

    args = parser.parse_args()

    # Parse arguments
    if args.all_configs:
        case_start, case_end = 1, 10
        cores_list = [1, 2, 3, 4, 5]
        problems = [1, 2, 3]
    else:
        case_parts = args.cases.split('-')
        case_start = int(case_parts[0])
        case_end = int(case_parts[1]) if len(case_parts) > 1 else case_start

        cores_list = [int(c) for c in args.cores.split(',')]
        problems = [int(p) for p in args.problem.split(',')]

    print("CABP++ Pilot Run")
    print(f"Cases: {case_start}-{case_end}")
    print(f"Cores: {cores_list}")
    print(f"Problems: {problems}")
    print(f"Output: {args.output}")
    print()

    # Run pilot
    run_pilot((case_start, case_end), cores_list, problems, args.output)


if __name__ == '__main__':
    main()

"""Ablation study: Multi-granularity candidates

Compares different partition granularities: k=N, k=1.5N, k=2N, k=3N
100 cases × 4 granularities = 400 evaluations

Usage:
    python run_ablation_granularity.py --output ablation_granularity.csv
"""

import sys
import os
import json
import csv
import time
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'cabp', 'code'))

from cabp import Graph
from cabp_plusplus import build_cabp_plusplus_plan
from official import load_graph, evaluate_multicore_plan


def run_granularity_ablation(output_csv, output_dir='ablation_output/granularity'):
    """
    Run multi-granularity ablation study.

    Tests 4 granularity levels:
    - k=N: Standard (parts_factor=1.0)
    - k=1.5N: Medium-fine (parts_factor=1.5)
    - k=2N: Fine-grain (parts_factor=2.0)
    - k=3N: Ultra-fine (parts_factor=3.0)
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    results = []
    total = 100
    count = 0
    start_time = time.time()

    granularities = {
        'N': 1.0,
        '1.5N': 1.5,
        '2N': 2.0,
        '3N': 3.0
    }

    print("Multi-Granularity Ablation Study")
    print(f"Total experiments: {total} cases × 4 granularities (4-core)")
    print(f"Granularities: {list(granularities.keys())}")
    print()

    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'case_id', 'timestamp',
            'makespan_N', 'makespan_1.5N', 'makespan_2N', 'makespan_3N',
            'best_granularity', 'best_makespan',
            'improvement_over_N_pct'
        ])
        writer.writeheader()

        for case_id in range(1, 101):
            count += 1
            print(f"[{count}/{total}] case_{case_id:03d}...", end='')

            try:
                graph_path = f"../../../01_data/official_cases/case_{case_id:03d}.json"
                graph_dict = load_graph(graph_path)
                graph = Graph(graph_dict)

                # Test each granularity
                granularity_results = {}
                for name, factor in granularities.items():
                    plan, stats = build_cabp_plusplus_plan(
                        graph, cores=4, seed=0,
                        parts_factor=factor,
                        use_dma_overlap=True,
                        use_adaptive_merge=True,
                        use_convex_partition=True
                    )

                    eval_result = evaluate_multicore_plan(graph_dict, plan, cores=4, problem=1)
                    granularity_results[name] = {
                        'makespan': eval_result['makespan'],
                        'factor': factor,
                        'final_parts': len(set(stats['scheduling'].get('placement', {}).values()))
                    }

                # Find best
                best_name = min(granularity_results.keys(),
                              key=lambda k: granularity_results[k]['makespan'])
                best_makespan = granularity_results[best_name]['makespan']
                baseline_makespan = granularity_results['N']['makespan']

                improvement = (baseline_makespan - best_makespan) / baseline_makespan * 100

                row = {
                    'case_id': case_id,
                    'timestamp': datetime.now().isoformat(),
                    'makespan_N': granularity_results['N']['makespan'],
                    'makespan_1.5N': granularity_results['1.5N']['makespan'],
                    'makespan_2N': granularity_results['2N']['makespan'],
                    'makespan_3N': granularity_results['3N']['makespan'],
                    'best_granularity': best_name,
                    'best_makespan': best_makespan,
                    'improvement_over_N_pct': improvement
                }

                writer.writerow(row)
                f.flush()
                results.append(row)

                print(f" best={best_name} ({best_makespan:.0f}), "
                      f"improvement={improvement:.2f}%")

                # Save detailed result
                detail_path = Path(output_dir) / f"case_{case_id:03d}.json"
                with open(detail_path, 'w') as df:
                    json.dump({
                        'case_id': case_id,
                        'granularity_results': granularity_results,
                        'best': best_name,
                        'improvement': improvement
                    }, df, indent=2)

            except Exception as e:
                print(f" FAILED: {e}")
                continue

            if count % 25 == 0:
                elapsed = time.time() - start_time
                rate = count / elapsed
                eta = (total - count) / rate
                print(f"  Progress: {count}/{total} | ETA: {eta/60:.1f} min")

    # Compute summary
    if results:
        avg_improvement = sum(r['improvement_over_N_pct'] for r in results) / len(results)

        # Selection frequency
        selection_freq = {name: 0 for name in granularities.keys()}
        for r in results:
            selection_freq[r['best_granularity']] += 1

        # Average makespan per granularity
        avg_makespan = {}
        for name in granularities.keys():
            col_name = f'makespan_{name.replace(".", ".")}'
            avg_makespan[name] = sum(r[col_name] for r in results) / len(results)

        summary = {
            'total_cases': len(results),
            'avg_improvement_over_N_pct': avg_improvement,
            'selection_frequency': selection_freq,
            'selection_percentage': {
                name: count / len(results) * 100
                for name, count in selection_freq.items()
            },
            'avg_makespan_per_granularity': avg_makespan
        }

        summary_path = Path(output_dir) / 'summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)

        print("\n" + "="*60)
        print("GRANULARITY ABLATION SUMMARY")
        print("="*60)
        print(f"Total cases: {summary['total_cases']}")
        print(f"Average improvement over k=N: {avg_improvement:.2f}%")
        print()
        print("Selection frequency:")
        for name, count in sorted(selection_freq.items(), key=lambda x: -x[1]):
            pct = count / len(results) * 100
            print(f"  {name:6s}: {count:3d} times ({pct:5.1f}%)")
        print()
        print("Average makespan per granularity:")
        for name, makespan in sorted(avg_makespan.items(), key=lambda x: x[1]):
            print(f"  {name:6s}: {makespan:8.0f} cycles")
        print("="*60)

        return summary


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Granularity ablation study')
    parser.add_argument('--output', default='ablation_granularity.csv', help='Output CSV')
    parser.add_argument('--output-dir', default='ablation_output/granularity', help='Output directory')
    args = parser.parse_args()

    run_granularity_ablation(args.output, args.output_dir)

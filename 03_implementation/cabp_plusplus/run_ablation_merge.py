"""Ablation study: Adaptive hotspot merging

Compares conservative (CABP) vs adaptive (CABP++) merge strategies.
100 cases × 5 cores = 500 paired comparisons

Usage:
    python run_ablation_merge.py --output ablation_merge.csv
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
from cabp_plusplus import ablation_study_adaptive_merge
from official import load_graph


def run_merge_ablation(output_csv, output_dir='ablation_output/merge'):
    """
    Run adaptive merge ablation study.

    Compares:
    - Conservative: capacity_slack=1.0, load_slack=1.05 (CABP original)
    - Adaptive: capacity_slack=1.2, load_slack=1.15 (CABP++)
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    results = []
    total = 100 * 5
    count = 0
    start_time = time.time()

    print("Adaptive Hotspot Merging Ablation Study")
    print(f"Total experiments: {total} (500 paired comparisons)")
    print()

    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'case_id', 'cores', 'timestamp',
            'makespan_conservative', 'makespan_adaptive',
            'adaptive_speedup', 'adaptive_improvement_pct',
            'conservative_accept_rate', 'adaptive_accept_rate',
            'accept_rate_increase'
        ])
        writer.writeheader()

        for case_id in range(1, 101):
            graph_path = f"../../../01_data/official_cases/case_{case_id:03d}.json"
            graph_dict = load_graph(graph_path)
            graph = Graph(graph_dict)

            for cores in range(1, 6):
                count += 1
                print(f"[{count}/{total}] case_{case_id:03d} {cores}-core...", end='')

                try:
                    result = ablation_study_adaptive_merge(graph, cores, seed=0)

                    row = {
                        'case_id': case_id,
                        'cores': cores,
                        'timestamp': datetime.now().isoformat(),
                        'makespan_conservative': result['makespan_conservative'],
                        'makespan_adaptive': result['makespan_adaptive'],
                        'adaptive_speedup': result['adaptive_speedup'],
                        'adaptive_improvement_pct': result['adaptive_improvement_pct'],
                        'conservative_accept_rate': result['conservative_accept_rate'],
                        'adaptive_accept_rate': result['adaptive_accept_rate'],
                        'accept_rate_increase': result['adaptive_accept_rate'] - result['conservative_accept_rate']
                    }

                    writer.writerow(row)
                    f.flush()
                    results.append(row)

                    print(f" improvement={result['adaptive_improvement_pct']:.2f}%, "
                          f"accept: {result['conservative_accept_rate']*100:.1f}%→{result['adaptive_accept_rate']*100:.1f}%")

                    # Save detailed result
                    detail_path = Path(output_dir) / f"case_{case_id:03d}_{cores}core.json"
                    with open(detail_path, 'w') as df:
                        json.dump(result, df, indent=2)

                except Exception as e:
                    print(f" FAILED: {e}")
                    continue

                if count % 50 == 0:
                    elapsed = time.time() - start_time
                    rate = count / elapsed
                    eta = (total - count) / rate
                    print(f"  Progress: {count}/{total} | ETA: {eta/60:.1f} min")

    # Compute summary
    if results:
        avg_improvement = sum(r['adaptive_improvement_pct'] for r in results) / len(results)
        avg_conservative_rate = sum(r['conservative_accept_rate'] for r in results) / len(results)
        avg_adaptive_rate = sum(r['adaptive_accept_rate'] for r in results) / len(results)

        summary = {
            'total_pairs': len(results),
            'avg_improvement_pct': avg_improvement,
            'avg_conservative_accept_rate': avg_conservative_rate,
            'avg_adaptive_accept_rate': avg_adaptive_rate,
            'accept_rate_increase': avg_adaptive_rate - avg_conservative_rate,
            'cases_with_higher_accept_rate': sum(1 for r in results if r['accept_rate_increase'] > 0)
        }

        summary_path = Path(output_dir) / 'summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)

        print("\n" + "="*60)
        print("MERGE ABLATION SUMMARY")
        print("="*60)
        print(f"Total pairs: {summary['total_pairs']}")
        print(f"Average improvement: {avg_improvement:.2f}%")
        print(f"Conservative accept rate: {avg_conservative_rate*100:.1f}%")
        print(f"Adaptive accept rate: {avg_adaptive_rate*100:.1f}%")
        print(f"Accept rate increase: +{(avg_adaptive_rate - avg_conservative_rate)*100:.1f} percentage points")
        print(f"Cases improved: {summary['cases_with_higher_accept_rate']}/{len(results)} "
              f"({summary['cases_with_higher_accept_rate']/len(results)*100:.1f}%)")
        print("="*60)

        return summary


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Adaptive merge ablation study')
    parser.add_argument('--output', default='ablation_merge.csv', help='Output CSV')
    parser.add_argument('--output-dir', default='ablation_output/merge', help='Output directory')
    args = parser.parse_args()

    run_merge_ablation(args.output, args.output_dir)

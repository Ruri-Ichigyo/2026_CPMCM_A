"""Ablation study: Convexity-aware partitioning

Compares layer-based repair (CABP) vs convexity-aware repair (CABP++).
100 cases × 1 config (4-core) = 100 comparisons

Usage:
    python run_ablation_convexity.py --output ablation_convexity.csv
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
from cabp_plusplus import ablation_study_convex_partition
from official import load_graph


def run_convexity_ablation(output_csv, output_dir='ablation_output/convexity'):
    """
    Run convexity-aware partitioning ablation study.

    Compares:
    - Layer-based repair: CABP original (split by topological levels)
    - Convexity-aware: CABP++ (merge without creating cycles)
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    results = []
    total = 100
    count = 0
    start_time = time.time()

    print("Convexity-Aware Partitioning Ablation Study")
    print(f"Total experiments: {total} cases (4-core configuration)")
    print()

    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'case_id', 'timestamp',
            'makespan_layer', 'makespan_convex',
            'convex_speedup', 'convex_improvement_pct',
            'parts_layer', 'parts_convex', 'parts_saved'
        ])
        writer.writeheader()

        for case_id in range(1, 101):
            count += 1
            print(f"[{count}/{total}] case_{case_id:03d}...", end='')

            try:
                graph_path = f"../../../01_data/official_cases/case_{case_id:03d}.json"
                graph_dict = load_graph(graph_path)
                graph = Graph(graph_dict)

                result = ablation_study_convex_partition(graph, cores=4, seed=0)

                row = {
                    'case_id': case_id,
                    'timestamp': datetime.now().isoformat(),
                    'makespan_layer': result['makespan_layer'],
                    'makespan_convex': result['makespan_convex'],
                    'convex_speedup': result['convex_speedup'],
                    'convex_improvement_pct': result['convex_improvement_pct'],
                    'parts_layer': result['parts_layer'],
                    'parts_convex': result['parts_convex'],
                    'parts_saved': result['parts_saved']
                }

                writer.writerow(row)
                f.flush()
                results.append(row)

                print(f" improvement={result['convex_improvement_pct']:.2f}%, "
                      f"parts: {result['parts_layer']}→{result['parts_convex']}")

                # Save detailed result
                detail_path = Path(output_dir) / f"case_{case_id:03d}.json"
                with open(detail_path, 'w') as df:
                    json.dump(result, df, indent=2)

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
        avg_improvement = sum(r['convex_improvement_pct'] for r in results) / len(results)
        avg_parts_layer = sum(r['parts_layer'] for r in results) / len(results)
        avg_parts_convex = sum(r['parts_convex'] for r in results) / len(results)
        avg_parts_saved = avg_parts_layer - avg_parts_convex

        cases_improved = sum(1 for r in results if r['convex_improvement_pct'] > 0)
        cases_fewer_parts = sum(1 for r in results if r['parts_saved'] > 0)

        summary = {
            'total_cases': len(results),
            'avg_improvement_pct': avg_improvement,
            'avg_parts_layer': avg_parts_layer,
            'avg_parts_convex': avg_parts_convex,
            'avg_parts_saved': avg_parts_saved,
            'cases_improved': cases_improved,
            'cases_fewer_parts': cases_fewer_parts,
            'improvement_rate': cases_improved / len(results),
            'parts_reduction_rate': cases_fewer_parts / len(results)
        }

        summary_path = Path(output_dir) / 'summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)

        print("\n" + "="*60)
        print("CONVEXITY ABLATION SUMMARY")
        print("="*60)
        print(f"Total cases: {summary['total_cases']}")
        print(f"Average improvement: {avg_improvement:.2f}%")
        print(f"Average subgraphs (layer): {avg_parts_layer:.1f}")
        print(f"Average subgraphs (convex): {avg_parts_convex:.1f}")
        print(f"Average parts saved: {avg_parts_saved:.1f}")
        print(f"\nCases with improvement: {cases_improved}/{len(results)} ({cases_improved/len(results)*100:.1f}%)")
        print(f"Cases with fewer subgraphs: {cases_fewer_parts}/{len(results)} ({cases_fewer_parts/len(results)*100:.1f}%)")
        print("="*60)

        return summary


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Convexity ablation study')
    parser.add_argument('--output', default='ablation_convexity.csv', help='Output CSV')
    parser.add_argument('--output-dir', default='ablation_output/convexity', help='Output directory')
    args = parser.parse_args()

    run_convexity_ablation(args.output, args.output_dir)

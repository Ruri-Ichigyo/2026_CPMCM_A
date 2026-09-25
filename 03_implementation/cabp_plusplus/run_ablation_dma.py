"""Ablation study: DMA async overlap

Runs paired experiments with/without DMA overlap optimization.
100 cases × 5 cores = 500 paired comparisons

Usage:
    python run_ablation_dma.py --output ablation_dma.csv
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
from cabp_plusplus import ablation_study_dma_overlap
from official import load_graph


def run_dma_ablation(output_csv, output_dir='ablation_output/dma'):
    """
    Run DMA overlap ablation study.

    Args:
        output_csv: Output CSV path
        output_dir: Directory for detailed results
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    results = []
    total = 100 * 5  # 100 cases × 5 cores
    count = 0
    start_time = time.time()

    print("DMA Async Overlap Ablation Study")
    print(f"Total experiments: {total} (500 paired comparisons)")
    print()

    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'case_id', 'cores', 'timestamp',
            'makespan_with_dma', 'makespan_no_dma',
            'dma_speedup', 'dma_improvement_pct',
            'overlap_ratio'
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
                    result = ablation_study_dma_overlap(graph, cores, seed=0)

                    row = {
                        'case_id': case_id,
                        'cores': cores,
                        'timestamp': datetime.now().isoformat(),
                        'makespan_with_dma': result['makespan_with_dma'],
                        'makespan_no_dma': result['makespan_no_dma'],
                        'dma_speedup': result['dma_speedup'],
                        'dma_improvement_pct': result['dma_improvement_pct'],
                        'overlap_ratio': result['overlap_ratio']
                    }

                    writer.writerow(row)
                    f.flush()  # Write immediately
                    results.append(row)

                    print(f" improvement={result['dma_improvement_pct']:.2f}%, "
                          f"overlap={result['overlap_ratio']*100:.1f}%")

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
        avg_speedup = sum(r['dma_speedup'] for r in results) / len(results)
        avg_improvement = sum(r['dma_improvement_pct'] for r in results) / len(results)
        avg_overlap = sum(r['overlap_ratio'] for r in results) / len(results)

        summary = {
            'total_pairs': len(results),
            'avg_dma_speedup': avg_speedup,
            'avg_improvement_pct': avg_improvement,
            'avg_overlap_ratio': avg_overlap,
            'improvements_distribution': {
                '0-5%': sum(1 for r in results if 0 <= r['dma_improvement_pct'] < 5),
                '5-10%': sum(1 for r in results if 5 <= r['dma_improvement_pct'] < 10),
                '10-15%': sum(1 for r in results if 10 <= r['dma_improvement_pct'] < 15),
                '15%+': sum(1 for r in results if r['dma_improvement_pct'] >= 15)
            }
        }

        summary_path = Path(output_dir) / 'summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)

        print("\n" + "="*60)
        print("DMA ABLATION SUMMARY")
        print("="*60)
        print(f"Total pairs: {summary['total_pairs']}")
        print(f"Average DMA speedup: {avg_speedup:.4f}x")
        print(f"Average improvement: {avg_improvement:.2f}%")
        print(f"Average overlap ratio: {avg_overlap*100:.1f}%")
        print("\nImprovement distribution:")
        for range_label, count in summary['improvements_distribution'].items():
            print(f"  {range_label}: {count} cases ({count/len(results)*100:.1f}%)")
        print("="*60)

        return summary


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='DMA ablation study')
    parser.add_argument('--output', default='ablation_dma.csv', help='Output CSV')
    parser.add_argument('--output-dir', default='ablation_output/dma', help='Output directory')
    args = parser.parse_args()

    run_dma_ablation(args.output, args.output_dir)

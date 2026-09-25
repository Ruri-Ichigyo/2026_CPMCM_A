"""Full experimental campaign for CABP++

Runs complete experiments:
- Main results: 100 cases × 5 cores × 3 problems = 1500 runs
- Ablation studies: DMA, merge, convexity, granularity
- Saves all plans with checksums for reproducibility

Usage:
    python run_full_experiments.py --output results_cabp_plusplus.csv
    python run_full_experiments.py --resume results_cabp_plusplus.csv  # Resume interrupted run
"""

import sys
import os
import json
import time
import argparse
import hashlib
import gzip
from pathlib import Path
from datetime import datetime
import csv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'cabp', 'code'))

from cabp import Graph
from cabp_plusplus import (
    build_cabp_plusplus_plan,
    multi_granularity_candidates,
    select_best_candidate
)
from official import load_graph, evaluate_multicore_plan


def compute_sha256(data_str):
    """Compute SHA256 hash of string data."""
    return hashlib.sha256(data_str.encode('utf-8')).hexdigest()


def save_plan_with_archive(plan, case_id, cores, problem, output_dir):
    """
    Save plan as JSON and gzip archive with checksum.

    Args:
        plan: Execution plan dict
        case_id: Case number
        cores: Core count
        problem: Problem number
        output_dir: Output directory

    Returns:
        Dict with file paths and checksums
    """
    plans_dir = Path(output_dir) / 'plans'
    plans_dir.mkdir(parents=True, exist_ok=True)

    base_name = f"case_{case_id:03d}_{cores}core_problem{problem}"

    # Save JSON
    json_path = plans_dir / f"{base_name}.json"
    plan_json = json.dumps(plan, indent=2)
    with open(json_path, 'w') as f:
        f.write(plan_json)

    json_hash = compute_sha256(plan_json)

    # Save gzip archive
    gz_path = plans_dir / f"{base_name}.plan.gz"
    with gzip.open(gz_path, 'wt', encoding='utf-8') as f:
        f.write(plan_json)

    return {
        'json_path': str(json_path),
        'gz_path': str(gz_path),
        'json_sha256': json_hash
    }


def run_single_experiment(case_id, cores, problem, output_dir, official_evaluate_func):
    """
    Run single experiment with full candidate evaluation.

    Args:
        case_id: Case number (1-100)
        cores: Core count (1-5)
        problem: Problem number (1, 2, 3)
        output_dir: Output directory
        official_evaluate_func: Official evaluation function

    Returns:
        Dict with complete results
    """
    # Load graph
    graph_path = f"../../../01_data/official_cases/case_{case_id:03d}.json"
    graph_dict = load_graph(graph_path)
    graph = Graph(graph_dict)

    # Generate candidates
    start_time = time.time()
    candidates = multi_granularity_candidates(
        graph, cores=cores, seed=0,
        include_baseline=True
    )
    generation_time = time.time() - start_time

    # Select best candidate
    start_eval = time.time()
    selection = select_best_candidate(
        candidates, graph, cores,
        lambda g, p, c: official_evaluate_func(g, p, c, problem)
    )
    evaluation_time = time.time() - start_eval

    # Save best plan
    plan_info = save_plan_with_archive(
        selection['best_plan'],
        case_id, cores, problem,
        output_dir
    )

    # Extract key metrics
    best_stats = next(
        (r['build_stats'] for r in selection['all_results']
         if r['candidate'] == selection['best_candidate']),
        {}
    )

    result = {
        'case_id': case_id,
        'cores': cores,
        'problem': problem,
        'timestamp': datetime.now().isoformat(),
        'best_candidate': selection['best_candidate'],
        'best_makespan': selection['best_makespan'],
        'generation_seconds': generation_time,
        'evaluation_seconds': evaluation_time,
        'total_seconds': generation_time + evaluation_time,
        'dma_overlap_ratio': best_stats.get('scheduling', {}).get('dma_overlap', {}).get('overlap_ratio', 0),
        'merge_accept_rate': best_stats.get('merge_accept_rate', 0),
        'final_subgraphs': len(set(best_stats.get('scheduling', {}).get('placement', {}).values())) if best_stats else 0,
        'plan_json_sha256': plan_info['json_sha256'],
        'all_candidates': {
            r['candidate']: r['makespan']
            for r in selection['all_results']
        }
    }

    return result


def run_main_experiments(output_csv, output_dir, resume=False):
    """
    Run main experimental campaign: 100 cases × 5 cores × 3 problems.

    Args:
        output_csv: Output CSV file path
        output_dir: Output directory for plans
        resume: If True, resume from existing CSV

    Returns:
        List of all results
    """
    # Determine which experiments to run
    completed = set()
    if resume and Path(output_csv).exists():
        with open(output_csv, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                completed.add((int(row['case_id']), int(row['cores']), int(row['problem'])))
        print(f"Resuming: {len(completed)} experiments already completed")

    # Generate experiment list
    experiments = [
        (case_id, cores, problem)
        for case_id in range(1, 101)
        for cores in range(1, 6)
        for problem in [1, 2, 3]
        if (case_id, cores, problem) not in completed
    ]

    total = len(experiments)
    print(f"Running {total} experiments ({1500 - len(completed)}/{1500})")

    # Run experiments
    results = []
    start_time = time.time()

    for idx, (case_id, cores, problem) in enumerate(experiments, 1):
        print(f"[{idx}/{total}] case_{case_id:03d} {cores}-core problem{problem}...", end='')

        try:
            result = run_single_experiment(
                case_id, cores, problem,
                output_dir,
                evaluate_multicore_plan
            )
            results.append(result)

            print(f" {result['best_makespan']:.0f} cycles ({result['best_candidate']}) "
                  f"[{result['total_seconds']:.1f}s]")

            # Append to CSV incrementally
            with open(output_csv, 'a', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'case_id', 'cores', 'problem', 'timestamp',
                    'best_candidate', 'best_makespan',
                    'generation_seconds', 'evaluation_seconds', 'total_seconds',
                    'dma_overlap_ratio', 'merge_accept_rate', 'final_subgraphs',
                    'plan_json_sha256'
                ])
                if idx == 1 and not resume:
                    writer.writeheader()

                writer.writerow({
                    k: v for k, v in result.items()
                    if k != 'all_candidates'
                })

            # Save detailed result as JSON
            detail_path = Path(output_dir) / 'details' / f"case_{case_id:03d}_{cores}core_problem{problem}.json"
            detail_path.parent.mkdir(parents=True, exist_ok=True)
            with open(detail_path, 'w') as f:
                json.dump(result, f, indent=2)

        except Exception as e:
            print(f" FAILED: {e}")
            continue

        # Progress report every 50 experiments
        if idx % 50 == 0:
            elapsed = time.time() - start_time
            rate = idx / elapsed
            remaining = (total - idx) / rate
            print(f"  Progress: {idx}/{total} ({idx/total*100:.1f}%) | "
                  f"Elapsed: {elapsed/3600:.1f}h | "
                  f"ETA: {remaining/3600:.1f}h")

    elapsed = time.time() - start_time
    print(f"\nCompleted {len(results)} experiments in {elapsed/3600:.2f} hours")

    return results


def generate_checksum_manifest(output_dir):
    """
    Generate manifest of all plan file checksums.

    Args:
        output_dir: Directory containing plans

    Returns:
        Dict with manifest data
    """
    plans_dir = Path(output_dir) / 'plans'
    manifest = {
        'generated': datetime.now().isoformat(),
        'total_files': 0,
        'checksums': {}
    }

    for json_file in sorted(plans_dir.glob('*.json')):
        with open(json_file, 'r') as f:
            content = f.read()
            sha256 = compute_sha256(content)

        manifest['checksums'][json_file.name] = {
            'sha256': sha256,
            'size_bytes': len(content)
        }
        manifest['total_files'] += 1

    manifest_path = Path(output_dir) / 'checksums_manifest.json'
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)

    print(f"Generated checksum manifest: {manifest['total_files']} files")
    return manifest


def compute_summary_statistics(results):
    """
    Compute aggregate statistics from results.

    Args:
        results: List of result dicts

    Returns:
        Dict with summary statistics
    """
    if not results:
        return {}

    # Overall statistics
    avg_makespan = sum(r['best_makespan'] for r in results) / len(results)
    avg_dma_overlap = sum(r['dma_overlap_ratio'] for r in results) / len(results)
    avg_merge_rate = sum(r['merge_accept_rate'] for r in results) / len(results)
    avg_time = sum(r['total_seconds'] for r in results) / len(results)

    # Per-problem statistics
    by_problem = {}
    for problem in [1, 2, 3]:
        problem_results = [r for r in results if r['problem'] == problem]
        if problem_results:
            by_problem[problem] = {
                'count': len(problem_results),
                'avg_makespan': sum(r['best_makespan'] for r in problem_results) / len(problem_results),
                'avg_dma_overlap': sum(r['dma_overlap_ratio'] for r in problem_results) / len(problem_results),
                'avg_merge_rate': sum(r['merge_accept_rate'] for r in problem_results) / len(problem_results)
            }

    # Candidate selection frequency
    candidate_counts = {}
    for r in results:
        cand = r['best_candidate']
        candidate_counts[cand] = candidate_counts.get(cand, 0) + 1

    summary = {
        'total_experiments': len(results),
        'avg_makespan': avg_makespan,
        'avg_dma_overlap_ratio': avg_dma_overlap,
        'avg_merge_accept_rate': avg_merge_rate,
        'avg_time_seconds': avg_time,
        'by_problem': by_problem,
        'candidate_selection_frequency': candidate_counts
    }

    return summary


def main():
    parser = argparse.ArgumentParser(description='CABP++ full experimental campaign')
    parser.add_argument('--output', default='results_cabp_plusplus.csv',
                       help='Output CSV file')
    parser.add_argument('--output-dir', default='experiment_output',
                       help='Output directory for plans and details')
    parser.add_argument('--resume', action='store_true',
                       help='Resume from existing output file')

    args = parser.parse_args()

    print("="*70)
    print("CABP++ FULL EXPERIMENTAL CAMPAIGN")
    print("="*70)
    print(f"Output CSV: {args.output}")
    print(f"Output directory: {args.output_dir}")
    print(f"Resume mode: {args.resume}")
    print("="*70)
    print()

    # Run experiments
    results = run_main_experiments(
        args.output,
        args.output_dir,
        resume=args.resume
    )

    # Generate checksum manifest
    generate_checksum_manifest(args.output_dir)

    # Compute and save summary
    summary = compute_summary_statistics(results)
    summary_path = Path(args.output_dir) / 'summary_statistics.json'
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)

    # Print summary
    print("\n" + "="*70)
    print("EXPERIMENT SUMMARY")
    print("="*70)
    print(f"Total experiments: {summary['total_experiments']}")
    print(f"Average makespan: {summary['avg_makespan']:.0f} cycles")
    print(f"Average DMA overlap: {summary['avg_dma_overlap_ratio']*100:.1f}%")
    print(f"Average merge accept rate: {summary['avg_merge_accept_rate']*100:.1f}%")
    print(f"Average time per experiment: {summary['avg_time_seconds']:.1f} seconds")
    print()
    print("Per-problem statistics:")
    for problem, stats in summary['by_problem'].items():
        print(f"  Problem {problem}:")
        print(f"    Count: {stats['count']}")
        print(f"    Avg makespan: {stats['avg_makespan']:.0f} cycles")
        print(f"    Avg DMA overlap: {stats['avg_dma_overlap']*100:.1f}%")
        print(f"    Avg merge rate: {stats['avg_merge_rate']*100:.1f}%")
    print()
    print("Most selected candidates:")
    for cand, count in sorted(summary['candidate_selection_frequency'].items(),
                             key=lambda x: -x[1])[:5]:
        print(f"  {cand}: {count} times ({count/summary['total_experiments']*100:.1f}%)")
    print("="*70)


if __name__ == '__main__':
    main()

"""Parallel driver for the CABP++ full experimental campaign.

Runs 1500 experiments (100 cases x 5 core counts x 3 problems) across a
worker pool. Per-case rows stream incrementally into ``results.csv`` so the
run is resumable; plan archives and per-run detail JSONs are written alongside.

Outputs (under --out-dir, default 03_implementation/cabp_plusplus/outputs/cabp_plus_full):
    results.csv              per-case table (13 columns, one row per experiment)
    summary.csv              overall + per-problem aggregates
    candidate_selection.csv  selection frequency of each candidate
    summary_statistics.json  aggregate statistics (JSON)
    checksums_manifest.json  sha256 of every plan archive
    plans/ details/          plan JSON+gzip archives, per-run detail JSONs
    errors.csv               failed experiments with reason (absent if none)

Compatibility: wires cabp_plusplus to the current official evaluator
(official.evaluate(graph, plan, problem)); supersedes the sequential
run_full_experiments.py, which targets the retired load_graph /
evaluate_multicore_plan API.

Usage (repo root):
    venv_cabp_plus/bin/python 03_implementation/cabp_plusplus/run_full_parallel.py \
        --out-dir 03_implementation/cabp_plusplus/outputs/cabp_plus_full --workers 18 [--probe 2]
"""

import argparse
import csv
import hashlib
import gzip
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
CABP_CODE = HERE.parent / 'cabp' / 'code'
sys.path.insert(0, str(CABP_CODE))
sys.path.insert(0, str(HERE))

import official  # noqa: E402
sys.path.append(str(official.LEGACY / 'code'))  # evaluator_wrapper for official_dns
from cabp import Graph  # noqa: E402
from cabp_plusplus import multi_granularity_candidates, select_best_candidate  # noqa: E402

CSV_FIELDS = [
    'case_id', 'cores', 'problem', 'timestamp',
    'best_candidate', 'best_makespan',
    'generation_seconds', 'evaluation_seconds', 'total_seconds',
    'dma_overlap_ratio', 'merge_accept_rate', 'final_subgraphs',
    'plan_json_sha256',
]


def _eval_bridge(problem):
    """Adapt select_best_candidate's (raw, plan, cores) callback to the
    official evaluator, whose signature is evaluate(graph, plan, problem)."""
    return lambda raw, plan, _cores: official.evaluate(raw, plan, problem)


def _save_plan(plan, case_id, cores, problem, out_dir):
    plans_dir = Path(out_dir) / 'plans'
    plans_dir.mkdir(parents=True, exist_ok=True)
    base = f"case_{case_id:03d}_{cores}core_problem{problem}"
    plan_json = json.dumps(plan, indent=2)
    (plans_dir / f"{base}.json").write_text(plan_json)
    with gzip.open(plans_dir / f"{base}.plan.gz", 'wt', encoding='utf-8') as f:
        f.write(plan_json)
    return hashlib.sha256(plan_json.encode('utf-8')).hexdigest()


def _run_one(task):
    case_id, cores, problem, out_dir = task
    try:
        raw = json.loads((official.ATTACHMENT / 'data' / f'case_{case_id:03d}.json').read_text())
        graph = Graph(raw)

        t0 = time.time()
        candidates = multi_granularity_candidates(graph, cores=cores, seed=0,
                                                  include_baseline=True)
        gen_s = time.time() - t0

        t0 = time.time()
        selection = select_best_candidate(candidates, graph, cores, _eval_bridge(problem))
        eval_s = time.time() - t0

        sha = _save_plan(selection['best_plan'], case_id, cores, problem, out_dir)
        details_dir = Path(out_dir) / 'details'
        details_dir.mkdir(parents=True, exist_ok=True)
        (details_dir / f"case_{case_id:03d}_{cores}core_problem{problem}.json").write_text(
            json.dumps({'case_id': case_id, 'cores': cores, 'problem': problem,
                        'best_candidate': selection['best_candidate'],
                        'best_makespan': selection['best_makespan'],
                        'all_candidates': {r['candidate']: r['makespan']
                                           for r in selection['all_results']}},
                       indent=2))

        best_stats = next((r['build_stats'] for r in selection['all_results']
                           if r['candidate'] == selection['best_candidate']), {})
        scheduling = best_stats.get('scheduling', {}) if best_stats else {}
        placement = scheduling.get('placement', {})
        if placement:
            final_subgraphs = len(set(placement.values()))
        else:
            final_subgraphs = len(set(selection['best_plan']['node_to_subgraph'].values()))

        return {
            'case_id': case_id,
            'cores': cores,
            'problem': problem,
            'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'best_candidate': selection['best_candidate'],
            'best_makespan': selection['best_makespan'],
            'generation_seconds': gen_s,
            'evaluation_seconds': eval_s,
            'total_seconds': gen_s + eval_s,
            'dma_overlap_ratio': scheduling.get('dma_overlap', {}).get('overlap_ratio', 0),
            'merge_accept_rate': best_stats.get('merge_accept_rate', 0) if best_stats else 0,
            'final_subgraphs': final_subgraphs,
            'plan_json_sha256': sha,
            'all_candidates': {r['candidate']: r['makespan'] for r in selection['all_results']},
        }
    except Exception:
        return {'__error__': {'case_id': case_id, 'cores': cores, 'problem': problem,
                              'error': traceback.format_exc(limit=3)}}


def _load_completed(csv_path):
    completed = set()
    if Path(csv_path).exists():
        with open(csv_path, newline='') as f:
            for row in csv.DictReader(f):
                completed.add((int(row['case_id']), int(row['cores']), int(row['problem'])))
    return completed


def _write_summary(out_dir, rows):
    # Accept both in-process dicts and csv.DictReader rows (string values).
    norm = [{'problem': int(r['problem']),
             'best_candidate': r['best_candidate'],
             'best_makespan': float(r['best_makespan']),
             'dma_overlap_ratio': float(r['dma_overlap_ratio']),
             'merge_accept_rate': float(r['merge_accept_rate']),
             'total_seconds': float(r['total_seconds'])} for r in rows]
    rows = norm
    by_problem = {}
    for p in (1, 2, 3):
        sub = [r for r in rows if r['problem'] == p]
        if sub:
            by_problem[p] = sub
    with open(Path(out_dir) / 'summary.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['scope', 'problem', 'count', 'avg_makespan',
                    'avg_dma_overlap_ratio', 'avg_merge_accept_rate', 'avg_time_seconds'])
        w.writerow(['overall', '', len(rows),
                    round(sum(r['best_makespan'] for r in rows) / len(rows), 2),
                    round(sum(float(r['dma_overlap_ratio']) for r in rows) / len(rows), 6),
                    round(sum(float(r['merge_accept_rate']) for r in rows) / len(rows), 6),
                    round(sum(r['total_seconds'] for r in rows) / len(rows), 2)])
        for p, sub in sorted(by_problem.items()):
            w.writerow(['problem', p, len(sub),
                        round(sum(r['best_makespan'] for r in sub) / len(sub), 2),
                        round(sum(float(r['dma_overlap_ratio']) for r in sub) / len(sub), 6),
                        round(sum(float(r['merge_accept_rate']) for r in sub) / len(sub), 6),
                        round(sum(r['total_seconds'] for r in sub) / len(sub), 2)])

    freq = {}
    for r in rows:
        freq[r['best_candidate']] = freq.get(r['best_candidate'], 0) + 1
    with open(Path(out_dir) / 'candidate_selection.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['candidate', 'count', 'share'])
        for cand, n in sorted(freq.items(), key=lambda x: -x[1]):
            w.writerow([cand, n, round(n / len(rows), 4)])

    summary = {
        'total_experiments': len(rows),
        'avg_makespan': sum(r['best_makespan'] for r in rows) / len(rows),
        'avg_dma_overlap_ratio': sum(float(r['dma_overlap_ratio']) for r in rows) / len(rows),
        'avg_merge_accept_rate': sum(float(r['merge_accept_rate']) for r in rows) / len(rows),
        'avg_time_seconds': sum(r['total_seconds'] for r in rows) / len(rows),
        'by_problem': {p: {'count': len(sub),
                           'avg_makespan': sum(r['best_makespan'] for r in sub) / len(sub),
                           'avg_dma_overlap': sum(float(r['dma_overlap_ratio']) for r in sub) / len(sub),
                           'avg_merge_rate': sum(float(r['merge_accept_rate']) for r in sub) / len(sub)}
                       for p, sub in by_problem.items()},
        'candidate_selection_frequency': freq,
    }
    with open(Path(out_dir) / 'summary_statistics.json', 'w') as f:
        json.dump(summary, f, indent=2)


def _write_manifest(out_dir):
    plans_dir = Path(out_dir) / 'plans'
    checksums = {}
    for jf in sorted(plans_dir.glob('*.json')):
        content = jf.read_text()
        checksums[jf.name] = {'sha256': hashlib.sha256(content.encode('utf-8')).hexdigest(),
                              'size_bytes': len(content)}
    with open(Path(out_dir) / 'checksums_manifest.json', 'w') as f:
        json.dump({'generated': time.strftime('%Y-%m-%dT%H:%M:%S'),
                   'total_files': len(checksums), 'checksums': checksums}, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description='CABP++ full campaign (parallel)')
    parser.add_argument('--out-dir', default=str(Path(__file__).resolve().parent / 'outputs/cabp_plus_full'))
    parser.add_argument('--workers', type=int, default=max(1, os.cpu_count() - 2))
    parser.add_argument('--probe', type=int, default=0,
                        help='Run only the first N pending experiments (timing smoke)')
    args = parser.parse_args()

    os.environ.setdefault('OMP_NUM_THREADS', '1')
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
    os.environ.setdefault('MKL_NUM_THREADS', '1')

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results_csv = out_dir / 'results.csv'
    errors_csv = out_dir / 'errors.csv'

    completed = _load_completed(results_csv)
    tasks = [(c, k, p, str(out_dir))
             for c in range(1, 101)
             for k in range(1, 6)
             for p in (1, 2, 3)
             if (c, k, p) not in completed]
    if args.probe:
        tasks = tasks[:args.probe]
    total = len(tasks)
    print(f"CAMPAIGN START total={total} workers={args.workers} out={out_dir} "
          f"resume_skipped={len(completed)}", flush=True)
    if not total:
        return

    new_header = not results_csv.exists() or not completed
    err_fields = ['case_id', 'cores', 'problem', 'error']
    n_err = 0
    t0 = time.time()
    rows = []
    with open(results_csv, 'a', newline='') as rf:
        writer = csv.DictWriter(rf, fieldnames=CSV_FIELDS, extrasaction='ignore')
        if new_header:
            writer.writeheader()
        with Pool(args.workers) as pool:
            for i, res in enumerate(pool.imap_unordered(_run_one, tasks, chunksize=1), 1):
                if '__error__' in res:
                    n_err += 1
                    e = res['__error__']
                    with open(errors_csv, 'a', newline='') as ef:
                        w = csv.DictWriter(ef, fieldnames=err_fields)
                        if n_err == 1:
                            w.writeheader()
                        w.writerow({**{k: e[k] for k in err_fields[:3]},
                                    'error': e['error'].strip().splitlines()[-1][:300]})
                    print(f"[{i}/{total}] case_{e['case_id']:03d} {e['cores']}c p{e['problem']} "
                          f"FAILED", flush=True)
                    continue
                writer.writerow(res)
                rf.flush()
                rows.append(res)
                if i % 20 == 0 or i == total:
                    rate = i / (time.time() - t0)
                    print(f"[{i}/{total}] last=case_{res['case_id']:03d}_{res['cores']}c_p{res['problem']} "
                          f"makespan={res['best_makespan']:.0f} cand={res['best_candidate']} "
                          f"rate={rate:.2f}/s eta={(total - i) / rate / 60:.1f}min "
                          f"errors={n_err}", flush=True)

    if rows:
        _write_manifest(out_dir)
        # Summary must cover every experiment on record, including rows
        # appended by earlier (probe/resumed) invocations.
        with open(results_csv, newline='') as f:
            all_rows = list(csv.DictReader(f))
        _write_summary(out_dir, all_rows)
        print(f"CAMPAIGN DONE ok={len(all_rows)} new={len(rows)} errors={n_err} "
              f"elapsed={(time.time() - t0) / 60:.1f}min", flush=True)


if __name__ == '__main__':
    main()

"""Stage-1 candidate expansion, explored in a worktree.

Every strategy enters as a CANDIDATE and is scored by the unmodified official
evaluator (problem 1); per-case min selection over a candidate superset is
monotone non-regressing versus the current portfolio. Problem 1 only.
"""
import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from cabp import Graph, build_plan
from official import ATTACHMENT, CONFIG, LEGACY, evaluate, read_evaluation_config, read_scene_a_config
from full_suite import metrics, write_result
from run_experiment import save, validate_result

import sys
sys.path.append(str(LEGACY / 'code'))
from official_dns import tensor_flow, make_plan  # noqa: E402

OUTPUT = Path(__file__).resolve().parent / 'outputs' / 'stage1_pilot'

BASELINE_KEYS = ('cabp_N', 'cabp_2N', 'topological64')


def extended_candidates(raw, graph, settings, scene, cores):
    bw, cw, sw = settings['bandwidth'], scene['task_cross_core_wait_cycles'], scene['task_same_core_wait_cycles']
    common = dict(capacity=settings['capacity'], bandwidth=bw, cross_wait=cw, same_wait=sw)
    candidates, meta = {}, {}

    def make(key, **kw):
        plan, audit = build_plan(graph, cores, **common, **kw)
        candidates[key] = plan
        meta[key] = dict(accepted_merges=sum(1 for e in audit['merge_events'] if e.get('accepted')),
                         merge_events=len(audit['merge_events']),
                         initial_parts=audit['partition']['initial_parts'],
                         repaired=audit['repair']['repaired'])

    # current portfolio (baseline for the delta measurement)
    make('cabp_N', seed=0, parts_factor=1)
    make('cabp_2N', seed=0, parts_factor=2)
    flow = tensor_flow(raw, bw)
    candidates['topological64'] = make_plan(flow, cores, 64, 'topological', bw, cw, sw)
    meta['topological64'] = dict(accepted_merges=0, merge_events=0, initial_parts=-1, repaired=False)
    # granularity sweep around the 64 sweet spot
    for k in (32, 48, 96, 128):
        candidates[f'topo_{k}'] = make_plan(flow, cores, k, 'topological', bw, cw, sw)
        meta[f'topo_{k}'] = dict(accepted_merges=0, merge_events=0, initial_parts=-1, repaired=False)
    # partition diversity: pymetis seeds 0/1 collide, so use 2/3; plus imbalance sweep
    for seed in (2, 3):
        make(f'cabp_N_s{seed}', seed=seed, parts_factor=1)
    make('cabp_2N_s2', seed=2, parts_factor=2)
    for imb in (0.03, 0.10):
        make(f'cabp_2N_i{int(imb*100)}', seed=0, parts_factor=2, imbalance=imb)
    # relaxed hotspot merging on the 2N partition (merging needs groups > cores)
    for name, fraction, load in (('mrg2N_f25', 0.25, 1.05), ('mrg2N_l115', 0.10, 1.15),
                                 ('mrg2N_agg', 0.25, 1.15)):
        make(name, seed=0, parts_factor=2, merge_fraction=fraction, merge_load_factor=load)
    # wider initial partition leaves merge headroom under the parallelism guard
    make('cabp_3N', seed=0, parts_factor=3)
    return candidates, meta


def best_of(scores, keys):
    valid = {k: scores[k] for k in keys if scores.get(k, {}).get('status') == 'ok'}
    if not valid:
        return None
    return min(valid, key=lambda k: (valid[k]['makespan_cycles'],
                                     valid[k]['extra_traffic_bytes'], k))


def run_group(job):
    index, cores = job
    name = f'case_{index:03d}'
    folder = OUTPUT / name / f'{cores}cores'
    done = folder / 'completed.json'
    if done.exists():
        return json.loads(done.read_text())
    started = time.monotonic()
    raw = json.loads((ATTACHMENT / 'data' / f'{name}.json').read_text())
    graph = Graph(raw)
    settings = read_evaluation_config(str(CONFIG))
    scene = read_scene_a_config(str(CONFIG))
    candidates, meta = extended_candidates(raw, graph, settings, scene, cores)
    for key, plan in candidates.items():
        save(folder / 'candidates' / f'{key}.plan.json', plan)
    save(folder / 'generation_meta.json', meta)

    scores = {}
    for key, plan in candidates.items():
        started_eval = time.monotonic()
        try:
            result = evaluate(raw, plan, 1)
            validate_result(result)
            detail = dict(status='ok', seconds=time.monotonic() - started_eval, **metrics(result))
            write_result(folder / 'candidates' / f'{key}.result.json.gz', result)
        except Exception as exc:
            detail = dict(status='error', error=str(exc), seconds=time.monotonic() - started_eval)
        save(folder / 'candidates' / f'{key}.receipt.json', detail)
        scores[key] = detail

    old_best = best_of(scores, BASELINE_KEYS)
    new_best = best_of(scores, list(candidates))
    if new_best is None:
        raise RuntimeError(f'{name}/{cores}c: every candidate failed')
    old_ref = old_best or new_best
    row = dict(case=name, cores=cores, old_portfolio_best=old_best,
               new_portfolio_best=new_best, **{f'old_{k}': v for k, v in scores[old_ref].items()
                                               if k in ('makespan_cycles', 'extra_traffic_bytes')},
               **{f'new_{k}': v for k, v in scores[new_best].items()
                  if k in ('makespan_cycles', 'extra_traffic_bytes')},
               all_scores={k: v.get('makespan_cycles') for k, v in scores.items()},
               errors={k: v.get('error') for k, v in scores.items() if v.get('status') == 'error'},
               seconds=time.monotonic() - started)
    save(done, row)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', default='1-10')
    parser.add_argument('--cores', default='4')
    parser.add_argument('--workers', type=int, default=5)
    args = parser.parse_args()

    def parse(spec):
        out = []
        for part in spec.split(','):
            if '-' in part:
                a, b = part.split('-')
                out.extend(range(int(a), int(b) + 1))
            else:
                out.append(int(part))
        return out

    jobs = [(i, c) for i in parse(args.cases) for c in parse(args.cores)]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_group, job): job for job in jobs}
        for future in as_completed(futures):
            job = futures[future]
            try:
                row = future.result()
                rows.append(row)
                old, new = row['old_makespan_cycles'], row['new_makespan_cycles']
                print(f"OK   {row['case']} {row['cores']}c old={old} new={new} "
                      f"best_new={row['new_portfolio_best']} ({row['seconds']:.0f}s)", flush=True)
            except Exception as exc:
                print(f"FAIL {job}: {exc}", flush=True)
    if rows:
        save(OUTPUT / f'summary_c{args.cores.replace(",", "_")}.json', rows)


if __name__ == '__main__':
    main()

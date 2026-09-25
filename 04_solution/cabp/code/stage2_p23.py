"""Stage-2: extend the validated candidate portfolio to problems 2 and 3.

Problem 2 (scene B) is scored for every candidate with the unmodified official
evaluator; per-case min selection over a superset is monotone non-regressing.
Problem 3 (L2 cache) uses the EXACT same plan as the selected scene-B plan
(delivery convention): the old-portfolio selection and the new-portfolio
selection are both evaluated on problem 3 for comparison.
"""
import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from official import ATTACHMENT, CONFIG, evaluate, read_evaluation_config, read_scene_a_config
from full_suite import metrics, write_result
from run_experiment import save, validate_result
from stage1_suite import extended_candidates, BASELINE_KEYS, OUTPUT

P23_OUT = Path(__file__).resolve().parent / 'outputs' / 'stage2_p23'


def best_of(scores, keys):
    valid = {k: v for k, v in scores.items() if k in keys and v.get('status') == 'ok'}
    if not valid:
        return None
    return min(valid, key=lambda k: (valid[k]['makespan_cycles'],
                                     valid[k]['extra_traffic_bytes'], k))


def run_group(job):
    index, cores = job
    name = f'case_{index:03d}'
    folder = P23_OUT / name / f'{cores}cores'
    done = folder / 'completed.json'
    if done.exists():
        return json.loads(done.read_text())
    started = time.monotonic()
    raw = json.loads((ATTACHMENT / 'data' / f'{name}.json').read_text())
    settings = read_evaluation_config(str(CONFIG))
    scene = read_scene_a_config(str(CONFIG))
    from cabp import Graph
    graph = Graph(raw)
    candidates, meta = extended_candidates(raw, graph, settings, scene, cores)
    for key, plan in candidates.items():
        save(folder / 'candidates' / f'{key}.plan.json', plan)

    scores = {}
    for key, plan in candidates.items():
        t0 = time.monotonic()
        try:
            result = evaluate(raw, plan, 2)
            validate_result(result)
            detail = dict(status='ok', seconds=time.monotonic() - t0, **metrics(result))
            write_result(folder / 'candidates' / f'p2_{key}.result.json.gz', result)
        except Exception as exc:
            detail = dict(status='error', error=str(exc), seconds=time.monotonic() - t0)
        save(folder / 'candidates' / f'p2_{key}.receipt.json', detail)
        scores[key] = detail

    old_best = best_of(scores, BASELINE_KEYS)
    new_best = best_of(scores, list(candidates))
    if new_best is None:
        raise RuntimeError(f'{name}/{cores}c: every candidate failed on problem 2')

    def p3(key):
        t0 = time.monotonic()
        try:
            result = evaluate(raw, candidates[key], 3)
            validate_result(result)
            return dict(status='ok', seconds=time.monotonic() - t0, **metrics(result))
        except Exception as exc:
            return dict(status='error', error=str(exc), seconds=time.monotonic() - t0)

    p3_old = p3(old_best or new_best)
    p3_new = p3(new_best) if new_best != (old_best or new_best) else p3_old

    row = dict(case=name, cores=cores,
               old_portfolio_best=old_best, new_portfolio_best=new_best,
               old_p2={k: v for k, v in scores[old_best].items() if k in ('makespan_cycles', 'extra_traffic_bytes')} if old_best else None,
               new_p2={k: v for k, v in scores[new_best].items() if k in ('makespan_cycles', 'extra_traffic_bytes')},
               p3_old=p3_old, p3_new=p3_new,
               all_scores={k: v.get('makespan_cycles') for k, v in scores.items()},
               errors={k: v.get('error') for k, v in scores.items() if v.get('status') == 'error'},
               seconds=time.monotonic() - started)
    save(done, row)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', default='1-10')
    parser.add_argument('--cores', default='2,3,4,5')
    parser.add_argument('--workers', type=int, default=8)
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
    P23_OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_group, job): job for job in jobs}
        for future in as_completed(futures):
            job = futures[future]
            try:
                row = future.result()
                rows.append(row)
                print(f"OK   {row['case']} {row['cores']}c "
                      f"p2 old={row['old_p2']['makespan_cycles'] if row['old_p2'] else '-'} "
                      f"new={row['new_p2']['makespan_cycles']} best={row['new_portfolio_best']} "
                      f"p3 old={row['p3_old'].get('makespan_cycles')} new={row['p3_new'].get('makespan_cycles')} "
                      f"({row['seconds']:.0f}s)", flush=True)
            except Exception as exc:
                print(f"FAIL {job}: {exc}", flush=True)
    if rows:
        save(P23_OUT / f'summary_c{args.cores.replace(",", "_")}.json', rows)


if __name__ == '__main__':
    main()

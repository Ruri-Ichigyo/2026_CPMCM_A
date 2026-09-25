"""Reproducible official CABP experiments with raw results and resumable jobs.

OpenAI Codex 辅助编写；所有成绩调用原样保留的官方评估器。
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import gzip
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import statistics
import time
import traceback
from cabp import Graph, build_plan
from official import ATTACHMENT, CONFIG, LEGACY, evaluate, read_evaluation_config, read_scene_a_config


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def validate_result(result):
    failures = []
    for core, peak in result['memory_peak_by_core'].items():
        for pos, limit in result['capacity_bytes'].items():
            if peak[pos] > limit:
                failures.append(f'core {core} exceeds {pos}')
    ops = [op for c in result['per_core_timeline'] for op in c['ops']]
    if abs(max((o['end'] for o in ops), default=0)-result['makespan']) > 1e-7:
        failures.append('makespan differs from last operation end')
    move = result['data_movement_bytes']
    if move['scheduled_copy_bytes'] - move['original_graph_copy_bytes'] != move['added_copy_bytes']:
        failures.append('traffic conservation failed')
    if failures:
        raise ValueError('; '.join(failures))
    return dict(official_execution_validation=True, capacity_valid=True,
                traffic_accounting_valid=True, makespan_timeline_valid=True)


def worker(job):
    index, cores, seed, variant, problem, factor, out = job
    case = f'case_{index:03d}'
    folder = Path(out)/f'p{problem}'/case/f'{cores}cores_seed{seed}_{variant}_parts{factor}'
    if (folder/'metrics.json').exists():
        return json.loads((folder/'metrics.json').read_text())
    start = time.monotonic()
    try:
        raw = json.loads((ATTACHMENT/'data'/f'{case}.json').read_text())
        graph = Graph(raw)
        settings, scene = read_evaluation_config(str(CONFIG)), read_scene_a_config(str(CONFIG))
        plan, audit = build_plan(graph, cores, seed=seed, merge=variant=='cabp', parts_factor=factor,
                                 capacity=settings['capacity'], bandwidth=settings['bandwidth'],
                                 cross_wait=scene['task_cross_core_wait_cycles'], same_wait=scene['task_same_core_wait_cycles'])
        generation_seconds = time.monotonic()-start
        save(folder/'plan.json', plan)
        save(folder/'algorithm_audit.json', audit)
        result = evaluate(raw, plan, problem)
        checks = validate_result(result)
        with gzip.open(folder/'official_result.json.gz', 'wt', encoding='utf-8') as stream:
            json.dump(result, stream, ensure_ascii=False, separators=(',', ':'))
        movement = result['data_movement_bytes']
        peaks = result['memory_peak_by_core'].values()
        row = dict(case=case, cores=cores, seed=seed, variant=variant, problem=problem, parts_factor=factor,
                    status='ok', makespan_cycles=result['makespan'],
                    extra_traffic_bytes=movement['added_copy_bytes'], scheduled_copy_bytes=movement['scheduled_copy_bytes'],
                    spill_bytes=movement['spill_added_copy_bytes'],
                    peak_L1_bytes=max((p['L1'] for p in peaks), default=0),
                    peak_UB_bytes=max((p['UB'] for p in peaks), default=0),
                    cache_hit_rate=result.get('cache_stats', {}).get('hit_rate'),
                    subgraphs=len(set(plan['node_to_subgraph'].values())),
                    active_cores=sum(bool(s) for s in plan['core_schedules']),
                    quotient_repaired=audit['repair']['repaired'],
                    accepted_merges=sum(e['accepted'] for e in audit['merge_events']),
                    partition_imbalance=audit['partition'].get('initial_max_mean_load', 1),
                    generation_seconds=generation_seconds, total_seconds=time.monotonic()-start,
                    checks=checks, artifact_dir=str(folder.resolve()))
        baseline = LEGACY/'results/phase0_official'/case/f'topological_{cores}cores.result.json'
        single = LEGACY/'results/phase0_official'/case/'singlecore.result.json'
        if problem == 1 and baseline.exists():
            b = json.loads(baseline.read_text())
            row['baseline_cycles'] = b['makespan']
            row['reduction_pct'] = 100*(1-result['makespan']/b['makespan'])
        if single.exists():
            s = json.loads(single.read_text())
            row['singlecore_cycles'] = s['makespan']
            row['speedup'] = s['makespan']/result['makespan']
        save(folder/'metrics.json', row)
        return row
    except Exception as exc:
        row = dict(case=case, cores=cores, seed=seed, variant=variant, problem=problem, parts_factor=factor,
                    status='error', error=str(exc), traceback=traceback.format_exc(), artifact_dir=str(folder.resolve()))
        save(folder/'error.json', row)
        return row


def summarize(rows, out):
    keys = sorted(set(k for r in rows for k in r if k not in ('checks', 'traceback')))
    with (out/'summary.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=keys, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r:(r['problem'], r['case'], r['cores'], r['seed'], r['variant'])))
    summaries = []
    for problem, variant, cores, seed, factor in sorted({(r['problem'],r['variant'],r['cores'],r['seed'],r['parts_factor']) for r in rows}):
        subset = [r for r in rows if (r['problem'],r['variant'],r['cores'],r['seed'],r['parts_factor']) == (problem,variant,cores,seed,factor)]
        good = [r for r in subset if r['status']=='ok']
        compared = [r for r in good if 'reduction_pct' in r]
        entry = dict(problem=problem, variant=variant, cores=cores, seed=seed, parts_factor=factor,
                     evaluated=len(subset), valid=len(good), errors=len(subset)-len(good))
        if compared:
            values = [r['reduction_pct'] for r in compared]
            case6 = next((r['reduction_pct'] for r in compared if r['case']=='case_006'), None)
            entry.update(mean_reduction_pct=statistics.mean(values), median_reduction_pct=statistics.median(values),
                          wins=sum(x>1e-9 for x in values), ties=sum(abs(x)<=1e-9 for x in values),
                          losses=sum(x < -1e-9 for x in values), case006_reduction_pct=case6)
            entry['gate_pass'] = (len(compared)>=10 and entry['errors']==0 and entry['mean_reduction_pct']>=5
                                  and entry['wins']>=6 and entry['losses']<=2 and case6 is not None and case6>=-10)
        summaries.append(entry)
    save(out/'aggregate.json', summaries)
    return summaries


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', default='1:10')
    parser.add_argument('--cores', type=int, nargs='+', default=[2,3,4,5])
    parser.add_argument('--seeds', type=int, nargs='+', default=[0])
    parser.add_argument('--variants', nargs='+', choices=['cabp','metis_heft'], default=['cabp','metis_heft'])
    parser.add_argument('--problem', type=int, choices=[1,2,3], default=1)
    parser.add_argument('--parts-factor', type=int, default=1)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    low, high = map(int,args.cases.split(':'))
    if not 1<=low<=high<=100 or any(c not in range(1,6) for c in args.cores):
        parser.error('cases 1:100, cores 1..5')
    args.output.mkdir(parents=True, exist_ok=args.resume)
    manifest = dict(python=platform.python_version(), pymetis=importlib.metadata.version('pymetis'),
                    cases=args.cases, cores=args.cores, seeds=args.seeds, variants=args.variants,
                    problem=args.problem, parts_factor=args.parts_factor,
                    code_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')},
                    official_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ATTACHMENT/'code').glob('*.py')},
                    config_sha256=hashlib.sha256(CONFIG.read_bytes()).hexdigest(),
                    input_hashes={f'case_{i:03d}':hashlib.sha256((ATTACHMENT/'data'/f'case_{i:03d}.json').read_bytes()).hexdigest() for i in range(low,high+1)})
    if (args.output/'manifest.json').exists():
        previous = json.loads((args.output/'manifest.json').read_text())
        if previous != manifest:
            raise ValueError('Resume manifest mismatch; use a new directory')
    save(args.output/'manifest.json', manifest)
    jobs = [(i,c,s,v,args.problem,args.parts_factor,str(args.output)) for i in range(low,high+1)
            for c in args.cores for s in args.seeds for v in args.variants]
    rows = []
    start = time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(worker, job):job for job in jobs}
        for future in as_completed(futures):
            row = future.result()
            rows.append(row)
            with (args.output/'progress.jsonl').open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(row, ensure_ascii=False)+'\n')
            msg = f'{len(rows)}/{len(jobs)} {row["case"]} {row["cores"]}c seed={row["seed"]} {row["variant"]}: '
            msg += f'{row["makespan_cycles"]} cycles; reduction={row.get("reduction_pct",0):.2f}%' if row['status']=='ok' else row['error']
            print(msg, flush=True)
            summarize(rows,args.output)
    summary = summarize(rows,args.output)
    print(json.dumps(summary,ensure_ascii=False,indent=2), flush=True)
    print(f'Elapsed {time.monotonic()-start:.2f}s', flush=True)
    if any(r['status']!='ok' for r in rows):
        raise SystemExit(2)


if __name__ == '__main__':
    main()

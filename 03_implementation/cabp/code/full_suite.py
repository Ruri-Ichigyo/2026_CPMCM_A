"""Fixed-budget CABP selection and 100-case official validation.

OpenAI Codex 辅助编写。Candidates are scored by the unmodified evaluator;
selection costs and rejected candidates are retained. L2 comparison uses the
EXACT same plan as the selected no-L2 scene B plan.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback
from cabp import Graph, build_plan
from official import ATTACHMENT, CONFIG, PROJECT, LEGACY, evaluate, read_evaluation_config, read_scene_a_config
from run_experiment import save, validate_result

sys.path.append(str(LEGACY/'code'))
from official_dns import tensor_flow, make_plan
from singlecore_evaluate import build_singlecore_plan


def load_result(path):
    if path.suffix == '.gz':
        with gzip.open(path, 'rt', encoding='utf-8') as stream:
            return json.load(stream)
    return json.loads(path.read_text())


def write_result(path, result):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, 'wt', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, separators=(',', ':'))


def known_cache(case, cores, problem, name, plan):
    """Only reuse a cached score when the exact submitted plan matches."""
    choices = []
    if name == 'topological64' and problem == 1:
        base = LEGACY/'results/phase0_official'/case
        choices.append((base/f'topological_{cores}cores.plan.json',base/f'topological_{cores}cores.result.json'))
    folders = {('cabp_N',1):('phase1_seed0',1), ('cabp_2N',1):('parts2_sensitivity',2),
               ('cabp_N',2):('scene_b_pilot',1), ('cabp_N',3):('l2_pilot',1)}
    if (name,problem) in folders:
        experiment,factor=folders[name,problem]
        base=PROJECT/'code/outputs'/experiment/f'p{problem}'/case/f'{cores}cores_seed0_cabp_parts{factor}'
        choices.append((base/'plan.json',base/'official_result.json.gz'))
    # Stage-1 (problem 1) and stage-2 (problem 2) exploration artifacts: plans and
    # official results were produced by this same evaluator; reuse only on exact
    # plan equality.
    if problem==1:
        base=PROJECT/'code/outputs/stage1_pilot'/case/f'{cores}cores/candidates'
        choices.append((base/f'{name}.plan.json',base/f'{name}.result.json.gz'))
    if problem==2:
        base=PROJECT/'code/outputs/stage2_p23'/case/f'{cores}cores/candidates'
        choices.append((base/f'{name}.plan.json',base/f'p2_{name}.result.json.gz'))
    for planpath,resultpath in choices:
        if planpath.exists() and resultpath.exists() and json.loads(planpath.read_text())==plan:
            return load_result(resultpath), str(resultpath.resolve())
    return None, None


def metrics(result):
    peaks = result['memory_peak_by_core'].values()
    move = result['data_movement_bytes']
    return dict(makespan_cycles=result['makespan'], extra_traffic_bytes=move['added_copy_bytes'],
                scheduled_copy_bytes=move['scheduled_copy_bytes'], spill_bytes=move['spill_added_copy_bytes'],
                peak_L1_bytes=max((p['L1'] for p in peaks),default=0),
                peak_UB_bytes=max((p['UB'] for p in peaks),default=0),
                cache_hit_rate=result.get('cache_stats',{}).get('hit_rate'))


def job_worker(job):
    index,cores,output=job
    name=f'case_{index:03d}'
    folder=Path(output)/name/f'{cores}cores'
    if (folder/'completed.json').exists():
        return json.loads((folder/'completed.json').read_text())
    started=time.monotonic()
    raw=json.loads((ATTACHMENT/'data'/f'{name}.json').read_text())
    graph=Graph(raw)
    settings,scene=read_evaluation_config(str(CONFIG)),read_scene_a_config(str(CONFIG))
    candidates={}
    audit={}
    if cores==1:
        candidates['whole_graph']=build_singlecore_plan(raw)
    else:
        for factor in (1,2):
            plan,details=build_plan(graph,cores,seed=0,parts_factor=factor,
                                    capacity=settings['capacity'],bandwidth=settings['bandwidth'],
                                    cross_wait=scene['task_cross_core_wait_cycles'],same_wait=scene['task_same_core_wait_cycles'])
            key='cabp_N' if factor==1 else 'cabp_2N'
            candidates[key],audit[key]=plan,details
        flow=tensor_flow(raw,settings['bandwidth'])
        candidates['topological64']=make_plan(flow,cores,64,'topological',settings['bandwidth'],
                                              scene['task_cross_core_wait_cycles'],scene['task_same_core_wait_cycles'])
        if os.environ.get('CABP_CANDIDATE_BUDGET','10') == '3' or (
            os.environ.get('CABP_CANDIDATE_BUDGET') == 'adaptive' and len(raw['ops']) >= 2000
        ):
            return finish_candidates(name, cores, folder, started, raw, candidates, audit)
        candidates['topo_48']=make_plan(flow,cores,48,'topological',settings['bandwidth'],
                                        scene['task_cross_core_wait_cycles'],scene['task_same_core_wait_cycles'])
        plan,details=build_plan(graph,cores,seed=0,parts_factor=3,
                                capacity=settings['capacity'],bandwidth=settings['bandwidth'],
                                cross_wait=scene['task_cross_core_wait_cycles'],same_wait=scene['task_same_core_wait_cycles'])
        candidates['cabp_3N'],audit['cabp_3N']=plan,details
        for seed in (2,3):
            plan,details=build_plan(graph,cores,seed=seed,parts_factor=1,
                                    capacity=settings['capacity'],bandwidth=settings['bandwidth'],
                                    cross_wait=scene['task_cross_core_wait_cycles'],same_wait=scene['task_same_core_wait_cycles'])
            candidates[f'cabp_N_s{seed}'],audit[f'cabp_N_s{seed}']=plan,details
        plan,details=build_plan(graph,cores,seed=2,parts_factor=2,
                                capacity=settings['capacity'],bandwidth=settings['bandwidth'],
                                cross_wait=scene['task_cross_core_wait_cycles'],same_wait=scene['task_same_core_wait_cycles'])
        candidates['cabp_2N_s2'],audit['cabp_2N_s2']=plan,details
        for imb in (0.03,0.10):
            plan,details=build_plan(graph,cores,seed=0,parts_factor=2,imbalance=imb,
                                    capacity=settings['capacity'],bandwidth=settings['bandwidth'],
                                    cross_wait=scene['task_cross_core_wait_cycles'],same_wait=scene['task_same_core_wait_cycles'])
            key=f'cabp_2N_i{int(imb*100)}'
            candidates[key],audit[key]=plan,details
    return finish_candidates(name, cores, folder, started, raw, candidates, audit)


def finish_candidates(name, cores, folder, started, raw, candidates, audit):
    save(folder/'generation_audit.json',audit)
    for key,plan in candidates.items():
        save(folder/'candidates'/f'{key}.plan.json',plan)
    records,selected={},{}

    def score(key,problem):
        plan=candidates[key]
        artifact=folder/'candidates'/f'p{problem}_{key}.result.json.gz'
        receipt=folder/'candidates'/f'p{problem}_{key}.receipt.json'
        if artifact.exists() and receipt.exists():
            return load_result(artifact),json.loads(receipt.read_text())
        start=time.monotonic()
        try:
            result,origin=known_cache(name,cores,problem,key,plan)
            if result is None:
                result=evaluate(raw,plan,problem)
            checks=validate_result(result)
            write_result(artifact,result)
            detail=dict(candidate=key,problem=problem,status='ok',checks=checks,
                        cached_from=origin,seconds=time.monotonic()-start,**metrics(result))
        except Exception as exc:
            result=None
            detail=dict(candidate=key,problem=problem,status='error',error=str(exc),
                        traceback=traceback.format_exc(),seconds=time.monotonic()-start)
        save(receipt,detail)
        return result,detail

    rows=[]
    for problem in (1,2):
        valid={}
        for key in list(candidates):
            result,detail=score(key,problem)
            records[f'p{problem}_{key}']=detail
            if result is not None:
                valid[key]=result
        if not valid:
            # Guaranteed structural fallback; errors remain in the receipts.
            candidates['whole_graph_fallback']=build_singlecore_plan(raw)
            candidates['whole_graph_fallback']['core_schedules'] += [[] for _ in range(cores-1)]
            save(folder/'candidates/whole_graph_fallback.plan.json',candidates['whole_graph_fallback'])
            result,detail=score('whole_graph_fallback',problem)
            records[f'p{problem}_whole_graph_fallback']=detail
            if result is None:
                raise RuntimeError(f'{name}/{cores}c/problem{problem}: even whole graph fallback failed')
            valid['whole_graph_fallback']=result
        best=min(valid,key=lambda k:(valid[k]['makespan'],valid[k]['data_movement_bytes']['added_copy_bytes'],k))
        selected[problem]=best
        save(folder/f'problem_{problem}.plan.json',candidates[best])
        write_result(folder/f'problem_{problem}.result.json.gz',valid[best])
        baseline=records.get(f'p{problem}_topological64',{})
        row=dict(case=name,cores=cores,problem=problem,selected_candidate=best,**metrics(valid[best]))
        if baseline.get('status')=='ok':
            row.update(topological_cycles=baseline['makespan_cycles'],
                        reduction_vs_topological_pct=100*(1-row['makespan_cycles']/baseline['makespan_cycles']))
        rows.append(row)
    key=selected[2]
    result,detail=score(key,3)
    records[f'p3_{key}']=detail
    if result is None:
        raise RuntimeError(f'{name}/{cores}c: matched L2 evaluation failed: {detail["error"]}')
    save(folder/'problem_3.plan.json',candidates[key])
    write_result(folder/'problem_3.result.json.gz',result)
    rows.append(dict(case=name,cores=cores,problem=3,selected_candidate=key,
                     l2_speedup_same_plan=rows[1]['makespan_cycles']/result['makespan'],**metrics(result)))
    output=dict(case=name,cores=cores,rows=rows,selection_audit=records,total_seconds=time.monotonic()-started)
    save(folder/'completed.json',output)
    return output


def summary(alljobs,out):
    rows=[dict(r) for job in alljobs for r in job['rows']]
    single={r['case']:r['makespan_cycles'] for r in rows if r['cores']==1 and r['problem']==1}
    for r in rows:
        if r['case'] in single:
            r['official_singlecore_cycles']=single[r['case']]
            r['speedup_vs_official_singlecore']=single[r['case']]/r['makespan_cycles']
    fields=sorted({k for r in rows for k in r})
    with (out/'summary.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(rows,key=lambda r:(r['case'],r['problem'],r['cores'])))
    save(out/'all_results.json',rows)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cases',default='1:100')
    parser.add_argument('--cores',nargs='+',type=int,default=[1,2,3,4,5])
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--candidate-budget',choices=['3','10','adaptive'],default='10',
                        help='adaptive: 3 base candidates for >=2000 ops, otherwise all 10')
    args=parser.parse_args()
    os.environ['CABP_CANDIDATE_BUDGET']=args.candidate_budget
    low,high=map(int,args.cases.split(':'))
    args.output.mkdir(parents=True,exist_ok=args.resume)
    files=[Path(__file__),Path(__file__).with_name('cabp.py'),Path(__file__).with_name('official.py'),Path(__file__).with_name('run_experiment.py')]
    manifest=dict(cases=args.cases,cores=args.cores,seed=0,
                  candidates=['cabp_2N','cabp_2N_i10','cabp_2N_i3','cabp_2N_s2','cabp_3N',
                              'cabp_N','cabp_N_s2','cabp_N_s3','topo_48','topological64'],
                  selection='Official makespan, then extra traffic; fixed per-instance search budget',
                  l2='Same selected scene-B plan, evaluated with official FIFO L2',
                  candidate_budget=args.candidate_budget,
                  adaptive_operation_threshold=2000 if args.candidate_budget=='adaptive' else None,
                  code_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                  official_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ATTACHMENT/'code').glob('*.py')},
                  config_sha256=hashlib.sha256(CONFIG.read_bytes()).hexdigest(),
                  input_hashes={f'case_{i:03d}':hashlib.sha256((ATTACHMENT/'data'/f'case_{i:03d}.json').read_bytes()).hexdigest() for i in range(low,high+1)})
    if (args.output/'manifest.json').exists() and json.loads((args.output/'manifest.json').read_text())!=manifest:
        raise ValueError('Manifest mismatch; use a new output directory')
    save(args.output/'manifest.json',manifest)
    jobs=[(i,c,str(args.output)) for i in range(low,high+1) for c in args.cores]
    # Largest graphs first prevents a slow tail; output ordering stays deterministic.
    jobs.sort(key=lambda job:(-(ATTACHMENT/'data'/f'case_{job[0]:03d}.json').stat().st_size,job[0],job[1]))
    finished=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(job_worker,j):j for j in jobs}
        for future in as_completed(futures):
            job=futures[future]
            try:
                result=future.result()
            except Exception as exc:
                save(args.output/f'failed_case{job[0]:03d}_{job[1]}cores.json',dict(error=str(exc),traceback=traceback.format_exc()))
                print(f'ERROR case_{job[0]:03d} {job[1]}cores: {exc}',flush=True)
                continue
            finished.append(result)
            with (args.output/'progress.jsonl').open('a',encoding='utf-8') as stream:
                stream.write(json.dumps(dict(case=result['case'],cores=result['cores'],seconds=result['total_seconds']))+'\n')
            print(f'{len(finished)}/{len(jobs)} {result["case"]} {result["cores"]}c: '+
                  ' '.join(f'p{r["problem"]}={r["makespan_cycles"]}' for r in result['rows']),flush=True)
            summary(finished,args.output)
    summary(finished,args.output)
    save(args.output/'completion.json',dict(expected_jobs=len(jobs),completed_jobs=len(finished),complete=len(jobs)==len(finished)))
    if len(jobs)!=len(finished):
        raise SystemExit(2)


if __name__=='__main__':
    main()

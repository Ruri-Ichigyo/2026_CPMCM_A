"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。
"""
"""Fresh, uncached, bounded evaluator checks; no upstream output is modified."""
from pathlib import Path
import csv
import hashlib
import json
import platform
import importlib.metadata
import sys
import time

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parent/'evidence/cabp-results-delivery'
sys.path.insert(0,str(REPO/'03_CABP新方案/code'))
from cabp import Graph, build_plan
from official import evaluate, CONFIG, read_evaluation_config, read_scene_a_config
from full_suite import tensor_flow, make_plan, metrics
from run_experiment import validate_result

settings=read_evaluation_config(str(CONFIG))
scene=read_scene_a_config(str(CONFIG))
with (REPO/'03_CABP新方案/reports/candidate_scores.csv').open(encoding='utf-8-sig') as f:
    reference={(r['case'],int(r['cores']),int(r['problem']),r['candidate']):r for r in csv.DictReader(f)}
with (REPO/'03_CABP新方案/reports/all_cases.csv').open(encoding='utf-8-sig') as f:
    final={(r['case'],int(r['cores']),int(r['problem'])):r for r in csv.DictReader(f)}
checks=[]
plan_dir=PAPER/'data/local_recheck_plans'
plan_dir.mkdir(exist_ok=True)
for number in (1,6,69):
    case=f'case_{number:03d}'
    raw=json.loads((PAPER.parent/'official/data'/f'{case}.json').read_text())
    graph=Graph(raw)
    plans={}
    for factor in (1,2):
        plan,_=build_plan(graph,4,seed=0,parts_factor=factor,capacity=settings['capacity'],bandwidth=settings['bandwidth'],cross_wait=scene['task_cross_core_wait_cycles'],same_wait=scene['task_same_core_wait_cycles'])
        plans['cabp_N' if factor==1 else 'cabp_2N']=plan
    plans['topological64']=make_plan(tensor_flow(raw,settings['bandwidth']),4,64,'topological',settings['bandwidth'],scene['task_cross_core_wait_cycles'],scene['task_same_core_wait_cycles'])
    for name,plan in plans.items():
        (plan_dir/f'{case}_4cores_{name}.json').write_text(json.dumps(plan,sort_keys=True,ensure_ascii=False)+'\n')
    selection={}
    for problem in (1,2,3):
        names=list(plans) if problem!=3 else sorted({selection[2],final[case,4,3]['selected_candidate']})
        scores={}
        for name in names:
            started=time.monotonic()
            result=evaluate(raw,plans[name],problem)
            validate_result(result)
            score=metrics(result)
            scores[name]=score
            ref=reference.get((case,4,problem,name))
            differences=({k:dict(actual=v,reported=ref[k]) for k,v in score.items() if
                         (ref[k]!='' and (v is None or abs(v-float(ref[k]))>1e-9)) or (ref[k]=='' and v is not None)}
                         if ref else {})
            check=dict(case=case,cores=4,problem=problem,candidate=name,seconds=time.monotonic()-started,metrics=score,differences=differences,
                       comparable=ref is not None,plan_sha256=hashlib.sha256(json.dumps(plans[name],sort_keys=True).encode()).hexdigest())
            checks.append(check)
        if problem!=3:
            selection[problem]=min(scores,key=lambda n:(scores[n]['makespan_cycles'],scores[n]['extra_traffic_bytes'],n))
        else:
            selection[problem]=selection[2]
        if selection[problem]!=final[case,4,problem]['selected_candidate']:
            checks[-1]['selection_difference']=dict(actual=selection[problem],reported=final[case,4,problem]['selected_candidate'])
    print(case,selection,flush=True)
report=dict(cases=['case_001','case_006','case_069'],cores=4,official_evaluations=len(checks),cached_results_used=False,
            environment=dict(python=platform.python_version(),platform=platform.platform(),pymetis=importlib.metadata.version('pymetis')),
            checks=checks,all_selected_metrics_match=not any(c['differences'] or c.get('selection_difference') for c in checks))
(PAPER/'data/sample_recheck.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('all_selected_metrics_match',report['all_selected_metrics_match'])

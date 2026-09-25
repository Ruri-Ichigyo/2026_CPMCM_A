"""Standalone plan generator: input official JSON, output legal plan.

OpenAI Codex 辅助编写。Default portfolio mode includes official evaluation time.
"""
import argparse
import json
from pathlib import Path
import time
from cabp import Graph, build_plan
from official import CONFIG, evaluate, read_evaluation_config, read_scene_a_config
from full_suite import tensor_flow, make_plan, metrics, build_singlecore_plan
from run_experiment import save, validate_result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('graph',type=Path)
    parser.add_argument('--cores',type=int,choices=range(1,6),required=True)
    parser.add_argument('--problem',type=int,choices=[1,2,3],default=1)
    parser.add_argument('--mode',choices=['portfolio','cabp'],default='portfolio')
    parser.add_argument('--parts-factor',type=int,default=2)
    parser.add_argument('--seed',type=int,default=0)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    start=time.monotonic()
    raw=json.loads(args.graph.read_text(encoding='utf-8'))
    graph=Graph(raw)
    settings,scene=read_evaluation_config(str(CONFIG)),read_scene_a_config(str(CONFIG))
    plans={}
    for factor in ([1,2] if args.mode=='portfolio' else [args.parts_factor]):
        plan,audit=build_plan(graph,args.cores,seed=args.seed,parts_factor=factor,
                              capacity=settings['capacity'],bandwidth=settings['bandwidth'],
                              cross_wait=scene['task_cross_core_wait_cycles'],same_wait=scene['task_same_core_wait_cycles'])
        plans['cabp_N' if factor==1 else f'cabp_{factor}N']=plan
    if args.mode=='portfolio':
        flow=tensor_flow(raw,settings['bandwidth'])
        plans['topological64']=make_plan(flow,args.cores,64,'topological',settings['bandwidth'],
                                         scene['task_cross_core_wait_cycles'],scene['task_same_core_wait_cycles'])
    if args.cores==1:
        plans={'whole_graph':build_singlecore_plan(raw)}
    scores={}
    for name,plan in plans.items():
        try:
            result=evaluate(raw,plan,2 if args.problem==3 else args.problem)
            validate_result(result)
            scores[name]=dict(status='ok',**metrics(result))
        except Exception as exc:
            scores[name]=dict(status='error',error=str(exc))
    valid=[n for n in scores if scores[n]['status']=='ok']
    if not valid:
        raise RuntimeError(scores)
    best=min(valid,key=lambda n:(scores[n]['makespan_cycles'],scores[n]['extra_traffic_bytes'],n))
    save(args.output,plans[best])
    audit=dict(selected=best,problem=args.problem,cores=args.cores,scores=scores,seconds=time.monotonic()-start)
    if args.problem==3:
        result=evaluate(raw,plans[best],3)
        validate_result(result)
        audit['l2_same_plan']=metrics(result)
    save(args.output.with_suffix('.audit.json'),audit)
    print(json.dumps(audit,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()

"""Run unchanged official code in a chosen Python interpreter. Codex 辅助编写。"""
import argparse
import gzip
import json
from pathlib import Path
import time
from official import evaluate


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--graph',type=Path,required=True)
    parser.add_argument('--plan',type=Path)
    parser.add_argument('--problem',type=int,default=1)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    graph=json.loads(args.graph.read_text())
    plan=json.loads(args.plan.read_text()) if args.plan else None
    start=time.monotonic()
    result=evaluate(graph,plan,args.problem)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(args.output,'wt',encoding='utf-8') as stream:
        json.dump(result,stream,ensure_ascii=False,separators=(',',':'))
    print(json.dumps(dict(makespan=result['makespan'],seconds=time.monotonic()-start)),flush=True)


if __name__=='__main__':
    main()

"""Compare scored outputs of untouched official code across Python runtimes."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
from official import PROJECT, ATTACHMENT, REPO
from run_experiment import save

runtime=REPO/'runtime/pypy3.11-v7.3.20-linux64/bin/pypy3'
checks=[]
for plan in sorted((PROJECT/'code/outputs/final_pilot').glob('case_*/*cores/problem_1.plan.json')):
    case=plan.parent.parent.name
    cores=int(plan.parent.name.removesuffix('cores'))
    output=PROJECT/'code/outputs/interpreter_check'/case/f'{cores}cores.json.gz'
    run=subprocess.run([str(runtime),str(Path(__file__).with_name('evaluate_external.py')),
                        '--graph',str(ATTACHMENT/'data'/f'{case}.json'),'--plan',str(plan),
                        '--output',str(output)],capture_output=True,text=True,check=True)
    with gzip.open(plan.with_name('problem_1.result.json.gz'),'rt') as stream:
        original=json.load(stream)
    with gzip.open(output,'rt') as stream:
        alternate=json.load(stream)
    fields=['makespan','data_movement_bytes','memory_peak_by_core','per_core_timeline','task_dependencies']
    differences=[k for k in fields if original[k]!=alternate[k]]
    metadata_differences=[k for k in original if original[k]!=alternate[k]]
    checks.append(dict(case=case,cores=cores,scoring_fields_equal=not differences,
                       scoring_differences=differences,all_field_differences=metadata_differences,
                       runtime=json.loads(run.stdout)))
    print(case,cores,'MATCH' if not differences else differences,flush=True)
    save(PROJECT/'reports/interpreter_equivalence.json',dict(runtime=str(runtime),checks=checks,
                                                           all_scoring_fields_equal=all(c['scoring_fields_equal'] for c in checks),complete=len(checks)==50))
if not all(c['scoring_fields_equal'] for c in checks):
    raise SystemExit(2)

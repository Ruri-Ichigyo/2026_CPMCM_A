"""Run full_suite using PyPy for large problem-1 graphs, identical official code.

OpenAI Codex 辅助编写。No changes to evaluator source, graph or config.
Small graphs and problems 2/3 use the existing CPython evaluator.
"""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import time
import full_suite
from official import PROJECT, REPO
from run_experiment import save

PYPY=REPO/'runtime/pypy3.11-v7.3.20-linux64/bin/pypy3'
LOCAL_EVALUATE=full_suite.evaluate


def runtime_evaluate(graph,plan=None,problem=1):
    if problem!=1 or len(graph['ops'])<2000:
        return LOCAL_EVALUATE(graph,plan,problem)
    # Input copies are transient; persistent runtime receipt identifies plan and graph hashes.
    graph_bytes=json.dumps(graph,sort_keys=True,separators=(',',':')).encode()
    plan_bytes=json.dumps(plan,sort_keys=True,separators=(',',':')).encode()
    digest=hashlib.sha256(graph_bytes+b'\0'+plan_bytes).hexdigest()
    started=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='cabp-eval-') as temp:
        temp=Path(temp)
        (temp/'graph.json').write_bytes(graph_bytes)
        args=[str(PYPY),str(Path(__file__).with_name('evaluate_external.py')),
              '--graph',str(temp/'graph.json'),'--problem','1','--output',str(temp/'result.json.gz')]
        if plan is not None:
            (temp/'plan.json').write_bytes(plan_bytes)
            args += ['--plan',str(temp/'plan.json')]
        run=subprocess.run(args,capture_output=True,text=True)
        if run.returncode:
            raise RuntimeError(f'Official PyPy evaluation failed: {run.stderr[-12000:]}')
        with gzip.open(temp/'result.json.gz','rt',encoding='utf-8') as stream:
            result=json.load(stream)
    save(PROJECT/'code/outputs/runtime_receipts'/f'{digest}.json',dict(
        interpreter=str(PYPY),graph_sha256=hashlib.sha256(graph_bytes).hexdigest(),
        plan_sha256=hashlib.sha256(plan_bytes).hexdigest(),problem=1,
        makespan=result['makespan'],seconds=time.monotonic()-started,
        bridge_sha256=hashlib.sha256(Path(__file__).with_name('evaluate_external.py').read_bytes()).hexdigest(),
        driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    return result


# Applied at module import as multiprocessing spawn/forkserver imports __main__.
full_suite.evaluate=runtime_evaluate

if __name__=='__main__':
    verification=json.loads((PROJECT/'reports/interpreter_equivalence.json').read_text())
    if not verification.get('complete') or not verification['all_scoring_fields_equal']:
        raise RuntimeError('Complete interpreter equivalence checks first')
    save(PROJECT/'code/outputs/runtime_policy.json',dict(
        policy='PyPy for problem 1 with >=2000 original ops; CPython otherwise',
        official_source_unchanged=True,verification='reports/interpreter_equivalence.json',
        driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        interpreter_archive_sha256='1410db3a7ae47603e2b7cbfd7ff6390b891b2e041c9eb4f1599f333677bccb3e'))
    full_suite.main()

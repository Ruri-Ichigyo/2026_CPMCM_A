"""Run the current full suite with explicitly verified exact-plan cache reuse.

The solver and official evaluator are unchanged. Cache inputs must be full-suite
outputs with matching official-source, configuration and graph SHA-256 hashes.
Every reused plan must equal the newly generated plan. Without --cache-inputs,
only duplicate plans within this run are reused. --pypy uses the repository's
existing, previously verified large-graph evaluator bridge.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

import full_suite
from official import ATTACHMENT, CONFIG, PROJECT
from run_experiment import save

CACHE_ROOTS = []
CACHE_CASES = {}
OUTPUT = None


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_cache(root):
    manifest = json.loads((root / 'manifest.json').read_text())
    expected = {p.name: sha256(p) for p in (ATTACHMENT / 'code').glob('*.py')}
    if manifest['official_hashes'] != expected:
        raise ValueError(f'Official evaluator hash mismatch: {root}')
    if manifest['config_sha256'] != sha256(CONFIG):
        raise ValueError(f'Configuration hash mismatch: {root}')
    for case, digest in manifest['input_hashes'].items():
        if sha256(ATTACHMENT / 'data' / f'{case}.json') != digest:
            raise ValueError(f'Input hash mismatch: {root}/{case}')
    return dict(path=str(root), manifest_sha256=sha256(root / 'manifest.json'),
                verified_inputs=len(manifest['input_hashes']))


def exact_plan_cache(case, cores, problem, name, plan):
    # Search freshly completed candidate scores first, then verified old runs.
    for root in [OUTPUT, *CACHE_ROOTS]:
        if root != OUTPUT and case not in CACHE_CASES.get(root, set()):
            continue
        folder = root / case / f'{cores}cores' / 'candidates'
        for result_path in sorted(folder.glob(f'p{problem}_*.result.json.gz')):
            candidate = result_path.name[len(f'p{problem}_'):-len('.result.json.gz')]
            plan_path = folder / f'{candidate}.plan.json'
            receipt_path = folder / f'p{problem}_{candidate}.receipt.json'
            if not plan_path.exists() or not receipt_path.exists():
                continue
            receipt = json.loads(receipt_path.read_text())
            if receipt.get('status') != 'ok':
                continue
            if json.loads(plan_path.read_text()) == plan:
                return full_suite.load_result(result_path), str(result_path.resolve())
    return None, None


def configure():
    global CACHE_ROOTS, CACHE_CASES, OUTPUT
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--cache-inputs', nargs='*', type=Path, default=[])
    parser.add_argument('--pypy', action='store_true')
    if __name__ == '__main__':
        os.environ['CABP_VERIFIED_SUITE_ARGS'] = json.dumps(sys.argv[1:])
    custom, remaining = parser.parse_known_args(json.loads(os.environ['CABP_VERIFIED_SUITE_ARGS']))
    base = argparse.ArgumentParser(add_help=False)
    base.add_argument('--output', type=Path, required=True)
    base.add_argument('--resume', action='store_true')
    suite, _ = base.parse_known_args(remaining)
    OUTPUT = suite.output.resolve()
    CACHE_ROOTS = [p.resolve() for p in custom.cache_inputs]
    verified = [verify_cache(p) for p in CACHE_ROOTS]
    CACHE_CASES = {p: set(json.loads((p / 'manifest.json').read_text())['input_hashes'])
                   for p in CACHE_ROOTS}
    if custom.pypy:
        import run_accelerated
        proof = PROJECT / 'reports/interpreter_equivalence.json'
        verification = json.loads(proof.read_text())
        if not verification.get('complete') or not verification['all_scoring_fields_equal']:
            raise ValueError('Complete interpreter equivalence verification required')
        if not run_accelerated.PYPY.is_file():
            raise ValueError('PyPy runtime is missing')
    full_suite.known_cache = exact_plan_cache
    # Forkserver workers import this module as __mp_main__; initialize there too.
    sys.argv = [sys.argv[0], *remaining]
    if __name__ == '__main__':
        policy = dict(cache_inputs=verified,
                      reuse='Exact plan equality; same official source, config and input hashes',
                      interpreter_policy='PyPy for problem 1 with >=2000 ops; CPython otherwise'
                      if custom.pypy else 'CPython',
                      driver_sha256=sha256(Path(__file__)))
        policy_path = OUTPUT.parent / (OUTPUT.name + '_execution_policy.json')
        if suite.resume and policy_path.exists():
            if json.loads(policy_path.read_text()) != policy:
                raise ValueError('Execution policy mismatch')
        save(policy_path, policy)


if __name__ in ('__main__', '__mp_main__'):
    configure()
    if __name__ == '__main__':
        full_suite.main()

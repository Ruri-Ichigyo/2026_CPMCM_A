"""Drive ccis_official.py over official cases x core counts, fault-tolerant, resumable."""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / '00_problem' / 'official_attachment' / 'data'
OUT = HERE.parent / 'results' / 'ccis_real'
OUT.mkdir(parents=True, exist_ok=True)

CASES = [f'case_{i:03d}' for i in range(1, 11)]
CORES = [2, 3, 4, 5]

log = (OUT / 'driver.log').open('a', encoding='utf-8')


def logln(msg):
    print(msg, flush=True)
    log.write(msg + '\n')
    log.flush()


for case in CASES:
    for cores in CORES:
        out = OUT / f'{case}_{cores}cores.json'
        if out.exists():
            logln(f'SKIP {case} {cores}cores (exists)')
            continue
        started = time.monotonic()
        proc = subprocess.run(
            [sys.executable, str(HERE / 'ccis_official.py'),
             str(DATA / f'{case}.json'), '--cores', str(cores), '--output', str(out)],
            capture_output=True, text=True, timeout=7200)
        elapsed = time.monotonic() - started
        if proc.returncode == 0:
            payload = json.loads(proc.stdout.strip().splitlines()[-1])
            logln(f"OK   {case} {cores}cores makespan={payload['official_makespan_cycles']} "
                  f"clusters={payload['ccis']['clusters']} {elapsed:.1f}s")
        else:
            err = (proc.stderr or '').strip().splitlines()
            logln(f"FAIL {case} {cores}cores {elapsed:.1f}s :: {err[-1] if err else 'no stderr'}")
            (OUT / f'{case}_{cores}cores.error.txt').write_text(
                proc.stderr or '', encoding='utf-8')
logln('DRIVER DONE')

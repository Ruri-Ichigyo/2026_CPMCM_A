"""Summarize CCIS real-case runs against topological / DNS / CABP baselines."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]                       # 04_solution
OUT = HERE.parent / 'results' / 'ccis_real'
CASES = [f'case_{i:03d}' for i in range(1, 11)]
CORES = [2, 3, 4, 5]


def load_baselines():
    """topological + CABP from all_cases.csv (official evaluator, same config)."""
    topo, cabp = {}, {}
    for row in csv.DictReader((HERE.parent / 'reports' / 'all_cases.csv').open(encoding='utf-8-sig')):
        key = (row['case'], int(row['cores']))
        if row['topological_cycles'] and key not in topo:
            topo[key] = int(row['topological_cycles'])
        if row['makespan_cycles'] and row['selected_candidate'].startswith('cabp'):
            ms = int(row['makespan_cycles'])
            cabp[key] = min(cabp.get(key, ms), ms)
    return topo, cabp


def load_dns():
    dns = {}
    phase0 = REPO / 'phase0_dns' / 'results' / 'phase0_official'
    for case in CASES:
        for c in CORES:
            p = phase0 / case / f'dns_velocity_{c}cores.result.json'
            if p.exists():
                dns[(case, c)] = json.loads(p.read_text())['makespan']
    return dns


def main():
    topo, cabp = load_baselines()
    dns = load_dns()
    ccis, meta = {}, {}
    for p in sorted(OUT.glob('case_*_?cores.json')):
        d = json.loads(p.read_text())
        key = (d['case'], d['cores'])
        ccis[key] = d['official_makespan_cycles']
        meta[key] = d['ccis']

    lines = ['case,cores,topological,ccis,ccis_vs_topo_pct,dns,cabp,clusters,ccis_est,ccis_seconds']
    print(lines[0])
    per_core = {c: [] for c in CORES}
    for case in CASES:
        for c in CORES:
            key = (case, c)
            t = topo.get(key)
            x = ccis.get(key)
            if t is None or x is None:
                row = f'{case},{c},{t or ""},{x or ""},MISSING,,,,,'
                print(row); lines.append(row)
                continue
            imp = (t - x) / t * 100
            per_core[c].append(imp)
            m = meta[key]
            row = (f'{case},{c},{t},{x},{imp:.3f},{dns.get(key, "")},{cabp.get(key, "")},'
                   f'{m["clusters"]},{m["ccis_makespan_cycles"]:.0f},{m["ccis_seconds"]:.2f}')
            print(row); lines.append(row)
    (OUT / 'summary.csv').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'\nwritten: {OUT / "summary.csv"}')

    print()
    print('core,avg_improvement_pct,win,tie,loss')
    for c in CORES:
        vals = per_core[c]
        if not vals:
            continue
        win = sum(v > 1e-9 for v in vals)
        tie = sum(abs(v) <= 1e-9 for v in vals)
        loss = sum(v < -1e-9 for v in vals)
        print(f'{c},{sum(vals)/len(vals):.3f},{win}/{tie}/{loss}')

    # worst / best cases at 4 cores for the report
    print()
    print('worst-best at 4 cores:')
    rows = []
    for case in CASES:
        t, x = topo.get((case, 4)), ccis.get((case, 4))
        if t and x:
            rows.append(((t - x) / t * 100, case, t, x))
    for imp, case, t, x in sorted(rows):
        print(f'  {case}: {imp:+.2f}%  (topo {t} -> ccis {x})')


if __name__ == '__main__':
    main()

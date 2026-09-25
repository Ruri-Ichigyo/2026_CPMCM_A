"""Analyze the validation-set stage1 run (cases 11-100).

Reports:
1. portfolio delta (fresh baseline trio vs expanded), per core + overall
2. lean-8 recommended set vs full 18-candidate set (does lean capture all gains?)
3. headline metric: mean reduction vs topological64, old vs new (comparable to
   the frozen +42.57% delivery number)
4. drift: fresh baseline makespans vs frozen delivery all_cases.csv
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'outputs' / 'stage1_pilot'
LEAN8 = {'cabp_N', 'cabp_2N', 'topological64', 'cabp_3N',
         'cabp_2N_i3', 'cabp_2N_i10', 'cabp_2N_s2', 'topo_48'}
BASE3 = {'cabp_N', 'cabp_2N', 'topological64'}


def best(scores, keys):
    valid = {k: v for k, v in scores.items() if k in keys and v is not None}
    if not valid:
        return None
    return min(valid.values())


def load_frozen():
    frozen = {}
    main_reports = HERE.parent / 'reports' / 'all_cases.csv'
    if not main_reports.exists():
        return frozen
    for row in csv.DictReader(main_reports.open(encoding='utf-8-sig')):
        if row['problem'] != '1':
            continue
        key = (row['case'], int(row['cores']))
        if row['selected_candidate'].startswith('cabp') and row['makespan_cycles']:
            ms = int(row['makespan_cycles'])
            frozen[key] = min(frozen.get(key, ms), ms)
    return frozen


def main():
    frozen = load_frozen()
    groups = {}
    for p in OUT.glob('case_*/*/completed.json'):
        case_no = int(p.parts[-3].split('_')[1])
        if case_no < 11:
            continue  # validation set only (11-100)
        rows = groups.setdefault(int(p.parts[-2][:-5]), [])
        rows.append(json.loads(p.read_text()))

    all_deltas, lean_misses = [], 0
    print('cores  groups  mean_delta  improved  regressed  old_red_vs_topo  new_red_vs_topo  '
          'lean8_vs_full18  drift_old_vs_frozen')
    for core in sorted(groups):
        rows = groups[core]
        deltas, reds_old, reds_new, drifts, lean_flags = [], [], [], [], []
        for r in rows:
            scores = r['all_scores']
            old = best(scores, BASE3)
            new = best(scores, scores.keys())
            lean = best(scores, LEAN8)
            topo = scores.get('topological64')
            if not (old and new and topo):
                continue
            deltas.append((old - new) / old * 100)
            reds_old.append((topo - old) / topo * 100)
            reds_new.append((topo - new) / topo * 100)
            lean_flags.append(lean == new)
            frozen_ms = frozen.get((r['case'], core))
            if frozen_ms:
                drifts.append((frozen_ms - old) / frozen_ms * 100)
        n = len(rows)
        lean_misses += sum(1 for f in lean_flags if not f)
        all_deltas += deltas
        print(f'{core:5d}  {n:6d}  {sum(deltas)/n:+9.3f}%  {sum(d > 1e-9 for d in deltas):8d}  '
              f'{sum(d < -1e-9 for d in deltas):9d}  {sum(reds_old)/n:+13.3f}%  '
              f'{sum(reds_new)/n:+13.3f}%  {sum(lean_flags)/n:12.3f}  '
              f'{(sum(drifts)/len(drifts) if drifts else float("nan")):+9.3f}%')

    n = len(all_deltas)
    print(f'\nALL    {n:6d}  mean_delta {sum(all_deltas)/n:+.3f}%  '
          f'improved {sum(d > 1e-9 for d in all_deltas)}  '
          f'regressed {sum(d < -1e-9 for d in all_deltas)}')
    print(f'lean-8 captures {1 - lean_misses / n:.1%} of groups exactly '
          f'({lean_misses} groups where full-18 finds strictly better)')

    # per-candidate wins across the whole validation set
    wins = {}
    for rows in groups.values():
        for r in rows:
            wins[r['new_portfolio_best']] = wins.get(r['new_portfolio_best'], 0) + 1
    print('\nwinner counts (top 10):')
    for k, v in sorted(wins.items(), key=lambda x: -x[1])[:10]:
        print(f'  {k:14s} {v}')


if __name__ == '__main__':
    main()

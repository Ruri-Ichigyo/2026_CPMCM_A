"""Aggregate stage1_pilot results: portfolio delta + per-candidate value."""
import json
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'outputs' / 'stage1_pilot'
BASELINE = {'cabp_N', 'cabp_2N', 'topological64'}


def main(core=4):
    rows = []
    for d in sorted(OUT.glob(f'case_*/{core}cores/completed.json')):
        rows.append(json.loads(d.read_text()))
    if not rows:
        print(f'no completed groups for {core} cores')
        return

    print(f'=== portfolio delta ({core} cores, official evaluator, problem 1) ===')
    print('case      old_best  cand            new_best  cand            delta%')
    deltas, wins, losses, ties = [], 0, 0, 0
    winner_counts = Counter()
    for r in sorted(rows, key=lambda r: r['case']):
        old, new = r['old_makespan_cycles'], r['new_makespan_cycles']
        d = (old - new) / old * 100
        deltas.append(d)
        wins += new < old; losses += new > old; ties += new == old
        winner_counts[r['new_portfolio_best']] += 1
        print(f"{r['case']}  {old:8d}  {r['old_portfolio_best']:14s}  {new:8d}  "
              f"{r['new_portfolio_best']:14s}  {d:+.2f}%")
    n = len(rows)
    print(f'\nmean delta {sum(deltas)/n:+.3f}%  improved {wins}/{n}  tied {ties}  regressed {losses}  '
          f'(regression impossible unless a baseline candidate failed)')

    print('\n=== which candidates carry the new portfolio ===')
    for k, v in winner_counts.most_common():
        tag = '(baseline)' if k in BASELINE else '(NEW)'
        print(f'  {k:14s} {tag:10s} {v}/{n}')

    print('\n=== per-candidate mean makespan & best-case contribution ===')
    stats = {}
    for r in rows:
        for k, ms in r['all_scores'].items():
            if ms is None:
                continue
            stats.setdefault(k, []).append(ms)
    for k, vals in sorted(stats.items(), key=lambda x: sum(x[1]) / len(x[1])):
        best_count = sum(1 for r in rows if r['all_scores'].get(r['new_portfolio_best']) is not None
                         and r['all_scores'][k] == min(v for v in r['all_scores'].values() if v is not None))
        print(f'  {k:14s} mean={sum(vals)/len(vals):10.0f}  min={min(vals):9.0f}  '
              f'n={len(vals):2d}  group_best={best_count}')
    errs = {r['case']: r['errors'] for r in rows if r['errors']}
    if errs:
        print('\nerrors:', json.dumps(errs, ensure_ascii=False)[:400])


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        total_deltas = []
        for core in (2, 3, 4, 5):
            main(core)
            print()
        print('==== all cores combined ====')
        rows = [json.loads(p.read_text())
                for p in sorted(OUT.glob('case_*/*/completed.json'))]
        deltas = [(r['old_makespan_cycles'] - r['new_makespan_cycles'])
                  / r['old_makespan_cycles'] * 100 for r in rows]
        wins = sum(d > 1e-9 for d in deltas)
        print(f'groups={len(rows)}  mean_delta={sum(deltas)/len(deltas):+.3f}%  '
              f'improved={wins}  regressed={sum(d < -1e-9 for d in deltas)}')
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)

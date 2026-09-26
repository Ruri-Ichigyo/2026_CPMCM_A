"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

把某一运行批次的官方记录重算为论文用数据表（唯一数据来源：`--run-dir`）。

输入（`03_implementation/cabp/reports/latest_20260926/`）：
  all_cases.csv（1500 条最终记录）、candidate_scores_p{1,2,3}.csv（候选评分）、
  aggregate.csv（批次自带汇总，用于交叉核对）
输出（`04_delivery/paper/data/`）：
  per_case_verified.csv、recomputed_aggregate.json、paper_tables.csv、l2_tables.csv、
  l2_slower_cases.csv、candidate_tables.csv、selection_shares.csv

所有数值由逐例记录现算，不抄批次汇总；并用批次 `aggregate.csv` 反查一致性。
"""
from pathlib import Path
import argparse, collections, csv, json, math, statistics as st

P = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument('--run-dir', type=Path, default=P.parent.parent / '03_implementation/cabp/reports/latest_20260926')
args = ap.parse_args()
SRC, OUT = args.run_dir.resolve(), P / 'data'
NUM = {'cores', 'problem', 'makespan_cycles', 'extra_traffic_bytes', 'scheduled_copy_bytes',
       'spill_bytes', 'peak_L1_bytes', 'peak_UB_bytes', 'official_singlecore_cycles',
       'topological_cycles', 'cache_hit_rate', 'speedup_vs_official_singlecore',
       'reduction_vs_topological_pct', 'l2_speedup_same_plan'}
FIELDS = ['cache_hit_rate', 'case', 'cores', 'extra_traffic_bytes', 'l2_speedup_same_plan',
          'makespan_cycles', 'official_singlecore_cycles', 'peak_L1_bytes', 'peak_UB_bytes',
          'problem', 'reduction_vs_topological_pct', 'scheduled_copy_bytes', 'selected_candidate',
          'speedup_vs_official_singlecore', 'spill_bytes', 'topological_cycles']
errors = []

def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in list(r.items()):
            if v is None or v == '':
                r[k] = None
            elif k in NUM:
                r[k] = float(v) if any(c in v.lower() for c in '.e') else int(v)
    return rows

def write_csv(name, rows, fields=None):
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with (OUT / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)

def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n')

rows = read_csv(SRC / 'all_cases.csv')
receipts = []
for p in (1, 2, 3):
    receipts += read_csv(SRC / f'candidate_scores_p{p}.csv')
idx = {(r['case'], r['cores'], r['problem']): r for r in rows}
cidx = {(r['case'], r['cores'], r['problem'], r['candidate']): r for r in receipts}
expected = {(f'case_{i:03d}', c, p) for i in range(1, 101) for c in range(1, 6) for p in (1, 2, 3)}
assert set(idx) == expected and len(rows) == 1500, '最终记录覆盖/重复'
assert all(r['status'] == 'ok' for r in receipts), '候选评分存在失败状态'
print(f'逐例记录 {len(rows)} 条，候选评分 {len(receipts)} 条')

per_case = []
for r in sorted(rows, key=lambda x: (x['case'], x['problem'], x['cores'])):
    rec = {k: r.get(k) for k in FIELDS}
    per_case.append(rec)
    assert math.isclose(r['speedup_vs_official_singlecore'],
                      r['official_singlecore_cycles'] / r['makespan_cycles'], rel_tol=1e-9), f"speedup {r['case']}"
    assert 0 <= (r['cache_hit_rate'] or 0) <= 1, f"hit rate {r['case']}"
    if r['problem'] in (1, 2) and r['cores'] > 1:
        assert math.isclose(r['reduction_vs_topological_pct'],
                          100 * (1 - r['makespan_cycles'] / r['topological_cycles']), rel_tol=1e-9), f"reduction {r['case']}"
        key = (r['case'], r['cores'], r['problem'])
        for n in ['cabp_N', 'cabp_2N', 'topological64']:
            assert (*key, n) in cidx, f"候选缺失 {key} {n}"
        pool = [k[3] for k in cidx if k[:3] == key and cidx[k]['status'] == 'ok']
        best = min(pool, key=lambda n: (cidx[(*key, n)]['makespan_cycles'],
                                        cidx[(*key, n)]['extra_traffic_bytes'], n))
        assert best == r['selected_candidate'], f"选优/平局规则 {r['case']} {r['cores']} {r['problem']}"
        assert len(pool) == int(r['evaluated_candidates']), f"候选计数 {key}"
    if r['problem'] == 3:
        prev = idx[(r['case'], r['cores'], 2)]
        assert prev['selected_candidate'] == r['selected_candidate'], f"L2 沿用方案 {r['case']}"
        assert math.isclose(r['l2_speedup_same_plan'], prev['makespan_cycles'] / r['makespan_cycles'], rel_tol=1e-9), f"L2 比值 {r['case']}"
write_csv('per_case_verified.csv', per_case, FIELDS)

def group_of(case, group):
    return group == 'all' or (int(case[-3:]) <= 10) == (group == 'calibration_001_010')

aggregates, tables = [], []
for group in ['all', 'calibration_001_010', 'validation_011_100']:
    for p in (1, 2, 3):
        for c in range(1, 6):
            sample = [r for r in rows if r['problem'] == p and r['cores'] == c and group_of(r['case'], group)]
            v = dict(group=group, problem=p, cores=c, cases=len(sample),
                     mean_speedup=st.mean(r['speedup_vs_official_singlecore'] for r in sample),
                     mean_makespan_cycles=st.mean(r['makespan_cycles'] for r in sample),
                     mean_extra_traffic_bytes=st.mean(r['extra_traffic_bytes'] for r in sample),
                     selected_candidates=dict(collections.Counter(r['selected_candidate'] for r in sample)))
            if p in (1, 2) and c > 1:
                gains = [r['reduction_vs_topological_pct'] for r in sample]
                v.update(mean_reduction_pct=st.mean(gains), wins=sum(x > 1e-9 for x in gains),
                         ties=sum(abs(x) <= 1e-9 for x in gains), losses=sum(x < -1e-9 for x in gains))
            if p == 3:
                v.update(mean_l2_speedup=st.mean(r['l2_speedup_same_plan'] for r in sample),
                         mean_cache_hit_rate=st.mean(r['cache_hit_rate'] for r in sample),
                         l2_slower_cases=sum(r['l2_speedup_same_plan'] < 1 for r in sample))
            aggregates.append(v)
            tables.append(dict(group=group, problem=p, cores=c, cases=len(sample),
                               mean_speedup=v['mean_speedup'], mean_makespan_cycles=v['mean_makespan_cycles'],
                               mean_extra_traffic_bytes=v['mean_extra_traffic_bytes'],
                               mean_reduction_pct=v.get('mean_reduction_pct', ''),
                               wins=v.get('wins', ''), ties=v.get('ties', ''), losses=v.get('losses', ''),
                               mean_l2_speedup=v.get('mean_l2_speedup', ''),
                               mean_cache_hit_rate=v.get('mean_cache_hit_rate', ''),
                               l2_slower_cases=v.get('l2_slower_cases', '')))
write_json('recomputed_aggregate.json', aggregates)
write_csv('paper_tables.csv', tables)

broadcast = read_csv(SRC / 'aggregate.csv')
byk = {(int(a['problem']), int(a['cores'])): a for a in broadcast}
for a in aggregates:
    if a['group'] != 'all':
        continue
    b = byk[(a['problem'], a['cores'])]
    assert math.isclose(a['mean_speedup'], float(b['mean_speedup_vs_singlecore']), rel_tol=1e-9), f"speedup 交叉核对 p{a['problem']} c{a['cores']}"
    if a['problem'] in (1, 2) and a['cores'] > 1:
        assert math.isclose(a['mean_reduction_pct'], float(b['mean_reduction_vs_topological_pct']), rel_tol=1e-9), f"reduction 交叉核对 p{a['problem']} c{a['cores']}"
print('全量汇总与批次 aggregate.csv 交叉核对通过')

l2_rows, slower = [], []
for c in range(1, 6):
    sample = [r for r in rows if r['problem'] == 3 and r['cores'] == c]
    l2_rows.append(dict(cores=c, mean_l2_speedup=st.mean(r['l2_speedup_same_plan'] for r in sample),
                        mean_l2_no_l2_makespan_ratio=st.mean(1 / r['l2_speedup_same_plan'] for r in sample),
                        mean_cache_hit_rate=st.mean(r['cache_hit_rate'] for r in sample),
                        slower_count=sum(r['l2_speedup_same_plan'] < 1 for r in sample)))
    for r in sample:
        if r['l2_speedup_same_plan'] < 1:
            prev = idx[(r['case'], c, 2)]
            slower.append(dict(case=r['case'], cores=c, no_l2_cycles=prev['makespan_cycles'],
                               l2_cycles=r['makespan_cycles'], l2_speedup=r['l2_speedup_same_plan'],
                               cache_hit_rate=r['cache_hit_rate']))
write_csv('l2_tables.csv', l2_rows)
write_csv('l2_slower_cases.csv', slower)
print(f'L2 统计：{len(slower)} 个退化组合，涉及 {len({r["case"] for r in slower})} 个算例')

cand, shares = [], []
for group in ['all', 'calibration_001_010', 'validation_011_100']:
    for p in (1, 2):
        for c in range(2, 6):
            for name in ['cabp_N', 'cabp_2N']:
                sample = [r for r in receipts if r['problem'] == p and r['cores'] == c and r['candidate'] == name
                          and group_of(r['case'], group)]
                gains = [100 * (1 - r['makespan_cycles'] / cidx[(r['case'], c, p, 'topological64')]['makespan_cycles'])
                         for r in sample if r['status'] == 'ok']
                cand.append(dict(group=group, problem=p, cores=c, candidate=name, evaluated=len(sample),
                                 feasible=sum(r['status'] == 'ok' for r in sample), comparable=len(gains),
                                 mean_reduction_pct=st.mean(gains), wins=sum(v > 1e-9 for v in gains),
                                 ties=sum(abs(v) <= 1e-9 for v in gains), losses=sum(v < -1e-9 for v in gains)))
write_csv('candidate_tables.csv', cand)

for group in ['all', 'calibration_001_010', 'validation_011_100']:
    for p in (1, 2, 3):
        for c in range(1, 6):
            sample = [r for r in rows if r['problem'] == p and r['cores'] == c and group_of(r['case'], group)]
            counts = collections.Counter(r['selected_candidate'] for r in sample)
            for name, n in sorted(counts.items()):
                shares.append(dict(group=group, problem=p, cores=c, candidate=name, count=n, share=n / len(sample)))
write_csv('selection_shares.csv', shares)

summary = {'source': str(SRC.relative_to(P.parent.parent)), 'rows': len(rows), 'candidates': len(receipts),
           'l2_slower_pairs': len(slower), 'l2_slower_cases': len({r['case'] for r in slower})}
(P / 'data/rebuild_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
print('写出：', ', '.join(sorted(p.name for p in OUT.glob('*') if p.suffix in {'.csv', '.json'})))

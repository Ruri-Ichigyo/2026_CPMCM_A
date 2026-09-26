"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。
"""
"""Read-only CABP evidence audit; stdlib only. OpenAI Codex assisted.

Run from any directory: python3 paper/scripts/verify_evidence.py
This verifies submitted tables, not the missing full official execution traces.
"""
from pathlib import Path
import collections
import csv
import gzip
import hashlib
import json
import math
import statistics as st

PAPER = Path(__file__).resolve().parents[1]
BASE = PAPER.parent
REPO = BASE / 'evidence/cabp-results-delivery'
CABP = REPO / '03_CABP新方案'
OUT = PAPER / 'data'
OUT.mkdir(exist_ok=True)
errors = []


def check(ok, label):
    if not ok:
        errors.append(label)


def equal(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-9)
    return a == b


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    numeric = {'cores','problem','makespan_cycles','extra_traffic_bytes',
               'scheduled_copy_bytes','spill_bytes','peak_L1_bytes','peak_UB_bytes',
               'official_singlecore_cycles','topological_cycles','cache_hit_rate',
               'speedup_vs_official_singlecore','reduction_vs_topological_pct',
               'l2_speedup_same_plan','seconds'}
    for r in rows:
        for k, v in r.items():
            if not v:
                r[k] = None
            elif k in numeric:
                r[k] = float(v) if any(c in v.lower() for c in '.e') else int(v)
    return rows


def save(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n')


def write_csv(name, rows):
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with (OUT/name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)


rows = read_csv(CABP/'reports/all_cases.csv')
receipts = read_csv(CABP/'reports/candidate_scores.csv')
idx = {(r['case'],r['cores'],r['problem']): r for r in rows}
cidx = {(r['case'],r['cores'],r['problem'],r['candidate']):r for r in receipts}
expected = {(f'case_{i:03d}',c,p) for i in range(1,101) for c in range(1,6) for p in (1,2,3)}
check(set(idx)==expected and len(rows)==1500, 'final row coverage/duplicates')
check(len(cidx)==len(receipts)==3100, 'candidate record count/duplicates')
check(all(r['status']=='ok' for r in receipts), 'candidate error status')
source_bytes = gzip.decompress((CABP/'figures/source_data.json.gz').read_bytes())
source = json.loads(source_bytes)
sidx = {(r['case'],r['cores'],r['problem']):r for r in source['final_results']}
check(set(sidx)==expected and len(source['final_results'])==1500, 'figure source coverage')
for key, r in idx.items():
    for k,v in r.items():
        check(equal(v,sidx[key].get(k)), f'CSV/figure row {key} {k}')
    check(r['peak_L1_bytes']<=524288 and r['peak_UB_bytes']<=131072, f'peak {key}')
    check(equal(r['speedup_vs_official_singlecore'],r['official_singlecore_cycles']/r['makespan_cycles']),f'speedup {key}')
    check(r['official_singlecore_cycles']==idx[r['case'],1,1]['makespan_cycles'],f'baseline {key}')
    selected=cidx.get((*key,r['selected_candidate']))
    check(selected is not None, f'selected candidate missing {key}')
    if selected:
        for k in ['makespan_cycles','extra_traffic_bytes','scheduled_copy_bytes','spill_bytes','peak_L1_bytes','peak_UB_bytes','cache_hit_rate']:
            check(equal(r[k],selected[k]),f'selection metrics {key} {k}')
    if r['problem'] in (1,2):
        names=['whole_graph'] if r['cores']==1 else ['cabp_N','cabp_2N','topological64']
        check(all((*key,n) in cidx for n in names), f'candidate coverage {key}')
        best=min(names,key=lambda n:(cidx[*key,n]['makespan_cycles'],cidx[*key,n]['extra_traffic_bytes'],n))
        check(best==r['selected_candidate'],f'selection/tiebreak {key}')
        if r['cores']>1:
            baseline=cidx[*key,'topological64']['makespan_cycles']
            check(baseline==r['topological_cycles'],f'topological baseline {key}')
            check(equal(r['reduction_vs_topological_pct'],100*(1-r['makespan_cycles']/baseline)),f'reduction {key}')
    else:
        b=idx[r['case'],r['cores'],2]
        check(b['selected_candidate']==r['selected_candidate'],f'L2 selected name {key}')
        check(equal(r['l2_speedup_same_plan'],b['makespan_cycles']/r['makespan_cycles']),f'L2 ratio {key}')
        check(0<=r['cache_hit_rate']<=1,f'L2 hit rate range {key}')

aggregates=json.loads((CABP/'reports/aggregate.json').read_text())
check(aggregates==source['aggregates'],'aggregate vs figure aggregate')
recomputed=[]
for a in aggregates:
    group,p,c=a['group'],a['problem'],a['cores']
    sample=[r for r in rows if r['problem']==p and r['cores']==c and
            (group=='all' or (int(r['case'][-3:])<=10)==(group=='calibration_001_010'))]
    v=dict(group=group,problem=p,cores=c,cases=len(sample),
           mean_speedup=st.mean(r['speedup_vs_official_singlecore'] for r in sample),
           mean_makespan_cycles=st.mean(r['makespan_cycles'] for r in sample),
           mean_extra_traffic_bytes=st.mean(r['extra_traffic_bytes'] for r in sample),
           selected_candidates=dict(collections.Counter(r['selected_candidate'] for r in sample)))
    if p in (1,2) and c>1:
        gains=[r['reduction_vs_topological_pct'] for r in sample]
        v.update(mean_reduction_pct=st.mean(gains),wins=sum(x>1e-9 for x in gains),ties=sum(abs(x)<=1e-9 for x in gains),losses=sum(x< -1e-9 for x in gains))
    if p==3:
        v.update(mean_l2_speedup=st.mean(r['l2_speedup_same_plan'] for r in sample),
                 mean_cache_hit_rate=st.mean(r['cache_hit_rate'] for r in sample),
                 l2_slower_cases=sum(r['l2_speedup_same_plan']<1 for r in sample))
    check(set(a)==set(v),f'aggregate keys {group,p,c}')
    for k in a:check(equal(a[k],v.get(k)),f'aggregate {group,p,c} {k}')
    recomputed.append(v)

candidate_stats=[]
for group in ['all','calibration_001_010','validation_011_100']:
    for p in (1,2):
        for c in range(2,6):
            for name in ['cabp_N','cabp_2N']:
                sample=[r for r in receipts if r['problem']==p and r['cores']==c and r['candidate']==name and (group=='all' or (int(r['case'][-3:])<=10)==(group=='calibration_001_010'))]
                vals=[100*(1-r['makespan_cycles']/cidx[r['case'],c,p,'topological64']['makespan_cycles']) for r in sample if r['status']=='ok']
                candidate_stats.append(dict(group=group,problem=p,cores=c,candidate=name,evaluated=len(sample),feasible=sum(r['status']=='ok' for r in sample),comparable=len(vals),mean_reduction_pct=st.mean(vals),wins=sum(v>1e-9 for v in vals),ties=sum(abs(v)<=1e-9 for v in vals),losses=sum(v< -1e-9 for v in vals)))
for a in json.loads((CABP/'reports/candidate_aggregate.json').read_text()):
    b=next(r for r in candidate_stats if r['group']=='all' and all(r[k]==a[k] for k in ['problem','cores','candidate']))
    for k in a:check(equal(a[k],b[k]),f'candidate aggregate {a["problem"],a["cores"],a["candidate"]} {k}')

official=BASE/'official'
old=REPO/'02_Phase0_DNS失败/official/attachment'
official_comparison=[]
for p in sorted(official.rglob('*')):
    if p.is_file() and '__pycache__' not in p.parts:
        other=old/p.relative_to(official)
        same=other.exists() and p.read_bytes()==other.read_bytes()
        check(same,f'official file {p.relative_to(official)}')
        official_comparison.append(dict(path=str(p.relative_to(official)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),identical=same))
original_copy={}
for path in sorted((official/'data').glob('case_*.json')):
    graph=json.loads(path.read_text())
    sizes={t['id']:t['size'] for t in graph['tensors']}
    types={o['id']:o['op'] for o in graph['ops']}
    total=0
    for e in graph['edges']:
        a,b=e['source'],e['target']
        if types.get(a)=='COPY_IN' and b in sizes:total+=sizes[b]
        if types.get(b)=='COPY_OUT' and a in sizes:total+=sizes[a]
    original_copy[path.stem]=total
for r in rows+receipts:
    check(r['scheduled_copy_bytes']-r['extra_traffic_bytes']==original_copy[r['case']],f'original traffic conservation {r["case"],r["cores"],r["problem"]}')
manifest_checks=[]
for batch in ['final_pilot','full_validation']:
    m=json.loads((CABP/'code/outputs'/batch/'manifest.json').read_text())
    candidates=[('config',official/'data/config.txt',m['config_sha256'])]
    candidates += [('code/'+n,CABP/'code'/n,h) for n,h in m['code_hashes'].items()]
    candidates += [('official/'+n,official/'code'/n,h) for n,h in m['official_hashes'].items()]
    candidates += [('input/'+n,official/'data'/f'{n}.json',h) for n,h in m['input_hashes'].items()]
    for name,path,want in candidates:
        ok=path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==want
        check(ok,f'manifest {batch} {name}')
        manifest_checks.append(dict(batch=batch,file=name,matched=ok))

merge=json.loads((CABP/'reports/merge_audit.json').read_text())
check(merge['accepted']==sum(e['accepted'] for e in merge['events']),'merge accepted count')
check(merge['reasons']==dict(collections.Counter(e['reason'] for e in merge['events'])),'merge reasons')
record=json.loads((CABP/'figures/generation_record.json').read_text())
check(record['source_sha256']==hashlib.sha256(source_bytes).hexdigest(),'figure decompressed source hash')
equivalence=json.loads((CABP/'reports/interpreter_equivalence.json').read_text())
check(len(equivalence['checks'])==50 and all(c['scoring_fields_equal'] for c in equivalence['checks']),'reported interpreter checks')

l2=[]
for c in range(1,6):
    sample=[r for r in rows if r['problem']==3 and r['cores']==c]
    l2.append(dict(cores=c,mean_l2_speedup=st.mean(r['l2_speedup_same_plan'] for r in sample),
                   mean_l2_no_l2_makespan_ratio=st.mean(1/r['l2_speedup_same_plan'] for r in sample),
                   mean_cache_hit_rate=st.mean(r['cache_hit_rate'] for r in sample),
                   slower_count=sum(r['l2_speedup_same_plan']<1 for r in sample)))
slower=[dict(case=r['case'],cores=r['cores'],no_l2_cycles=idx[r['case'],r['cores'],2]['makespan_cycles'],l2_cycles=r['makespan_cycles'],l2_speedup=r['l2_speedup_same_plan'],cache_hit_rate=r['cache_hit_rate']) for r in rows if r['problem']==3 and r['l2_speedup_same_plan']<1]
selection=[dict(group=a['group'],problem=a['problem'],cores=a['cores'],candidate=n,count=k,share=k/a['cases']) for a in recomputed if a['problem'] in (1,2) for n,k in a['selected_candidates'].items()]
write_csv('paper_tables.csv',[{k:v for k,v in a.items() if k!='selected_candidates'} for a in recomputed])
write_csv('candidate_tables.csv',candidate_stats)
write_csv('selection_shares.csv',selection)
write_csv('l2_tables.csv',l2)
write_csv('l2_slower_cases.csv',slower)
write_csv('per_case_verified.csv',rows)
save('recomputed_aggregate.json',recomputed)
save('source_hashes.json',official_comparison)
save('manifest_checks.json',manifest_checks)
report=dict(final_rows=len(rows),expected_final_combinations=len(expected),candidate_rows=len(receipts),
            aggregate_groups_verified=len(recomputed),single_candidate_groups_verified=16,
            original_official_files_compared=len(official_comparison),manifest_file_checks=len(manifest_checks),
            csv_candidate_selection_verified=True,missing_original_plans=1500,missing_final_result_gzip=1500,
            full_official_execution_rerun=False,full_trace_independent_verification=False,
            p2_p3_candidate_labels_match=True,p2_p3_exact_plan_equality_independently_verified=False,
            p2_p3_scheduled_copy_bytes_equal=all(r['scheduled_copy_bytes']==idx[r['case'],r['cores'],2]['scheduled_copy_bytes'] for r in rows if r['problem']==3),
            hotspot_events=len(merge['events']),hotspot_accepted=merge['accepted'],
            l2_slower_pairs=slower,errors=errors,submitted_table_checks_passed=not errors)
save('verification_summary.json',report)
print(json.dumps(report,ensure_ascii=False,indent=2))
if errors:raise SystemExit(1)

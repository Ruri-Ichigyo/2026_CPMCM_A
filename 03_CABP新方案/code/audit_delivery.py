"""Final file integrity, exact-plan and official-result audit. Codex 辅助编写。"""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
from official import PROJECT, REPO, ATTACHMENT, derive_multicore_plan
from run_experiment import save, validate_result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--inputs',nargs='+',type=Path,default=[PROJECT/'code/outputs/final_pilot',PROJECT/'code/outputs/full_validation'])
    args=parser.parse_args()
    original=json.loads((REPO/'repository_tree.json').read_text())
    mismatches=[]
    for item in original['tree']:
        if item['type']!='blob':
            continue
        path=REPO/item['path']
        data=path.read_bytes()
        sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if sha!=item['sha']:
            mismatches.append(item['path'])
    if mismatches:
        raise ValueError(f'Original repository files changed: {mismatches}')
    identities=set()
    official_results=0
    cache_plan_pairs=0
    all_rows=[]
    for folder in args.inputs:
        done=json.loads((folder/'completion.json').read_text())
        if not done['complete']:
            raise ValueError('Incomplete run')
        manifest=json.loads((folder/'manifest.json').read_text())
        for name,expected in manifest['code_hashes'].items():
            if hashlib.sha256((PROJECT/'code'/name).read_bytes()).hexdigest()!=expected:
                raise ValueError(f'Implementation changed after experiment: {name}')
        rows=json.loads((folder/'all_results.json').read_text())
        all_rows.extend(rows)
        for case_dir in sorted(folder.glob('case_*')):
            graph=json.loads((ATTACHMENT/'data'/f'{case_dir.name}.json').read_text())
            for core_dir in sorted(case_dir.glob('*cores')):
                cores=int(core_dir.name.removesuffix('cores'))
                b=json.loads((core_dir/'problem_2.plan.json').read_text())
                c=json.loads((core_dir/'problem_3.plan.json').read_text())
                if b!=c:
                    raise ValueError('L2 plan changed relative to no-L2 control')
                cache_plan_pairs+=1
                for problem in (1,2,3):
                    key=(case_dir.name,cores,problem)
                    if key in identities:
                        raise ValueError('Duplicate final result')
                    identities.add(key)
                    plan=json.loads((core_dir/f'problem_{problem}.plan.json').read_text())
                    view=derive_multicore_plan(graph,plan)
                    if view['num_cores']!=cores:
                        raise ValueError('Core count mismatch')
                    with gzip.open(core_dir/f'problem_{problem}.result.json.gz','rt',encoding='utf-8') as stream:
                        result=json.load(stream)
                    validate_result(result)
                    row=next(r for r in rows if (r['case'],r['cores'],r['problem'])==key)
                    if row['makespan_cycles']!=result['makespan']:
                        raise ValueError('CSV/JSON makespan mismatch')
                    if row['extra_traffic_bytes']!=result['data_movement_bytes']['added_copy_bytes']:
                        raise ValueError('CSV/JSON traffic mismatch')
                    official_results+=1
    cases={r['case'] for r in all_rows}
    expected={(case,core,problem) for case in cases for core in range(1,6) for problem in (1,2,3)}
    if identities!=expected:
        raise ValueError('Missing case/core/problem combination')
    csv_path=PROJECT/'reports/all_cases.csv'
    with csv_path.open(encoding='utf-8-sig',newline='') as stream:
        csv_rows=list(csv.DictReader(stream))
    csv_index={(r['case'],int(r['cores']),int(r['problem'])):r for r in csv_rows}
    if set(csv_index)!=identities or len(csv_rows)!=len(identities):
        raise ValueError('Rebuild report CSV: missing or duplicate result rows')
    for row in all_rows:
        saved=csv_index[row['case'],row['cores'],row['problem']]
        for field in ('makespan_cycles','extra_traffic_bytes','peak_L1_bytes','peak_UB_bytes'):
            if float(saved[field])!=row[field]:
                raise ValueError(f'Report CSV mismatch: {field}')
    source=json.loads((PROJECT/'figures/source_data.json').read_text())
    source_index={(r['case'],r['cores'],r['problem']):r for r in source['final_results']}
    if source_index!={(r['case'],r['cores'],r['problem']):r for r in all_rows}:
        raise ValueError('Figure source data mismatch')
    report=dict(repository_snapshot=original['sha'],original_files_verified=sum(x['type']=='blob' for x in original['tree']),
                original_files_modified=mismatches,cases=len(cases),final_official_results=official_results,
                same_plan_l2_comparisons=cache_plan_pairs,
                report_csv_verified=True,figure_source_verified=True,
                complete_100_cases=cases=={f'case_{i:03d}' for i in range(1,101)},
                valid=True)
    save(PROJECT/'reports/final_audit.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()

"""Audit a completed full_suite run and export compact, reviewable CSV tables."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import statistics

from full_suite import load_result, metrics
from official import ATTACHMENT
from run_experiment import save, validate_result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def export(source, output, source_commit, baseline=None):
    completion = json.loads((source / 'completion.json').read_text())
    assert completion == dict(expected_jobs=500, completed_jobs=500, complete=True), completion
    manifest = json.loads((source / 'manifest.json').read_text())
    expected = {(f'case_{i:03d}', c, p) for i in range(1, 101)
                for c in range(1, 6) for p in (1, 2, 3)}
    rows, receipts, artifacts = [], [], []
    jobs = sorted(source.glob('case_*/*cores/completed.json'))
    assert len(jobs) == 500
    for path in jobs:
        job = json.loads(path.read_text())
        folder = path.parent
        case, cores = job['case'], job['cores']
        assert len(job['rows']) == 3
        assert json.loads((folder / 'problem_2.plan.json').read_text()) == json.loads(
            (folder / 'problem_3.plan.json').read_text()), (case, cores, 'unpaired L2')
        op_count = len(json.loads((ATTACHMENT / 'data' / f'{case}.json').read_text())['ops'])
        budget = manifest.get('candidate_budget', '10')
        reduced = budget == '3' or (budget == 'adaptive' and op_count >= 2000)
        names = (['whole_graph'] if cores == 1 else
                 ['cabp_N', 'cabp_2N', 'topological64'] if reduced else manifest['candidates'])
        audit = job['selection_audit']
        assert len(audit) == 2 * len(names) + 1, (case, cores)
        for problem in (1, 2):
            assert {v['candidate'] for v in audit.values() if v['problem'] == problem} == set(names)
        for value in audit.values():
            cached = value.get('cached_from')
            origin = ('current_run' if Path(cached).is_relative_to(source.resolve())
                      else 'verified_previous_run') if cached else 'fresh_evaluation'
            receipts.append(dict(case=case, cores=cores, problem=value['problem'],
                                 candidate=value['candidate'], status=value['status'],
                                 makespan_cycles=value.get('makespan_cycles'),
                                 extra_traffic_bytes=value.get('extra_traffic_bytes'),
                                 elapsed_seconds=value['seconds'], evaluation_origin=origin,
                                 error=value.get('error', '')))
            if value['status'] == 'ok':
                assert all(value['checks'].values()), (case, cores, value)
        for saved in job['rows']:
            row = dict(saved)
            problem = row['problem']
            row['evaluated_candidates'] = 1 if problem == 3 else len(names)
            row['selection_budget'] = len(names)
            row['original_operation_count'] = op_count
            plan_path = folder / f'problem_{problem}.plan.json'
            result_path = folder / f'problem_{problem}.result.json.gz'
            result = load_result(result_path)
            validate_result(result)
            assert all(row[k] == v for k, v in metrics(result).items()), (case, cores, problem)
            if problem in (1, 2):
                valid = [v for v in audit.values() if v['problem'] == problem and v['status'] == 'ok']
                best = min(valid, key=lambda v: (v['makespan_cycles'], v['extra_traffic_bytes'], v['candidate']))
                assert row['selected_candidate'] == best['candidate']
            else:
                paired = next(r for r in job['rows'] if r['problem'] == 2)
                assert row['selected_candidate'] == paired['selected_candidate']
                assert row['l2_speedup_same_plan'] == paired['makespan_cycles'] / row['makespan_cycles']
            artifacts.append(dict(case=case, cores=cores, problem=problem,
                                  plan_sha256=digest(plan_path), result_gzip_sha256=digest(result_path)))
            rows.append(row)
    assert len(rows) == 1500 and {(r['case'], r['cores'], r['problem']) for r in rows} == expected
    assert len(receipts) == sum(r['evaluated_candidates'] for r in rows)
    singles = {r['case']: r['makespan_cycles'] for r in rows if r['cores'] == 1 and r['problem'] == 1}
    old = {}
    if baseline:
        with baseline.open(encoding='utf-8-sig', newline='') as stream:
            old = {(r['case'], int(r['cores']), int(r['problem'])): r for r in csv.DictReader(stream)}
        assert set(old) == expected
    for row in rows:
        row['official_singlecore_cycles'] = singles[row['case']]
        row['speedup_vs_official_singlecore'] = singles[row['case']] / row['makespan_cycles']
        if old:
            previous = old[row['case'], row['cores'], row['problem']]
            row['previous_3candidate_cycles'] = int(previous['makespan_cycles'])
            row['reduction_vs_previous_pct'] = 100 * (1 - row['makespan_cycles'] / int(previous['makespan_cycles']))
    rows.sort(key=lambda r: (r['case'], r['problem'], r['cores']))
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / 'all_cases.csv', rows)
    wide = []
    for case in sorted(singles):
        item = dict(case=case, official_singlecore_cycles=singles[case])
        multi = next(r for r in rows if r['case'] == case and r['cores'] == 2)
        item['original_operation_count'] = multi['original_operation_count']
        item['multicore_selection_budget'] = multi['selection_budget']
        for row in (r for r in rows if r['case'] == case):
            prefix = f'p{row["problem"]}_{row["cores"]}core'
            item[prefix + '_cycles'] = row['makespan_cycles']
            item[prefix + '_candidate'] = row['selected_candidate']
            if row['problem'] == 3:
                item[prefix + '_l2_speedup'] = row['l2_speedup_same_plan']
            elif row['cores'] > 1:
                item[prefix + '_reduction_vs_topological_pct'] = row['reduction_vs_topological_pct']
        wide.append(item)
    write_csv(output / 'per_case.csv', wide)
    aggregates = []
    for problem in (1, 2, 3):
        sample_receipts = sorted((r for r in receipts if r['problem'] == problem),
                                 key=lambda r: (r['case'], r['cores'], r['candidate']))
        write_csv(output / f'candidate_scores_p{problem}.csv', sample_receipts)
        for cores in range(1, 6):
            sample = [r for r in rows if r['problem'] == problem and r['cores'] == cores]
            entry = dict(problem=problem, cores=cores, cases=len(sample),
                         mean_makespan_cycles=statistics.mean(r['makespan_cycles'] for r in sample),
                         mean_speedup_vs_singlecore=statistics.mean(r['speedup_vs_official_singlecore'] for r in sample))
            if problem in (1, 2) and cores > 1:
                entry['mean_reduction_vs_topological_pct'] = statistics.mean(r['reduction_vs_topological_pct'] for r in sample)
            if problem == 3:
                entry['mean_l2_speedup_same_plan'] = statistics.mean(r['l2_speedup_same_plan'] for r in sample)
                entry['l2_slower_cases'] = sum(r['l2_speedup_same_plan'] < 1 for r in sample)
            if old:
                entry['mean_reduction_vs_previous_pct'] = statistics.mean(r['reduction_vs_previous_pct'] for r in sample)
                entry['wins_vs_previous'] = sum(r['reduction_vs_previous_pct'] > 1e-9 for r in sample)
                entry['ties_vs_previous'] = sum(abs(r['reduction_vs_previous_pct']) <= 1e-9 for r in sample)
                entry['losses_vs_previous'] = sum(r['reduction_vs_previous_pct'] < -1e-9 for r in sample)
            aggregates.append(entry)
    write_csv(output / 'aggregate.csv', aggregates)
    write_csv(output / 'artifact_hashes.csv', artifacts)
    save(output / 'run_manifest.json', manifest)
    policy = json.loads((source.parent / (source.name + '_execution_policy.json')).read_text())
    save(output / 'execution_policy.json', policy)
    result = dict(source_commit=source_commit, exported_utc=datetime.now(timezone.utc).isoformat(),
                  python=platform.python_version(), pymetis=importlib.metadata.version('pymetis'),
                  cases=100, completed_jobs=500, final_results=1500, candidate_scores=len(receipts),
                  candidate_status_counts=dict(Counter(r['status'] for r in receipts)),
                  evaluation_origin_counts=dict(Counter(r['evaluation_origin'] for r in receipts)),
                  candidate_budget=manifest.get('candidate_budget','10'),
                  selection_budget_rows=dict(Counter(r['selection_budget'] for r in rows)),
                  full_case_core_problem_coverage=True, selected_results_valid=True,
                  selection_minimum_verified=True, identical_problem_2_3_plans=True,
                  artifact_directory=str(source.resolve()),
                  previous_csv_sha256=digest(baseline) if baseline else None,
                  export_script_sha256=digest(Path(__file__)),
                  files_sha256={p.name: digest(p) for p in sorted(output.iterdir()) if p.is_file() and p.name != 'audit.json'})
    save(output / 'audit.json', result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source-commit', required=True)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    export(args.input, args.output, args.source_commit, args.baseline)

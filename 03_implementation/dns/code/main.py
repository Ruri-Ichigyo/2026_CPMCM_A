"""Phase 0 CLI and reproducible synthetic diagnostics. OpenAI Codex 辅助编写。"""
import argparse
import csv
import json
from pathlib import Path
import random
from dns_scheduler import compare
from tfg import TensorFlowGraph


def synthetic_case(seed, count):
    rng = random.Random(seed)
    operations, tensors = [], []
    for i in range(count):
        oid, tid = f'op_{i:04d}', f't_{i:04d}'
        predecessors = sorted(rng.sample(range(i), k=min(i, rng.randrange(0, 5))))
        inputs = [f't_{p:04d}' for p in predecessors]
        operations.append(dict(id=oid, cycles=rng.randint(10, 1000), inputs=inputs, outputs=[tid]))
        tensors.append(dict(id=tid, size_bytes=2 ** rng.randint(6, 18)))
    return dict(schema='dns-normalized-v1', provenance='synthetic_diagnostic_only',
                seed=seed, operations=operations, tensors=tensors)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description='DNS Phase 0 原型；未接入官方评估器')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--synthetic', action='store_true', help='生成10个诊断用例，不能用于竞赛成绩')
    source.add_argument('--graphs', nargs='+', type=Path, help='dns-normalized-v1 JSON文件')
    parser.add_argument('--cores', nargs='+', type=int, default=[1, 12])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    # Never silently overwrite a previous experiment.
    args.output.mkdir(parents=True, exist_ok=False)
    if args.synthetic:
        cases = [(f'synthetic_{i:03d}', synthetic_case(20260923 + i, 30 + i * 7)) for i in range(10)]
        inputs = args.output / 'inputs'
        inputs.mkdir()
        for name, data in cases:
            save(inputs / f'{name}.json', data)
    else:
        cases = [(f'{i:03d}_{p.stem}', json.loads(p.read_text(encoding='utf-8'))) for i, p in enumerate(args.graphs)]
    rows = []
    for name, data in cases:
        graph = TensorFlowGraph(data)
        for cores in args.cores:
            result = compare(graph, cores)
            result['case'] = name
            result['input_provenance'] = data.get('provenance', 'user_supplied_unverified')
            save(args.output / f'{name}_{cores}cores.json', result)
            base, dns = result['topological'], result['dns_velocity']
            btime, dtime = base['makespan_cycles'], dns['makespan_cycles']
            bmem, dmem = base['peak_logical_tensor_bytes'], dns['peak_logical_tensor_bytes']
            rows.append(dict(case=name, cores=cores, official_evaluation=False,
                             baseline_cycles=btime, dns_cycles=dtime,
                             makespan_reduction_pct=100 * (btime - dtime) / btime if btime else 0,
                             baseline_peak_logical_bytes=bmem, dns_peak_logical_bytes=dmem,
                             memory_reduction_pct=100 * (bmem - dmem) / bmem if bmem else 0))
    with (args.output / 'summary.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for cores in args.cores:
        selected = [r for r in rows if r['cores'] == cores]
        summary[str(cores)] = dict(cases=len(selected),
            mean_makespan_reduction_pct=sum(r['makespan_reduction_pct'] for r in selected) / len(selected),
            mean_memory_reduction_pct=sum(r['memory_reduction_pct'] for r in selected) / len(selected),
            makespan_wins=sum(r['makespan_reduction_pct'] > 1e-9 for r in selected),
            makespan_ties=sum(abs(r['makespan_reduction_pct']) <= 1e-9 for r in selected),
            makespan_losses=sum(r['makespan_reduction_pct'] < -1e-9 for r in selected),
            cases_meeting_both_thresholds=sum(r['makespan_reduction_pct'] >= 5 and r['memory_reduction_pct'] >= 10 for r in selected))
    output = dict(official_evaluation=False, phase0_gate='PENDING_OFFICIAL_DATA_AND_EVALUATOR',
                  scope='synthetic diagnostics' if args.synthetic else 'normalized input diagnostics', by_cores=summary)
    save(args.output / 'aggregate.json', output)
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()

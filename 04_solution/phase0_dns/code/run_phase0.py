"""Phase 0 official experiment, no tuning or post-hoc case selection.

本程序及实验汇总由 OpenAI Codex 辅助编写；原始成绩由官方评估器给出。
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import time
from evaluator_wrapper import OFFICIAL, evaluate, read_evaluation_config, read_scene_a_config
from official_dns import tensor_flow, make_plan


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=10)
    parser.add_argument('--cores', type=int, nargs='+', default=[2, 3, 4, 5])
    parser.add_argument('--chunk-size', type=int, default=64)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.count < 1 or args.count > 100 or any(c < 2 or c > 5 for c in args.cores):
        parser.error('count范围1~100；cores范围2~5')
    args.output.mkdir(parents=True, exist_ok=False)
    config = OFFICIAL / 'data' / 'config.txt'
    settings, waits = read_evaluation_config(str(config)), read_scene_a_config(str(config))
    manifest = dict(experiment='Phase 0 legal DNS adaptation', count=args.count,
                    cores=args.cores, chunk_size=args.chunk_size,
                    velocity_reference='fixed serial topological order; min lifetime 1 cycle',
                    memory_metric='max over cores of reported peak L1 + peak UB (not simultaneous peak)',
                    official_sha256={str(p.relative_to(OFFICIAL)): hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in sorted((OFFICIAL / 'code').glob('*.py'))} |
                                    {'data/config.txt': hashlib.sha256(config.read_bytes()).hexdigest()},
                    code_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sorted(Path(__file__).parent.glob('*.py'))},
                    cases={})
    save(args.output / 'manifest.json', manifest)
    rows = []
    for index in range(1, args.count + 1):
        name = f'case_{index:03d}'
        graph_path = OFFICIAL / 'data' / f'{name}.json'
        manifest['cases'][name] = hashlib.sha256(graph_path.read_bytes()).hexdigest()
        graph = json.loads(graph_path.read_text(encoding='utf-8'))
        case_dir = args.output / name
        case_dir.mkdir()
        flow = tensor_flow(graph, settings['bandwidth'])
        save(case_dir / 'tfg.json', flow['metrics'])
        print(f'{name}: {len(graph["ops"])} ops; singlecore start', flush=True)
        begin = time.monotonic()
        single = evaluate(graph)
        save(case_dir / 'singlecore.result.json', single)
        print(f'{name}: singlecore={single["makespan"]}, {time.monotonic()-begin:.2f}s', flush=True)
        for cores in args.cores:
            pair = {}
            for strategy in ('topological', 'dns_velocity'):
                stem = f'{strategy}_{cores}cores'
                plan = make_plan(flow, cores, args.chunk_size, strategy, settings['bandwidth'],
                                 waits['task_cross_core_wait_cycles'], waits['task_same_core_wait_cycles'])
                save(case_dir / f'{stem}.plan.json', plan)
                begin = time.monotonic()
                result = evaluate(graph, plan)
                save(case_dir / f'{stem}.result.json', result)
                peaks = result['memory_peak_by_core'].values()
                row = dict(case=name, cores=cores, strategy=strategy,
                            makespan_cycles=result['makespan'],
                            speedup_vs_official_singlecore=single['makespan'] / result['makespan'],
                            peak_L1_bytes=max((p['L1'] for p in peaks), default=0),
                            peak_UB_bytes=max((p['UB'] for p in peaks), default=0),
                            max_core_sum_of_tier_peaks_bytes=max((p['L1'] + p['UB'] for p in peaks), default=0),
                            extra_traffic_bytes=result['data_movement_bytes']['added_copy_bytes'],
                            evaluator_seconds=time.monotonic() - begin)
                rows.append(row)
                pair[strategy] = row
                print(f'{name} {cores} cores {strategy}: makespan={result["makespan"]}', flush=True)
            b, d = pair['topological'], pair['dns_velocity']
            d['makespan_reduction_pct'] = 100 * (1 - d['makespan_cycles'] / b['makespan_cycles'])
            d['memory_reduction_pct'] = 100 * (1 - d['max_core_sum_of_tier_peaks_bytes'] /
                                               b['max_core_sum_of_tier_peaks_bytes']) if b['max_core_sum_of_tier_peaks_bytes'] else 0
        # Preserve usable partial results if interrupted.
        fields = list(rows[0]) + ['makespan_reduction_pct', 'memory_reduction_pct']
        with (args.output / 'summary.csv').open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        save(args.output / 'manifest.json', manifest)
    comparisons = [r for r in rows if r['strategy'] == 'dns_velocity']
    by_cores = {}
    for core in args.cores:
        subset = [r for r in comparisons if r['cores'] == core]
        by_cores[core] = dict(
            mean_makespan_reduction_pct=sum(r['makespan_reduction_pct'] for r in subset) / len(subset),
            mean_memory_reduction_pct=sum(r['memory_reduction_pct'] for r in subset) / len(subset),
            wins=sum(r['makespan_reduction_pct'] > 1e-9 for r in subset),
            ties=sum(abs(r['makespan_reduction_pct']) <= 1e-9 for r in subset),
            losses=sum(r['makespan_reduction_pct'] < -1e-9 for r in subset),
            cases_meeting_both_thresholds=sum(r['makespan_reduction_pct'] >= 5 and r['memory_reduction_pct'] >= 10 for r in subset))
    passed = all(r['makespan_reduction_pct'] >= 5 and r['memory_reduction_pct'] >= 10 for r in comparisons)
    aggregate = dict(official_evaluation=True, problem=1, cases=args.count,
                     comparisons=len(comparisons), by_cores=by_cores,
                     phase0_gate='PASS' if passed and args.count >= 10 else 'NOT_PASSED',
                     gate_rule='Each tested case/core: makespan reduction >=5%, memory proxy reduction >=10%; at least 10 cases',
                     next_step='Proceed to Phase 1' if passed and args.count >= 10 else 'Stop DNS expansion; review modeling mismatch and fallback')
    save(args.output / 'aggregate.json', aggregate)
    print(json.dumps(aggregate, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()

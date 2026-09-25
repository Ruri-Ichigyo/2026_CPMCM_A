"""CCIS on official real cases: case JSON -> CCIS schedule -> legal plan -> official evaluator.

OpenAI Codex 辅助编写。The plan/evaluation contracts are the unmodified official
interfaces; only the partition/schedule comes from CCIS (ccis_implementation).
"""
import argparse
import json
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parent
sys.path.insert(0, str(PROJECT / 'code'))
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(PROJECT / 'ccis_implementation'))
sys.path.insert(0, str(REPO.parent / '00_problem' / 'official_attachment' / 'code'))

from cabp import Graph  # official-consistent loader: copy contraction, tensor bytes, cycles
from official import CONFIG, evaluate, read_evaluation_config, read_scene_a_config
from run_experiment import validate_result

import networkx as nx


def build_ccis_dag(graph: Graph) -> nx.DiGraph:
    """Op-level DAG with CCIS attributes: nodes exec_time (cycles), edges tensor_size (bytes)."""
    dag = nx.DiGraph()
    for op in graph.eligible:
        dag.add_node(op, exec_time=float(graph.cycles[op]))
    for a in graph.eligible:
        for b in graph.succ[a]:
            dag.add_edge(a, b, tensor_size=float(graph.edge_bytes.get((a, b), 0)))
    return dag


def ccis_plan(dag: nx.DiGraph, cores: int):
    """Run CCIS and convert its schedule into an official multicore plan."""
    from ccis_scheduler import CCISScheduler

    scheduler = CCISScheduler(num_cores=cores, verbose=False)
    timeline = scheduler.schedule(dag)
    schedule = scheduler.schedule_result  # {cluster_id: {core, start_time, finish_time, nodes}}

    node_to_subgraph, per_core = {}, {c: [] for c in range(cores)}
    for cluster_id, info in schedule.items():
        per_core[info['core']].append((info['start_time'], cluster_id))
        for node in info['nodes']:
            if node in node_to_subgraph:
                raise RuntimeError(f'node {node} assigned to multiple clusters')
            node_to_subgraph[node] = int(cluster_id)
    if set(node_to_subgraph) != set(dag.nodes()):
        raise RuntimeError('CCIS clusters do not cover the op set exactly')

    core_schedules = [
        [cid for _, cid in sorted(entries)] for entries in per_core.values()
    ]
    plan = {
        'node_to_subgraph': {str(k): v for k, v in node_to_subgraph.items()},
        'core_schedules': core_schedules,
    }
    ccis_stats = {
        'clusters': len(schedule),
        'ccis_makespan_cycles': timeline['makespan'],
        'ccis_cross_core_bytes': timeline['statistics'].get('cross_core_volume'),
        'load_balance_cv': timeline['statistics'].get('load_balance_cv'),
        'ccis_seconds': timeline['execution_time'],
    }
    return plan, ccis_stats


def precheck_plan(raw, plan):
    """Mirror the official entry checks cheaply, before paying for full evaluation."""
    from stub_multicore_cut_and_schedule import derive_multicore_plan
    view = derive_multicore_plan(raw, plan)  # raises on coverage/cycle/order violations
    return {'subgraphs': len(view['subgraph_ids']),
            'dependency_pairs': len(view['dependency_pairs'])}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('case', type=Path)
    parser.add_argument('--cores', type=int, choices=range(2, 6), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)

    started = time.monotonic()
    raw = json.loads(args.case.read_text(encoding='utf-8'))
    graph = Graph(raw)
    dag = build_ccis_dag(graph)
    plan, ccis_stats = ccis_plan(dag, args.cores)
    check = precheck_plan(raw, plan)

    result = evaluate(raw, plan, 1)
    validate_result(result)
    official_makespan = result['makespan']
    extra_traffic = result['data_movement_bytes']['added_copy_bytes']

    payload = {
        'case': args.case.stem,
        'cores': args.cores,
        'problem': 1,
        'ccis': ccis_stats,
        'plan_check': check,
        'official_makespan_cycles': official_makespan,
        'extra_traffic_bytes': extra_traffic,
        'wall_seconds': time.monotonic() - started,
        'plan': plan,
    }
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in payload.items() if k != 'plan'},
                     ensure_ascii=False))


if __name__ == '__main__':
    main()

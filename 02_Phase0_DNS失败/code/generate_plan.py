"""Generate a legal Phase 0 plan for an individual official case. Codex 辅助编写。"""
import argparse
import json
from pathlib import Path
from evaluator_wrapper import read_evaluation_config, read_scene_a_config
from official_dns import tensor_flow, make_plan


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('graph', type=Path)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--cores', type=int, choices=range(1, 6), required=True)
    parser.add_argument('--strategy', choices=['topological', 'dns_velocity'], default='dns_velocity')
    parser.add_argument('--chunk-size', type=int, default=64)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    graph = json.loads(args.graph.read_text(encoding='utf-8'))
    settings = read_evaluation_config(str(args.config))
    waits = read_scene_a_config(str(args.config))
    flow = tensor_flow(graph, settings['bandwidth'])
    plan = make_plan(flow, args.cores, args.chunk_size, args.strategy, settings['bandwidth'],
                     waits['task_cross_core_wait_cycles'], waits['task_same_core_wait_cycles'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(plan, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(args.output)


if __name__ == '__main__':
    main()

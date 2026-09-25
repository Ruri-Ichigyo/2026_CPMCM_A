import json
from pathlib import Path
from multiprocessing import Pool
import sys
sys.path.append('03_implementation/cabp/code')
sys.path.append('00_problem/official_attachment/code')

from cabp import Graph, build_plan
from official import ATTACHMENT, evaluate, read_evaluation_config, read_scene_a_config

CONFIG = Path('00_problem/official_attachment/data/config.json')

def evaluate_ablation(job):
    index, cores = job
    name = f'case_{index:03d}'
    raw = json.loads((ATTACHMENT / 'data' / f'{name}.json').read_text())
    graph = Graph(raw)
    settings, scene = read_evaluation_config(str(CONFIG)), read_scene_a_config(str(CONFIG))

    # We only care about Scene A Problem 1 for this ablation
    results = {}
    for merge in [True, False]:
        plan, details = build_plan(graph, cores, seed=0, merge=merge, parts_factor=2)
        try:
            res = evaluate(raw, plan, settings, scene, problem=1)
            results[f'merge_{merge}'] = {
                'makespan': res['makespan'],
                'accepted_merges': len([e for e in details.get('merge_events', []) if e['action'] == 'merged']) if merge else 0
            }
        except Exception as e:
            results[f'merge_{merge}'] = {'error': str(e)}

    return index, cores, results

if __name__ == '__main__':
    jobs = [(i, cores) for i in range(1, 101) for cores in (4, 5)]
    output_data = {}
    with Pool() as pool:
        for idx, cores, res in pool.imap_unordered(evaluate_ablation, jobs):
            print(f"Done: {idx:03d} {cores}cores")
            key = f"case_{idx:03d}_{cores}cores"
            output_data[key] = res

    with open('04_delivery/paper/data/ablation_hotspot.json', 'w') as f:
        json.dump(output_data, f, indent=2)

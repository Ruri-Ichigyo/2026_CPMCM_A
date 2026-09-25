
import json, sys
sys.path.insert(0, 'code'); sys.path.insert(0, '../../00_problem/official_attachment/code')
from collections import defaultdict
from cabp import Graph, build_plan
from official import read_evaluation_config, read_scene_a_config, CONFIG, evaluate
from stub_multicore_cut_and_schedule import derive_multicore_plan
from run_experiment import validate_result

def split_all_tasks(g, mapping, cores, min_ops=None):
    min_ops = min_ops or 4 * cores
    ind = {o: len(g.pred[o]) for o in g.eligible}
    succ = defaultdict(list)
    for a in g.eligible:
        for b in g.succ[a]: succ[a].append(b)
    stack = [o for o in g.eligible if ind[o] == 0]
    topo = []
    while stack:
        o = stack.pop(); topo.append(o)
        for s in succ[o]:
            ind[s] -= 1
            if ind[s] == 0: stack.append(s)
    by_task = defaultdict(list)
    for o in topo: by_task[mapping[o]].append(o)
    new_map, next_id = {}, max(mapping.values()) + 1
    for tid, ops in sorted(by_task.items()):
        if len(ops) < min_ops:
            for o in ops: new_map[o] = tid
            continue
        k = cores
        cuts, acc, aim, done = [], 0.0, sum(g.cycles[o] for o in ops) / k, 0
        for o in ops:
            acc += g.cycles[o]
            if acc >= aim and done < k - 1: cuts.append(True); acc = 0.0; done += 1
            else: cuts.append(False)
        cid, chunk = tid, 0
        for o, cut in zip(ops, cuts):
            new_map[o] = cid
            if cut:
                chunk += 1
                if chunk < k: cid = next_id; next_id += 1
    return new_map

def heft_balanced(g, mapping, cores, bandwidth, cross_wait, same_wait):
    pred, succ = g.quotient(mapping)
    order = []
    ind = {s: len(pred[s]) for s in pred}
    stack = [s for s in pred if ind[s] == 0]
    while stack:
        s = stack.pop(); order.append(s)
        for c in sorted(succ[s]):
            ind[c] -= 1
            if ind[c] == 0: stack.append(c)
    costs = g.task_costs(mapping, bandwidth)
    comm = g.communication(mapping)
    ranks = {}
    for sg in reversed(order):
        ranks[sg] = costs[sg] + max((ranks[c] + 2 * comm.get((sg, c), 0) / bandwidth + cross_wait
                                     for c in succ[sg]), default=0)
    order = sorted(order, key=lambda s: -ranks[s])
    schedules, ends, placement = [[] for _ in range(cores)], {}, {}
    core_finish = [0.0] * cores
    for sg in order:
        cands = []
        for core in range(cores):
            release = core_finish[core] + (same_wait if schedules[core] else 0)
            ready = max((ends[p] + (same_wait if placement[p] == core else cross_wait)
                         for p in pred[sg]), default=0)
            cands.append((max(release, ready) + costs[sg], core_finish[core], core))
        finish, _, core = min(cands)          # EFT tie -> least-loaded core
        schedules[core].append(sg)
        ends[sg], placement[sg], core_finish[core] = finish, core, finish
    return (dict(node_to_subgraph={str(o): int(s) for o, s in mapping.items()},
                 core_schedules=schedules),
            dict(subgraphs_per_core=[len(s) for s in schedules]))

settings = read_evaluation_config(str(CONFIG)); scene = read_scene_a_config(str(CONFIG))
common = dict(capacity=settings['capacity'], bandwidth=settings['bandwidth'],
              cross_wait=scene['task_cross_core_wait_cycles'], same_wait=scene['task_same_core_wait_cycles'])
for case, frozen in [('case_051', 610176), ('case_016', 7717434), ('case_044', 129589), ('case_001', 58984)]:
    raw = json.loads(open(f'../../00_problem/official_attachment/data/{case}.json').read())
    g = Graph(raw)
    base, _ = build_plan(g, 4, seed=0, parts_factor=1, **common)
    r0 = evaluate(raw, base, 1)
    m0 = {int(k): v for k, v in base['node_to_subgraph'].items()}
    m1 = split_all_tasks(g, m0, 4)
    plan1, sched = heft_balanced(g, m1, 4, settings['bandwidth'],
                                 scene['task_cross_core_wait_cycles'], scene['task_same_core_wait_cycles'])
    derive_multicore_plan(raw, plan1)
    r1 = evaluate(raw, plan1, 1); validate_result(r1)
    print(f"{case}: base={r0['makespan']} split+balanced={r1['makespan']} "
          f"({(r0['makespan']-r1['makespan'])/r0['makespan']*100:+.1f}%) tasks={len(sched['subgraphs_per_core'])} "
          f"per_core={sched['subgraphs_per_core']}")

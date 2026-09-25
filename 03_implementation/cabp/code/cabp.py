"""Communication-aware balanced partitioning, legal contest adaptation.

OpenAI Codex 辅助编写。METIS is provided by PyMetis; official evaluator unchanged.
"""
from collections import defaultdict
import heapq
import math
import pymetis
from official import validate_graph, _build_op_adjacency, _contract_excluded_copy_nodes, derive_multicore_plan


def topo(pred, succ, priorities=None):
    priorities = priorities or {}
    degree = {v: len(p) for v, p in pred.items()}
    ready = [(-priorities.get(v, 0), v) for v, d in degree.items() if d == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        _, v = heapq.heappop(ready)
        order.append(v)
        for w in sorted(succ[v]):
            degree[w] -= 1
            if degree[w] == 0:
                heapq.heappush(ready, (-priorities.get(w, 0), w))
    if len(order) != len(pred):
        raise ValueError('dependency cycle')
    return order


class Graph:
    def __init__(self, graph):
        validate_graph(graph)
        self.raw = graph
        self.ops = {o['id']: o for o in graph['ops']}
        self.tensors = {t['id']: t for t in graph['tensors']}
        self.eligible = sorted(o for o in self.ops if self.ops[o]['op'] not in ('COPY_IN', 'COPY_OUT'))
        self.producers, self.consumers = defaultdict(set), defaultdict(set)
        self.inputs, self.outputs = defaultdict(set), defaultdict(set)
        for e in graph['edges']:
            a, b = e['source'], e['target']
            if a in self.ops and b in self.tensors:
                self.producers[b].add(a)
                self.outputs[a].add(b)
            elif a in self.tensors and b in self.ops:
                self.consumers[a].add(b)
                self.inputs[b].add(a)
        _, full_succ = _build_op_adjacency(graph)
        self.pred, self.succ = _contract_excluded_copy_nodes(self.eligible, full_succ)
        self.order = topo(self.pred, self.succ)
        eligible_set = set(self.eligible)
        self.edge_bytes = defaultdict(int)
        for tid, tensor in self.tensors.items():
            for p in self.producers[tid] & eligible_set:
                for c in self.consumers[tid] & eligible_set:
                    if p != c:
                        self.edge_bytes[p, c] += tensor['size']
        self.cycles = {o: max(1, self.ops[o]['cycles']) for o in self.eligible}

    def quotient(self, mapping):
        ids = set(mapping.values())
        pred, succ = {s: set() for s in ids}, {s: set() for s in ids}
        for a in self.eligible:
            for b in self.succ[a]:
                x, y = mapping[a], mapping[b]
                if x != y:
                    pred[y].add(x)
                    succ[x].add(y)
        return pred, succ

    def communication(self, mapping):
        """Bytes per producer/consumer subgraph pair, deduplicated by tensor."""
        traffic = defaultdict(int)
        for tid, tensor in self.tensors.items():
            source = {mapping[o] for o in self.producers[tid] if o in mapping}
            target = {mapping[o] for o in self.consumers[tid] if o in mapping}
            for a in source:
                for b in target:
                    if a != b:
                        traffic[a, b] += tensor['size']
        return traffic

    def memory_bound(self, members):
        # Conservative all-distinct-tensors bound, no lifetime reuse assumptions.
        tids = set()
        for op in members:
            tids.update(self.inputs[op] | self.outputs[op])
        return {pos: sum(self.tensors[t]['size'] for t in tids if self.tensors[t]['pos'] == pos)
                for pos in ('L1', 'UB')}

    def task_costs(self, mapping, bandwidth):
        groups = defaultdict(list)
        for op, sg in mapping.items():
            groups[sg].append(op)
        costs = {}
        for sg, ops in groups.items():
            pipes = defaultdict(float)
            boundary_in, boundary_out = set(), set()
            for op in ops:
                pipes[self.ops[op]['pipe']] += self.ops[op]['cycles']
                for t in self.inputs[op]:
                    if not self.producers[t] or any(mapping.get(p) != sg for p in self.producers[t]):
                        boundary_in.add(t)
                for t in self.outputs[op]:
                    if not self.consumers[t] or any(mapping.get(c) != sg for c in self.consumers[t]):
                        boundary_out.add(t)
            # Each boundary direction counts separately; possible read+write of same tensor.
            volume = sum(self.tensors[t]['size'] for t in boundary_in) + sum(self.tensors[t]['size'] for t in boundary_out)
            costs[sg] = max(1.0, max(pipes.values(), default=0) + volume / bandwidth)
        return costs


def balanced_partition(graph, nparts, seed=0, imbalance=0.05):
    nodes = graph.eligible
    if not nodes:
        return {}, {'edge_cut_weight': 0, 'requested_parts': nparts, 'initial_parts': 0}
    nparts = min(nparts, len(nodes))
    if nparts == 1:
        return dict.fromkeys(nodes, 0), {'edge_cut_weight': 0, 'requested_parts': 1, 'initial_parts': 1}
    index = {v: i for i, v in enumerate(nodes)}
    adjacency = [defaultdict(int) for _ in nodes]
    for a in nodes:
        for b in graph.succ[a]:
            weight = max(1, graph.edge_bytes.get((a, b), 0))
            adjacency[index[a]][index[b]] += weight
            adjacency[index[b]][index[a]] += weight
    xadj, adjncy, eweights = [0], [], []
    for row in adjacency:
        for v, weight in sorted(row.items()):
            adjncy.append(v)
            eweights.append(weight)
        xadj.append(len(adjncy))
    # Keep all integer weights positive; weights are bytes, not edge counts.
    options = pymetis.Options(seed=seed, ufactor=round(imbalance * 1000))
    partition = pymetis.part_graph(nparts, adjacency=pymetis.CSRAdjacency(xadj, adjncy),
                                  vweights=[graph.cycles[v] for v in nodes],
                                  eweights=eweights, options=options, recursive=False)
    mapping = dict(zip(nodes, map(int, partition.vertex_part)))
    loads = [0] * nparts
    for v, part in mapping.items():
        loads[part] += graph.cycles[v]
    return mapping, dict(edge_cut_weight=int(partition.edge_cuts), requested_parts=nparts,
                         initial_parts=len(set(mapping.values())), partition_compute_loads=loads,
                         initial_max_mean_load=max(loads) / (sum(loads) / nparts))


def repair_acyclic(graph, mapping):
    pred, succ = graph.quotient(mapping)
    try:
        topo(pred, succ)
        return dict(mapping), dict(repaired=False, parts_before=len(pred), parts_after=len(pred))
    except ValueError:
        pass
    # Every inter-part edge strictly increases level. Intra-part edges cannot
    # decrease level, so the refined quotient admits lexicographic topological order.
    level = {}
    for v in graph.order:
        level[v] = max((level[p] + int(mapping[p] != mapping[v]) for p in graph.pred[v]), default=0)
    keys = sorted({(level[v], mapping[v]) for v in graph.eligible})
    labels = {key: i for i, key in enumerate(keys)}
    result = {v: labels[level[v], mapping[v]] for v in graph.eligible}
    p, s = graph.quotient(result)
    topo(p, s)
    return result, dict(repaired=True, parts_before=len(pred), parts_after=len(p))


def merge_hotspots(graph, mapping, cores, capacity, fraction=0.1, load_factor=1.05):
    mapping = dict(mapping)
    pairs = sorted(graph.communication(mapping).items(), key=lambda x: (-x[1], x[0]))
    pairs = [item for item in pairs if item[1] > 0]
    pairs = pairs[:math.ceil(len(pairs) * fraction)]
    events = []
    total = sum(graph.cycles.values())
    for (a, b), volume in pairs:
        groups = defaultdict(list)
        for op, group in mapping.items():
            groups[group].append(op)
        event = dict(pair=[a, b], bytes=volume, accepted=False)
        if a not in groups or b not in groups:
            event['reason'] = 'already_merged'
        elif len(groups) <= cores:
            event['reason'] = 'preserve_task_parallelism'
        else:
            joined = groups[a] + groups[b]
            bound = graph.memory_bound(joined)
            load = sum(graph.cycles[o] for o in joined)
            event.update(memory_bound=bound, combined_compute=load)
            if any(bound[pos] > capacity[pos] for pos in capacity):
                event['reason'] = 'conservative_capacity_bound'
            elif load > max(total / cores * load_factor, max(graph.cycles.values(), default=0)):
                event['reason'] = 'load_balance_guard'
            else:
                proposed = {o: a if sg == b else sg for o, sg in mapping.items()}
                try:
                    topo(*graph.quotient(proposed))
                except ValueError:
                    event['reason'] = 'quotient_cycle'
                else:
                    mapping = proposed
                    event.update(accepted=True, reason='accepted')
        events.append(event)
    return mapping, events


def heft_schedule(graph, mapping, cores, bandwidth=60, cross_wait=1000, same_wait=100):
    pred, succ = graph.quotient(mapping)
    order = topo(pred, succ)
    costs = graph.task_costs(mapping, bandwidth)
    comm = graph.communication(mapping)
    ranks = {}
    for sg in reversed(order):
        ranks[sg] = costs[sg] + max((ranks[c] + 2 * comm.get((sg, c), 0) / bandwidth + cross_wait
                                    for c in succ[sg]), default=0)
    order = topo(pred, succ, ranks)
    schedules, ends, placement = [[] for _ in range(cores)], {}, {}
    core_finish = [0.0] * cores
    for sg in order:
        candidates = []
        for core in range(cores):
            release = core_finish[core] + (same_wait if schedules[core] else 0)
            data_ready = max((ends[p] + (same_wait if placement[p] == core else cross_wait)
                              for p in pred[sg]), default=0)
            candidates.append((max(release, data_ready) + costs[sg], core))
        finish, core = min(candidates)
        schedules[core].append(sg)
        ends[sg], placement[sg], core_finish[core] = finish, core, finish
    return dict(node_to_subgraph={str(o): int(s) for o, s in mapping.items()}, core_schedules=schedules), dict(
        upward_ranks=ranks, estimated_task_costs=costs, predicted_core_finish=core_finish,
        subgraphs_per_core=[len(s) for s in schedules], dependency_pairs=sum(map(len, pred.values())))


def build_plan(graph, cores, seed=0, merge=True, parts_factor=1, capacity=None,
               bandwidth=60, cross_wait=1000, same_wait=100,
               merge_fraction=0.1, merge_load_factor=1.05, imbalance=0.05):
    if cores < 1 or parts_factor < 1:
        raise ValueError('cores and parts_factor must be positive')
    capacity = capacity or {'L1': 524288, 'UB': 131072}
    mapping, partition = balanced_partition(graph, cores * parts_factor, seed, imbalance)
    mapping, repair = repair_acyclic(graph, mapping)
    events = []
    if merge:
        mapping, events = merge_hotspots(graph, mapping, cores, capacity,
                                         fraction=merge_fraction,
                                         load_factor=merge_load_factor)
    plan, scheduling = heft_schedule(graph, mapping, cores, bandwidth, cross_wait, same_wait)
    derive_multicore_plan(graph.raw, plan)
    return plan, dict(seed=seed, merge=merge, parts_factor=parts_factor,
                      partition=partition, repair=repair, merge_events=events, scheduling=scheduling)

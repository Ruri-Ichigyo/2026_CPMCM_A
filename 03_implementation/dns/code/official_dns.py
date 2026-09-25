"""Contest-compatible Phase 0: velocity-prioritized topological partitioning.

OpenAI Codex 辅助编写。Only legal plan fields are emitted. No evaluator edits.
Both variants use identical fixed-size contiguous chunks and placement rules.
"""
import heapq
from collections import defaultdict
from evaluator_wrapper import validate_graph
from stub_multicore_cut_and_schedule import (
    _build_op_adjacency, _contract_excluded_copy_nodes, derive_multicore_plan,
)


def topological(pred, succ, priorities=None):
    priorities = priorities or {}
    degree = {o: len(p) for o, p in pred.items()}
    ready = [(-priorities.get(o, 0.0), o) for o in pred if degree[o] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        _, oid = heapq.heappop(ready)
        order.append(oid)
        for child in sorted(succ[oid]):
            degree[child] -= 1
            if degree[child] == 0:
                heapq.heappush(ready, (-priorities.get(child, 0.0), child))
    if len(order) != len(pred):
        raise ValueError('操作依赖存在环')
    return order


def tensor_flow(graph, bandwidth):
    validate_graph(graph)
    ops = {o['id']: o for o in graph['ops']}
    tensors = {t['id']: t for t in graph['tensors']}
    inputs, outputs = defaultdict(list), defaultdict(list)
    producers, consumers = defaultdict(list), defaultdict(list)
    for edge in graph['edges']:
        src, dst = edge['source'], edge['target']
        if src in tensors and dst in ops:
            inputs[dst].append(src)
            consumers[src].append(dst)
        elif src in ops and dst in tensors:
            outputs[src].append(dst)
            producers[dst].append(src)
    pred, succ = _build_op_adjacency(graph)
    reference_order = topological(pred, succ)
    # Fixed serial topological reference: a heuristic estimate, never a score.
    starts, ends, clock = {}, {}, 0.0
    for oid in reference_order:
        op = ops[oid]
        if op['op'] in ('COPY_IN', 'COPY_OUT'):
            tids = outputs[oid] if op['op'] == 'COPY_IN' else inputs[oid]
            cost = sum(tensors[t]['size'] for t in tids) / bandwidth
        else:
            cost = op['cycles']
        starts[oid], ends[oid] = clock, clock + cost
        clock += cost
    metrics = {}
    for tid, tensor in tensors.items():
        created = max((ends[p] for p in producers[tid]), default=0.0)
        last_use = max((starts[c] for c in consumers[tid]), default=clock)
        lifetime = max(1.0, last_use - created)
        metrics[tid] = dict(size_bytes=tensor['size'], pos=tensor['pos'],
                            producers=producers[tid], consumers=consumers[tid],
                            estimated_create=created, estimated_last_use_start=last_use,
                            estimated_lifespan_cycles=lifetime,
                            velocity_bytes_per_cycle=tensor['size'] / lifetime)
    priorities = {oid: max((metrics[t]['velocity_bytes_per_cycle']
                            for t in inputs[oid] or outputs[oid]), default=0.0) for oid in ops}
    eligible = {oid for oid, op in ops.items() if op['op'] not in ('COPY_IN', 'COPY_OUT')}
    cpred, csucc = _contract_excluded_copy_nodes(sorted(eligible), succ)
    return dict(ops=ops, tensors=tensors, inputs=inputs, outputs=outputs,
                producers=producers, consumers=consumers, metrics=metrics,
                priorities=priorities, pred=cpred, succ=csucc)


def make_plan(flow, cores, chunk_size, strategy, bandwidth, cross_wait, same_wait):
    if cores < 1 or chunk_size < 1 or strategy not in ('topological', 'dns_velocity'):
        raise ValueError('无效调度参数')
    order = topological(flow['pred'], flow['succ'],
                        flow['priorities'] if strategy == 'dns_velocity' else None)
    chunks = [order[i:i + chunk_size] for i in range(0, len(order), chunk_size)]
    mapping = {oid: sg for sg, chunk in enumerate(chunks) for oid in chunk}
    pred = {sg: set() for sg in range(len(chunks))}
    for child, parents in flow['pred'].items():
        for parent in parents:
            if mapping[parent] != mapping[child]:
                pred[mapping[child]].add(mapping[parent])
    schedules = [[] for _ in range(cores)]
    available, ends, placement = [0.0] * cores, {}, {}
    for sg, chunk in enumerate(chunks):
        # Estimate independent compute pipes plus boundary transfer cost.
        pipes = defaultdict(float)
        boundary_in, boundary_out = set(), set()
        members = set(chunk)
        for oid in chunk:
            op = flow['ops'][oid]
            pipes[op['pipe']] += op['cycles']
            for tid in flow['inputs'][oid]:
                if not flow['producers'][tid] or any(p not in members for p in flow['producers'][tid]):
                    boundary_in.add(tid)
            for tid in flow['outputs'][oid]:
                if not flow['consumers'][tid] or any(c not in members for c in flow['consumers'][tid]):
                    boundary_out.add(tid)
        transfer = sum(flow['tensors'][t]['size'] for t in boundary_in | boundary_out) / bandwidth
        duration = max(pipes.values(), default=0) + transfer
        candidates = []
        for core in range(cores):
            release = available[core] + (same_wait if schedules[core] else 0)
            dependency = max((ends[p] + (same_wait if placement[p] == core else cross_wait)
                              for p in pred[sg]), default=0)
            candidates.append((max(release, dependency) + duration, core))
        finish, core = min(candidates)
        schedules[core].append(sg)
        placement[sg], ends[sg], available[core] = core, finish, finish
    return dict(node_to_subgraph={str(o): sg for o, sg in mapping.items()}, core_schedules=schedules)

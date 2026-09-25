"""Phase 0 diagnostic scheduler. 本程序由 OpenAI Codex 辅助编写。

Homogeneous compute-only event simulation, unlimited memory, zero transfer cost.
This is not a replacement for the official evaluator.
"""
import heapq


def schedule(graph, cores=1, velocities=None):
    if isinstance(cores, bool) or not isinstance(cores, int) or cores < 1:
        raise ValueError('cores必须为正整数')
    rank = {oid: i for i, oid in enumerate(graph.topological_order)}
    priority = {}
    for oid, op in graph.operations.items():
        # A ready operation inherits the highest velocity of its input tensors.
        # Source operations without inputs use their outputs; no tensors -> 0.
        tensors = op.inputs or op.outputs
        priority[oid] = max((velocities[t] for t in tensors), default=0.0) if velocities else 0.0
    degree = {o: len(p) for o, p in graph.predecessors.items()}
    ready = [(-priority[o], rank[o], o) for o in rank if degree[o] == 0]
    heapq.heapify(ready)
    free = list(range(cores))
    running, result = [], {}
    now = 0.0
    while ready or running:
        while ready and free:
            _, _, oid = heapq.heappop(ready)
            core = heapq.heappop(free)
            end = now + graph.operations[oid].cycles
            result[oid] = dict(core=core, start=now, end=end)
            heapq.heappush(running, (end, core, oid))
        if not running:
            raise ValueError('调度无法继续')
        now = running[0][0]
        # Process all same-time completions BEFORE choosing the next ready op.
        while running and running[0][0] == now:
            _, core, oid = heapq.heappop(running)
            heapq.heappush(free, core)
            for succ in sorted(graph.successors[oid]):
                degree[succ] -= 1
                if degree[succ] == 0:
                    heapq.heappush(ready, (-priority[succ], rank[succ], succ))
    validate_schedule(graph, result, cores)
    return result


def validate_schedule(graph, result, cores):
    if set(result) != set(graph.operations):
        raise ValueError('调度操作集合不完整')
    for oid, row in result.items():
        if not 0 <= row['core'] < cores or row['start'] < 0:
            raise ValueError('核心或时间非法')
        if abs(row['end'] - row['start'] - graph.operations[oid].cycles) > 1e-7:
            raise ValueError('操作耗时不一致')
        if any(result[p]['end'] > row['start'] + 1e-7 for p in graph.predecessors[oid]):
            raise ValueError('依赖未完成')
    for core in range(cores):
        rows = sorted((r for r in result.values() if r['core'] == core), key=lambda r: r['start'])
        if any(a['end'] > b['start'] + 1e-7 for a, b in zip(rows, rows[1:])):
            raise ValueError('同一核心计算重叠')


def peak_live_bytes(graph, result):
    """Logical tensor liveness, not a measured L1/UB peak.

    Allocate outputs at producer start; retain inputs through consumer end.
    External used inputs are resident at time 0; final outputs survive until
    makespan. Half-open intervals release before allocating at equal times.
    """
    makespan = max((r['end'] for r in result.values()), default=0.0)
    changes = {}
    for tensor in graph.tensors.values():
        if tensor.producer is None and not tensor.consumers:
            continue
        start = result[tensor.producer]['start'] if tensor.producer else 0.0
        end = max((result[c]['end'] for c in tensor.consumers), default=makespan)
        if end <= start:
            continue
        changes[start] = changes.get(start, 0) + tensor.size_bytes
        changes[end] = changes.get(end, 0) - tensor.size_bytes
    usage = peak = 0
    for time in sorted(changes):
        usage += changes[time]
        peak = max(peak, usage)
    return peak


def compare(graph, cores=1):
    baseline = schedule(graph, cores)
    metrics = graph.flow_metrics(baseline)
    dns = schedule(graph, cores, {t: m['velocity_bytes_per_cycle'] for t, m in metrics.items()})
    results = {}
    for label, rows in [('topological', baseline), ('dns_velocity', dns)]:
        results[label] = dict(makespan_cycles=max((r['end'] for r in rows.values()), default=0.0),
                              peak_logical_tensor_bytes=peak_live_bytes(graph, rows), schedule=rows)
    return dict(model='diagnostic_compute_only_v1', official_evaluation=False, cores=cores,
                operations=len(graph.operations), tensors=len(graph.tensors),
                tensor_metrics=metrics, **results)

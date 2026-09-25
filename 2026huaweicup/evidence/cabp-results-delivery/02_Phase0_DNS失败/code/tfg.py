"""Phase 0 TFG. 本程序由 OpenAI Codex 辅助编写，需由参赛队审核。

The normalized schema here is NOT the unprovided official graph format.
"""
from dataclasses import dataclass
import heapq
import math


@dataclass(frozen=True)
class Operation:
    id: str
    cycles: float
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    depends_on: tuple[str, ...] = ()


@dataclass(frozen=True)
class Tensor:
    id: str
    size_bytes: int
    producer: str | None
    consumers: tuple[str, ...]


class TensorFlowGraph:
    def __init__(self, data):
        if data.get('schema') != 'dns-normalized-v1':
            raise ValueError('需要 dns-normalized-v1；尚未适配官方数据格式')
        self.operations = {}
        sizes = {}
        for item in data['tensors']:
            tid, size = item['id'], item['size_bytes']
            if not isinstance(tid, str) or not tid or tid in sizes:
                raise ValueError('tensor ID必须是唯一非空字符串')
            if isinstance(size, bool) or not isinstance(size, int) or size < 0:
                raise ValueError('size_bytes必须为非负整数')
            sizes[tid] = size
        producers = dict.fromkeys(sizes)
        consumers = {tid: [] for tid in sizes}
        for item in data['operations']:
            oid, cycles = item['id'], item['cycles']
            if not isinstance(oid, str) or not oid or oid in self.operations:
                raise ValueError('operation ID必须是唯一非空字符串')
            if isinstance(cycles, bool) or not isinstance(cycles, (int, float)):
                raise ValueError('cycles必须为正有限数')
            if not math.isfinite(cycles) or cycles <= 0:
                raise ValueError('cycles必须为正有限数')
            inputs, outputs = tuple(item.get('inputs', [])), tuple(item.get('outputs', []))
            deps = tuple(item.get('depends_on', []))
            for group in (inputs, outputs, deps):
                if len(group) != len(set(group)):
                    raise ValueError('输入、输出或依赖有重复项')
            if set(inputs) & set(outputs):
                raise ValueError('本原型不支持原地覆盖tensor')
            for tid in inputs + outputs:
                if tid not in sizes:
                    raise ValueError(f'未声明tensor: {tid}')
            for tid in outputs:
                if producers[tid] is not None:
                    raise ValueError(f'tensor存在多个生产者: {tid}')
                producers[tid] = oid
            for tid in inputs:
                consumers[tid].append(oid)
            self.operations[oid] = Operation(oid, float(cycles), inputs, outputs, deps)
        self.tensors = {tid: Tensor(tid, size, producers[tid], tuple(consumers[tid]))
                        for tid, size in sizes.items()}
        self.predecessors = {}
        self.successors = {oid: set() for oid in self.operations}
        for oid, op in self.operations.items():
            pred = set(op.depends_on)
            pred.update(producers[t] for t in op.inputs if producers[t] is not None)
            if not pred <= self.operations.keys():
                raise ValueError(f'未知操作依赖: {oid}')
            self.predecessors[oid] = pred
            for p in pred:
                self.successors[p].add(oid)
        degree = {o: len(p) for o, p in self.predecessors.items()}
        ready = [o for o in self.operations if degree[o] == 0]
        heapq.heapify(ready)
        self.topological_order = []
        while ready:
            oid = heapq.heappop(ready)
            self.topological_order.append(oid)
            for succ in sorted(self.successors[oid]):
                degree[succ] -= 1
                if degree[succ] == 0:
                    heapq.heappush(ready, succ)
        if len(self.topological_order) != len(self.operations):
            raise ValueError('操作图包含环')
        # An operation is a hyperedge; preserve multiple inputs/outputs explicitly.
        self.flow_edges = [(src, dst, op.id) for op in self.operations.values()
                           for src in op.inputs for dst in op.outputs]

    def flow_metrics(self, reference_schedule):
        """Freeze estimates from a baseline to avoid circular priority definitions.

        Definition uses last consumer START, as in the supplied plan. Memory
        accounting separately retains tensors through last consumer END.
        A one-cycle floor handles immediate consumption and output tensors.
        """
        end = max((r['end'] for r in reference_schedule.values()), default=0.0)
        result = {}
        for tid, tensor in self.tensors.items():
            created = reference_schedule[tensor.producer]['end'] if tensor.producer else 0.0
            last_use = max((reference_schedule[c]['start'] for c in tensor.consumers),
                           default=end)
            lifespan = max(1.0, last_use - created)
            result[tid] = dict(size_bytes=tensor.size_bytes, producer=tensor.producer,
                               consumers=list(tensor.consumers), create_time=created,
                               last_use_start=last_use, estimated_lifespan_cycles=lifespan,
                               velocity_bytes_per_cycle=tensor.size_bytes / lifespan)
        return result

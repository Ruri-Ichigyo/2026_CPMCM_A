"""Component-isolated CABP plan builders and safe merge candidates.

The production ``cabp.py`` pipeline deliberately remains untouched.  This
module exposes compatible plan builders for paired ablations:

* weighted METIS versus a contiguous topological partitioner;
* level-based quotient-DAG repair versus a legal singleton fallback;
* no merge versus a lifetime-screened adaptive merge candidate;
* rank/EFT list scheduling versus topological-EFT scheduling.

For problem 2, ``scene_b_list_schedule`` uses the scene-B semantics directly:
same-core producer/consumer pairs have no synthetic task-boundary transfer,
whereas cross-core pairs pay two copy transfers and the configured release
delay.  It is still a heuristic; official ``evaluate(..., problem=2)`` is the
only score and feasibility authority.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
import math
from typing import Dict, Iterable, List, Mapping, Tuple

from cabp import (
    Graph,
    balanced_partition,
    heft_schedule,
    merge_hotspots,
    repair_acyclic,
    topo,
)
from official import derive_multicore_plan


@dataclass(frozen=True)
class ComponentConfig:
    """One legal setting of the four components under study."""

    partition: str = "metis"  # metis | topological
    repair: str = "level"  # level | singleton_fallback
    merge: str = "adaptive"  # none | conservative | adaptive
    scheduler: str = "heft"  # heft | topological_eft

    def as_dict(self) -> Dict[str, str]:
        return asdict(self)


def paired_component_configs(merge_mode: str = "adaptive") -> Dict[str, ComponentConfig]:
    """Return a full treatment and four one-component controls.

    A truly disabled repair can yield an invalid quotient DAG.  Its control is
    therefore a singleton fallback: it preserves legal submissions but removes
    the level-aware coarsening used by CABP.  The runner records this explicitly
    instead of silently dropping failed observations.
    """

    if merge_mode not in {"conservative", "adaptive"}:
        raise ValueError("merge_mode must be conservative or adaptive")
    full = ComponentConfig(merge=merge_mode)
    return {
        "full": full,
        "partition_topological": replace(full, partition="topological"),
        "repair_singleton_fallback": replace(full, repair="singleton_fallback"),
        "merge_off": replace(full, merge="none"),
        "scheduler_topological_eft": replace(full, scheduler="topological_eft"),
    }


def factorial_component_configs(merge_mode: str = "adaptive") -> Dict[str, ComponentConfig]:
    """Return all 2^4 legal component settings for interaction analysis."""

    if merge_mode not in {"conservative", "adaptive"}:
        raise ValueError("merge_mode must be conservative or adaptive")
    settings: Dict[str, ComponentConfig] = {}
    for partition, ptag in (("metis", "P1"), ("topological", "P0")):
        for repair, rtag in (("level", "R1"), ("singleton_fallback", "R0")):
            for merge, mtag in ((merge_mode, "M1"), ("none", "M0")):
                for scheduler, stag in (("heft", "S1"), ("topological_eft", "S0")):
                    settings["_".join((ptag, rtag, mtag, stag))] = ComponentConfig(
                        partition=partition,
                        repair=repair,
                        merge=merge,
                        scheduler=scheduler,
                    )
    return settings


def _groups(mapping: Mapping[int, int]) -> Dict[int, List[int]]:
    groups: Dict[int, List[int]] = defaultdict(list)
    for op, subgraph in mapping.items():
        groups[subgraph].append(op)
    return groups


def topological_balanced_partition(graph: Graph, nparts: int) -> Tuple[Dict[int, int], Dict[str, object]]:
    """Split a topological order into contiguous, compute-balanced groups.

    Contiguity in a topological order makes the quotient graph acyclic, so this
    is a valid non-METIS control rather than an invalid "no partition" plan.
    """

    if nparts < 1:
        raise ValueError("nparts must be positive")
    nodes = graph.eligible
    if not nodes:
        return {}, {"kind": "topological", "requested_parts": nparts, "initial_parts": 0}
    nparts = min(nparts, len(nodes))
    total = sum(graph.cycles[node] for node in nodes)
    target = total / nparts
    mapping: Dict[int, int] = {}
    part = 0
    load = 0
    loads = [0] * nparts
    for index, node in enumerate(graph.order):
        mapping[node] = part
        weight = graph.cycles[node]
        load += weight
        loads[part] += weight
        remaining_nodes = len(graph.order) - index - 1
        remaining_parts = nparts - part - 1
        must_reserve_one_per_part = remaining_nodes == remaining_parts
        if part < nparts - 1 and remaining_nodes >= remaining_parts and (
            load >= target or must_reserve_one_per_part
        ):
            part += 1
            load = 0
    edge_cut_weight = sum(
        weight
        for (source, target), weight in graph.edge_bytes.items()
        if mapping[source] != mapping[target]
    )
    return mapping, {
        "kind": "topological",
        "edge_cut_weight": int(edge_cut_weight),
        "requested_parts": nparts,
        "initial_parts": len(set(mapping.values())),
        "partition_compute_loads": loads,
        "initial_max_mean_load": max(loads) / (total / nparts) if total else 1.0,
    }


def repair_with_singleton_fallback(graph: Graph, mapping: Mapping[int, int]) -> Tuple[Dict[int, int], Dict[str, object]]:
    """Keep an acyclic mapping, otherwise use one topological singleton/task.

    This is the ablation control for level repair.  It has no quotient-cycle
    heuristic and is always admissible to the official plan validator.
    """

    pred, succ = graph.quotient(mapping)
    try:
        topo(pred, succ)
    except ValueError:
        repaired = {op: index for index, op in enumerate(graph.order)}
        return repaired, {
            "repaired": True,
            "method": "singleton_fallback",
            "parts_before": len(pred),
            "parts_after": len(repaired),
        }
    return dict(mapping), {
        "repaired": False,
        "method": "none_needed",
        "parts_before": len(pred),
        "parts_after": len(pred),
    }


def lifetime_peak_estimate(graph: Graph, members: Iterable[int]) -> Dict[str, int]:
    """Estimate local L1/UB live bytes along the graph's fixed topological order.

    This is more informative than counting every tensor touched by a candidate
    merge.  It is an admissibility screen, not a replacement for the official
    Step2/Step3 memory simulation: DDR tensors become local UB tensors in the
    official scene builders, and final capacity validity is checked there.
    """

    member_set = set(members)
    order = [op for op in graph.order if op in member_set]
    first: Dict[int, int] = {}
    last: Dict[int, int] = {}
    for index, op in enumerate(order):
        for tensor_id in graph.inputs[op] | graph.outputs[op]:
            if tensor_id not in first:
                first[tensor_id] = index
            last[tensor_id] = index
    changes: Dict[int, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for tensor_id, start in first.items():
        tensor = graph.tensors[tensor_id]
        position = tensor["pos"]
        # The official scene-A/B task constructors convert original DDR tensors
        # to UB before building the local execution graph.
        if position == "DDR":
            position = "UB"
        if position not in {"L1", "UB"}:
            continue
        size = tensor["size"]
        changes[start][position] += size
        changes[last[tensor_id] + 1][position] -= size
    current = {"L1": 0, "UB": 0}
    peak = {"L1": 0, "UB": 0}
    for index in range(len(order) + 1):
        for position, delta in changes.get(index, {}).items():
            current[position] += delta
            peak[position] = max(peak[position], current[position])
    return peak


def _merge_score(
    graph: Graph,
    mapping: Mapping[int, int],
    source: int,
    target: int,
    volume: int,
    cores: int,
    capacity: Mapping[str, int],
    bandwidth: float,
    scene: str,
    cross_copy_delay: float,
) -> Tuple[float, Dict[str, object]]:
    """Rank a merge by communication saving versus load/memory pressure."""

    groups = _groups(mapping)
    joined = groups[source] + groups[target]
    load = sum(graph.cycles[op] for op in joined)
    total_load = sum(graph.cycles.values())
    mean_load = total_load / cores if cores else total_load
    peak = lifetime_peak_estimate(graph, joined)
    load_excess = max(0.0, load - mean_load) / max(1.0, mean_load)
    memory_excess = sum(
        max(0.0, peak.get(position, 0) - capacity[position]) / max(1.0, capacity[position])
        for position in capacity
    )
    # A scene-B remote tensor creates COPY_OUT and COPY_IN plus a 500-cycle
    # (configured) release delay.  Scene A has two boundary transfers but uses
    # task waits in its final official simulator.
    transfer_cycles = 2.0 * volume / bandwidth
    if scene == "B":
        transfer_cycles += cross_copy_delay
    score = transfer_cycles / (1.0 + load_excess + 2.0 * memory_excess)
    return score, {
        "combined_compute": load,
        "mean_compute": mean_load,
        "lifetime_peak_estimate": peak,
        "load_excess_ratio": load_excess,
        "memory_excess_ratio": memory_excess,
        "estimated_transfer_saved_cycles": transfer_cycles,
    }


def adaptive_merge_hotspots(
    graph: Graph,
    mapping: Mapping[int, int],
    cores: int,
    capacity: Mapping[str, int],
    *,
    bandwidth: float = 60,
    scene: str = "A",
    cross_copy_delay: float = 0,
    fraction: float = 0.25,
    load_factor: float = 1.15,
    max_accepted: int = 8,
) -> Tuple[Dict[int, int], List[Dict[str, object]]]:
    """Build a legal, lifetime-screened adaptive hotspot-merge candidate.

    Hard guards are: at least ``cores`` subgraphs, the configured load limit,
    and an acyclic quotient after each merge.  A merge also must pass the
    lifetime screen.  The returned plan is subsequently passed to
    ``derive_multicore_plan`` and the unmodified official evaluator; no local
    estimate is treated as a feasibility or performance proof.
    """

    if not 0 < fraction <= 1:
        raise ValueError("fraction must be in (0, 1]")
    if load_factor < 1:
        raise ValueError("load_factor must be at least 1")
    if max_accepted < 0:
        raise ValueError("max_accepted must be non-negative")
    if scene not in {"A", "B"}:
        raise ValueError("scene must be A or B")
    if bandwidth <= 0:
        raise ValueError("bandwidth must be positive")

    result = dict(mapping)
    events: List[Dict[str, object]] = []
    total_load = sum(graph.cycles.values())
    hard_load_limit = max(
        total_load / cores * load_factor,
        max(graph.cycles.values(), default=0),
    )
    accepted = 0
    while accepted < max_accepted:
        communication = graph.communication(result)
        ranked = sorted(
            ((pair, volume) for pair, volume in communication.items() if volume > 0),
            key=lambda item: (-item[1], item[0]),
        )
        ranked = ranked[: math.ceil(len(ranked) * fraction)]
        viable: List[Tuple[float, int, int, int, Dict[int, int], Dict[str, object]]] = []
        for (source, target), volume in ranked:
            groups = _groups(result)
            event: Dict[str, object] = {
                "pair": [source, target],
                "bytes": volume,
                "accepted": False,
                "scene": scene,
            }
            if source not in groups or target not in groups:
                event["reason"] = "already_merged"
                events.append(event)
                continue
            if len(groups) <= cores:
                event["reason"] = "preserve_task_parallelism"
                events.append(event)
                continue
            score, facts = _merge_score(
                graph,
                result,
                source,
                target,
                volume,
                cores,
                capacity,
                bandwidth,
                scene,
                cross_copy_delay,
            )
            event.update(facts)
            if facts["combined_compute"] > hard_load_limit:
                event["reason"] = "load_balance_guard"
                event["hard_load_limit"] = hard_load_limit
                events.append(event)
                continue
            peak = facts["lifetime_peak_estimate"]
            if any(peak.get(position, 0) > capacity[position] for position in capacity):
                event["reason"] = "lifetime_capacity_screen"
                events.append(event)
                continue
            proposed = {op: source if subgraph == target else subgraph for op, subgraph in result.items()}
            try:
                topo(*graph.quotient(proposed))
            except ValueError:
                event["reason"] = "quotient_cycle"
                events.append(event)
                continue
            event["score"] = score
            viable.append((score, source, target, volume, proposed, event))
        if not viable:
            break
        # Deterministic tie breaking protects repeatability across processes.
        _, source, target, _, proposed, event = min(
            viable,
            key=lambda item: (-item[0], item[1], item[2]),
        )
        result = proposed
        event["accepted"] = True
        event["reason"] = "accepted_lifetime_screened"
        event["accepted_index"] = accepted
        events.append(event)
        accepted += 1
    return result, events


def topological_eft_schedule(
    graph: Graph,
    mapping: Mapping[int, int],
    cores: int,
    *,
    bandwidth: float = 60,
    cross_wait: float = 1000,
    same_wait: float = 100,
) -> Tuple[Dict[str, object], Dict[str, object]]:
    """EFT placement without the HEFT upward-rank priority rule."""

    pred, succ = graph.quotient(mapping)
    order = topo(pred, succ)
    costs = graph.task_costs(mapping, bandwidth)
    schedules: List[List[int]] = [[] for _ in range(cores)]
    ends: Dict[int, float] = {}
    placement: Dict[int, int] = {}
    core_finish = [0.0] * cores
    for subgraph in order:
        candidates = []
        for core in range(cores):
            release = core_finish[core] + (same_wait if schedules[core] else 0)
            data_ready = max(
                (
                    ends[parent] + (same_wait if placement[parent] == core else cross_wait)
                    for parent in pred[subgraph]
                ),
                default=0.0,
            )
            candidates.append((max(release, data_ready) + costs[subgraph], core))
        finish, core = min(candidates)
        schedules[core].append(subgraph)
        ends[subgraph] = finish
        placement[subgraph] = core
        core_finish[core] = finish
    return (
        {
            "node_to_subgraph": {str(op): int(subgraph) for op, subgraph in mapping.items()},
            "core_schedules": schedules,
        },
        {
            "scheduler": "topological_eft",
            "estimated_task_costs": costs,
            "predicted_core_finish": core_finish,
            "subgraphs_per_core": [len(schedule) for schedule in schedules],
            "placement": placement,
            "ends": ends,
            "dependency_pairs": sum(map(len, pred.values())),
        },
    )


def _scene_b_compute_costs(graph: Graph, mapping: Mapping[int, int]) -> Dict[int, float]:
    groups = _groups(mapping)
    costs: Dict[int, float] = {}
    for subgraph, ops in groups.items():
        pipe_cycles: Dict[str, float] = defaultdict(float)
        for op in ops:
            pipe_cycles[graph.ops[op]["pipe"]] += graph.ops[op]["cycles"]
        costs[subgraph] = max(1.0, max(pipe_cycles.values(), default=0.0))
    return costs


def scene_b_list_schedule(
    graph: Graph,
    mapping: Mapping[int, int],
    cores: int,
    *,
    bandwidth: float,
    cross_core_copy_delay: float,
    use_upward_rank: bool,
) -> Tuple[Dict[str, object], Dict[str, object]]:
    """Scene-B aware list scheduling used only for candidate construction.

    The core choice models same-core tensor reuse as zero external-copy delay.
    A cross-core edge pays two bandwidth transfers and Scene B's configured
    COPY release delay.  Shared DDR contention and exact spills remain with the
    official evaluator.
    """

    if bandwidth <= 0:
        raise ValueError("bandwidth must be positive")
    pred, succ = graph.quotient(mapping)
    base_order = topo(pred, succ)
    compute_costs = _scene_b_compute_costs(graph, mapping)
    communication = graph.communication(mapping)
    ranks: Dict[int, float] = {}
    for subgraph in reversed(base_order):
        ranks[subgraph] = compute_costs[subgraph] + max(
            (
                ranks[child]
                + 2.0 * math.ceil(communication.get((subgraph, child), 0) / bandwidth)
                + cross_core_copy_delay
                for child in succ[subgraph]
            ),
            default=0.0,
        )
    order = topo(pred, succ, ranks if use_upward_rank else None)
    schedules: List[List[int]] = [[] for _ in range(cores)]
    ends: Dict[int, float] = {}
    placement: Dict[int, int] = {}
    core_finish = [0.0] * cores
    for subgraph in order:
        candidates = []
        for core in range(cores):
            data_ready = 0.0
            for parent in pred[subgraph]:
                if placement[parent] == core:
                    transfer = 0.0
                else:
                    volume = communication.get((parent, subgraph), 0)
                    transfer = 2.0 * math.ceil(volume / bandwidth) + cross_core_copy_delay
                data_ready = max(data_ready, ends[parent] + transfer)
            finish = max(core_finish[core], data_ready) + compute_costs[subgraph]
            candidates.append((finish, core))
        finish, core = min(candidates)
        schedules[core].append(subgraph)
        ends[subgraph] = finish
        placement[subgraph] = core
        core_finish[core] = finish
    return (
        {
            "node_to_subgraph": {str(op): int(subgraph) for op, subgraph in mapping.items()},
            "core_schedules": schedules,
        },
        {
            "scheduler": "scene_b_heft" if use_upward_rank else "scene_b_topological_eft",
            "scene_b_cost_model": {
                "same_core_copy_delay": 0,
                "cross_core_copy_delay": cross_core_copy_delay,
                "cross_core_transfer_cycles": "2*ceil(bytes/bandwidth)+delay",
            },
            "upward_ranks": ranks if use_upward_rank else {},
            "estimated_task_costs": compute_costs,
            "predicted_core_finish": core_finish,
            "subgraphs_per_core": [len(schedule) for schedule in schedules],
            "placement": placement,
            "ends": ends,
            "dependency_pairs": sum(map(len, pred.values())),
        },
    )


def build_component_plan(
    graph: Graph,
    cores: int,
    *,
    config: ComponentConfig,
    problem: int,
    capacity: Mapping[str, int],
    bandwidth: float,
    scene_a_cross_wait: float = 1000,
    scene_a_same_wait: float = 100,
    scene_b_cross_copy_delay: float = 500,
    seed: int = 0,
    parts_factor: int = 2,
    merge_fraction: float = 0.25,
    merge_load_factor: float = 1.15,
    merge_max_accepted: int = 8,
) -> Tuple[Dict[str, object], Dict[str, object]]:
    """Construct one valid plan for a component-ablation treatment."""

    if problem not in {1, 2, 3}:
        raise ValueError("component ablation supports problems 1, 2 and 3")
    if cores < 1 or parts_factor < 1:
        raise ValueError("cores and parts_factor must be positive")
    if config.partition not in {"metis", "topological"}:
        raise ValueError("unknown partition setting")
    if config.repair not in {"level", "singleton_fallback"}:
        raise ValueError("unknown repair setting")
    if config.merge not in {"none", "conservative", "adaptive"}:
        raise ValueError("unknown merge setting")
    if config.scheduler not in {"heft", "topological_eft"}:
        raise ValueError("unknown scheduler setting")

    requested_parts = cores * parts_factor
    if config.partition == "metis":
        mapping, partition = balanced_partition(graph, requested_parts, seed=seed)
    else:
        mapping, partition = topological_balanced_partition(graph, requested_parts)
    if config.repair == "level":
        mapping, repair = repair_acyclic(graph, mapping)
    else:
        mapping, repair = repair_with_singleton_fallback(graph, mapping)

    if config.merge == "none":
        merge_events: List[Dict[str, object]] = []
    elif config.merge == "conservative":
        mapping, merge_events = merge_hotspots(
            graph,
            mapping,
            cores,
            dict(capacity),
            fraction=merge_fraction,
            load_factor=merge_load_factor,
        )
    else:
        mapping, merge_events = adaptive_merge_hotspots(
            graph,
            mapping,
            cores,
            dict(capacity),
            bandwidth=bandwidth,
            scene="A" if problem == 1 else "B",
            cross_copy_delay=scene_a_cross_wait if problem == 1 else scene_b_cross_copy_delay,
            fraction=merge_fraction,
            load_factor=merge_load_factor,
            max_accepted=merge_max_accepted,
        )

    if problem != 1:
        plan, scheduling = scene_b_list_schedule(
            graph,
            mapping,
            cores,
            bandwidth=bandwidth,
            cross_core_copy_delay=scene_b_cross_copy_delay,
            use_upward_rank=config.scheduler == "heft",
        )
    elif config.scheduler == "heft":
        plan, scheduling = heft_schedule(
            graph,
            mapping,
            cores,
            bandwidth=bandwidth,
            cross_wait=scene_a_cross_wait,
            same_wait=scene_a_same_wait,
        )
    else:
        plan, scheduling = topological_eft_schedule(
            graph,
            mapping,
            cores,
            bandwidth=bandwidth,
            cross_wait=scene_a_cross_wait,
            same_wait=scene_a_same_wait,
        )
    # Structural validity is a hard guard before the expensive official run.
    derive_multicore_plan(graph.raw, plan)
    audit: Dict[str, object] = {
        "component_config": config.as_dict(),
        "problem": problem,
        "seed": seed,
        "parts_factor": parts_factor,
        "partition": partition,
        "repair": repair,
        "merge_events": merge_events,
        "merge_attempts": len(merge_events),
        "accepted_merges": sum(bool(event.get("accepted")) for event in merge_events),
        "scheduling": scheduling,
        "final_subgraphs": len(set(mapping.values())),
    }
    return plan, audit

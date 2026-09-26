"""Scene-B-aware candidate generation for the multi-core scheduling problem.

The contest interface lets a solver choose only an operation-to-subgraph map and
the ordered subgraphs on each core.  It does *not* expose cache addresses or a
spill policy.  This module therefore uses a two-level method:

1. A deterministic Scene-B surrogate ranks legal one-subgraph relocation
   neighbours.  It distinguishes cross-core transfers from same-core reuse,
   estimates per-core L1/UB resident peaks from subgraph lifetimes, and keeps
   pipe load in the score.  Resident overflow is a soft penalty: the official
   evaluator, rather than this proxy, inserts spill/reload operations.
2. A fixed number of candidates is evaluated by the unmodified official
   problem-2 evaluator.  The lexicographically best official
   ``(makespan, added_copy_bytes, name)`` result becomes the next local-search
   incumbent.

This is deliberately an evaluator-in-the-loop heuristic, not a claim of a
closed-form Scene-B simulator or of global optimality.  ``cabp.py`` remains a
generic seed-plan generator; callers can pass its plans through
``search_scene_b_portfolio`` without changing that module.

Run a small structural and official-case smoke test from this directory with:

    python scene_b.py --self-test
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from cabp import Graph, build_plan, topo
from official import (
    ATTACHMENT,
    CONFIG,
    derive_multicore_plan,
    evaluate,
    read_evaluation_config,
    read_scene_a_config,
    read_scene_b_config,
)


OfficialEvaluator = Callable[[dict[str, Any], dict[str, Any], int], dict[str, Any]]


def plan_sha256(plan: Mapping[str, Any]) -> str:
    """Return a stable hash for a submitted two-field plan."""
    payload = json.dumps(plan, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _scene_b_settings(
    capacity: Mapping[str, int] | None,
    bandwidth: float | None,
    cross_core_copy_delay: float | None,
) -> tuple[dict[str, int], float, float]:
    """Read omitted fixed settings from the official config exactly once."""
    if capacity is None or bandwidth is None or cross_core_copy_delay is None:
        common = read_evaluation_config(str(CONFIG))
        scene_b = read_scene_b_config(str(CONFIG))
        if capacity is None:
            capacity = common["capacity"]
        if bandwidth is None:
            bandwidth = common["bandwidth"]
        if cross_core_copy_delay is None:
            cross_core_copy_delay = scene_b["cross_core_copy_delay_cycles"]
    result_capacity = {str(pos): int(limit) for pos, limit in dict(capacity).items()}
    if bandwidth is None or bandwidth <= 0:
        raise ValueError("bandwidth must be positive")
    if cross_core_copy_delay is None or cross_core_copy_delay < 0:
        raise ValueError("cross_core_copy_delay must be non-negative")
    return result_capacity, float(bandwidth), float(cross_core_copy_delay)


def _result_metrics(result: Mapping[str, Any]) -> dict[str, Any]:
    """Extract the official fields used for selection and auditing."""
    movement = result["data_movement_bytes"]
    peaks = list(result["memory_peak_by_core"].values())
    return {
        "makespan_cycles": result["makespan"],
        "extra_traffic_bytes": movement["added_copy_bytes"],
        "scheduled_copy_bytes": movement["scheduled_copy_bytes"],
        "spill_bytes": movement["spill_added_copy_bytes"],
        "peak_L1_bytes": max((peak.get("L1", 0) for peak in peaks), default=0),
        "peak_UB_bytes": max((peak.get("UB", 0) for peak in peaks), default=0),
        "cross_task_traffic": result.get("cross_task_traffic"),
    }


def _validate_official_result(result: Mapping[str, Any]) -> dict[str, bool]:
    """Check the observable feasibility invariants of an official result.

    The official Scene-B evaluator handles actual spill insertion.  This check
    is intentionally post-evaluation and does not turn the proxy peak into an
    invalidity rule.
    """
    failures: list[str] = []
    for core, peak in result["memory_peak_by_core"].items():
        for pos, limit in result["capacity_bytes"].items():
            if peak.get(pos, 0) > limit:
                failures.append(f"core {core} exceeds {pos}")
    operations = [
        operation
        for core in result.get("per_core_timeline", ())
        for operation in core.get("ops", ())
    ]
    if operations:
        last_end = max(operation["end"] for operation in operations)
        if abs(last_end - result["makespan"]) > 1e-7:
            failures.append("makespan differs from last operation end")
    movement = result["data_movement_bytes"]
    if (movement["scheduled_copy_bytes"] - movement["original_graph_copy_bytes"]
            != movement["added_copy_bytes"]):
        failures.append("traffic conservation failed")
    if failures:
        raise ValueError("; ".join(failures))
    return {
        "official_execution_validation": True,
        "capacity_valid": True,
        "traffic_accounting_valid": True,
        "makespan_timeline_valid": True,
    }


def _plan_view(graph: Graph, plan: Mapping[str, Any]) -> dict[str, Any]:
    """Validate a plan through the same public contest-plan derivation path."""
    return derive_multicore_plan(graph.raw, dict(plan))


def _plan_from_assignment(
    graph: Graph,
    mapping: Mapping[int, int],
    assignment: Mapping[int, int],
    cores: int,
) -> dict[str, Any]:
    """Create a legal plan after relocating complete subgraphs between cores.

    A global topological quotient order is filtered onto each core.  That makes
    every same-core dependency ordered correctly after a relocation while
    preserving the operation-to-subgraph partition.
    """
    expected = set(mapping.values())
    if set(assignment) != expected:
        raise ValueError("assignment must cover every subgraph exactly once")
    if any(core < 0 or core >= cores for core in assignment.values()):
        raise ValueError("subgraph assignment contains an invalid core")
    quotient_pred, quotient_succ = graph.quotient(mapping)
    order = topo(quotient_pred, quotient_succ)
    schedules = [[] for _ in range(cores)]
    for subgraph in order:
        schedules[assignment[subgraph]].append(subgraph)
    plan = {
        "node_to_subgraph": {str(op): int(subgraph) for op, subgraph in mapping.items()},
        "core_schedules": schedules,
    }
    # Keep this validation close to construction.  It catches future changes to
    # plan syntax or to the contest's same-core ordering rule.
    derive_multicore_plan(graph.raw, plan)
    return plan


def _tensor_proxy_data(
    graph: Graph,
    view: Mapping[str, Any],
    capacity: Mapping[str, int],
    bandwidth: float,
    cross_core_copy_delay: float,
) -> dict[str, Any]:
    """Compute Scene-B communication and resident-lifetime proxy quantities."""
    mapping: Mapping[int, int] = view["mapping"]
    core_by_subgraph: Mapping[int, int] = view["core_by_subgraph"]
    core_by_op = {op: core_by_subgraph[subgraph] for op, subgraph in mapping.items()}
    cores = view["num_cores"]
    order_index = {
        core: {subgraph: index for index, subgraph in enumerate(view["core_orders"][core])}
        for core in range(cores)
    }

    transfer_out = [0.0] * cores
    transfer_in = [0.0] * cores
    input_fetch = [0] * cores
    cross_core_bytes = 0
    cross_core_links = 0
    colocated_bytes = 0
    shared_input_reuse_bytes = 0
    intervals: dict[int, dict[str, list[tuple[int, int, int, int]]]] = {
        core: {pos: [] for pos in capacity} for core in range(cores)
    }

    eligible = set(mapping)
    for tensor_id in sorted(graph.tensors):
        tensor = graph.tensors[tensor_id]
        size = int(tensor["size"])
        producers = sorted(graph.producers[tensor_id] & eligible)
        consumers = sorted(graph.consumers[tensor_id] & eligible)
        if not producers and not consumers:
            continue
        producer_cores = sorted({core_by_op[op] for op in producers})
        consumer_cores = sorted({core_by_op[op] for op in consumers})

        # This follows the official Scene-B task builder: an internal tensor
        # crossing source-core -> target-core creates one COPY_OUT/COPY_IN pair;
        # an original graph input is fetched once for each consumer core.
        if producers:
            for source_core in producer_cores:
                for target_core in consumer_cores:
                    if source_core == target_core:
                        colocated_bytes += size
                        continue
                    cross_core_bytes += size
                    cross_core_links += 1
                    cycles = 2.0 * size / bandwidth + cross_core_copy_delay
                    transfer_out[source_core] += cycles
                    transfer_in[target_core] += cycles
        else:
            for core in consumer_cores:
                input_fetch[core] += size
            consumer_subgraphs_by_core: dict[int, set[int]] = defaultdict(set)
            for op in consumers:
                consumer_subgraphs_by_core[core_by_op[op]].add(mapping[op])
            for subgraphs in consumer_subgraphs_by_core.values():
                shared_input_reuse_bytes += size * max(0, len(subgraphs) - 1)

        # The evaluator converts DDR logical tensors to local UB copies within a
        # core Task.  A tensor is treated as live from its earliest involved
        # subgraph to its latest involved subgraph on that core.  The inclusive
        # interval deliberately errs towards a larger peak, then turns excess
        # into a soft spill-risk penalty below.
        resident_pos = "UB" if tensor.get("pos") == "DDR" else tensor.get("pos")
        if resident_pos not in capacity:
            continue
        for core in range(cores):
            involved = [
                mapping[op] for op in producers + consumers
                if core_by_op[op] == core
            ]
            if not involved:
                continue
            slots = [order_index[core][subgraph] for subgraph in involved]
            intervals[core][resident_pos].append(
                (min(slots), max(slots), size, tensor_id))

    # Direct op -> op edges are rare in the supplied graphs but are permitted by
    # the official interface.  Account for their declared data size when present.
    for edge in graph.raw.get("edges", ()):
        source, target = edge.get("source"), edge.get("target")
        if source not in eligible or target not in eligible:
            continue
        source_core, target_core = core_by_op[source], core_by_op[target]
        size = max(0, int(edge.get("data_size", 0)))
        if source_core == target_core:
            colocated_bytes += size
            continue
        cross_core_bytes += size
        cross_core_links += 1
        cycles = 2.0 * size / bandwidth + cross_core_copy_delay
        transfer_out[source_core] += cycles
        transfer_in[target_core] += cycles

    resident_peak = {core: {} for core in range(cores)}
    overflow = {core: {} for core in range(cores)}
    for core in range(cores):
        for pos, limit in capacity.items():
            events: dict[int, int] = defaultdict(int)
            for start, end, size, _ in intervals[core][pos]:
                events[start] += size
                events[end + 1] -= size
            used, peak = 0, 0
            for slot in sorted(events):
                used += events[slot]
                peak = max(peak, used)
            resident_peak[core][pos] = peak
            overflow[core][pos] = max(0, peak - limit)

    return {
        "transfer_out_cycles": transfer_out,
        "transfer_in_cycles": transfer_in,
        "input_fetch_bytes": input_fetch,
        "cross_core_bytes": cross_core_bytes,
        "cross_core_links": cross_core_links,
        "same_core_reuse_bytes": colocated_bytes,
        "shared_input_reuse_bytes": shared_input_reuse_bytes,
        "resident_peak_bytes": resident_peak,
        "resident_overflow_bytes": overflow,
    }


def scene_b_surrogate(
    graph: Graph,
    plan: Mapping[str, Any],
    *,
    capacity: Mapping[str, int] | None = None,
    bandwidth: float | None = None,
    cross_core_copy_delay: float | None = None,
) -> dict[str, Any]:
    """Return a deterministic Scene-B ranking proxy for one legal plan.

    The score is used only to rank local neighbours.  Each core receives its
    maximum pipe workload, half its inbound/outbound cross-core delay, its input
    fetch time, and a two-way DDR-time penalty for predicted resident overflow.
    The maximum core burden plus a small global transfer term discourages both
    extreme imbalance and excessive cross-core traffic.
    """
    capacity, bandwidth, cross_core_copy_delay = _scene_b_settings(
        capacity, bandwidth, cross_core_copy_delay)
    view = _plan_view(graph, plan)
    cores = view["num_cores"]
    proxy = _tensor_proxy_data(
        graph, view, capacity, bandwidth, cross_core_copy_delay)

    pipe_work: list[dict[str, int]] = [defaultdict(int) for _ in range(cores)]
    for operation, subgraph in view["mapping"].items():
        core = view["core_by_subgraph"][subgraph]
        op = graph.ops[operation]
        pipe_work[core][op["pipe"]] += int(op["cycles"])
    max_pipe_work = [max(work.values(), default=0) for work in pipe_work]
    mean_work = sum(max_pipe_work) / max(1, cores)

    per_core: list[dict[str, Any]] = []
    burdens: list[float] = []
    total_overflow = 0
    for core in range(cores):
        overflow = sum(proxy["resident_overflow_bytes"][core].values())
        total_overflow += overflow
        # Each overflow byte is conservatively charged for one spill-out and one
        # reload.  It stays a penalty rather than a rejection because Step2 owns
        # the real feasible spill sequence.
        spill_penalty = 2.0 * overflow / bandwidth
        transfer_burden = 0.5 * (
            proxy["transfer_out_cycles"][core]
            + proxy["transfer_in_cycles"][core]
        )
        input_penalty = proxy["input_fetch_bytes"][core] / bandwidth
        burden = max_pipe_work[core] + transfer_burden + input_penalty + spill_penalty
        burdens.append(burden)
        per_core.append({
            "core": core,
            "max_pipe_work_cycles": max_pipe_work[core],
            "transfer_burden_cycles": transfer_burden,
            "input_fetch_cycles": input_penalty,
            "soft_spill_penalty_cycles": spill_penalty,
            "burden_cycles": burden,
            "resident_peak_bytes": proxy["resident_peak_bytes"][core],
            "resident_overflow_bytes": proxy["resident_overflow_bytes"][core],
        })
    global_transfer = (
        2.0 * proxy["cross_core_bytes"] / bandwidth
        + proxy["cross_core_links"] * cross_core_copy_delay
    )
    # The small global term breaks ties between plans with a similar critical
    # core while retaining the critical-path-oriented max burden as the main
    # term.  It is a ranking heuristic, not an official timing formula.
    score = max(burdens, default=0.0) + 0.05 * global_transfer
    return {
        "surrogate_score": score,
        "score_components": {
            "max_core_burden_cycles": max(burdens, default=0.0),
            "global_cross_core_cycles": global_transfer,
            "soft_overflow_bytes": total_overflow,
        },
        "cross_core_bytes": proxy["cross_core_bytes"],
        "cross_core_links": proxy["cross_core_links"],
        "same_core_reuse_bytes": proxy["same_core_reuse_bytes"],
        "shared_input_reuse_bytes": proxy["shared_input_reuse_bytes"],
        "max_pipe_load_imbalance": (
            max(max_pipe_work, default=0) / mean_work if mean_work else 1.0
        ),
        "per_core": per_core,
        "settings": {
            "capacity": dict(capacity),
            "bandwidth_bytes_per_cycle": bandwidth,
            "cross_core_copy_delay_cycles": cross_core_copy_delay,
        },
    }


def _cross_subgraph_edges(graph: Graph, view: Mapping[str, Any]) -> Iterable[tuple[int, int, int]]:
    """Yield high-value producer/consumer subgraph pairs for relocation moves."""
    mapping: Mapping[int, int] = view["mapping"]
    weights: dict[tuple[int, int], int] = defaultdict(int)
    for tensor_id, tensor in graph.tensors.items():
        sources = {mapping[op] for op in graph.producers[tensor_id] if op in mapping}
        targets = {mapping[op] for op in graph.consumers[tensor_id] if op in mapping}
        for source in sources:
            for target in targets:
                if source != target:
                    weights[source, target] += int(tensor["size"])
    for (source, target), size in sorted(weights.items(), key=lambda item: (-item[1], item[0])):
        if size:
            yield source, target, size


def colocation_neighbors(
    graph: Graph,
    plan: Mapping[str, Any],
    *,
    max_edges: int = 24,
    capacity: Mapping[str, int] | None = None,
    bandwidth: float | None = None,
    cross_core_copy_delay: float | None = None,
) -> list[dict[str, Any]]:
    """Generate legal one-subgraph moves that can create Scene-B reuse.

    For each high-traffic cross-core subgraph pair, both endpoint-to-other-core
    relocations are considered.  The original partition is retained, so this
    differs from blindly merging subgraphs: Scene B can keep their separate
    priority positions while placing them inside one physical Task.
    """
    if max_edges < 1:
        raise ValueError("max_edges must be positive")
    capacity, bandwidth, cross_core_copy_delay = _scene_b_settings(
        capacity, bandwidth, cross_core_copy_delay)
    view = _plan_view(graph, plan)
    mapping: Mapping[int, int] = view["mapping"]
    original_assignment = dict(view["core_by_subgraph"])
    cores = view["num_cores"]
    baseline_proxy = scene_b_surrogate(
        graph, plan, capacity=capacity, bandwidth=bandwidth,
        cross_core_copy_delay=cross_core_copy_delay)
    seen = {plan_sha256(plan)}
    neighbours: list[dict[str, Any]] = []

    for edge_index, (source, target, bytes_) in enumerate(_cross_subgraph_edges(graph, view)):
        if edge_index >= max_edges:
            break
        source_core = original_assignment[source]
        target_core = original_assignment[target]
        if source_core == target_core:
            continue
        for moved, destination, role in (
            (target, source_core, "consumer_to_producer_core"),
            (source, target_core, "producer_to_consumer_core"),
        ):
            assignment = dict(original_assignment)
            old_core = assignment[moved]
            if old_core == destination:
                continue
            assignment[moved] = destination
            candidate_plan = _plan_from_assignment(graph, mapping, assignment, cores)
            candidate_hash = plan_sha256(candidate_plan)
            if candidate_hash in seen:
                continue
            seen.add(candidate_hash)
            proxy = scene_b_surrogate(
                graph, candidate_plan, capacity=capacity, bandwidth=bandwidth,
                cross_core_copy_delay=cross_core_copy_delay)
            neighbours.append({
                "plan": candidate_plan,
                "plan_sha256": candidate_hash,
                "move": {
                    "kind": "colocate",
                    "role": role,
                    "subgraph": moved,
                    "from_core": old_core,
                    "to_core": destination,
                    "edge": [source, target],
                    "edge_bytes": bytes_,
                },
                "surrogate": proxy,
                "estimated_score_delta": (
                    baseline_proxy["surrogate_score"] - proxy["surrogate_score"]
                ),
            })
    neighbours.sort(key=lambda item: (
        item["surrogate"]["surrogate_score"],
        item["surrogate"]["cross_core_bytes"],
        item["surrogate"]["score_components"]["soft_overflow_bytes"],
        item["plan_sha256"],
    ))
    return neighbours


def _official_key(record: Mapping[str, Any]) -> tuple[float, float, str]:
    official = record["official"]
    return (
        float(official["makespan_cycles"]),
        float(official["extra_traffic_bytes"]),
        str(record["candidate"]),
    )


def _evaluate_candidate(
    graph_json: dict[str, Any],
    candidate: str,
    plan: dict[str, Any],
    surrogate: Mapping[str, Any],
    *,
    parent: str | None,
    move: Mapping[str, Any] | None,
    evaluator: OfficialEvaluator,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Evaluate one candidate and retain an auditable compact receipt."""
    receipt: dict[str, Any] = {
        "candidate": candidate,
        "parent": parent,
        "move": dict(move) if move else None,
        "plan_sha256": plan_sha256(plan),
        "surrogate": dict(surrogate),
    }
    try:
        result = evaluator(graph_json, plan, 2)
        receipt.update({
            "status": "ok",
            "official": _result_metrics(result),
            "validation": _validate_official_result(result),
        })
        return receipt, result
    except Exception as exc:  # Keep failed official attempts visible in the audit.
        receipt.update({"status": "error", "error": f"{type(exc).__name__}: {exc}"})
        return receipt, None


def search_scene_b_portfolio(
    graph_json: dict[str, Any],
    base_candidates: Mapping[str, Mapping[str, Any]],
    *,
    budget: int = 12,
    neighbours_per_round: int = 4,
    max_edges: int = 24,
    capacity: Mapping[str, int] | None = None,
    bandwidth: float | None = None,
    cross_core_copy_delay: float | None = None,
    evaluator: OfficialEvaluator | None = None,
) -> dict[str, Any]:
    """Run a fixed-budget Scene-B local search over legal co-location moves.

    ``budget`` counts official problem-2 evaluator invocations, including each
    supplied base candidate and failed attempts.  At each round, the best
    official incumbent produces deterministic, Scene-B-surrogate-ranked
    relocation neighbours.  An official result is accepted only if its
    lexicographic ``(makespan, added_copy_bytes, candidate name)`` key improves
    the incumbent.  All probes, failures and rejections remain in ``records``.
    """
    if not base_candidates:
        raise ValueError("base_candidates must not be empty")
    if budget < len(base_candidates):
        raise ValueError("budget must cover every supplied base candidate")
    if neighbours_per_round < 1:
        raise ValueError("neighbours_per_round must be positive")
    capacity, bandwidth, cross_core_copy_delay = _scene_b_settings(
        capacity, bandwidth, cross_core_copy_delay)
    evaluator = evaluate if evaluator is None else evaluator
    graph = Graph(graph_json)

    records: list[dict[str, Any]] = []
    plans_by_hash: dict[str, dict[str, Any]] = {}
    evaluated_hashes: set[str] = set()
    incumbent: dict[str, Any] | None = None
    incumbent_plan: dict[str, Any] | None = None
    official_calls = 0

    # Evaluate every named seed.  Duplicated seed plans are recorded without
    # spending evaluator budget, which avoids presenting repeated scoring as
    # independent evidence.
    for name in sorted(base_candidates):
        plan = copy.deepcopy(dict(base_candidates[name]))
        hash_ = plan_sha256(plan)
        plans_by_hash[hash_] = plan
        surrogate = scene_b_surrogate(
            graph, plan, capacity=capacity, bandwidth=bandwidth,
            cross_core_copy_delay=cross_core_copy_delay)
        if hash_ in evaluated_hashes:
            records.append({
                "candidate": name,
                "parent": None,
                "move": None,
                "plan_sha256": hash_,
                "surrogate": surrogate,
                "status": "duplicate_plan",
            })
            continue
        evaluated_hashes.add(hash_)
        receipt, _ = _evaluate_candidate(
            graph_json, name, plan, surrogate, parent=None, move=None,
            evaluator=evaluator)
        official_calls += 1
        receipt["accepted"] = False
        if receipt["status"] == "ok" and (
            incumbent is None or _official_key(receipt) < _official_key(incumbent)
        ):
            receipt["accepted"] = True
            receipt["acceptance_reason"] = "best_official_seed"
            incumbent, incumbent_plan = receipt, plan
        elif receipt["status"] == "ok":
            receipt["acceptance_reason"] = "not_best_official_seed"
        records.append(receipt)

    if incumbent is None or incumbent_plan is None:
        raise RuntimeError("all supplied Scene-B seed plans failed official evaluation")

    rounds: list[dict[str, Any]] = []
    round_index = 0
    while official_calls < budget:
        parent_name = str(incumbent["candidate"])
        raw_neighbours = colocation_neighbors(
            graph, incumbent_plan, max_edges=max_edges, capacity=capacity,
            bandwidth=bandwidth, cross_core_copy_delay=cross_core_copy_delay)
        candidates = [item for item in raw_neighbours if item["plan_sha256"] not in evaluated_hashes]
        if not candidates:
            rounds.append({
                "round": round_index,
                "parent": parent_name,
                "proposed_neighbours": len(raw_neighbours),
                "evaluated_neighbours": 0,
                "stop_reason": "no_unseen_legal_neighbour",
            })
            break

        batch = candidates[:min(neighbours_per_round, budget - official_calls)]
        before = _official_key(incumbent)
        accepted_this_round: list[str] = []
        for index, item in enumerate(batch, start=1):
            candidate_name = f"scene_b_r{round_index:02d}_{index:02d}_{item['plan_sha256'][:10]}"
            candidate_plan = item["plan"]
            evaluated_hashes.add(item["plan_sha256"])
            plans_by_hash[item["plan_sha256"]] = candidate_plan
            receipt, _ = _evaluate_candidate(
                graph_json, candidate_name, candidate_plan, item["surrogate"],
                parent=parent_name, move=item["move"], evaluator=evaluator)
            official_calls += 1
            receipt["estimated_score_delta"] = item["estimated_score_delta"]
            receipt["accepted"] = False
            if receipt["status"] == "ok" and _official_key(receipt) < _official_key(incumbent):
                receipt["accepted"] = True
                receipt["acceptance_reason"] = "improved_official_lexicographic_score"
                incumbent, incumbent_plan = receipt, candidate_plan
                accepted_this_round.append(candidate_name)
            elif receipt["status"] == "ok":
                receipt["acceptance_reason"] = "not_better_than_current_official_incumbent"
            records.append(receipt)
        rounds.append({
            "round": round_index,
            "parent": parent_name,
            "proposed_neighbours": len(raw_neighbours),
            "unseen_neighbours": len(candidates),
            "evaluated_neighbours": len(batch),
            "official_key_before": before,
            "accepted_candidates": accepted_this_round,
            "official_key_after": _official_key(incumbent),
        })
        round_index += 1

    return {
        "selected_name": incumbent["candidate"],
        "selected_plan": copy.deepcopy(incumbent_plan),
        "selected_official": dict(incumbent["official"]),
        "records": records,
        "rounds": rounds,
        "search_metadata": {
            "method": "scene_b_colocation_fixed_budget_official_local_search",
            "budget": budget,
            "official_evaluations": official_calls,
            "neighbours_per_round": neighbours_per_round,
            "max_cross_subgraph_edges_per_round": max_edges,
            "capacity": dict(capacity),
            "bandwidth_bytes_per_cycle": bandwidth,
            "cross_core_copy_delay_cycles": cross_core_copy_delay,
            "proxy": {
                "cross_core": "2*bytes/bandwidth + delay per source-core/target-core pair",
                "same_core": "no explicit cross-core COPY pair; tracked as reuse bytes",
                "resident_peak": "inclusive subgraph lifetime peak; overflow is a soft two-way DDR penalty",
                "load": "maximum per-core pipe workload plus communication and soft-spill burden",
            },
            "selection": "official (makespan, added_copy_bytes, candidate_name)",
        },
    }


def make_scene_b_seed_candidates(
    graph_json: dict[str, Any],
    cores: int,
    *,
    parts_factors: Iterable[int] = (1, 2),
    seed: int = 0,
    capacity: Mapping[str, int] | None = None,
    bandwidth: float | None = None,
    cross_core_copy_delay: float | None = None,
) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """Create CABP seed plans for the Scene-B local search.

    ``build_plan`` is used only to obtain diverse legal partitions.  Its
    generic timing arguments receive the real Scene-B cross-core delay and no
    Scene-A same-task delay; the following search performs the B-specific
    co-location optimization and official scoring.
    """
    if cores < 1:
        raise ValueError("cores must be positive")
    capacity, bandwidth, cross_core_copy_delay = _scene_b_settings(
        capacity, bandwidth, cross_core_copy_delay)
    graph = Graph(graph_json)
    candidates: dict[str, dict[str, Any]] = {}
    audits: dict[str, Any] = {}
    for factor in parts_factors:
        if factor < 1:
            raise ValueError("parts_factors must contain positive integers")
        name = "cabp_N" if factor == 1 else f"cabp_{factor}N"
        plan, audit = build_plan(
            graph, cores, seed=seed, parts_factor=int(factor),
            capacity=capacity, bandwidth=bandwidth,
            cross_wait=cross_core_copy_delay, same_wait=0,
        )
        candidates[name] = plan
        audits[name] = audit
    return candidates, {
        "seed_generator": "generic_cabp_partition_seed_only",
        "seed": seed,
        "scene_b_settings": {
            "capacity": dict(capacity),
            "bandwidth_bytes_per_cycle": bandwidth,
            "cross_core_copy_delay_cycles": cross_core_copy_delay,
        },
        "seed_audits": audits,
    }


def build_scene_b_portfolio(
    graph_json: dict[str, Any],
    cores: int,
    *,
    base_candidates: Mapping[str, Mapping[str, Any]] | None = None,
    budget: int = 12,
    neighbours_per_round: int = 4,
    max_edges: int = 24,
    capacity: Mapping[str, int] | None = None,
    bandwidth: float | None = None,
    cross_core_copy_delay: float | None = None,
    evaluator: OfficialEvaluator | None = None,
) -> dict[str, Any]:
    """Convenience entry point returning an auditable Scene-B portfolio result."""
    seeds_meta = None
    if base_candidates is None:
        base_candidates, seeds_meta = make_scene_b_seed_candidates(
            graph_json, cores, capacity=capacity, bandwidth=bandwidth,
            cross_core_copy_delay=cross_core_copy_delay)
    result = search_scene_b_portfolio(
        graph_json, base_candidates, budget=budget,
        neighbours_per_round=neighbours_per_round, max_edges=max_edges,
        capacity=capacity, bandwidth=bandwidth,
        cross_core_copy_delay=cross_core_copy_delay, evaluator=evaluator)
    if seeds_meta is not None:
        result["seed_metadata"] = seeds_meta
    return result


def _tiny_graph() -> dict[str, Any]:
    """A three-subgraph chain used to test legal relocation construction."""
    return {
        "ops": [
            {"id": 0, "op": "ADD", "pipe": "PIPE_V", "cycles": 8},
            {"id": 1, "op": "MUL", "pipe": "PIPE_M", "cycles": 8},
            {"id": 2, "op": "ADD", "pipe": "PIPE_V", "cycles": 8},
        ],
        "tensors": [
            {"id": 10, "pos": "UB", "size": 4096},
            {"id": 11, "pos": "UB", "size": 4096},
        ],
        "edges": [
            {"source": 0, "target": 10}, {"source": 10, "target": 1},
            {"source": 1, "target": 11}, {"source": 11, "target": 2},
        ],
    }


def _self_test() -> None:
    """Run a cheap structural test and one official case-001 search smoke test."""
    raw = _tiny_graph()
    graph = Graph(raw)
    split_plan = {
        "node_to_subgraph": {"0": 0, "1": 1, "2": 2},
        "core_schedules": [[0, 2], [1]],
    }
    split_proxy = scene_b_surrogate(
        graph, split_plan, capacity={"L1": 524288, "UB": 131072},
        bandwidth=60, cross_core_copy_delay=500)
    neighbours = colocation_neighbors(
        graph, split_plan, max_edges=4, capacity={"L1": 524288, "UB": 131072},
        bandwidth=60, cross_core_copy_delay=500)
    assert neighbours, "tiny graph should produce a legal co-location neighbour"
    for neighbour in neighbours:
        derive_multicore_plan(raw, neighbour["plan"])
    assert any(
        item["surrogate"]["cross_core_bytes"] < split_proxy["cross_core_bytes"]
        for item in neighbours
    ), "co-location must lower the proxy cross-core bytes on the tiny chain"

    case = json.loads((ATTACHMENT / "data" / "case_001.json").read_text(encoding="utf-8"))
    settings = read_evaluation_config(str(CONFIG))
    scene_a = read_scene_a_config(str(CONFIG))
    seed_plan, _ = build_plan(
        Graph(case), 2, seed=0, parts_factor=2,
        capacity=settings["capacity"], bandwidth=settings["bandwidth"],
        cross_wait=scene_a["task_cross_core_wait_cycles"],
        same_wait=scene_a["task_same_core_wait_cycles"],
    )
    search = search_scene_b_portfolio(
        case, {"case001_seed": seed_plan}, budget=2, neighbours_per_round=1,
        max_edges=4)
    derive_multicore_plan(case, search["selected_plan"])
    assert search["search_metadata"]["official_evaluations"] == 2
    assert search["selected_official"]["makespan_cycles"] > 0
    print(json.dumps({
        "status": "ok",
        "selected": search["selected_name"],
        "official_evaluations": search["search_metadata"]["official_evaluations"],
        "makespan_cycles": search["selected_official"]["makespan_cycles"],
    }, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Scene-B-aware CABP local-search helpers")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if not args.self_test:
        parser.error("use --self-test, or import build_scene_b_portfolio")
    _self_test()


if __name__ == "__main__":
    main()

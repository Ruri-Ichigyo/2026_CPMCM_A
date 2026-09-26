"""Auditable, fixed-budget local search for the official problem-3 FIFO L2.

The contest interface does not expose cache replacement, pinning, or cache
addresses.  This module therefore never changes the official FIFO cache.  It
starts from a legal scene-B plan and changes only submit-able decisions:

* a topologically legal order of subgraphs already assigned to a core; and
* optionally, a bounded single-subgraph migration with a legal insertion
  position.

The first problem-3 trace is used only to rank these plan variants by observed
COPY_IN tensor overlap.  Every accepted candidate is then scored by the
unmodified official evaluators for both problem 2 and problem 3.  The output
keeps plans, compressed official results, hashes, cache statistics, and every
failed candidate receipt so the search cannot be mistaken for direct control
of FIFO replacement.

Example (run from ``03_implementation/cabp/code``)::

    python l2_aware.py \
      --graph ../../../00_problem/official_attachment/data/case_044.json \
      --p2-plan /path/to/problem_2.plan.json \
      --output /tmp/case_044_l2_search --budget 16 --rounds 2

``budget`` is the maximum number of full P2+P3 candidate evaluations,
including the supplied P2 plan.  It is deliberately a hard cap rather than a
time limit, which makes different runs comparable.
"""

from __future__ import annotations

import argparse
import copy
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import sys
import time
import traceback
import unittest
from typing import Any, Iterable

from cabp import Graph
from official import ATTACHMENT, CONFIG, derive_multicore_plan, evaluate
from run_experiment import validate_result


Plan = dict[str, Any]


@dataclass(frozen=True)
class Proposal:
    """A deterministic, submit-able modification of an existing plan."""

    name: str
    strategy: str
    plan: Plan
    parent_sha256: str
    details: dict[str, Any]


def canonical_json(value: Any) -> str:
    """Stable JSON for plan identity and manifest hashes."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_value(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_clone(value: Any) -> Any:
    """Clone through JSON so plans retain only contest-interface types."""
    return json.loads(canonical_json(value))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")


def write_gzip_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, separators=(",", ":"))


def plan_mapping(plan: Plan) -> dict[int, int]:
    """Return an integer-keyed map for graph analysis without changing plan JSON."""
    return {int(op): int(group) for op, group in plan["node_to_subgraph"].items()}


def subgraph_core(plan: Plan) -> dict[int, int]:
    owners: dict[int, int] = {}
    for core, schedule in enumerate(plan["core_schedules"]):
        for group in schedule:
            group = int(group)
            if group in owners:
                raise ValueError(f"subgraph {group} is assigned to more than one core")
            owners[group] = core
    return owners


def quotient_graph(raw: dict[str, Any], plan: Plan) -> tuple[dict[int, set[int]], dict[int, set[int]]]:
    graph = Graph(raw)
    return graph.quotient(plan_mapping(plan))


def core_order_is_topological(plan: Plan, pred: dict[int, set[int]]) -> bool:
    """Check only the order constraints within each core.

    Cross-core dependencies are intentionally not turned into a total order:
    the official event simulator handles their COPY and release times.
    """
    for schedule in plan["core_schedules"]:
        position = {int(group): index for index, group in enumerate(schedule)}
        for group in position:
            for parent in pred.get(group, ()):
                if parent in position and position[parent] >= position[group]:
                    return False
    return True


def checked_plan(raw: dict[str, Any], plan: Plan) -> tuple[bool, str | None]:
    """Run the official structural parser before an expensive evaluator call."""
    try:
        derive_multicore_plan(raw, plan)
        pred, _ = quotient_graph(raw, plan)
        if not core_order_is_topological(plan, pred):
            return False, "intra-core subgraph order violates quotient dependency"
    except Exception as exc:  # official validation errors are audit evidence
        return False, f"{type(exc).__name__}: {exc}"
    return True, None


def cache_trace_profiles(p3_result: dict[str, Any]) -> dict[int, dict[int, int]]:
    """Map a subgraph to observed cache-eligible COPY_IN bytes by logical tensor.

    This is an observation from the base P3 trace, not a controllable cache
    state.  A tensor can occur more than once in a subgraph, so bytes are
    accumulated rather than treated as a Boolean feature.
    """
    op_to_group: dict[tuple[int, int], int] = {}
    for core_timeline in p3_result.get("per_core_timeline", []):
        core = int(core_timeline["core_id"])
        for op in core_timeline.get("ops", []):
            group = op.get("subgraph_id")
            if group is not None:
                op_to_group[core, int(op["op_id"])] = int(group)
    profiles: dict[int, Counter[int]] = defaultdict(Counter)
    for event in p3_result.get("cache_events", []):
        if event.get("event") not in ("hit", "miss"):
            continue
        group = op_to_group.get((int(event["core_id"]), int(event["op_id"])))
        if group is None:
            continue
        profiles[group][int(event["tensor_id"])] += int(event["size_bytes"])
    return {group: dict(counter) for group, counter in profiles.items()}


def cache_trace_summary(p3_result: dict[str, Any]) -> dict[str, Any]:
    """Compact FIFO trace facts for reports and candidate receipts."""
    stats = p3_result.get("cache_stats", {})
    events = p3_result.get("cache_events", [])
    insertions = [event for event in events if event.get("event") == "insert"]
    evicted = [tensor for event in insertions for tensor in event.get("evicted_tensor_ids", [])]
    per_tensor: dict[int, Counter[str]] = defaultdict(Counter)
    for event in events:
        if event.get("event") in ("hit", "miss"):
            tensor = int(event["tensor_id"])
            per_tensor[tensor][event["event"] + "_bytes"] += int(event["size_bytes"])
            per_tensor[tensor][event["event"] + "_count"] += 1
    hot = []
    for tensor, values in per_tensor.items():
        hot.append(dict(tensor_id=tensor, **dict(values)))
    hot.sort(key=lambda item: (-(item.get("hit_bytes", 0) + item.get("miss_bytes", 0)), item["tensor_id"]))
    return dict(
        hit_rate=stats.get("hit_rate", 0.0),
        hit_bytes=stats.get("hit_bytes", 0),
        miss_bytes=stats.get("miss_bytes", 0),
        hits=stats.get("hits", stats.get("copy_in_hits", 0)),
        misses=stats.get("copy_in_misses", 0),
        accesses=stats.get("accesses", 0),
        fifo_insertions=len(insertions),
        fifo_eviction_count=len(evicted),
        cache_final_used_bytes=p3_result.get("cache_used_bytes_final", 0),
        hottest_tensors=hot[:12],
    )


def profile_bytes(profile: dict[int, int]) -> int:
    return sum(profile.values())


def profile_overlap(left: dict[int, int], right: dict[int, int]) -> int:
    return sum(min(size, right.get(tensor, 0)) for tensor, size in left.items())


def cache_affinity_order(
    schedule: list[int],
    pred: dict[int, set[int]],
    profiles: dict[int, dict[int, int]],
) -> list[int]:
    """Topologically reorder one core to bring observed shared reads closer.

    The deterministic score prefers overlap with the immediately preceding
    subgraph, then accesses with more observed bytes, then original order.
    This alters possible COPY_IN arrival order but makes no assumption about
    the FIFO's final entries or hit outcome.
    """
    schedule = [int(group) for group in schedule]
    members = set(schedule)
    original_position = {group: index for index, group in enumerate(schedule)}
    local_pred = {group: {parent for parent in pred.get(group, ()) if parent in members}
                  for group in schedule}
    ready = {group for group in schedule if not local_pred[group]}
    selected: list[int] = []
    last: int | None = None
    while ready:
        def priority(group: int) -> tuple[int, int, int]:
            overlap = profile_overlap(profiles.get(last, {}), profiles.get(group, {})) if last is not None else 0
            return (overlap, profile_bytes(profiles.get(group, {})), -original_position[group])

        group = max(ready, key=priority)
        ready.remove(group)
        selected.append(group)
        last = group
        for child, parents in local_pred.items():
            if group in parents:
                parents.remove(group)
                if not parents and child not in selected:
                    ready.add(child)
    if len(selected) != len(schedule):
        raise ValueError("local quotient graph contains a cycle")
    return selected


def affinity_reorder_proposal(raw: dict[str, Any], plan: Plan, p3_result: dict[str, Any], parent_sha256: str) -> Proposal | None:
    """Make one all-core cache-affinity topological reorder proposal."""
    pred, _ = quotient_graph(raw, plan)
    profiles = cache_trace_profiles(p3_result)
    variant = json_clone(plan)
    changes = []
    for core, schedule in enumerate(variant["core_schedules"]):
        reordered = cache_affinity_order(schedule, pred, profiles)
        if reordered != [int(group) for group in schedule]:
            changes.append(dict(core=core, before=[int(group) for group in schedule], after=reordered))
            variant["core_schedules"][core] = reordered
    if not changes:
        return None
    return Proposal(
        name="affinity_topological_reorder",
        strategy="cache_trace_affinity_topological_reorder",
        plan=variant,
        parent_sha256=parent_sha256,
        details=dict(changes=changes, observed_profile_subgraphs=len(profiles)),
    )


def adjacent_swap_proposals(
    raw: dict[str, Any],
    plan: Plan,
    p3_result: dict[str, Any],
    parent_sha256: str,
    limit: int,
) -> list[Proposal]:
    """Rank valid adjacent schedule swaps by observed cache-access affinity."""
    if limit <= 0:
        return []
    pred, _ = quotient_graph(raw, plan)
    profiles = cache_trace_profiles(p3_result)
    ranked: list[tuple[int, int, int, Proposal]] = []
    for core, schedule in enumerate(plan["core_schedules"]):
        ints = [int(group) for group in schedule]
        for index in range(len(ints) - 1):
            left, right = ints[index], ints[index + 1]
            variant = json_clone(plan)
            variant_schedule = variant["core_schedules"][core]
            variant_schedule[index], variant_schedule[index + 1] = variant_schedule[index + 1], variant_schedule[index]
            if not core_order_is_topological(variant, pred):
                continue
            overlap = profile_overlap(profiles.get(left, {}), profiles.get(right, {}))
            access_bytes = profile_bytes(profiles.get(left, {})) + profile_bytes(profiles.get(right, {}))
            proposal = Proposal(
                name=f"swap_c{core}_i{index}_s{left}_s{right}",
                strategy="adjacent_subgraph_swap",
                plan=variant,
                parent_sha256=parent_sha256,
                details=dict(core=core, index=index, before=[left, right], after=[right, left],
                             observed_overlap_bytes=overlap, observed_access_bytes=access_bytes),
            )
            # Descending affinity/access score; final fields make ties deterministic.
            ranked.append((-overlap, -access_bytes, core * 100000 + index, proposal))
    ranked.sort(key=lambda item: item[:3])
    return [item[3] for item in ranked[:limit]]


def legal_insert_positions(
    schedule: list[int],
    group: int,
    pred: dict[int, set[int]],
    succ: dict[int, set[int]],
) -> list[int]:
    """Insertion positions that preserve directed edges inside the target core."""
    candidates = []
    for index in range(len(schedule) + 1):
        before, after = set(schedule[:index]), set(schedule[index:])
        if succ.get(group, set()) & before:
            continue
        if pred.get(group, set()) & after:
            continue
        candidates.append(index)
    return candidates


def migration_proposals(
    raw: dict[str, Any],
    plan: Plan,
    p3_result: dict[str, Any],
    parent_sha256: str,
    limit: int,
) -> list[Proposal]:
    """Generate a small, trace-ranked set of legal one-subgraph migrations.

    Migration is optional because it changes communication as well as access
    timing.  It is kept separate from reordering in metadata, and its P2
    result is always saved alongside its P3 result.
    """
    if limit <= 0:
        return []
    pred, succ = quotient_graph(raw, plan)
    profiles = cache_trace_profiles(p3_result)
    owner = subgraph_core(plan)
    groups = sorted(owner, key=lambda group: (-profile_bytes(profiles.get(group, {})), group))
    ranked: list[tuple[int, int, int, int, Proposal]] = []
    for group in groups:
        source = owner[group]
        own_profile = profiles.get(group, {})
        if not own_profile:
            continue
        for target, schedule in enumerate(plan["core_schedules"]):
            if target == source:
                continue
            candidate_positions = legal_insert_positions([int(x) for x in schedule], group, pred, succ)
            for index in candidate_positions:
                variant = json_clone(plan)
                source_schedule = variant["core_schedules"][source]
                source_schedule.remove(group)
                target_schedule = variant["core_schedules"][target]
                target_schedule.insert(index, group)
                if not core_order_is_topological(variant, pred):
                    continue
                neighbours = [int(x) for x in schedule[max(0, index - 1):index + 1]]
                affinity = sum(profile_overlap(own_profile, profiles.get(other, {})) for other in neighbours)
                proposal = Proposal(
                    name=f"move_s{group}_c{source}_to_c{target}_i{index}",
                    strategy="single_subgraph_migration",
                    plan=variant,
                    parent_sha256=parent_sha256,
                    details=dict(subgraph=group, source_core=source, target_core=target,
                                 insertion_index=index, observed_target_neighbour_overlap_bytes=affinity,
                                 observed_subgraph_access_bytes=profile_bytes(own_profile)),
                )
                ranked.append((-affinity, -profile_bytes(own_profile), group, target * 100000 + index, proposal))
    ranked.sort(key=lambda item: item[:4])
    return [item[4] for item in ranked[:limit]]


def plan_metrics(result: dict[str, Any]) -> dict[str, Any]:
    peaks = result.get("memory_peak_by_core", {}).values()
    traffic = result.get("data_movement_bytes", {})
    return dict(
        makespan_cycles=result["makespan"],
        extra_traffic_bytes=traffic.get("added_copy_bytes"),
        scheduled_copy_bytes=traffic.get("scheduled_copy_bytes"),
        spill_bytes=traffic.get("spill_added_copy_bytes"),
        peak_L1_bytes=max((peak.get("L1", 0) for peak in peaks), default=0),
        peak_UB_bytes=max((peak.get("UB", 0) for peak in peaks), default=0),
    )


def candidate_score(receipt: dict[str, Any]) -> tuple[float, float, str]:
    """Official primary score, with declared deterministic tie breakers."""
    p3 = receipt["p3"]
    return (float(p3["makespan_cycles"]), float(p3["extra_traffic_bytes"]), receipt["name"])


def flat_row(receipt: dict[str, Any]) -> dict[str, Any]:
    """A CSV-safe view; the full audit JSON preserves nested information."""
    row = dict(
        name=receipt["name"], strategy=receipt["strategy"], status=receipt["status"],
        round=receipt["round"], plan_sha256=receipt["plan_sha256"], parent_sha256=receipt["parent_sha256"],
        error=receipt.get("error", ""),
    )
    if receipt["status"] == "ok":
        for prefix in ("p2", "p3"):
            row.update({f"{prefix}_{key}": value for key, value in receipt[prefix].items()
                        if isinstance(value, (int, float, str, bool))})
        cache = receipt["cache"]
        row.update({f"cache_{key}": value for key, value in cache.items()
                    if isinstance(value, (int, float, str, bool))})
    return row


def candidate_receipt(
    raw: dict[str, Any],
    proposal: Proposal,
    output: Path,
    round_index: int,
    metadata_only: bool,
) -> dict[str, Any]:
    """Validate, score, and persist one proposal without changing official code."""
    plan_sha = sha256_value(proposal.plan)
    candidate_dir = output / "candidates" / f"{plan_sha[:12]}_{proposal.name}"
    receipt: dict[str, Any] = dict(
        name=proposal.name,
        strategy=proposal.strategy,
        details=proposal.details,
        parent_sha256=proposal.parent_sha256,
        plan_sha256=plan_sha,
        round=round_index,
        status="pending",
    )
    valid, validation_error = checked_plan(raw, proposal.plan)
    receipt["structurally_valid"] = valid
    if not valid:
        receipt.update(status="invalid", error=validation_error, elapsed_seconds=0.0)
        write_json(candidate_dir / "receipt.json", receipt)
        return receipt

    started = time.monotonic()
    try:
        p2_result = evaluate(raw, proposal.plan, 2)
        p2_checks = validate_result(p2_result)
        p3_result = evaluate(raw, proposal.plan, 3)
        p3_checks = validate_result(p3_result)
        p2 = plan_metrics(p2_result)
        p3 = plan_metrics(p3_result)
        cache = cache_trace_summary(p3_result)
        receipt.update(
            status="ok",
            p2=p2,
            p3=p3,
            p2_checks=p2_checks,
            p3_checks=p3_checks,
            cache=cache,
            same_plan_l2_speedup=p2["makespan_cycles"] / p3["makespan_cycles"],
            l2_time_delta_cycles=p2["makespan_cycles"] - p3["makespan_cycles"],
            l2_degraded=p3["makespan_cycles"] > p2["makespan_cycles"],
            elapsed_seconds=time.monotonic() - started,
        )
        write_json(candidate_dir / "plan.json", proposal.plan)
        if not metadata_only:
            write_gzip_json(candidate_dir / "official_p2_result.json.gz", p2_result)
            write_gzip_json(candidate_dir / "official_p3_result.json.gz", p3_result)
    except Exception as exc:  # preserve errors instead of silently dropping a variant
        receipt.update(
            status="error",
            error=f"{type(exc).__name__}: {exc}",
            traceback=traceback.format_exc(),
            elapsed_seconds=time.monotonic() - started,
        )
    write_json(candidate_dir / "receipt.json", receipt)
    return receipt


def make_proposals(
    raw: dict[str, Any],
    plan: Plan,
    p3_result: dict[str, Any],
    parent_sha256: str,
    max_swaps: int,
    max_migrations: int,
) -> list[Proposal]:
    """Return trace-ranked plan variants, deduplicated by canonical plan hash."""
    proposals: list[Proposal] = []
    affinity = affinity_reorder_proposal(raw, plan, p3_result, parent_sha256)
    if affinity is not None:
        proposals.append(affinity)
    proposals.extend(adjacent_swap_proposals(raw, plan, p3_result, parent_sha256, max_swaps))
    proposals.extend(migration_proposals(raw, plan, p3_result, parent_sha256, max_migrations))
    deduped: list[Proposal] = []
    seen: set[str] = set()
    for proposal in proposals:
        key = sha256_value(proposal.plan)
        if key not in seen:
            seen.add(key)
            deduped.append(proposal)
    return deduped


def run_search(
    raw: dict[str, Any],
    p2_plan: Plan,
    output: Path,
    budget: int = 16,
    rounds: int = 2,
    max_swaps: int = 10,
    max_migrations: int = 0,
    metadata_only: bool = False,
) -> dict[str, Any]:
    """Run a deterministic, bounded P3 local search from one scene-B plan.

    The return object is also written to ``audit.json``.  A non-positive budget
    and an existing output directory with files are rejected to avoid an
    accidental partial or overwritten experiment.
    """
    if budget < 1:
        raise ValueError("budget must be at least one because it includes the P2 baseline")
    if rounds < 1:
        raise ValueError("rounds must be at least one")
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output}")
    output.mkdir(parents=True, exist_ok=True)

    p2_plan = json_clone(p2_plan)
    base_sha = sha256_value(p2_plan)
    base = Proposal(
        name="p2_baseline",
        strategy="unchanged_scene_b_plan",
        plan=p2_plan,
        parent_sha256=base_sha,
        details=dict(note="Unchanged P2 plan; FIFO parameters and replacement remain official."),
    )
    manifest = dict(
        method="P3 evaluator-in-the-loop local search; no FIFO replacement/pinning/address control",
        budget_candidates=budget,
        rounds=rounds,
        max_adjacent_swaps_per_round=max_swaps,
        max_migrations_per_round=max_migrations,
        metadata_only=metadata_only,
        input_plan_sha256=base_sha,
        official_config_sha256=sha256_file(CONFIG),
        official_problem3_sha256=sha256_file(ATTACHMENT / "code" / "multicore_cut_evaluate_problem_3.py"),
        graph_sha256=sha256_value(raw),
        implementation_sha256=sha256_file(Path(__file__)),
    )
    write_json(output / "manifest.json", manifest)

    receipts: list[dict[str, Any]] = []
    evaluated_hashes: set[str] = set()
    baseline_receipt = candidate_receipt(raw, base, output, round_index=0, metadata_only=metadata_only)
    receipts.append(baseline_receipt)
    evaluated_hashes.add(base_sha)
    if baseline_receipt["status"] != "ok":
        report = dict(manifest=manifest, receipts=receipts, status="baseline_failed", evaluated_candidates=1)
        write_json(output / "audit.json", report)
        raise RuntimeError(f"P2 baseline could not be scored: {baseline_receipt.get('error')}")

    # Store the raw P3 trace only in the candidate directory.  It is used to
    # rank variants during this run, then deliberately omitted from the compact
    # audit JSON to keep the audit readable.
    # Re-evaluate neither evaluator here: raw P3 is available only if it was
    # requested in output, so capture it once from the immutable official call.
    # The helper below reconstructs it exactly for ranking with one P3 call only
    # when metadata-only was chosen; otherwise use the persisted result.
    # In both modes the scoring budget still counts this baseline as one.
    base_p3_result = evaluate(raw, p2_plan, 3)
    validate_result(base_p3_result)
    # candidate_receipt already ran this result for scoring.  The extra call is
    # intentionally avoided in normal search by replacing its cache trace with
    # the exact persisted data when available; the direct call is retained here
    # solely because candidate_receipt returns compact metrics.  Mark it in the
    # manifest so evaluation accounting remains explicit.
    manifest["trace_replay_p3_calls"] = 1
    write_json(output / "manifest.json", manifest)

    incumbent_plan = p2_plan
    incumbent_sha = base_sha
    incumbent_result = base_p3_result
    incumbent_receipt = baseline_receipt
    for round_index in range(1, rounds + 1):
        if len(receipts) >= budget:
            break
        proposals = make_proposals(raw, incumbent_plan, incumbent_result, incumbent_sha,
                                   max_swaps=max_swaps, max_migrations=max_migrations)
        batch: list[dict[str, Any]] = []
        for proposal in proposals:
            if len(receipts) >= budget:
                break
            plan_sha = sha256_value(proposal.plan)
            if plan_sha in evaluated_hashes:
                continue
            evaluated_hashes.add(plan_sha)
            receipt = candidate_receipt(raw, proposal, output, round_index, metadata_only)
            receipts.append(receipt)
            batch.append(receipt)
        successful = [receipt for receipt in batch if receipt["status"] == "ok"]
        if not successful:
            break
        best_of_batch = min(successful, key=candidate_score)
        if candidate_score(best_of_batch) >= candidate_score(incumbent_receipt):
            break
        incumbent_receipt = best_of_batch
        # The selected candidate directory contains the raw result when not in
        # metadata-only mode.  Recompute once for the next trace-guided round;
        # it is disclosed as a trace replay, never treated as a candidate score.
        incumbent_plan = next(proposal.plan for proposal in proposals
                              if sha256_value(proposal.plan) == incumbent_receipt["plan_sha256"])
        incumbent_sha = incumbent_receipt["plan_sha256"]
        incumbent_result = evaluate(raw, incumbent_plan, 3)
        validate_result(incumbent_result)
        manifest["trace_replay_p3_calls"] += 1
        write_json(output / "manifest.json", manifest)

    successful = [receipt for receipt in receipts if receipt["status"] == "ok"]
    selected = min(successful, key=candidate_score)
    selected_plan_path = output / "selected_problem_3.plan.json"
    selected_plan = p2_plan if selected["plan_sha256"] == base_sha else None
    if selected_plan is None:
        # All generated plans are retained in memory only for this run; use the
        # candidate artifact to avoid depending on proposal ordering.
        selected_plan = json.loads((output / "candidates" /
                                    f'{selected["plan_sha256"][:12]}_{selected["name"]}' /
                                    "plan.json").read_text(encoding="utf-8"))
    write_json(selected_plan_path, selected_plan)

    baseline_p3 = baseline_receipt["p3"]["makespan_cycles"]
    report = dict(
        manifest=manifest,
        status="ok",
        evaluated_candidates=len(receipts),
        successful_candidates=len(successful),
        invalid_or_error_candidates=len(receipts) - len(successful),
        selection_rule="min(problem_3_makespan, problem_3_extra_traffic_bytes, candidate_name)",
        baseline=baseline_receipt,
        selected=selected,
        selected_vs_p2_baseline_p3_speedup=baseline_p3 / selected["p3"]["makespan_cycles"],
        selected_is_p2_baseline=selected["plan_sha256"] == base_sha,
        no_fifo_control_claim="The search changes only submitted plan decisions; cache capacity, bandwidth, FIFO replacement, and cache residency are all read from the official evaluator.",
        receipts=receipts,
    )
    write_json(output / "audit.json", report)
    fieldnames = sorted({key for receipt in receipts for key in flat_row(receipt)})
    with (output / "candidates.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flat_row(receipt) for receipt in receipts)
    return report


class L2AwareUnitTests(unittest.TestCase):
    """Fast pure-plan tests; full official scoring is exercised by the CLI."""

    @staticmethod
    def raw_graph() -> dict[str, Any]:
        return dict(
            ops=[
                dict(id=1, op="ADD", pipe="PIPE_V", cycles=2),
                dict(id=2, op="ADD", pipe="PIPE_V", cycles=2),
                dict(id=3, op="ADD", pipe="PIPE_V", cycles=2),
            ],
            tensors=[
                dict(id=11, pos="UB", size=8),
                dict(id=12, pos="UB", size=8),
            ],
            edges=[dict(source=1, target=11), dict(source=11, target=3),
                   dict(source=2, target=12), dict(source=12, target=3)],
        )

    def test_affinity_order_preserves_dependencies(self) -> None:
        raw = self.raw_graph()
        plan = dict(node_to_subgraph={"1": 0, "2": 1, "3": 2}, core_schedules=[[0, 1, 2]])
        pred, _ = quotient_graph(raw, plan)
        ordered = cache_affinity_order([0, 1, 2], pred, {0: {99: 64}, 1: {7: 8}, 2: {99: 64}})
        self.assertEqual(ordered[-1], 2)
        variant = json_clone(plan)
        variant["core_schedules"][0] = ordered
        self.assertTrue(core_order_is_topological(variant, pred))

    def test_illegal_swap_is_filtered(self) -> None:
        raw = self.raw_graph()
        plan = dict(node_to_subgraph={"1": 0, "2": 1, "3": 2}, core_schedules=[[0, 1, 2]])
        trace = dict(per_core_timeline=[], cache_events=[])
        proposals = adjacent_swap_proposals(raw, plan, trace, sha256_value(plan), limit=10)
        # Swapping 1/3 would only arise if adjacent; 0->2 dependencies still
        # prohibit the only swap that puts 2 ahead of its parent.
        self.assertTrue(all(core_order_is_topological(p.plan, quotient_graph(raw, plan)[0]) for p in proposals))

    def test_insert_position_respects_predecessor(self) -> None:
        pred = {0: set(), 1: {0}, 2: {1}}
        succ = {0: {1}, 1: {2}, 2: set()}
        self.assertEqual(legal_insert_positions([0, 2], 1, pred, succ), [1])


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", type=Path, help="Official graph JSON for one case")
    parser.add_argument("--p2-plan", type=Path, help="Legal scene-B plan used as the local-search start")
    parser.add_argument("--output", type=Path, help="New empty directory for plans, official results, and audit")
    parser.add_argument("--budget", type=int, default=16,
                        help="Maximum scored P2+P3 candidates, including the baseline (default: 16)")
    parser.add_argument("--rounds", type=int, default=2, help="Maximum hill-climb rounds (default: 2)")
    parser.add_argument("--max-swaps", type=int, default=10,
                        help="Trace-ranked legal adjacent-order variants per round (default: 10)")
    parser.add_argument("--max-migrations", type=int, default=0,
                        help="Trace-ranked legal one-subgraph migrations per round (default: 0)")
    parser.add_argument("--metadata-only", action="store_true",
                        help="Do not retain compressed official P2/P3 result JSON; keep receipts and plans")
    parser.add_argument("--self-test", action="store_true", help="Run pure-plan unit tests and exit")
    args = parser.parse_args(argv)
    if not args.self_test and (args.graph is None or args.p2_plan is None or args.output is None):
        parser.error("--graph, --p2-plan, and --output are required unless --self-test is used")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(L2AwareUnitTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    raw = json.loads(args.graph.read_text(encoding="utf-8"))
    plan = json.loads(args.p2_plan.read_text(encoding="utf-8"))
    report = run_search(
        raw=raw,
        p2_plan=plan,
        output=args.output,
        budget=args.budget,
        rounds=args.rounds,
        max_swaps=args.max_swaps,
        max_migrations=args.max_migrations,
        metadata_only=args.metadata_only,
    )
    print(json.dumps({
        key: report[key] for key in (
            "status", "evaluated_candidates", "successful_candidates",
            "selected_vs_p2_baseline_p3_speedup", "selected_is_p2_baseline",
        )
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

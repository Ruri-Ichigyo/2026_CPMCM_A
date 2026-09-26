"""Run reproducible official paired/factorial CABP component ablations.

The command never changes ``cabp.py`` or ``full_suite.py``.  Every generated
plan first passes the official structural validator and is then scored by the
unmodified official evaluator.  The output stores plan JSON, generation audit,
compressed official result, receipt, manifest and paired summary.

Example (fast smoke test)::

    python 03_implementation/cabp/code/run_ablation_v2.py \
      --cases 6 --cores 2 --problems 1 2 --workers 1 \
      --output /tmp/cabp-ablation-smoke
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import gzip
import hashlib
import json
from pathlib import Path
import statistics
import time
import traceback
from typing import Dict, Iterable, List, Tuple

from ablation_components import (
    ComponentConfig,
    build_component_plan,
    factorial_component_configs,
    paired_component_configs,
)
from cabp import Graph
from official import (
    ATTACHMENT,
    CONFIG,
    evaluate,
    read_evaluation_config,
    read_scene_a_config,
    read_scene_b_config,
)
from run_experiment import validate_result


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def write_result(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, separators=(",", ":"))


def result_metrics(result: Dict[str, object]) -> Dict[str, object]:
    peaks = result["memory_peak_by_core"].values()
    movement = result["data_movement_bytes"]
    return {
        "makespan_cycles": result["makespan"],
        "extra_traffic_bytes": movement["added_copy_bytes"],
        "scheduled_copy_bytes": movement["scheduled_copy_bytes"],
        "spill_bytes": movement["spill_added_copy_bytes"],
        "peak_L1_bytes": max((peak["L1"] for peak in peaks), default=0),
        "peak_UB_bytes": max((peak["UB"] for peak in peaks), default=0),
        "cache_hit_rate": result.get("cache_stats", {}).get("hit_rate"),
    }


def parse_int_ranges(spec: str, *, minimum: int, maximum: int) -> List[int]:
    """Parse ``6``, ``1:10``, ``1-10`` and comma-separated combinations."""

    values = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        separator = ":" if ":" in part else "-" if "-" in part else None
        if separator is None:
            values.add(int(part))
        else:
            low, high = (int(token) for token in part.split(separator, 1))
            if low > high:
                raise ValueError(f"range lower bound exceeds upper bound: {part}")
            values.update(range(low, high + 1))
    if not values or min(values) < minimum or max(values) > maximum:
        raise ValueError(f"values must be in [{minimum}, {maximum}]")
    return sorted(values)


def choose_configs(design: str, merge_mode: str) -> Dict[str, ComponentConfig]:
    if design == "paired":
        return paired_component_configs(merge_mode)
    if design == "factorial":
        return factorial_component_configs(merge_mode)
    raise ValueError(f"unknown design {design}")


def _job_worker(job: Tuple[object, ...]) -> List[Dict[str, object]]:
    (
        index,
        cores,
        problem,
        output_text,
        settings,
        scene_a,
        scene_b,
        config_items,
        seed,
        parts_factor,
        merge_fraction,
        merge_load_factor,
        merge_max_accepted,
    ) = job
    output = Path(output_text)
    case = f"case_{index:03d}"
    folder = output / case / f"{cores}cores"
    raw = json.loads((ATTACHMENT / "data" / f"{case}.json").read_text(encoding="utf-8"))
    graph = Graph(raw)
    records: List[Dict[str, object]] = []
    for label, config_dict in config_items:
        config = ComponentConfig(**config_dict)
        prefix = f"p{problem}_{label}"
        plan_path = folder / "plans" / f"{prefix}.json"
        audit_path = folder / "audits" / f"{prefix}.json"
        result_path = folder / "official_results" / f"{prefix}.json.gz"
        receipt_path = folder / "receipts" / f"{prefix}.json"
        if receipt_path.exists():
            records.append(json.loads(receipt_path.read_text(encoding="utf-8")))
            continue
        started = time.monotonic()
        record: Dict[str, object] = {
            "case": case,
            "cores": cores,
            "problem": problem,
            "variant": label,
            "component_config": config.as_dict(),
        }
        try:
            plan, audit = build_component_plan(
                graph,
                cores,
                config=config,
                problem=problem,
                capacity=settings["capacity"],
                bandwidth=settings["bandwidth"],
                scene_a_cross_wait=scene_a["task_cross_core_wait_cycles"],
                scene_a_same_wait=scene_a["task_same_core_wait_cycles"],
                scene_b_cross_copy_delay=scene_b["cross_core_copy_delay_cycles"],
                seed=seed,
                parts_factor=parts_factor,
                merge_fraction=merge_fraction,
                merge_load_factor=merge_load_factor,
                merge_max_accepted=merge_max_accepted,
            )
            write_json(plan_path, plan)
            write_json(audit_path, audit)
            result = evaluate(raw, plan, problem)
            checks = validate_result(result)
            write_result(result_path, result)
            record.update(
                status="ok",
                generation_audit=str(audit_path.relative_to(output)),
                plan=str(plan_path.relative_to(output)),
                official_result=str(result_path.relative_to(output)),
                generation_seconds=time.monotonic() - started,
                accepted_merges=audit["accepted_merges"],
                merge_attempts=audit["merge_attempts"],
                final_subgraphs=audit["final_subgraphs"],
                quotient_repaired=audit["repair"]["repaired"],
                checks=checks,
                **result_metrics(result),
            )
        except Exception as exc:  # Preserve every failed treatment for auditability.
            record.update(
                status="error",
                error=str(exc),
                traceback=traceback.format_exc(),
                generation_seconds=time.monotonic() - started,
            )
        write_json(receipt_path, record)
        records.append(record)
    return records


def build_manifest(args: argparse.Namespace, configs: Dict[str, ComponentConfig], cases: Iterable[int]) -> Dict[str, object]:
    code_files = [Path(__file__), Path(__file__).with_name("ablation_components.py"), Path(__file__).with_name("cabp.py")]
    return {
        "design": args.design,
        "variants": {label: config.as_dict() for label, config in configs.items()},
        "cases": list(cases),
        "cores": args.cores,
        "problems": args.problems,
        "seed": args.seed,
        "parts_factor": args.parts_factor,
        "merge_fraction": args.merge_fraction,
        "merge_load_factor": args.merge_load_factor,
        "merge_max_accepted": args.merge_max_accepted,
        "config_sha256": hashlib.sha256(CONFIG.read_bytes()).hexdigest(),
        "input_sha256": {
            f"case_{index:03d}": hashlib.sha256(
                (ATTACHMENT / "data" / f"case_{index:03d}.json").read_bytes()
            ).hexdigest()
            for index in cases
        },
        "code_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in code_files},
        "official_code_sha256": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted((ATTACHMENT / "code").glob("*.py"))
        },
    }


def summarize(records: List[Dict[str, object]], output: Path) -> Dict[str, object]:
    rows = sorted(records, key=lambda row: (row["case"], row["cores"], row["problem"], row["variant"]))
    fields = sorted({key for row in rows for key, value in row.items() if not isinstance(value, (dict, list))})
    with (output / "summary.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    index = {(row["case"], row["cores"], row["problem"], row["variant"]): row for row in rows}
    paired = []
    for row in rows:
        if row["variant"] == "full":
            continue
        full = index.get((row["case"], row["cores"], row["problem"], "full"))
        if not full or row.get("status") != "ok" or full.get("status") != "ok":
            continue
        delta = row["makespan_cycles"] - full["makespan_cycles"]
        paired.append(
            {
                "case": row["case"],
                "cores": row["cores"],
                "problem": row["problem"],
                "control": row["variant"],
                "full_makespan_cycles": full["makespan_cycles"],
                "control_makespan_cycles": row["makespan_cycles"],
                "control_minus_full_cycles": delta,
                "control_minus_full_pct": 100 * delta / full["makespan_cycles"],
            }
        )
    write_json(output / "paired_deltas.json", paired)

    groups: Dict[Tuple[object, ...], List[Dict[str, object]]] = {}
    for item in paired:
        groups.setdefault((item["control"], item["cores"], item["problem"]), []).append(item)
    effects = []
    for (control, cores, problem), group in sorted(groups.items()):
        values = [item["control_minus_full_pct"] for item in group]
        effects.append(
            {
                "control": control,
                "cores": cores,
                "problem": problem,
                "paired_cases": len(group),
                "mean_control_minus_full_pct": statistics.mean(values),
                "median_control_minus_full_pct": statistics.median(values),
                "full_wins": sum(value > 0 for value in values),
                "ties": sum(abs(value) <= 1e-9 for value in values),
                "control_wins": sum(value < 0 for value in values),
            }
        )
    status_counts: Dict[str, int] = {}
    for row in rows:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
    summary = {
        "records": len(rows),
        "status_counts": status_counts,
        "paired_comparisons": len(paired),
        "effects": effects,
    }
    write_json(output / "summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Official CABP component-ablation runner")
    parser.add_argument("--cases", default="1:100", help="e.g. 6, 1:10, 1-10, or 1,3,8")
    parser.add_argument("--cores", nargs="+", type=int, default=[2, 3, 4, 5])
    parser.add_argument("--problems", nargs="+", type=int, choices=[1, 2, 3], default=[1, 2])
    parser.add_argument("--design", choices=["paired", "factorial"], default="paired")
    parser.add_argument("--merge-mode", choices=["conservative", "adaptive"], default="adaptive")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--parts-factor", type=int, default=2)
    parser.add_argument("--merge-fraction", type=float, default=0.25)
    parser.add_argument("--merge-load-factor", type=float, default=1.15)
    parser.add_argument("--merge-max-accepted", type=int, default=8)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if any(core < 1 or core > 5 for core in args.cores):
        parser.error("cores must be in 1..5")
    if args.workers < 1:
        parser.error("workers must be positive")
    if args.parts_factor < 1:
        parser.error("parts-factor must be positive")
    try:
        cases = parse_int_ranges(args.cases, minimum=1, maximum=100)
    except ValueError as exc:
        parser.error(str(exc))
    configs = choose_configs(args.design, args.merge_mode)
    manifest = build_manifest(args, configs, cases)
    if args.output.exists():
        manifest_path = args.output / "manifest.json"
        if not args.resume or not manifest_path.exists():
            raise FileExistsError(f"output exists; use --resume with a matching manifest: {args.output}")
        previous = json.loads(manifest_path.read_text(encoding="utf-8"))
        if previous != manifest:
            raise ValueError("resume manifest mismatch; use a new output directory")
    else:
        args.output.mkdir(parents=True)
        write_json(args.output / "manifest.json", manifest)

    settings = read_evaluation_config(str(CONFIG))
    scene_a = read_scene_a_config(str(CONFIG))
    scene_b = read_scene_b_config(str(CONFIG))
    config_items = [(label, config.as_dict()) for label, config in configs.items()]
    jobs = [
        (
            index,
            core,
            problem,
            str(args.output),
            settings,
            scene_a,
            scene_b,
            config_items,
            args.seed,
            args.parts_factor,
            args.merge_fraction,
            args.merge_load_factor,
            args.merge_max_accepted,
        )
        for index in cases
        for core in args.cores
        for problem in args.problems
    ]
    all_records: List[Dict[str, object]] = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(_job_worker, job): job[:3] for job in jobs}
        for future in as_completed(futures):
            index, core, problem = futures[future]
            try:
                records = future.result()
            except Exception as exc:
                failure = {
                    "case": f"case_{index:03d}",
                    "cores": core,
                    "problem": problem,
                    "variant": "worker_failure",
                    "status": "error",
                    "error": str(exc),
                    "traceback": traceback.format_exc(),
                }
                all_records.append(failure)
                print(f"FAIL {failure['case']} {core}c p{problem}: {exc}", flush=True)
                continue
            all_records.extend(records)
            ok = sum(record.get("status") == "ok" for record in records)
            print(f"OK {index:03d} {core}c p{problem}: {ok}/{len(records)} variants", flush=True)
    summary = summarize(all_records, args.output)
    write_json(
        args.output / "completion.json",
        {
            "expected_jobs": len(jobs),
            "completed_jobs": len(jobs),
            "records": len(all_records),
            "status_counts": summary["status_counts"],
            "complete": True,
        },
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

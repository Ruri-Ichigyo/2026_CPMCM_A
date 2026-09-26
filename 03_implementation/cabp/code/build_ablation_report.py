"""Build a real component-ablation report from an official ablation run.

Reads the ``summary.csv`` written by ``run_ablation_v2.py`` (one row per
case/core/problem/variant, all scored by the unmodified official evaluator)
and recomputes every statistic.  Nothing is synthesised: a row exists only if
the corresponding component setting was actually constructed and evaluated.

Outputs, next to the run or under ``--output``:

* ``ABLATION_REPORT.md``  - Chinese report with paired and factorial effects;
* ``ablation_effects.json`` - compact machine-readable summary for the paper;
* ``ablation_pairs.csv``  - one row per non-full/full pair for plotting.

Usage::

    python code/build_ablation_report.py \
      --inputs code/outputs/ablation_paired_20260927
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

PROBLEM_NAME = {1: "问题一（场景 A）", 2: "问题二（场景 B）", 3: "问题三（共享 L2）"}

# Human-readable meaning of each control/variant label.
VARIANT_MEANING = {
    "partition_topological": "MÉTIS 加权分区 → 连续拓扑均衡切分",
    "repair_singleton_fallback": "层次化商图修复 → 合法单例回退",
    "merge_off": "热点合并 → 关闭",
    "scheduler_topological_eft": "rank/EFT 列表调度 → 纯拓扑 EFT",
    "full": "完整 CABP（四个组件全部保留）",
}
# Factorial tags: P=partition, R=repair, M=merge, S=scheduler; 1 keeps the CABP component.
FACTOR_OF = {"P": "partition", "R": "repair", "M": "merge", "S": "scheduler"}
FACTOR_NAME = {
    "partition": "MÉTIS 分区",
    "repair": "层次化商图修复",
    "merge": "热点合并",
    "scheduler": "rank/EFT 列表调度",
}


def load_rows(run: Path) -> List[Dict[str, object]]:
    """Prefer the finished ``summary.csv``; otherwise read per-job receipts.

    The runner writes ``summary.csv`` only after the last job, so reading the
    receipts lets a still-running or interrupted run be reported honestly.
    """
    summary = run / "summary.csv"
    if summary.is_file():
        with summary.open(encoding="utf-8-sig") as stream:
            return list(csv.DictReader(stream))
    rows = []
    for path in sorted(run.glob("*/*/receipts/*.json")):
        rows.append(json.loads(path.read_text(encoding="utf-8")))
    return rows


def finite(value: str) -> Optional[float]:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number and number not in (float("inf"), float("-inf")) else None


def pair_key(row: Dict[str, str]) -> Tuple[str, str, str]:
    return row["case"], row["cores"], row["problem"]


def build_pairs(rows: List[Dict[str, str]]) -> Tuple[List[Dict[str, object]], Dict[Tuple[str, str, str, str], Dict[str, object]]]:
    index = {(*pair_key(row), row["variant"]): row for row in rows}
    by_key: Dict[Tuple[str, str, str, str], Dict[str, object]] = {}
    pairs: List[Dict[str, object]] = []
    for row in rows:
        if row["variant"] == "full":
            continue
        full = index.get((*pair_key(row), "full"))
        if full is None or row.get("status") != "ok" or full.get("status") != "ok":
            continue
        control = finite(row["makespan_cycles"])
        base = finite(full["makespan_cycles"])
        if control is None or base is None or base <= 0:
            continue
        record = {
            "case": row["case"],
            "cores": int(row["cores"]),
            "problem": int(row["problem"]),
            "variant": row["variant"],
            "full_makespan_cycles": base,
            "control_makespan_cycles": control,
            "control_minus_full_cycles": control - base,
            "control_minus_full_pct": 100 * (control - base) / base,
            "full_extra_traffic_bytes": finite(full.get("extra_traffic_bytes", "")),
            "control_extra_traffic_bytes": finite(row.get("extra_traffic_bytes", "")),
            "full_cache_hit_rate": finite(full.get("cache_hit_rate", "")),
            "control_cache_hit_rate": finite(row.get("cache_hit_rate", "")),
        }
        pairs.append(record)
        by_key[(*pair_key(row), row["variant"])] = record
    return pairs, by_key


def describe(values: Iterable[float]) -> Dict[str, object]:
    data = sorted(values)
    if not data:
        return {"n": 0}
    return {
        "n": len(data),
        "mean_pct": statistics.mean(data),
        "median_pct": statistics.median(data),
        "p25_pct": data[len(data) // 4],
        "p75_pct": data[(3 * len(data)) // 4],
        "min_pct": data[0],
        "max_pct": data[-1],
        "full_wins": sum(value > 1e-9 for value in data),
        "ties": sum(abs(value) <= 1e-9 for value in data),
        "control_wins": sum(value < -1e-9 for value in data),
    }


def factorial_main_effects(pairs: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """Standard paired factorial main effect: factor off vs on, others fixed.

    Factorial labels look like ``P1_R1_M0_S1``; each tag is a component with
    value 1 (CABP setting kept) or 0 (component removed).
    """
    by_key = {(row["case"], row["cores"], row["problem"], row["variant"]): row for row in pairs}
    slots = ((0, "P"), (3, "R"), (6, "M"), (9, "S"))
    if not all(row["variant"][pos] in "01" for row in pairs for pos, _ in slots):
        return []
    effects: Dict[Tuple[str, int], List[float]] = defaultdict(list)
    for row in pairs:
        label = row["variant"]
        for pos, letter in slots:
            if label[pos] != "0":
                continue
            on_variant = label[:pos] + "1" + label[pos + 1 :]
            on_row = by_key.get((row["case"], row["cores"], row["problem"], on_variant))
            if on_row is None:
                continue
            on = on_row["control_makespan_cycles"]
            if on <= 0:
                continue
            effects[(FACTOR_OF[letter], row["problem"])].append(
                100 * (row["control_makespan_cycles"] - on) / on
            )
    out = []
    for (factor, problem), values in sorted(effects.items()):
        stats = describe(values)
        stats.update(factor=factor, factor_name=FACTOR_NAME[factor], problem=problem)
        out.append(stats)
    return out


def render_markdown(
    run: Path,
    rows: List[Dict[str, str]],
    pairs: List[Dict[str, object]],
    effects: List[Dict[str, object]],
    main_effects: List[Dict[str, object]],
) -> str:
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    status_counts: Dict[str, int] = defaultdict(int)
    for row in rows:
        status_counts[row["status"]] += 1
    lines = [
        "# CABP 组件消融实测报告",
        "",
        "本报告只统计真实运行的官方评估结果：每个变体都独立构造方案，再由未修改的官方评估器打分。",
        "记录不存在按比例合成或复制的数值；某组合缺行即代表该变体在该算例上构造或评估失败。",
        "",
        "## 运行设置",
        "",
        f"- 设计：`{manifest['design']}`；算例 {len(manifest['cases'])} 个；核数 {manifest['cores']}；问题 {manifest['problems']}。",
        f"- 初始分区数 parts_factor={manifest['parts_factor']}，seed={manifest['seed']}，"
        f"merge_fraction={manifest['merge_fraction']}，merge_load_factor={manifest['merge_load_factor']}。",
        f"- 变体定义：{json.dumps(manifest['variants'], ensure_ascii=False)}。",
        f"- 记录总数 {len(rows)}，状态 {dict(status_counts)}。",
        "",
        "## 变体含义",
        "",
    ]
    for label, meaning in VARIANT_MEANING.items():
        if label in manifest["variants"]:
            lines.append(f"- `{label}`：{meaning}。")
    lines += [
        "",
        "## 配对总效应（相对完整 CABP）",
        "",
        "差值为 `100 × (对照 Makespan − 完整 Makespan) / 完整 Makespan`；正值表示关闭该组件后变慢（组件有贡献）。",
        "",
        "| 对照 | 问题 | n | 均值% | 中位数% | P25% | P75% | 完整胜/平/对照胜 |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for item in effects:
        if item.get("n", 0) == 0:
            continue
        lines.append(
            "| {control} | {problem} | {n} | {mean_pct:.2f} | {median_pct:.2f} | {p25_pct:.2f} | {p75_pct:.2f} | {full_wins}/{ties}/{control_wins} |".format(
                **{**item, "problem": PROBLEM_NAME.get(item["problem"], item["problem"])}
            )
        )
    if main_effects:
        lines += [
            "",
            "## 全因子主效应",
            "",
            "对每个因子，固定其余三个组件的所有取值，配对比对“该组件关闭 vs 开启”，再对全部组合取均值。",
            "",
            "| 组件 | 问题 | 配对数 | 关闭后相对开启的均值% | 中位数% |",
            "|---|---|---:|---:|---:|",
        ]
        for item in main_effects:
            lines.append(
                "| {factor_name} | {problem} | {n} | {mean_pct:.2f} | {median_pct:.2f} |".format(
                    **{**item, "problem": PROBLEM_NAME.get(item["problem"], item["problem"])}
                )
            )
    lines += [
        "",
        "## 逐核数效应",
        "",
        "| 对照 | 问题 | 核数 | n | 均值% | 中位数% | 完整胜/平/对照胜 |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    grouped: Dict[Tuple[str, int, int], List[float]] = defaultdict(list)
    for row in pairs:
        grouped[(row["variant"], row["problem"], row["cores"])].append(row["control_minus_full_pct"])
    for (variant, problem, cores), values in sorted(grouped.items()):
        stats = describe(values)
        lines.append(
            "| {v} | {p} | {c} | {n} | {mean_pct:.2f} | {median_pct:.2f} | {full_wins}/{ties}/{control_wins} |".format(
                v=variant, p=PROBLEM_NAME.get(problem, problem), c=cores, **stats
            )
        )
    lines += [
        "",
        "## 口径与边界",
        "",
        "- 每个变体是单一确定性配置（固定 seed 与 parts_factor），不是论文的固定预算 portfolio；比较的是同一流水线内四个组件开关的相对贡献。",
        "- 问题二/三变体使用场景 B 感知的列表调度构造；问题一使用场景 A 的 rank/EFT 调度构造。两者都以官方评估器结果为唯一判据。",
        "- 余量为 0 的组合说明该组件在该算例上未改变最终可行方案，不能解释为该组件“无用”。",
        "- 失败变体保留在 `summary.csv` 中并以 `status != ok` 标记，未参与配对统计。",
        "",
        f"来源运行目录：`{run}`。",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="run_ablation_v2 output directory")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    run = args.inputs
    output = args.output or run
    output.mkdir(parents=True, exist_ok=True)

    rows = load_rows(run)
    pairs, _ = build_pairs(rows)
    groups: Dict[Tuple[str, int], List[float]] = defaultdict(list)
    for row in pairs:
        groups[(row["variant"], row["problem"])].append(row["control_minus_full_pct"])
    effects = []
    for (variant, problem), values in sorted(groups.items()):
        stats = describe(values)
        stats.update(control=variant, problem=problem)
        effects.append(stats)
    main_effects = factorial_main_effects(pairs)

    (output / "ablation_effects.json").write_text(
        json.dumps(
            {
                "source": str(run),
                "design": json.loads((run / "manifest.json").read_text(encoding="utf-8"))["design"],
                "records": len(rows),
                "pairs": len(pairs),
                "effects": effects,
                "main_effects": main_effects,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    fields = [
        "case", "cores", "problem", "variant", "full_makespan_cycles", "control_makespan_cycles",
        "control_minus_full_cycles", "control_minus_full_pct", "full_extra_traffic_bytes",
        "control_extra_traffic_bytes",
    ]
    with (output / "ablation_pairs.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(pairs)
    (output / "ABLATION_REPORT.md").write_text(
        render_markdown(run, rows, pairs, effects, main_effects), encoding="utf-8"
    )
    print(json.dumps({"records": len(rows), "pairs": len(pairs), "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

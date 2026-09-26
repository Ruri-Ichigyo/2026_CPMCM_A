from pathlib import Path
import sys
import json
import csv
import os
from concurrent.futures import ProcessPoolExecutor, as_completed

# ============================================================
# 路径
# ============================================================

CABP_PLUS = Path(
    "/Users/huangtingting/Downloads/cabp_plus_full"
)

PROJECT = Path(
    "/Users/huangtingting/Documents/2026_CPMCM_A"
)

PAPER = (
    PROJECT
    / "2026huaweicup"
    / "paper"
)

OFFICIAL = (
    PROJECT
    / "00_problem"
    / "official_attachment"
)

OUTPUT = (
    PAPER
    / "data"
    / "cabp_plus_p3_same_plan"
)

CHECKPOINTS = OUTPUT / "checkpoints"

# 防止每个进程内部再次开很多 BLAS 线程
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"


# ============================================================
# 基础检查
# ============================================================

def preflight():
    required = [
        CABP_PLUS / "results.csv",
        CABP_PLUS / "plans",
        OFFICIAL / "data" / "config.txt",
        OFFICIAL / "data" / "case_001.json",
        OFFICIAL / "data" / "case_100.json",
        OFFICIAL / "code" / "multicore_cut_evaluate_problem_3.py",
    ]

    for p in required:
        if not p.exists():
            raise FileNotFoundError(f"找不到：{p}")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    CHECKPOINTS.mkdir(parents=True, exist_ok=True)


# ============================================================
# 读取 results.csv
# ============================================================

def load_results():
    result = {}

    with (CABP_PLUS / "results.csv").open(
        newline="",
        encoding="utf-8-sig",
    ) as f:
        for row in csv.DictReader(f):
            key = (
                int(row["case_id"]),
                int(row["cores"]),
                int(row["problem"]),
            )
            result[key] = row

    return result


# ============================================================
# 单个 case × core 的 P3 same-plan 评价
# ============================================================

def evaluate_one(case_id, cores):

    # 每个 worker 自己加载官方模块
    sys.path.insert(
        0,
        str(OFFICIAL / "code"),
    )

    from evaluation_validation import read_evaluation_config
    from multicore_cut_evaluate_problem_2 import read_scene_b_config
    from multicore_cut_evaluate_problem_3 import (
        evaluate_problem_3,
        read_cache_config,
    )

    checkpoint = (
        CHECKPOINTS
        / f"case_{case_id:03d}_{cores}core.json"
    )

    # 断点续跑
    if checkpoint.exists():
        return json.loads(
            checkpoint.read_text(encoding="utf-8")
        )

    graph_path = (
        OFFICIAL
        / "data"
        / f"case_{case_id:03d}.json"
    )

    # 关键：
    # P3 始终加载 Problem 2 的最终 plan
    plan_path = (
        CABP_PLUS
        / "plans"
        / f"case_{case_id:03d}_{cores}core_problem2.json"
    )

    if not plan_path.exists():
        raise FileNotFoundError(
            f"缺少 P2 plan：{plan_path}"
        )

    graph = json.loads(
        graph_path.read_text(encoding="utf-8")
    )

    plan = json.loads(
        plan_path.read_text(encoding="utf-8")
    )

    config_path = (
        OFFICIAL
        / "data"
        / "config.txt"
    )

    settings = read_evaluation_config(
        str(config_path)
    )

    scene_b = read_scene_b_config(
        str(config_path)
    )

    cache_cfg = read_cache_config(
        str(config_path)
    )

    result = evaluate_problem_3(
        graph,
        plan,
        bandwidth=settings["bandwidth"],
        capacity=settings["capacity"],
        cross_core_copy_delay=
            scene_b["cross_core_copy_delay_cycles"],
        **cache_cfg,
    )

    cache = result.get(
        "cache_stats",
        {}
    )

    movement = result.get(
        "data_movement_bytes",
        {}
    )

    row = {
        "case_id": case_id,
        "cores": cores,

        "p2_plan":
            plan_path.name,

        "with_l2_makespan":
            int(result["makespan"]),

        "cache_hit_rate":
            float(cache.get("hit_rate", 0.0)),

        "copy_in_hits":
            int(cache.get("copy_in_hits", 0)),

        "copy_in_misses":
            int(cache.get("copy_in_misses", 0)),

        "hit_bytes":
            int(cache.get("hit_bytes", 0)),

        "miss_bytes":
            int(cache.get("miss_bytes", 0)),

        "added_copy_bytes":
            int(movement.get("added_copy_bytes", 0)),

        "scheduled_copy_bytes":
            int(movement.get("scheduled_copy_bytes", 0)),
    }

    checkpoint.write_text(
        json.dumps(
            row,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return row


# ============================================================
# 主程序
# ============================================================

def main():

    preflight()

    stored = load_results()

    jobs = [
        (case_id, cores)
        for case_id in range(1, 101)
        for cores in range(1, 6)
    ]

    print("======================================")
    print("P3 EXACT SAME-PLAN REPLAY")
    print("======================================")
    print("任务数:", len(jobs))
    print("workers: 2")
    print()

    rows = []

    with ProcessPoolExecutor(
        max_workers=2
    ) as executor:

        futures = {
            executor.submit(
                evaluate_one,
                case_id,
                cores,
            ): (case_id, cores)
            for case_id, cores in jobs
        }

        completed = 0

        for future in as_completed(futures):

            case_id, cores = futures[future]

            try:
                row = future.result()
            except Exception as e:
                print(
                    f"❌ case_{case_id:03d} "
                    f"{cores}core: {e}"
                )
                raise

            # 无 L2 直接读取现成 P2 best makespan
            p2 = stored[
                (case_id, cores, 2)
            ]

            no_l2 = int(
                p2["best_makespan"]
            )

            baseline = int(
                stored[
                    (case_id, 1, 2)
                ]["best_makespan"]
            )

            with_l2 = int(
                row["with_l2_makespan"]
            )

            row["no_l2_makespan"] = no_l2

            row["single_core_baseline"] = baseline

            row["no_l2_speedup_vs_single"] = (
                baseline / no_l2
            )

            row["with_l2_speedup_vs_single"] = (
                baseline / with_l2
            )

            row["l2_incremental_speedup"] = (
                no_l2 / with_l2
            )

            if with_l2 < no_l2:
                row["l2_result"] = "faster"
            elif with_l2 == no_l2:
                row["l2_result"] = "equal"
            else:
                row["l2_result"] = "slower"

            rows.append(row)

            completed += 1

            print(
                f"[{completed:3d}/500] "
                f"case_{case_id:03d} "
                f"{cores}core "
                f"P2={no_l2} "
                f"P3={with_l2}"
            )

    # ========================================================
    # 保存逐例数据
    # ========================================================

    rows.sort(
        key=lambda x: (
            x["case_id"],
            x["cores"],
        )
    )

    per_case_csv = (
        OUTPUT
        / "problem3_same_plan.csv"
    )

    fields = list(
        rows[0].keys()
    )

    with per_case_csv.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fields,
        )

        writer.writeheader()
        writer.writerows(rows)

    # ========================================================
    # 聚合
    # ========================================================

    aggregate = []

    for cores in range(1, 6):

        subset = [
            r for r in rows
            if r["cores"] == cores
        ]

        n = len(subset)

        no_l2_speedup = sum(
            r["no_l2_speedup_vs_single"]
            for r in subset
        ) / n

        with_l2_speedup = sum(
            r["with_l2_speedup_vs_single"]
            for r in subset
        ) / n

        incremental = sum(
            r["l2_incremental_speedup"]
            for r in subset
        ) / n

        hit_rate = sum(
            r["cache_hit_rate"]
            for r in subset
        ) / n

        faster = sum(
            r["l2_result"] == "faster"
            for r in subset
        )

        equal = sum(
            r["l2_result"] == "equal"
            for r in subset
        )

        slower = sum(
            r["l2_result"] == "slower"
            for r in subset
        )

        aggregate.append({
            "cores": cores,
            "no_l2_mean_speedup":
                no_l2_speedup,
            "with_l2_mean_speedup":
                with_l2_speedup,
            "mean_l2_incremental_speedup":
                incremental,
            "mean_cache_hit_rate":
                hit_rate,
            "faster": faster,
            "equal": equal,
            "slower": slower,
        })

    agg_csv = (
        OUTPUT
        / "problem3_aggregate.csv"
    )

    with agg_csv.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(
                aggregate[0].keys()
            ),
        )

        writer.writeheader()
        writer.writerows(aggregate)

    print()
    print("======================================")
    print("FINAL AGGREGATE")
    print("======================================")

    for r in aggregate:
        print(
            f"{r['cores']} core | "
            f"noL2={r['no_l2_mean_speedup']:.4f} | "
            f"L2={r['with_l2_mean_speedup']:.4f} | "
            f"incremental={r['mean_l2_incremental_speedup']:.4f} | "
            f"hit={100*r['mean_cache_hit_rate']:.2f}% | "
            f"{r['faster']}/{r['equal']}/{r['slower']}"
        )

    print()
    print("逐例：", per_case_csv)
    print("汇总：", agg_csv)


if __name__ == "__main__":
    main()
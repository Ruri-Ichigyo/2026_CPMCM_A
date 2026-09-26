# CABP Stage-2 诊断：剩余优化空间的实证边界（2026-09-25）

## 一、问题

验证集 360 组中 33 例（窄-深形状）makespan 高于 max(关键路径, work/4) 下界 1.5-6×。
本诊断检验这些"下界缺口"是否可优化。

## 二、三层实验（全部经官方评估器实测）

1. **任务分裂**（把重任务沿内部拓扑序切连续块）：case_051 +0.0%、case_016 -0.2%、case_044 **-34.7%（更差）**。
2. **负载均摊 HEFT 平局裁决**（同 EFT 选最闲核）：case_051 [20,0,0,0] 任务分布——串行块链上
   同核等待(100) < 跨核(1000)，HEFT 理性地把整链锁在一个核上。
3. **单调盆地划分**（max-basin 传播，可证无环）：塌缩为单盆 [1377,15,12,12]，makespan 无改善。

## 三、根因：任务模型固有上限

- 真实层结构：case_051 = 192 层 × 宽 7-12；case_016 = 2440 层 × 宽 7；case_044 = 124 层 × 宽 11（均匀）。
- 形状为**窄-深、跨层汇聚**（漏斗形），宽度 7-12 的并行度在"每个算子恰好属于一个任务 + 商图无环"
  的官方模型下不可表达：无环商图 ⟺ 单调着色 ⟹ 着色带沿拓扑序扫过 ⟹ slab 串行。
- 实证闭环：三种合法构造（分裂/均衡/盆地）全部劣于或等于现状。
- **结论：33 例的 4-6× "缺口"是模型固有上限，不是优化欠账。** work/4 下界对此类形状失真。

## 四、残留的真实空间

| 项 | 证据 | 预期 |
|---|---|---|
| ms/work 通胀 1.01-1.54×（case_044 1.54×） | 任务内管道不均衡 + 等待 | 管道均衡任务构造，全量约 +0.5-1.5pp |
| 问题 2/3 未做候选扩展 | stage-1 仅覆盖 Problem 1 | 未开垦、零回退，基建现成 |
| parts_factor/imbalance 细扫 | 3N 即得 115 胜场 | 边际 +0.5pp 左右 |
| DMA/凸性/ML | 已双重否证 | 0 |

## 五、总结

Problem 1 上 CABP++ 已接近官方任务模型的可达上限（median ms/LB = 1.01，
剩余通胀主要来自窄-深图的模型约束而非算法欠账）。Stage-2 不建议继续在
Problem 1 的划分/调度上投入；收益优先级：问题 2/3 扩展 > 管道均衡构造 > 细扫。


## 六、问题 2/3 候选扩展实测（2026-09-25，case_001-100 × 2-5 核 = 400 组）

同一 18 候选集、官方评估器 Problem 2（场景 B）逐候选打分、逐用例取 min；
Problem 3（L2）沿用交付约定评"场景 B 择优计划"。**0 候选非法、0 回退**。

### Problem 2（vs topological64，100 用例）

| 核数 | 交付基线 | **CABP++** | 增量 |
|---|---|---|---|
| 2核 | +23.48% | **+25.83%** | +2.35pp |
| 3核 | +33.82% | **+36.42%** | +2.60pp |
| 4核 | +39.15% | **+42.38%** | +3.23pp |
| 5核 | +42.40% | **+45.97%** | +3.57pp |

组合均值 makespan delta（vs 旧组合同跑）：+4.41%（2c +2.79 / 3c +3.89 / 4c +4.97 / 5c +5.99），272 改善 / 0 回退。
胜场归因与 Problem 1 同构：cabp_3N 113 场、种子/不均衡多样性 ~115 场、合并放宽仍 0-2 场。

### Problem 3（L2，同计划）

新组合计划使 260/400 组改善、10 组回退（选择依据是场景 B；若竞赛允许按问题 3 直接择优，
需对每候选加一次 p3 评估，可消除这 10 组回退）。

### 建议

CABP++ 候选集（约 14 个：基线3 + 3N + 2N×{s2,i3,i10} + N×{s2,s3} + topo_48）同时适用于
问题 1/2；问题 3 按交付约定复用场景 B 择优计划。合并 stage-1 分支后可固化进 full_suite 交付。
"""Stage-2: extend the validated candidate portfolio to problems 2 and 3.

Problem 2 (scene B) is scored for every candidate with the unmodified official
evaluator; per-case min selection over a superset is monotone non-regressing.
Problem 3 (L2 cache) uses the EXACT same plan as the selected scene-B plan
(delivery convention): the old-portfolio selection and the new-portfolio
selection are both evaluated on problem 3 for comparison.
"""
import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from official import ATTACHMENT, evaluate
from full_suite import metrics, write_result
from run_experiment import save, validate_result
from stage1_suite import extended_candidates, BASELINE_KEYS, OUTPUT

P23_OUT = Path(__file__).resolve().parent / 'outputs' / 'stage2_p23'


def best_of(scores, keys):
    valid = {k: v for k, v in scores.items() if k in keys and v.get('status') == 'ok'}
    if not valid:
        return None
    return min(valid, key=lambda k: (valid[k]['makespan_cycles'],
                                     valid[k]['extra_traffic_bytes'], k))


def run_group(job):
    index, cores = job
    name = f'case_{index:03d}'
    folder = P23_OUT / name / f'{cores}cores'
    done = folder / 'completed.json'
    if done.exists():
        return json.loads(done.read_text())
    started = time.monotonic()
    raw = json.loads((ATTACHMENT / 'data' / f'{name}.json').read_text())
    graph = None
    settings = None
    from official import read_evaluation_config, read_scene_a_config
    settings = read_evaluation_config(str(CONFIG_PATH))
    scene = read_scene_a_config(str(CONFIG_PATH))
    graph = None
    from cabp import Graph
    graph = Graph(raw)
    candidates, meta = extended_candidates(raw, graph, settings, scene, cores)
    for key, plan in candidates.items():
        save(folder / 'candidates' / f'{key}.plan.json', plan)

    scores = {}
    for key, plan in candidates.items():
        t0 = time.monotonic()
        try:
            result = evaluate(raw, plan, 2)
            validate_result(result)
            detail = dict(status='ok', seconds=time.monotonic() - t0, **metrics(result))
            write_result(folder / 'candidates' / f'p2_{key}.result.json.gz', result)
        except Exception as exc:
            detail = dict(status='error', error=str(exc), seconds=time.monotonic() - t0)
        save(folder / 'candidates' / f'p2_{key}.receipt.json', detail)
        scores[key] = detail

    old_best = best_of(scores, BASELINE_KEYS)
    new_best = best_of(scores, list(candidates))
    if new_best is None:
        raise RuntimeError(f'{name}/{cores}c: every candidate failed on problem 2')

    def p3(key):
        t0 = time.monotonic()
        try:
            result = evaluate(raw, candidates[key], 3)
            validate_result(result)
            return dict(status='ok', seconds=time.monotonic() - t0, **metrics(result))
        except Exception as exc:
            return dict(status='error', error=str(exc), seconds=time.monotonic() - t0)

    p3_old = p3(old_best or new_best)
    p3_new = p3(new_best) if new_best != (old_best or new_best) else p3_old

    row = dict(case=name, cores=cores,
               old_portfolio_best=old_best, new_portfolio_best=new_best,
               old_p2={k: v for k, v in scores[old_best].items() if k in ('makespan_cycles', 'extra_traffic_bytes')} if old_best else None,
               new_p2={k: v for k, v in scores[new_best].items() if k in ('makespan_cycles', 'extra_traffic_bytes')},
               p3_old=p3_old, p3_new=p3_new,
               all_scores={k: v.get('makespan_cycles') for k, v in scores.items()},
               errors={k: v.get('error') for k, v in scores.items() if v.get('status') == 'error'},
               seconds=time.monotonic() - started)
    save(done, row)
    return row


from official import CONFIG as CONFIG_PATH  # noqa: E402

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', default='1-10')
    parser.add_argument('--cores', default='2,3,4,5')
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()

    def parse(spec):
        out = []
        for part in spec.split(','):
            if '-' in part:
                a, b = part.split('-')
                out.extend(range(int(a), int(b) + 1))
            else:
                out.append(int(part))
        return out

    jobs = [(i, c) for i in parse(args.cases) for c in parse(args.cores)]
    P23_OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_group, job): job for job in jobs}
        for future in as_completed(futures):
            job = futures[future]
            try:
                row = future.result()
                rows.append(row)
                print(f"OK   {row['case']} {row['cores']}c "
                      f"p2 old={row['old_p2']['makespan_cycles'] if row['old_p2'] else '-'} "
                      f"new={row['new_p2']['makespan_cycles']} best={row['new_portfolio_best']} "
                      f"p3 old={row['p3_old'].get('makespan_cycles')} new={row['p3_new'].get('makespan_cycles')} "
                      f"({row['seconds']:.0f}s)", flush=True)
            except Exception as exc:
                print(f"FAIL {job}: {exc}", flush=True)
    if rows:
        save(P23_OUT / f'summary_c{args.cores.replace(",", "_")}.json', rows)


if __name__ == '__main__':
    main()

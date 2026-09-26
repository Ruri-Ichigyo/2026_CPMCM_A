# CABP 组件消融实测报告

本报告只统计真实运行的官方评估结果：每个变体都独立构造方案，再由未修改的官方评估器打分。
记录不存在按比例合成或复制的数值；某组合缺行即代表该变体在该算例上构造或评估失败。

## 运行设置

- 设计：`paired`；算例 100 个；核数 [2, 3, 4, 5]；问题 [1, 2, 3]。
- 初始分区数 parts_factor=2，seed=0，merge_fraction=0.1，merge_load_factor=1.05。
- 变体定义：{"full": {"partition": "metis", "repair": "level", "merge": "conservative", "scheduler": "heft"}, "partition_topological": {"partition": "topological", "repair": "level", "merge": "conservative", "scheduler": "heft"}, "repair_singleton_fallback": {"partition": "metis", "repair": "singleton_fallback", "merge": "conservative", "scheduler": "heft"}, "merge_off": {"partition": "metis", "repair": "level", "merge": "none", "scheduler": "heft"}, "scheduler_topological_eft": {"partition": "metis", "repair": "level", "merge": "conservative", "scheduler": "topological_eft"}}。
- 记录总数 6000，状态 {'ok': 6000}。

## 变体含义

- `partition_topological`：MÉTIS 加权分区 → 连续拓扑均衡切分。
- `repair_singleton_fallback`：层次化商图修复 → 合法单例回退。
- `merge_off`：热点合并 → 关闭。
- `scheduler_topological_eft`：rank/EFT 列表调度 → 纯拓扑 EFT。
- `full`：完整 CABP（四个组件全部保留）。

## 配对总效应（相对完整 CABP）

差值为 `100 × (对照 Makespan − 完整 Makespan) / 完整 Makespan`；正值表示关闭该组件后变慢（组件有贡献）。

| 对照 | 问题 | n | 均值% | 中位数% | P25% | P75% | 完整胜/平/对照胜 |
|---|---|---:|---:|---:|---:|---:|---|
| merge_off | 问题一（场景 A） | 400 | -0.58 | 0.00 | 0.00 | 0.00 | 7/351/42 |
| merge_off | 问题二（场景 B） | 400 | -0.73 | 0.00 | 0.00 | 0.00 | 7/352/41 |
| merge_off | 问题三（共享 L2） | 400 | -0.77 | 0.00 | 0.00 | 0.00 | 7/352/41 |
| partition_topological | 问题一（场景 A） | 400 | 137.10 | 104.70 | 26.73 | 207.78 | 363/23/14 |
| partition_topological | 问题二（场景 B） | 400 | 135.52 | 101.53 | 37.85 | 202.35 | 360/23/17 |
| partition_topological | 问题三（共享 L2） | 400 | 138.67 | 101.83 | 39.24 | 206.25 | 360/23/17 |
| repair_singleton_fallback | 问题一（场景 A） | 400 | 53.31 | 0.00 | 0.00 | 88.83 | 143/249/8 |
| repair_singleton_fallback | 问题二（场景 B） | 400 | 3.46 | 0.00 | 0.00 | 0.00 | 67/249/84 |
| repair_singleton_fallback | 问题三（共享 L2） | 400 | 1.19 | 0.00 | 0.00 | 0.00 | 66/249/85 |
| scheduler_topological_eft | 问题一（场景 A） | 400 | 1.64 | 0.04 | -0.01 | 1.31 | 219/72/109 |
| scheduler_topological_eft | 问题二（场景 B） | 400 | 0.95 | 0.00 | -0.25 | 1.05 | 169/113/118 |
| scheduler_topological_eft | 问题三（共享 L2） | 400 | 1.19 | 0.00 | -0.18 | 1.13 | 171/109/120 |

## 逐核数效应

| 对照 | 问题 | 核数 | n | 均值% | 中位数% | 完整胜/平/对照胜 |
|---|---|---:|---:|---:|---:|---|
| merge_off | 问题一（场景 A） | 2 | 100 | -0.19 | 0.00 | 0/97/3 |
| merge_off | 问题一（场景 A） | 3 | 100 | -0.39 | 0.00 | 3/91/6 |
| merge_off | 问题一（场景 A） | 4 | 100 | -0.21 | 0.00 | 2/85/13 |
| merge_off | 问题一（场景 A） | 5 | 100 | -1.52 | 0.00 | 2/78/20 |
| merge_off | 问题二（场景 B） | 2 | 100 | -0.24 | 0.00 | 0/97/3 |
| merge_off | 问题二（场景 B） | 3 | 100 | -0.44 | 0.00 | 3/91/6 |
| merge_off | 问题二（场景 B） | 4 | 100 | -0.51 | 0.00 | 2/85/13 |
| merge_off | 问题二（场景 B） | 5 | 100 | -1.71 | 0.00 | 2/79/19 |
| merge_off | 问题三（共享 L2） | 2 | 100 | -0.24 | 0.00 | 0/97/3 |
| merge_off | 问题三（共享 L2） | 3 | 100 | -0.46 | 0.00 | 3/91/6 |
| merge_off | 问题三（共享 L2） | 4 | 100 | -0.58 | 0.00 | 2/85/13 |
| merge_off | 问题三（共享 L2） | 5 | 100 | -1.79 | 0.00 | 2/79/19 |
| partition_topological | 问题一（场景 A） | 2 | 100 | 62.77 | 89.02 | 87/9/4 |
| partition_topological | 问题一（场景 A） | 3 | 100 | 124.62 | 170.11 | 94/3/3 |
| partition_topological | 问题一（场景 A） | 4 | 100 | 155.79 | 154.72 | 89/8/3 |
| partition_topological | 问题一（场景 A） | 5 | 100 | 205.20 | 198.81 | 93/3/4 |
| partition_topological | 问题二（场景 B） | 2 | 100 | 61.41 | 88.95 | 86/9/5 |
| partition_topological | 问题二（场景 B） | 3 | 100 | 123.34 | 163.68 | 91/5/4 |
| partition_topological | 问题二（场景 B） | 4 | 100 | 153.16 | 170.85 | 90/5/5 |
| partition_topological | 问题二（场景 B） | 5 | 100 | 204.16 | 198.03 | 93/4/3 |
| partition_topological | 问题三（共享 L2） | 2 | 100 | 61.78 | 89.61 | 86/9/5 |
| partition_topological | 问题三（共享 L2） | 3 | 100 | 124.90 | 164.40 | 91/5/4 |
| partition_topological | 问题三（共享 L2） | 4 | 100 | 156.81 | 188.01 | 90/5/5 |
| partition_topological | 问题三（共享 L2） | 5 | 100 | 211.20 | 215.80 | 93/4/3 |
| repair_singleton_fallback | 问题一（场景 A） | 2 | 100 | 48.52 | 0.00 | 29/71/0 |
| repair_singleton_fallback | 问题一（场景 A） | 3 | 100 | 48.85 | 0.00 | 34/64/2 |
| repair_singleton_fallback | 问题一（场景 A） | 4 | 100 | 57.49 | 0.00 | 38/59/3 |
| repair_singleton_fallback | 问题一（场景 A） | 5 | 100 | 58.38 | 0.00 | 42/55/3 |
| repair_singleton_fallback | 问题二（场景 B） | 2 | 100 | -4.29 | 0.00 | 9/71/20 |
| repair_singleton_fallback | 问题二（场景 B） | 3 | 100 | -0.39 | 0.00 | 16/64/20 |
| repair_singleton_fallback | 问题二（场景 B） | 4 | 100 | 7.19 | 0.00 | 20/59/21 |
| repair_singleton_fallback | 问题二（场景 B） | 5 | 100 | 11.33 | 0.00 | 22/55/23 |
| repair_singleton_fallback | 问题三（共享 L2） | 2 | 100 | -4.20 | 0.00 | 9/71/20 |
| repair_singleton_fallback | 问题三（共享 L2） | 3 | 100 | -1.56 | 0.00 | 15/64/21 |
| repair_singleton_fallback | 问题三（共享 L2） | 4 | 100 | 3.85 | 0.00 | 20/59/21 |
| repair_singleton_fallback | 问题三（共享 L2） | 5 | 100 | 6.67 | 0.00 | 22/55/23 |
| scheduler_topological_eft | 问题一（场景 A） | 2 | 100 | 0.11 | 0.00 | 36/33/31 |
| scheduler_topological_eft | 问题一（场景 A） | 3 | 100 | 1.07 | 0.00 | 50/15/35 |
| scheduler_topological_eft | 问题一（场景 A） | 4 | 100 | 2.41 | 0.19 | 60/16/24 |
| scheduler_topological_eft | 问题一（场景 A） | 5 | 100 | 2.96 | 0.77 | 73/8/19 |
| scheduler_topological_eft | 问题二（场景 B） | 2 | 100 | -0.50 | 0.00 | 29/43/28 |
| scheduler_topological_eft | 问题二（场景 B） | 3 | 100 | 0.50 | 0.00 | 41/27/32 |
| scheduler_topological_eft | 问题二（场景 B） | 4 | 100 | 1.68 | 0.00 | 48/22/30 |
| scheduler_topological_eft | 问题二（场景 B） | 5 | 100 | 2.11 | 0.01 | 51/21/28 |
| scheduler_topological_eft | 问题三（共享 L2） | 2 | 100 | -0.51 | 0.00 | 28/43/29 |
| scheduler_topological_eft | 问题三（共享 L2） | 3 | 100 | 0.50 | 0.00 | 41/26/33 |
| scheduler_topological_eft | 问题三（共享 L2） | 4 | 100 | 1.89 | 0.00 | 49/21/30 |
| scheduler_topological_eft | 问题三（共享 L2） | 5 | 100 | 2.87 | 0.05 | 53/19/28 |

## 口径与边界

- 每个变体是单一确定性配置（固定 seed 与 parts_factor），不是论文的固定预算 portfolio；比较的是同一流水线内四个组件开关的相对贡献。
- 问题二/三变体使用场景 B 感知的列表调度构造；问题一使用场景 A 的 rank/EFT 调度构造。两者都以官方评估器结果为唯一判据。
- 余量为 0 的组合说明该组件在该算例上未改变最终可行方案，不能解释为该组件“无用”。
- 失败变体保留在 `summary.csv` 中并以 `status != ok` 标记，未参与配对统计。

来源运行目录：`code/outputs/ablation_paired_20260927`。

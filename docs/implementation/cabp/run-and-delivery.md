# CABP 实现与实验复现

本阶段依据建模手修改后的 CABP 方案继续。原始仓库快照 `74af33282955d930ac23923af033689bd4e6076d` 已通过已连接的 GitHub 账户读取，并逐个核对全部 343 个文件。由于本机 Git 没有该私有仓库凭据，采用完整内容快照同步；未伪装成带历史的 git clone，也未推送远端。

## 首先查看

全量计算已完成：100 个算例 × 5 个核数 × 3 个问题 = 1500 份最终成绩。固定候选验证共保留 3100 条候选评分，全部成功；另保留校准、随机种子、消融及分区敏感性阶段数据。12 项单元/接口测试通过。全量审计状态以 [`final_audit.json`](../../../03_implementation/cabp/reports/final_audit.json) 为准。

100 图算术平均耗时降低（相对同核拓扑 64 操作分块）：

| 核数 | 问题一 | 问题二 |
|---|---:|---:|
| 2 | 27.229% | 24.154% |
| 3 | 37.484% | 34.615% |
| 4 | 43.222% | 40.229% |
| 5 | 46.787% | 43.729% |

上表为 N、2N、拓扑三个候选经过官方评分后的组合选优成绩，不是纯 CABP 一次运行的保证。单候选成绩、校准/验证分组和 L2 反例均在结果报告中保留。

- [`reports/RESULTS_REPORT.md`](reports/RESULTS_REPORT.md)：全量实验数值、限制和图表引用。
- [`all_cases.csv`](../../../03_implementation/cabp/reports/all_cases.csv)：逐图逐核三题成绩。
- [`candidate_scores.csv`](../../../03_implementation/cabp/reports/candidate_scores.csv) 与 [`candidate_aggregate.json`](../../../03_implementation/cabp/reports/candidate_aggregate.json)：不经过选优的单候选成绩，避免将组合选优收益误认为 CABP 本身的保证。
- [`merge_audit.json`](../../../03_implementation/cabp/reports/merge_audit.json)：每次热点合并筛选的接受/拒绝原因。
- [`reports/ANALYSIS_MODELING_REPORT.md`](reports/ANALYSIS_MODELING_REPORT.md)：模型到官方接口的适配说明。
- [`final_audit.json`](../../../03_implementation/cabp/reports/final_audit.json)：完整性和原始文件哈希核查。只有 `complete_100_cases=true` 时，才可视作全部 100 图验证完成。
- `03_implementation/cabp/code/outputs/*/completion.json`：相应批量运行是否完成。
- [`figures/`](../../../03_implementation/cabp/figures/)：中文矢量数据图，同名 PNG 为预览，图内没有大标题。

## 环境

本机主环境：`/home/zhang/2026_CPMCM_A/.venv/bin/python`，Python 3.14.4。PyMetis 2025.2.2，Matplotlib 3.11.2。依赖版本锁定在 requirements.txt。

在本目录运行，跨平台普通安装方式：

```bash
python -m venv .venv
# 激活环境后：
python -m pip install -r requirements.txt
python -m unittest discover -s code -p 'test_*.py' -v
```

作图需要中文字体：本机使用 Windows 微软雅黑；其他机器可安装 Noto Sans CJK。项目不分发 Windows 字体文件。

## 单图求解和官方复核

```bash
python code/solve.py ../../00_problem/official_attachment/data/case_006.json --cores 4 --problem 1 --output code/outputs/example.plan.json
python ../../00_problem/official_attachment/code/multicore_cut_evaluate_problem_1.py ../../00_problem/official_attachment/data/case_006.json code/outputs/example.plan.json --config ../../00_problem/official_attachment/data/config.txt --output code/outputs/example.result.json --trace-output code/outputs/example.trace.json --log-output code/outputs/example.log.txt
```

默认 `--mode portfolio` 对 N 分区、2N 分区和拓扑分块三个候选调用官方评估后择优，保存选优记录；单核采用整图基准。`--mode cabp --parts-factor 2 --seed 0` 只生成并评分一个 CABP 变体。问题 3 沿用按问题 2 选择的方案，给出配对缓存比较。

## 各阶段命令

```bash
python code/run_experiment.py --cases 1:10 --seeds 0 --variants cabp metis_heft --output code/outputs/reproduce_phase1
python code/run_experiment.py --cases 1:10 --seeds 1 2 3 4 --variants cabp --output code/outputs/reproduce_stability
python code/run_experiment.py --cases 1:10 --seeds 0 --parts-factor 2 --variants cabp --output code/outputs/reproduce_parts2
python code/run_experiment.py --cases 1:10 --seeds 0 --problem 2 --variants cabp --output code/outputs/reproduce_scene_b
python code/run_experiment.py --cases 1:10 --seeds 0 --problem 3 --variants cabp --output code/outputs/reproduce_l2
python code/full_suite.py --cases 1:100 --workers 4 --output code/outputs/reproduce_full
```

## 组件消融（真实运行）

消融入口独立于上面的 portfolio 流程，逐变体单独构造方案并交给未修改的官方评估器打分，不做候选选优。

```bash
python code/run_ablation_v2.py --cases 1:100 --cores 2 3 4 5 --problems 1 2 3 \
  --design paired --merge-mode conservative --merge-fraction 0.1 --merge-load-factor 1.05 \
  --parts-factor 2 --seed 0 --workers 18 --output code/outputs/ablation_paired_20260927
python code/build_ablation_report.py --inputs code/outputs/ablation_paired_20260927 \
  --output reports/ablation_20260927
python ../../04_delivery/paper/scripts/make_ablation_figure.py \
  --inputs code/outputs/ablation_paired_20260927 --preview-dir ../../04_delivery/paper/figures/preview
```

`paired` 为完整 CABP 加四个单组件对照（关 MÉTIS 分区、关层次化修复、关热点合并、关 rank/EFT 调度）；`factorial` 得到 2^4 全部组合用于交互分析，代价约为配对设计的 3 倍。`--resume` 依据 manifest 逐作业续跑，已完成的 `receipts/*.json` 直接复用。消融是单一确定性配置，不是 portfolio 成绩，报告与论文据此限定口径。

新实验使用新目录。中断后使用相同命令追加 `--resume`，代码和配置哈希不一致时拒绝混用结果。原始官方 JSON 以 gzip 压缩保存；计划为普通 JSON，可直接传给官方 CLI。

`build_ablation_report.py` 写出 `ABLATION_REPORT.md`（含配对总效应、逐核数效应与口径边界）、`ablation_effects.json` 与 `ablation_pairs.csv`；省略 `--output` 时写入运行目录，随仓库提交的副本由 `--output reports/ablation_20260927` 生成（本轮 100 算例 × 2–5 核 × 三问 = 6000 次官方评估、4800 个配对）；`make_ablation_figure.py` 据此更新 `04_delivery/paper/generated_ablation_table.typ` 与 `figures/svg/fig_stat_ablation.svg`，论文第 7 章直接引用这两份文件。运行目录 `code/outputs/` 被 `.gitignore` 排除，随仓库提交的是上述报告副本与由脚本生成的论文产物，重跑命令即可复现。

运行时可在另一个终端执行 `python code/progress.py`，只读查看完整任务数、候选评分数和错误，不影响实验。

本机实际运行曾因 WSL 重启而中断，随后从 39 个完整任务恢复；在 53 个完整任务后由 4 路改为 6 路并行。候选评分和模型参数不变。复现时 `--workers` 可按机器内存调整；已完成任务的计时不包含中断损失，不能据此还原全部实验总耗时。

默认最后汇总本机的校准集 `final_pilot` 和验证集 `full_validation`：

```bash
python code/build_results.py
python code/audit_delivery.py
```

复现实验在别的目录时，将 `--inputs code/outputs/reproduce_full` 传给两条命令。图表的校准/稳定性数据仍来自保留的对应阶段目录。

## 参数和结果口径

容量及等待参数读取官方 config.txt，不修改。METIS 只提供无向分区，需要无环修复；最终分区数可能超过 N 或 2N。热点合并受容量、负载和并行度保护；原始 10 图中该改进没有被接受，不能把整体收益归因于它。

实际 solver 包含每实例 3 候选的官方评分，求解成本必须报告。完整结果同时区分前 10 图校准集、后 90 图验证集与全 100 图。局部敏感性不等价于未知图的理论保证。L2 命中率按字节定义，L2 对照保证方案完全相同。

本程序、实验分析和图表在 OpenAI Codex 辅助下完成。不得把上游文档中的预期改善、无条件近似比或获奖概率当成本次验证结论。

## 大图运行加速

问题 1 的官方模拟器每次事件都重建任务操作列表，大图上开销很高。可用 PyPy 运行同一份官方源码，保持评分算法与参数不变。本机在 50 组校准集方案上检查 makespan、流量、峰值、依赖及最终时间线的一致性，结果见 `reports/interpreter_equivalence.json`。内部内存依赖边计数存在少量差异，不能宣称所有内部数据完全一致。

本机 PyPy：`../runtime/pypy3.11-v7.3.20-linux64/bin/pypy3`。官方压缩包 SHA-256 为 `1410db3a7ae47603e2b7cbfd7ff6390b891b2e041c9eb4f1599f333677bccb3e`。完成核对后：

```bash
python code/run_accelerated.py --cases 11:100 --output code/outputs/full_validation --resume
```

该入口只对操作数至少 2000 的问题 1 使用 PyPy，其他调用仍用 CPython。已完成的评分会读取断点；解释器切换记录在 runtime_policy.json、runtime_receipts/，不会删除之前已完成的官方结果。跨机器运行需使用配套运行环境；如选择全部 CPython，预留更长时间。

交付包包含 PyPy 官方 Linux x86-64 压缩包，未包含解压目录和本机虚拟环境。使用加速入口前，在仓库根目录执行：

```bash
python -m tarfile -e runtime/pypy3.11-v7.3.20-linux64.tar.bz2 runtime
```

Windows 原生 Python 可运行普通 CPython 入口；配套 PyPy 压缩包应在 WSL/Linux x86-64 中使用。

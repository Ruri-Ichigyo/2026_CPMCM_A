# 2026 中国研究生数学建模竞赛 A 题

**赛题：** 通用神经网络处理器（NPU）下的多核调度问题
**竞赛：** 2026 年中国研究生数学建模竞赛（华为杯）

本项目研究 NPU 多核任务图的划分、调度与片上 L2 缓存评估。最终论文使用 **CABP（Communication-Aware Balanced Partitioning）组合候选方案**：对 CABP-N、CABP-2N 与拓扑 64 操作分块候选逐一调用官方评估器，按 makespan 与额外搬运量择优。

项目文档统一收录在 [`docs/`](docs/)，代码、数据、图表与 Typst 源文件仍保留在各自的功能目录中。

## 当前状态

- CABP 已完成 100 个官方算例、1–5 核、3 个问题的全量验证，共 **1,500** 份官方结果；结果与图表审计通过，详见 [`final_audit.json`](03_implementation/cabp/reports/final_audit.json)。
- 全部候选评分记录共 **3,100** 条，逐例指标见 [`all_cases.csv`](03_implementation/cabp/reports/all_cases.csv)，方法、统计口径与限制见 [`结果报告`](docs/implementation/cabp/reports/RESULTS_REPORT.md)。
- CABP++ 仅保留为后续探索。它在 `case_006`、4 核、问题一上为 37,281 周期，低于 CABP 的 27,957 周期，因此未用于论文结果或最终方案。
- 论文终稿材料位于 [`04_delivery/paper/`](04_delivery/paper/)；提交前仍需由参赛队完成队伍信息、AI 工具信息和文件提交等人工核对，详见 [`论文终审`](docs/delivery/paper/FINAL_AUDIT.md)。

## 2026-09-26 限时逐 case 重跑

最新代码在半小时交付预算下的结果见 [逐 case 汇总（100 行）](03_implementation/cabp/reports/latest_20260926/per_case.csv) 和 [逐 case／核数／问题明细（1,500 行）](03_implementation/cabp/reports/latest_20260926/all_cases.csv)，[运行说明与核验](docs/implementation/cabp/runs/20260926.md) 记录了配置和复现命令。

本次采用显式 `--candidate-budget adaptive`：原始操作数少于 2,000 的 39 个图使用最新代码的 10 候选，其余 61 个图使用 CABP-N、CABP-2N、topological64 三个基础候选。单核采用整图，问题三沿用问题二选定方案。它不是所有图均跑满 10 候选的结果；每行记录实际候选数。只有官方源码、输入、配置及新生成方案全部匹配时才复用已有评分，统计中保留复用与新评估数量。上面的论文历史数据仍对应原来的三候选全量实验。

## 主要结果

下表为 100 个算例上相对同核拓扑 64 操作分块基准的逐例耗时降低率算术平均。数值反映固定预算组合候选择优的结果，不代表单次 CABP 启发式的性能保证。

| 核数 | 问题一 | 问题二 |
| ---: | ---: | ---: |
| 2 | 26.895% | 23.478% |
| 3 | 36.919% | 33.820% |
| 4 | 42.567% | 39.146% |
| 5 | 45.740% | 42.401% |

问题三在问题二选定的同一方案上比较官方 FIFO L2 缓存。平均 L2 加速比为 1.0086–1.0220；2、3、4 核分别有 1、2、2 个算例变慢，完整数据见 [`结果报告`](docs/implementation/cabp/reports/RESULTS_REPORT.md)。

## 项目结构

| 路径 | 内容 |
| --- | --- |
| [`00_problem/`](00_problem/) | 官方代码、配置与 100 个输入算例 |
| [`01_references/`](01_references/) | 文献 PDF 与竞赛规范文件 |
| [`02_modeling/`](02_modeling/) | 建模过程产生的数据与其他非 Markdown 材料 |
| [`03_implementation/cabp/`](03_implementation/cabp/) | 最终 CABP 代码、官方评估、结果数据与图表 |
| [`03_implementation/cabp_plusplus/`](03_implementation/cabp_plusplus/) | CABP++ 探索代码，未纳入最终结果 |
| [`03_implementation/dns/`](03_implementation/dns/) | 早期 DNS 代码与实验数据 |
| [`04_delivery/paper/`](04_delivery/paper/) | Typst 论文源文件、图表、核验数据和 PDF |
| [`docs/`](docs/) | 问题说明、参考资料、建模、实现、交付与归档文档 |
| [`99_archive/`](99_archive/) | 历史工程 Git 数据等非 Markdown 归档材料 |

## 快速运行

以下命令在 [`03_implementation/cabp/`](03_implementation/cabp/) 中执行：

```bash
cd 03_implementation/cabp
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# 生成并官方评估一个方案
python code/solve.py ../../00_problem/official_attachment/data/case_006.json \
  --cores 4 --problem 1 --output code/outputs/example.plan.json

# 运行单元与官方接口测试
python -m unittest discover -s code -p 'test_*.py' -v
```

完整重跑会覆盖 100 个算例、1–5 核和三道问题，可按机器资源调整 `--workers`：

```bash
python code/full_suite.py --cases 1:100 --cores 1 2 3 4 5 --workers 4 \
  --output code/outputs/reproduce_full
```

断点恢复、报告重建与跨解释器核对见 [`运行与交付说明`](docs/implementation/cabp/run-and-delivery.md)。

## 论文编译与核验

论文入口是 [`main.typ`](04_delivery/paper/main.typ)，当前输出包括 [`paper_final.pdf`](04_delivery/paper/paper_final.pdf) 和 [`supplementary_results.pdf`](04_delivery/paper/supplementary_results.pdf)。在论文目录安装 Typst 0.15.0 后可编译：

```bash
cd 04_delivery/paper
typst compile main.typ paper_final.pdf
typst compile supplementary_results.typ supplementary_results.pdf
```

数据重建、图表生成、证据核验与字体要求见 [`论文复现说明`](docs/delivery/paper/README_reproduce_paper.md)。

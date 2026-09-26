# 2026 中国研究生数学建模竞赛 A 题

**赛题：** 通用神经网络处理器（NPU）下的多核调度问题
**竞赛：** 2026 年中国研究生数学建模竞赛（华为杯）

本项目研究 NPU 多核任务图的划分、调度与片上 L2 缓存评估。最终论文使用 **CABP（Communication-Aware Balanced Partitioning）组合候选方案**：对 CABP-N、CABP-2N 与拓扑 64 操作分块候选逐一调用官方评估器，按 makespan 与额外搬运量择优。

建模设计集中在 [`02_modeling/`](02_modeling/)，运行说明、论文说明和历史记录收录在 [`docs/`](docs/)。代码、数据、图表与 Typst 源文件保留在各自的功能目录中。

## 当前状态

- CABP 已完成 100 个官方算例、1–5 核、3 个问题的全量验证，共 **1,500** 份官方结果；结果与图表审计通过，详见 [`final_audit.json`](03_implementation/cabp/reports/final_audit.json)。
- 全部候选评分记录共 **3,100** 条，逐例指标见 [`all_cases.csv`](03_implementation/cabp/reports/all_cases.csv)，方法、统计口径与限制见 [`结果报告`](docs/implementation/cabp/reports/RESULTS_REPORT.md)。
- CABP++ 仅保留为后续探索。它在 `case_006`、4 核、问题一上为 37,281 周期，高于 CABP 的 27,957 周期，因此未用于论文结果或最终方案。
- 已归档按竞赛规则命名的 63 页提交版 PDF 及其 MD5 校验文件；首页包含团队信息，第 2–63 页文本检索未发现学校名称、队员姓名或队伍编号。
- 竞赛平台上传和识别码提交需在平台完成。历史审阅记录见 [`论文终审`](docs/archive/paper-history/FINAL_AUDIT.md)。

## 参赛论文提交文件

| 项目 | 内容 |
| --- | --- |
| 试题编号 | **A** |
| 队伍编号 | **26105370025** |
| 提交版 PDF | [`A26105370025.pdf`](04_delivery/submission/A26105370025.pdf) |
| 页数 | 63 页，首页为团队信息封皮 |
| MD5 校验文件 | [`A26105370025.md5`](04_delivery/submission/A26105370025.md5) |
| 32 位论文识别码 | `02af007688c8ee53c215259150d6f426` |

上传时选择 **A 题**，使用上表的 PDF 文件，并用 FileMD5.exe 复核识别码。Linux 下可在仓库根目录执行：

```bash
(cd 04_delivery/submission && md5sum -c A26105370025.md5)
```

复制、移动或重命名不会改变文件内容及 MD5；编辑或重新编译 PDF 后必须重新计算识别码。当前提交版是固定文件，后续源文件构建结果不保证与它逐字节一致。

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
| [`02_modeling/`](02_modeling/) | CABP 建模设计、方案规划与效果对比 |
| [`03_implementation/cabp/`](03_implementation/cabp/) | 最终 CABP 代码、官方评估、结果数据与图表 |
| [`03_implementation/cabp_plusplus/`](03_implementation/cabp_plusplus/) | CABP++ 探索代码，未纳入最终结果 |
| [`03_implementation/dns/`](03_implementation/dns/) | 早期 DNS 代码与实验数据 |
| [`04_delivery/submission/`](04_delivery/submission/) | 最终上传 PDF 与 MD5 校验文件 |
| [`04_delivery/paper/`](04_delivery/paper/) | 可编辑论文工程：Typst 源码、图表、数据与构建脚本 |
| [`docs/`](docs/) | 问题说明、参考资料、建模、实现、交付与归档文档 |
| [`99_archive/`](99_archive/) | 交付包归档与协作者论文预览等非 Markdown 材料 |

完整目录用途与存放规则见 [目录导航](docs/DIRECTORY_GUIDE.md)。压缩备份放在 `99_archive/packages/`，旧预览放在 `99_archive/previews/`，历史论文报告放在 `docs/archive/paper-history/`。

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

论文入口为 [`main.typ`](04_delivery/paper/main.typ)。使用 Typst 0.15.1 和仓库提供的字体下载脚本构建；字体二进制不入库，首次运行需要网络：

```bash
cd 04_delivery/paper
sh fonts/fetch.sh
typst compile --font-path fonts --ignore-system-fonts main.typ main.pdf
```

`main.pdf` 为本地构建产物，不纳入 Git；用于本次提交的固定文件为上方的 `A26105370025.pdf`。封皮信息在 `main.typ` 开头维护，身份信息仅应出现在首页。

数据重建、图表生成与证据核验见 [`论文复现说明`](docs/delivery/paper/README_reproduce_paper.md)；历史编译说明单独归档，当前操作以该说明为准。图表设计说明见 [`学术图表设计`](docs/delivery/paper/ACADEMIC_FIGURE_DESIGN.md) 和 [`AI 绘图提示词`](docs/delivery/paper/AI_DRAWING_PROMPTS.md)。

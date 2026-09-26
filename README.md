# 2026 中国研究生数学建模竞赛 A 题论文工程

赛题：通用神经网络处理器（NPU）下的多核调度问题。论文采用通信感知平衡划分与调度方法 CABP。

本仓库以论文为中心，保留正文与图表、提交文件、建模过程、引用资料、实验数据及算法复现依赖。CABP++ 实验代码、旧论文报告、压缩包和预览已移出项目；建模与方案探索文档集中保留在 `02_modeling/`。

## 论文入口

| 文件 | 用途 |
| --- | --- |
| [main.pdf](04_delivery/paper/main.pdf) | 当前源码的本地编译结果（不入 Git） |
| [main.typ](04_delivery/paper/main.typ) | 当前论文入口，包含封皮与正文 |
| [sections/](04_delivery/paper/sections/) | 分章正文、AI 声明和附录 |
| [A26105370025.pdf](04_delivery/submission/A26105370025.pdf) | 固定提交快照，63 页 |
| [A26105370025.md5](04_delivery/submission/A26105370025.md5) | 提交快照校验文件 |

试题编号 **A**，队伍编号 **26105370025**。固定提交文件的 MD5：

```text
02af007688c8ee53c215259150d6f426
```

论文工程只保留 `main.pdf` 与正式提交 PDF 两份完整论文；Typst 分章文件均为 `main.typ` 的必要依赖。当前源码可能包含提交快照之后的修改；重新编译不会自动替换提交快照。替换 PDF 后必须重新计算识别码。平台上传与识别码提交在竞赛平台完成。

## 编译与校验

安装 Typst 0.15.1，在仓库根目录运行：

```bash
cd 04_delivery/paper
sh fonts/fetch.sh
python3 scripts/compile_paper.py
```

输出 `04_delivery/paper/main.pdf`。字体首次下载需要网络，后续编译使用本地字体。正式封皮位于 `main.typ`，身份信息只应出现在首页。

检查固定提交文件：

```bash
(cd 04_delivery/submission && md5sum -c A26105370025.md5)
```

## 保留目录与依赖

| 目录 | 保留原因 |
| --- | --- |
| [04_delivery/paper/](04_delivery/paper/) | 论文源码、插图、核验数据、字体与生成脚本 |
| [04_delivery/submission/](04_delivery/submission/) | 固定提交 PDF 和 MD5 |
| [00_problem/](00_problem/) | 官方题面、100 个输入算例、配置与评估器 |
| [01_references/](01_references/) | 引用论文与竞赛格式、AI 使用规范 |
| [02_modeling/](02_modeling/) | DNS、CABP 建模过程、方案对比与探索记录 |
| [03_implementation/cabp/](03_implementation/cabp/) | 论文算法、实验报告、图表统计来源及测试 |
| [03_implementation/dns/](03_implementation/dns/) | CABP 导入的拓扑基准工具和使用的基准结果 |
| [docs/](docs/) | 论文构建、数据证据与复现说明 |

编号沿用原路径，以保留代码和证据引用；建模过程保留在 `02_modeling/`；`99_archive/` 中的旧压缩包和预览已移出项目。依赖关系见 [目录与依赖说明](docs/DIRECTORY_GUIDE.md)。

## 算法复现

在 `03_implementation/cabp/` 安装 `requirements.txt` 后，可生成并评估单个方案：

```bash
cd 03_implementation/cabp
python code/solve.py ../../00_problem/official_attachment/data/case_006.json \
  --cores 4 --problem 1 --output code/outputs/example.plan.json
python -m unittest discover -s code -p 'test_*.py' -v
```

组件消融由 `code/run_ablation_v2.py` 真实运行（每次只关一个组件，官方评估器打分），
结果用 `code/build_ablation_report.py` 汇总；命令见[运行说明](docs/implementation/cabp/run-and-delivery.md)。

论文固定实验记录包含 100 个算例、1–5 核、3 个问题，共 1,500 条结果。详见 [结果报告](docs/implementation/cabp/reports/RESULTS_REPORT.md) 和 [运行说明](docs/implementation/cabp/run-and-delivery.md)。重新运行的结果应与论文固定数据分开存放。

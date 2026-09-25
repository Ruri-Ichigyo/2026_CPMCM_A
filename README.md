# 2026 中国研究生数学建模竞赛 · A 题项目

**赛题**：通用神经网络处理器（NPU）下的多核调度问题
**竞赛**：2026 年中国研究生数学建模竞赛（华为杯）

---

## 目录结构

| 路径 | 内容 |
| --- | --- |
| `00_problem/` | 赛题原文与官方附件：`statement.txt`（题面文本）、`statement.docx`（题面原文）、`official_attachment/`（官方附件解压版：`docs/` 算法说明、`code/` 评测代码、`data/` 101 个用例） |
| `01_references/` | 文献支撑与竞赛规范：`papers/` 14 篇 PDF 原文；`notes/` 参考文献清单、前沿文献与算法优化建议、文献验证报告；`rules/` 竞赛官方规范 |
| `02_modeling/` | 建模与方案文档：`phase0_dns/` DNS 原创算法设计（已废弃）、`phase1_cabp/` CABP 算法设计与优化、`comparison/` 三方案效果对比 |
| `03_implementation/` | **代码实现**：`cabp/` CABP++ 最终方案的完整实现（`code/` 算法与评估、`tests/`、`reports/` 结果报告、`figures/` 图表、`results/`）；`dns/` DNS 实现（保留作为工具依赖） |
| `04_delivery/` | 竞赛交付包：`paper/` 论文材料、`code_package/` 代码打包、`PACKAGE_CONTENTS.md` 交付清单 |
| `99_archive/` | 归档：建模交付物完整包、DNS Phase 0 交付包、历史项目整理方案，以及原主体工程仓库完整 `.git` |

---

## 运行与复现

```bash
cd 03_implementation/cabp
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 单图求解
python code/solve.py ../../00_problem/official_attachment/data/case_006.json \
  --cores 4 --problem 1 --output code/outputs/example.plan.json

# 完整测试套件（1500组官方评估）
python code/full_suite.py --cases 1:100 --cores 1 2 3 4 5 --workers 8

# 单元测试
python -m unittest discover -s code -p "test_*.py" -v
```

完整命令见 `03_implementation/cabp/README_运行与交付.md`，算法与结果说明见 `03_implementation/cabp/README.md`。

---

## 本次重整说明

### 第一次重整（2026-03）
由「两个仓库指向同一远程」合并为**单一仓库**，顶层统一为编号英文目录；原主体工程 `A题_NPU多核调度/` 的两个阶段目录迁入 `04_solution/`。

### 第二次重整（整洁架构）
遵循整洁架构原则，消除重复目录，统一命名规范：
- ✅ 删除4个重复目录（`phase0_dns/`、`03_CABP新方案/`、`01_建模阶段/`、`2026huaweicup/`）
- ✅ 合并文献与规范到 `01_references/`
- ✅ 合并建模文档到 `02_modeling/`
- ✅ 统一代码实现到 `03_implementation/`
- ✅ 整理竞赛交付到 `04_delivery/`
- ✅ 更新所有代码路径引用

详见 `README_NEW_STRUCTURE.md`。

### 代码路径同步修改（9 个文件，已逐条校验可达）

| 文件 | 修改内容 |
| --- | --- |
| `04_solution/cabp/code/official.py` | 路径常量集中点：`PROJECT` / `REPO` / 新增 `ROOT` / `LEGACY` → `04_solution/phase0_dns` / `ATTACHMENT` → `00_problem/official_attachment` |
| `04_solution/cabp/code/ccis_official.py` | 官方评测代码 `sys.path` 注入路径 |
| `04_solution/cabp/code/run_ccis_real.py` | 官方用例数据目录 |
| `04_solution/cabp/code/summarize_ccis_real.py` | Phase 0 DNS 基线结果目录 |
| `04_solution/cabp/code/stage2_split_prototype.py` | 两处 CWD 相对路径 |
| `04_solution/cabp/code/stage1_validation_analysis.py` | 冻结结果 `reports/all_cases.csv` 定位（改为更稳健的相对路径） |
| `04_solution/cabp/tests/test_convex_clustering_fast_equivalence.py` | 官方 `case_010.json` 定位 |
| `04_solution/phase0_dns/code/evaluator_wrapper.py` | 官方评测器目录 |
| `04_solution/phase0_dns/code/package_delivery.py`、`04_solution/cabp/code/package_delivery.py` | 打包脚本中的官方附件目录 |

另补充 `requirements.txt` 中缺失的运行时依赖：`networkx==3.7`、`pytest`（此前手工装在 venv 中，未记录）。

> 历史日志类文档（`STAGE1_探索结果.md`、`CCIS*.md`、`cabp-ascend-optimization-skill.md`）保留其当时的路径记录，未作改写。

### 已清理内容

- `04_solution/cabp/code/outputs/`：约 4.6 G / 6.5 万个实验中间产物（可重新生成，已加入 `.gitignore`）
- Python 虚拟环境与缓存：`.venv`（190 M）、`ccis_env`（6 M）、`.pytest_cache`、各 `__pycache__`
- 其他赛题（B–F）材料约 4.4 G
- 重复副本：14 篇文献 PDF、6 份建模文档、官方附件（现仅保留 `00_problem/official_attachment/` 一份，与主体工程副本抽查逐字节一致）

---

## 归档：原主体工程 Git 历史

`99_archive/repo_history.git/` 是原 `A题_NPU多核调度/.git` 的完整副本（35,528 个对象），保留了 master 全部提交（含 9 个未推送到远程的提交）：

```bash
git --git-dir=99_archive/repo_history.git log --oneline -5
git --git-dir=99_archive/repo_history.git show <commit>
```

---

## 远程仓库

`git@github.com:lanshi17/2026_CPMCM_A.git`

| 分支 | 内容 |
| --- | --- |
| `master` | 原主体工程历史（合并前的工作） |
| `codex/cabp-results-delivery` | CABP 交付阶段分支 |
| `codex/competition-materials` | 当前（重整后）项目根仓库状态 |

---

# 04_solution — 求解交付

最优方案：**CABP++**（通信感知负载均衡分区 + 划分多样性候选择优，10 候选组合）。

## 布局

- **03_implementation/cabp/** — 唯一保留的方案（CABP++）
  - `code/` — 全部代码。核心：`full_suite.py`（10 候选择优 + 1500 组官方验证）、`cabp.py`（划分/HEFT/合并）、`official.py`（官方评估接口）、`official_dns.py`（拓扑块候选工具）、`stage2_p23.py`（问题 2/3 扩展）
  - `code/outputs/cabp_plus_full/` — **最终交付结果**：100 用例 × 5 核 × 3 问题 = 1500 组官方评估（summary.csv / all_results.json / manifest.json 含哈希）
  - `reports/` `figures/` — 论文用聚合与图表
  - `STAGE1_探索结果.md` `STAGE2_诊断结果.md` — 候选扩展与剩余空间诊断（含否证记录）
- **03_implementation/dns/** — DNS Phase 0（已否决方案），保留作为 CABP++ 拓扑候选的工具依赖；`Phase0_实验报告.md` 为失败数据出处

## 关键数字（官方评估器，vs 拓扑基准）

| 问题 | 2核 | 3核 | 4核 | 5核 |
|---|---|---|---|---|
| P1 | +28.37% | +38.81% | **+44.85%** | +48.58% |
| P2 | +25.75% | +36.33% | **+42.37%** | +45.97% |
| P3 | 同 P2 计划，L2 下 212/500 组进一步加速 |||

对冻结交付逐行对比（1500 行）：更优 802 / 相同 689 / 更差 9（全部 P3，选择约定效应）。

## 复跑

```bash
cd 03_implementation/cabp && .venv/bin/python code/full_suite.py --cases 1:100 --cores 1 2 3 4 5 --workers 8 --output code/outputs/cabp_plus_full
```

已否决方案（DNS 细节、CCIS 凸聚类实现与文档、分裂/盆地原型）归档于 `99_archive/`。

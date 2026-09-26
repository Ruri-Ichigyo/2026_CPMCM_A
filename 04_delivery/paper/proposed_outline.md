# 论文建议结构与逐节证据计划

这是后续写作提纲，不是正文。当前审计结束后等待用户确认。论文主线是 CABP 候选生成与官方评估器在环的固定预算选优；DNS 仅在必要的项目历史说明中一两句提及。

## 工程组织与模板继承

保留根目录 `../main.typ` 和配套 assets、refs、tables 不变。确认进入正文后，在 `paper/` 建立 `main.typ` 工作副本，保留原字体、页边距、标题样式、页码与封面逻辑，以 include 拆分正文；原模板留作可比对来源。先替换副本中的 EEG 题目、关键词与占位文献，再逐章接入。没有必要重写一套无关模板。

建议文件：

```text
paper/
  main.typ                         # 后续从原模板复制与接入，当前未创建
  sections/
    abstract.typ
    problem_statement.typ
    analysis.typ
    assumptions_symbols.typ
    problem1.typ
    problem2.typ
    problem3.typ
    evaluation.typ
    conclusion.typ
    ai_statement.typ
    appendix_code.typ
    appendix_results.typ
  figures/{source,pdf,svg,png}/      # 当前只规划，不提前作图
  data/                            # 当前已提供复算数据和独立审计记录
  scripts/                         # 当前已提供统计核验与抽样复算脚本
  bibliography.bib                 # 后续由核验过的真实条目建立
  paper_audit.md
  claims_evidence_matrix.md
  proposed_outline.md
  figure_plan.md
  README_reproduce_paper.md         # 编译与论文生成阶段补充
  FINAL_AUDIT.md                    # 论文完成后生成，当前不伪造最终通过状态
```

题目暂拟“基于通信感知平衡划分与固定预算候选择优的多核 NPU 调度”，最终题名待正文和实验边界确认。

## 摘要、关键词与目录

目的：准确概括三题的硬件差别、可控决策、近似候选构造与官方评分；说明 portfolio 而非把成绩归给单一 CABP。摘要待正文、数字和原始实验差异解决后最后写。

证据：题面 1.5、C/code/full_suite.py、确认后的 data/paper_tables.csv 与 l2_tables.csv。当前只可规划，不将审计仍为 PARTIAL 的成绩直接写成定稿摘要。

关键词建议：多核 NPU；计算图划分；通信感知；列表调度；固定预算候选择优。目录依用户要求预留，是否用于正式匿名提交需对照官方格式原件。

## 1 问题重述 → problem_statement.typ

| 小节 | 写作目的 | 证据 |
|---|---|---|
| 1.1 问题背景 | 简述多核并行、私有存储与共享 DDR 的耦合，不堆泛化 AI 背景 | 题面 1.1–1.3；O/README；TSO 核验原文用于相关背景 |
| 1.2 问题提出 | 定义输入与允许输出；准确区分 A、B、B+L2 三问及规定结果 | 题面 1.5、附录 B；config；derive_multicore_plan |

## 2 问题分析 → analysis.typ

| 小节 | 写作目的 | 证据 |
|---|---|---|
| 2.1 问题一分析 | 并行收益与跨子图 DDR、Task 等待的矛盾 | 题面 A 机制；problem_1._build_scene_a_tasks |
| 2.2 问题二分析 | 同核复用减少边界 COPY，也增加驻留压力；跨核 COPY 同步 | problem_2._build_scene_b_tasks；schedule_step2/3 |
| 2.3 问题三分析 | 固定 FIFO 与独立 L2 带宽如何间接改变执行轨迹 | problem_3.cache_eligible/insert_cache/带宽池 |
| 2.4 递进关系 | 明确沿用哪些决策，哪些执行机制改变 | 三题 Task 构造；Fig.2 |

## 3 模型假设与符号说明 → assumptions_symbols.typ

3.1 模型假设：输入静态 DAG、给定 cycles/size、固定配置、模拟器的资源抽象。把题目已给条件标为题设，不伪装成自创假设；不假定独立子图一定并行、缓存无限、L2 必然改善、平均带宽恒定分给每核。候选构造的简化另在对应算法小节公开。

3.2 通用符号：`G=(V,E), V=T∪O`；明确 `O_c` 为排除 COPY 的可划分操作；tensor 字节 `s_t`、操作周期 `c_o`、核数 N、最终子图数 K、子图 S_k、π、κ、σ_c、DDR 带宽、L1/UB 容量、T_max、D_extra、指示函数。避免用 `t` 同时表示 tensor 和时刻而不说明。

局部符号在首次使用处定义：METIS 初始 K_0、level、R_bal、D_ab、边界集合、rank、EFT、估计结束时刻、各类等待；问题三的命中/访问字节与 L2 比值。原符号表中的 EEG 样本、采样频率不得沿用到新正文。

## 4 问题一：场景 A 下多核计算图划分与调度 → problem1.typ

| 小节 | 写作目的 | 证据/公式来源 |
|---|---|---|
| 4.1 建模 | 以 π、κ、σ 为决策，明确整图输入到可执行计划 | 题面 B.5；official 接口 |
| 4.2 目标与硬约束 | 官方 Makespan 为主、新增搬运为辅，完整覆盖、DAG、资源和全局执行合法性 | evaluation_validation；paper_audit §5 公式 1/5 |
| 4.3 加权操作图 | 二部图投影、COPY 收缩、计算权重与张量字节边权 | cabp.Graph、balanced_partition；式 2/3 |
| 4.4 CABP 平衡划分 | METIS 是求解器；解释 N/2N、seed=0、ufactor=50 和边界 | balanced_partition；式 4；METIS 原文 |
| 4.5 DAG 无环修复 | 商图可能成环，给 level 递推及无环性理由 | repair_acyclic；式 6；已有结构测试 |
| 4.6 通信热点安全合并 | top 10% 与四类保护，区分启发式筛选与性能证据 | merge_hotspots；merge_audit；式 7 |
| 4.7 rank 与 EFT 调度 | 近似耗时、ready 队列、前驱完成与核心可用；估计不替代官方评分 | task_costs/heft_schedule；式 8–10；HEFT 原文 |
| 4.8 固定预算候选择优 | 三候选、可行过滤、字典序平局、单核整图和实验成本 | solve/full_suite；式 11；candidate_scores |
| 4.9 求解流程与伪代码 | 一张算法图、核心伪代码，图中区分算法与 evaluator 职责 | Fig.5；同上源文件 |
| 4.10 实验结果 | 1–5 核曲线、全量/校准/验证、逐 case、单候选与 portfolio、选择比例 | 自动 CSV 与原始包补证；Fig.7–9、补充图 |

必须限制：不写精确多 Pipe 模型、不写保证最优、不写无条件近似比、不把安全合并直接称为已验证收益来源。原始成绩未核验前，不把复算表格当作完整实验验证。

## 5 问题二：考虑同核复用的场景 B 调度 → problem2.typ

| 小节 | 写作目的 | 证据 |
|---|---|---|
| 5.1 场景 B 机制与决策 | 每核合为 Task，保留同核数据依赖，跨核复制+500 周期 | 题面 1.5/D.2；problem_2._build_scene_b_tasks |
| 5.2 目标与约束重建 | 以 κ 判定跨核边界；驻留集合随执行变化；官方 spill、Pipe、全局依赖检查 | Step2/Step3、evaluator；局部定义驻留/容量变量 |
| 5.3 候选生成与评分 | 如实说明仍用 A 代价生成三候选，B 官方机制独立评分和选优 | full_suite/solve 参数传递 |
| 5.4 实验结果 | B 的 1–5 核加速比、拓扑改善、单候选负例、extra/spill 分析 | data/paper_tables、candidate_tables、per_case_verified；Fig.10–12 |
| 5.5 局限 | 没有 Scene-B-aware 生成，也不能用分别选优的 A/B 总成绩隔离同核复用的因果贡献 | 代码；对应计划缺失限制 |

场景 B 的性能变化不能只复制问题一文字；B 中同核多个子图的划分边界不是 A 中强制 DDR 边界。若画 A/B 对比应写明“各场景分别选优”，除非另取得同计划配对实验。

## 6 问题三：共享 L2 下的性能分析 → problem3.typ

| 小节 | 写作目的 | 证据 |
|---|---|---|
| 6.1 固定资源与可控边界 | FIFO、只读、独立带宽、不可 pin/LRU；调度只间接影响 | config；problem_3 |
| 6.2 同方案配对设计 | 问题二获选计划原样用于问题三；原始包到位后逐一哈希验证 | full_suite；final_audit；缺失计划 |
| 6.3 指标关系 | 定义 T2/T3、T3/T2、字节命中率；区分逻辑 COPY 与实际 DDR 服务 | paper_audit §6；cache_stats 与路径时间线 |
| 6.4 实验 | 无/有 L2 曲线、L2 比值、字节率、5 个退化组合 | data/l2_tables、l2_slower_cases；Fig.13–15 |
| 6.5 范围与不足 | 小幅平均收益和退化是已报样本事实；不能以命中率独自解释 Makespan，也未扫描容量/带宽 | 题面问题三 vs 现有固定配置结果 |

题面提出研究容量/带宽影响；当前只有固定配置对照，对该研究目标的覆盖有限。只能如实讨论机制和局限；如补充参数敏感性，保持规定配置正式成绩独立，并标注扩展实验，不能伪造扫描曲线。

## 7 模型评价与改进 → evaluation.typ

7.1 优点：模块化候选构造、商图修复、合法性过滤、固定预算比较、记录单候选。限于已证实机制，不预设全量可复现性通过。

7.2 局限：场景 A 近似用于 B；多 Pipe/共享带宽估计粗；保守合并实测平均无正收益（已由全量组件消融量化）；验证范围有限；当前原始交付与本机差异待解决。

7.3 复杂度与复现：分别分析图预处理、METIS、修复、逐次合并商图检查、列表调度、官方评分。报告 3 候选选择成本；区分缓存命中计时和冷启动成本。说明 12 测试、3 图抽查、未全量重跑、官方源文件哈希。

7.4 后续改进：Scene-B-aware 候选、多 Pipe 代价、更细 DDR 竞争模型、evaluator-guided 局部搜索、自适应预算。现有 N/2N 粒度与种子敏感性为“已进行的实验”；前述新方法均为“未来方向”，不混为已验证贡献。

## 8 结论 → conclusion.typ

只保留证据矩阵准入主张。技术结论与实验结论分别措辞；不引入新数字、不夸大 L2、不将组合选优当 CABP 支配性定理。正式定稿前解决原计划和本机差异，不隐去影响复现的事实。

## 参考文献与附录

参考文献：由真实来源建立 bibliography.bib，与正文逐条对应。优先 METIS、HEFT、必要的 NPU/内存调度文献；已有文献列表只是检索线索。待确认官方格式再设置 Typst bibliography 样式，不默认继承示例 IEEE 风格就是比赛要求。

附录 A：AI 工具使用说明。明确本次 OpenAI Codex 用于代码阅读、数据核验、结构规划，后续图表和草稿等按实际发生记录。不得沿用他人范例模型名称，不得提前声称人工已审查全部结论。

附录 B：核心程序。以 Algorithm 1（生成候选）/Algorithm 2（官方选优与 L2 配对）为正文伪代码；列出 cabp.py、solve.py、full_suite.py、结果核验脚本的电子附件位置。官方评估器与历史目录基准依赖单独说明，不把整个 DNS 工程作为主程序。

附录 C：补充结果。1500 行逐 case 指标、校准与验证拆分、单候选负例、选择比例、合并记录、L2 退化组合。原始运行计划与时间线作为电子附件，来源可追溯。

## 进入正文前的条件

本阶段四份文档已准备；等待用户确认写作范围。完整编程交付包与复现差异属于实验结论定稿前的实质问题。即使先写题意、模型和机制，也必须保留实验部分待核验标记，不能先做出看似最终通过的 PDF。


## 2026-09-25 实施状态

已按用户后续明确结构生成摘要、8 章、参考文献及附录 A/B/C；12 个 sections 源文件。匿名预览无独立目录，工作目录可选。正文 10 张图、附录 2 张图，逐例数据另附 15 页 PDF。2026-09-27 补入第 7 章「消融实验与证据边界」后为 9 章、13 个 sections 源文件，正文 9 图、附录 C 1 图，匿名 PDF 共 50 页（同日图表排版规范调整后为 54 页，见 draft_review.md 补充核验）。以 figure_plan.md 的本轮实际清单为准。原提纲保留作过程记录，证据等级以 claims_evidence_matrix.md 为准。

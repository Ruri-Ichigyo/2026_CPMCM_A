# A题 参考文献验证报告

**当前版本核对时间**：2026-09-27  
**核对工具**：Crossref REST API（DOI → 题名/作者/卷期页码/被引数）、arXiv API（编号 → 题名/作者/提交日期/摘要全文）、本地官方材料源码与文档  
**历史版本**：2026-09-23 版使用 Semantic Scholar API，遇到 429 限流，导致多条文献被误标为"已验证"且作者名单为误记；该版本结论已作废，以本版为准。

---

## 一、结论总览

外部文献 13 条全部通过唯一标识回查（DOI 16 个 + arXiv 编号 9 个，含正文引用的近年文献）；官方材料 5 条均为仓库内文件。

| 编号 | 文献（核对后） | 标识 | 核对结果 |
|------|----------------|------|----------|
| [1] | Topcuoglu, Hariri, Wu — Performance-Effective and Low-Complexity Task Scheduling… | 10.1109/71.993206 | ✅ 题名/作者/卷期页一致 |
| [2] | Arabnejad, Barbosa — List Scheduling Algorithm… Optimistic Cost Table | 10.1109/TPDS.2013.57 | ✅ 一致（25(3):682-694, 2014） |
| [3] | Kwok, Ahmad — Static Scheduling Algorithms… | 10.1145/344588.344618 | ✅ 一致（31(4):406-471, 1999） |
| [4] | Coffman, Graham — Optimal Scheduling for Two-Processor Systems | 10.1007/BF00288685 | ✅ 一致（DOI 已修正，见第五节） |
| [5] | Kulagina, Benoit, Meyerhenke — Memory-aware Adaptive Scheduling… | arXiv:2503.22365 | ✅ 一致（作者名单已修正） |
| [6] | Zhou, Lai, Gu, Zhang — DCO: Dynamic Cache Orchestration… | arXiv:2512.07312 | ✅ 一致（作者名单已修正） |
| [7] | Zhu, Feng, Feng, Xia — From Principles to Practice… Multi-core NPUs | arXiv:2510.05632 | ✅ 一致（作者/题名已修正） |
| [8] | Jin, Ai, Zhang, et al. — HyperParallel-MoE… | arXiv:2605.23764 | ✅ 一致（作者/题名已修正） |
| [9] | Liu, Pei, Ding, et al. — LATTICE: Constraint-Directed Scheduling… | arXiv:2607.17422 | ✅ 一致（方法名实为 LATTICE，作者已修正） |
| [10] | Karypis, Kumar — A Fast and High Quality Multilevel Scheme… | 10.1137/S1064827595287997 | ✅ 一致（20(1):359-392, 1998） |
| [11] | Çatalyürek, Devine, Faraj, et al. — More Recent Advances in (Hyper)Graph Partitioning | 10.1145/3571808 | ✅ 一致（ACM CSUR 55(12), 2023，非 arXiv 2024） |
| [12] | Bagchi, Joshi, Panda — COBRRA… | 10.1145/3632748 | ✅ 一致（TECS 23(1):1-30, 2024，作者与期刊已修正） |
| [13] | Sullivan, Manley, Alian, Yun — Per-Bank Bandwidth Regulation… | 10.1109/RTSS62706.2024.00036 | ✅ 一致（RTSS 2024:336-348；作者已修正） |
| [14]-[18] | 官方材料 | 仓库内文件 | ✅ 存在且参数逐项核对 |

被引数（Crossref `is-referenced-by-count`，与 Semantic Scholar 口径不同，仅作量级参考）：[1] 2978、[2] 604、[3] 1004、[4] 446、[10] 4077、[11] 73、[12] 5。[5]-[9]、[13] 为预印本或新会议论文，Crossref 未记被引数。

---

## 二、2026-09-23 版报告中的错误（已修正）

| 位置 | 原记录 | 实际情况 |
|------|--------|----------|
| [4] DOI | 10.1007/BF00289513 | 该 DOI 属于 "On non-determinancy in simple computing devices"；本篇应为 **10.1007/BF00288685** |
| [4] 被引数 | 74 | Crossref 记 446 |
| [5] 作者 | J. Herrmann, S. Kulagina, A. Benoit, H. Meyerhenke | 仅 **S. Kulagina, A. Benoit, H. Meyerhenke** 三人 |
| [6] 作者 | Y. Zhu, C. Wang, Z. Chen, et al. | **Z. Zhou, C. Lai, Y. Gu, W. Zhang** |
| [6] 被引数 | 0 | 无 Crossref 记录（预印本），不应声称具体被引数 |
| [7] 作者 | Z. Chen, H. Wang, Z. Liu, et al. | **T. Zhu, D. Feng, E. Feng, Y. Xia** |
| [7] 被引数 | 2 | 无 Crossref 记录 |
| [9] 名称/作者 | "DAN-Scheduler"；Y. Zhang, Y. Ding, H. Li, et al. | 原文方法名为 **LATTICE**；作者为 **R. Liu, M. Pei, F. Ding, et al.** |
| [12] 作者 | A. Kumar, A. Mishra, A. Srivastava | **A. Bagchi, D. Joshi, P. R. Panda** |
| [12] 期刊 | ACM TACO, 2023, 21(1), Article 9 | **ACM TECS, 2024, 23(1): 1-30** |
| [11] 作者/年 | J. Herrmann, P. Sanders, C. Schulz（2024） | 10 位作者（Çatalyürek 等），**ACM Computing Surveys 2023** |
| [13] 作者 | X. Ren, Z. Wang, L. N. Duong, et al. | arXiv:2410.14003 实为 **C. Sullivan, A. Manley, M. Alian, H. Yun** |
| [8]、[13] 状态 | "❌ 未找到" | 两个编号均真实存在（本次已核） |
| [2][3][10][11] 状态 | "⚠️ API 限流未验证" | 本次已全部回查通过 |

---

## 三、删除的无出处定量表述

以下表述在对应原文的摘要或正文中查不到出处，已从 `A题_参考文献.md` / `A题_前沿文献与算法优化建议.md` 删除或改写：

| 出处 | 原表述 | 原文实际 |
|------|--------|----------|
| [5] | 相对 FIFO 降低 40–60% 驱逐次数；makespan 仅增加 3–7%；基准为 LANL Traces | 基准为 atacseq/bacass/chipseq/eager/methylseq（WFGen 放大）；无上述百分比 |
| [6] | A100 GPU 实测；命中率 42%→68% | 周期精确模拟器，FlashAttention 类负载，相对 LRU 的 LLC 最高 1.90× |
| [7] | 跨核同步 500–1000 cycles；Pipe 利用率 60–70%；DDR 60→30 GB/s 使 makespan 增 40–60% | 论文给出的是配置空间（每核 HBM 30–480 GB/s 等），无上述结论 |
| [8] | 吞吐 2.1×；Cube/Vector 利用率 58%→82%；Ascend 910B | MoE-FFN 延迟降低 1.49×–1.58×；AIC MAC 利用率约 67%；未提 910B |
| [9] | 24 个 ResNet/BERT/GPT workload；TVM/Ansor/Rammer/UNIT 四个外部基线 | 6 条标注源自 Da Vinci NPU 流程的 trace，共 24 项 workload–metric 比较；基线为"每条工作负载/指标上的最优评估基线" |
| [10] | 割边权重比谱方法低 30–50%；快 10–100× | 摘要仅称"一致优于谱划分且耗时显著更短" |
| [12] | ARM Cortex-A57 上 makespan 降 12–18%；带宽利用率 62%→85% | 正文未获取（付费墙），摘要无该数值 |
| [3] | (2−1/m) 界限标注为 Graham 1966 | 应为 **Graham 1969**（10.1137/0117039） |
| [4] | 关键路径优先算法给出 (2−1/m) 界限 | Coffman–Graham 1972 给出的是 (2−2/m)（单位权任务）；(2−1/m) 出自 Graham 1969 |

保留的、可在原文核对的具体数值：[6] 1.90×；[8] 1.49×–1.58×、67%、18%、17%、61%；[9] 18.3%、20.4%、14.1%、16.3%、12.1%；[12] 被引数 5；[13] RTSS 2024 pp. 336-348。

---

## 四、官方材料核对（本题内部，非文献）

| 编号 | 文件 | 核对结果 |
|------|------|----------|
| [14] | `00_problem/official_attachment/code/` | 评估入口 `stub_multicore_cut_and_schedule.py`、`contest_io.py` 存在；问题1/2/3 评估器齐备 |
| [15] | `docs/problem/official/核内调度算法.md` | 容量超载时牺牲者选择 `v = argmax v.next_use  # Belady`，与 `code/schedule_step2.py:172` 的 `finite.sort(key=lambda x: -x[0])` 一致 |
| [16] | `docs/problem/official/多核并行模拟执行算法.md` | §5 问题3 为只读 FIFO Cache（命中不刷新顺序）；DDR 与 CACHE_READ 带宽池相互独立 |
| [17] | `00_problem/official_attachment/data/config.txt` | L1 524288、UB 131072、bandwidth 60、场景A 1000/100 cycles、场景B 500 cycles、问题3 缓存 1048576 字节与 250 字节/周期，与清单逐项一致 |
| [18] | `00_problem/statement.txt` | 题面原文在库 |

此前清单引用的 `/tmp/A_cpmcm/...` 路径已失效，`A题_参考文献.md` 第十节已改为仓库内路径。

---

## 五、本轮核对方法（可复现）

```bash
# DOI：题名 / 作者 / 卷期页 / 被引数
curl -s "https://api.crossref.org/works/10.1007/BF00288685" | python3 -m json.tool | head -40

# arXiv：题名 / 作者 / 提交日期 / 摘要
curl -s "https://export.arxiv.org/api/query?id_list=2503.22365"

# 反查错误归属：按题名搜索唯一标识
curl -s "https://api.crossref.org/works?query.title=Acyclic%20Partitioning%20of%20Large%20Directed%20Acyclic%20Graphs&rows=5"
```

判定规则：题名归一化后相似度 ≥0.85 视为命中；卷/期/页/年份逐字段比对；摘要或正文中查不到的定量说法一律不作为引用依据。

**与正式 bibliography 的关系**：`04_delivery/paper/data/references_verified.json`、`bibliography.bib`、`bibliography.typ` 为论文投稿用清单，已在同批次核对中修正（6 个错误 DOI、3 处页码、1 处会议/期刊归属），本报告的结论与之一致。

---

**报告状态**：13 条外部文献全部通过唯一标识回查；无出处的定量表述已清除；官方材料参数已与本地文件对齐。

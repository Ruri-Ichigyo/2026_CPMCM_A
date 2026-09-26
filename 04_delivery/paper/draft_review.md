# 技术草稿审查记录

审查日期：2026-09-25。性质：可继续人工修改的技术草稿，不是提交就绪认证。主源固定提交：9d457c6e7cf0ec68e82918bfe41f96c1cd673309。

## PARTIAL 段落逐项清单

以下逐段摘录正文中以 ptext 标记的限定性结论，包含其中所有句子。动态数字表达式直接读取核验 JSON；渲染值见 PDF。`ptext` 只用于定位，不改变 PDF 样式。全部实验表、数据图及逐例 PDF 也继承 PARTIAL，表格一致性复算本身为 CONFIRMED。

### P01：sections/abstract.typ:13

```typst
固定分支保存的 100 个算例记录中，五核时问题一、二 portfolio 的平均单核加速比分别为 #fmt(stat(1,5).mean_speedup,digits:6) 和 #fmt(stat(2,5).mean_speedup,digits:6)，相对各自场景 Topological64 的平均耗时降低率分别为 #fmt(stat(1,5).mean_reduction_pct,digits:6)% 和 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。1 至 5 核的 L2 平均加速比减 1 约为 #fmt(100*(stat(3,1).mean_l2_speedup - 1),digits:3)% 至 #fmt(100*(stat(3,5).mean_l2_speedup - 1),digits:3)%，且存在退化组合。统计结果已完成一致性复算；部分原始逐实例执行计划缺失，跨环境完全重生成一致性仍需进一步核验。
```

### P02：sections/problem1.typ:82

```typst
实验按 case_001 至 case_010 为校准集，case_011 至 case_100 为验证集；全量汇总包含两组，不能视为全部未参与校准的数据。核心数为 1 至 5。
```

### P03：sections/problem1.typ:88

```typst
固定分支保存的 100 例记录中，问题一 portfolio 的四核平均加速比为 #fmt(stat(1,4).mean_speedup, digits:6)，相对 Topological64 平均降低 #fmt(stat(1,4).mean_reduction_pct, digits:6)%。五核平均加速比为 #fmt(stat(1,5).mean_speedup, digits:6)。这些统计描述给定记录中的性能，完整原始计划重放仍需补充材料。
```

### P04：sections/problem1.typ:93

```typst
表中 portfolio 在各多核配置下均未出现相对 Topological64 的负例，但纯 CABP-N 与 CABP-2N 都存在负例。两种初始粒度的互补性以及基准候选的保留共同影响最终结果，不能将 portfolio 的全部改善归于单独一种分区粒度。
```

### P05：sections/problem2.typ:23

```typst
固定分支的全 100 例记录中，问题二 portfolio 在四核下的平均加速比为 #fmt(stat(2,4).mean_speedup,digits:6)，平均耗时降低 #fmt(stat(2,4).mean_reduction_pct,digits:6)%；五核平均加速比为 #fmt(stat(2,5).mean_speedup,digits:6)，平均耗时降低 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。降低率以场景 B 的 Topological64 为对照，不能直接与问题一降低率相减后解释为复用收益。
```

### P06：sections/problem2.typ:27

```typst
问题二各多核配置中仍存在 Topological64 被选中的记录，说明在当前有限候选集合内，两种 CABP 粒度没有覆盖全部最优选择。纯 CABP 的胜/平/负在附录列出；portfolio 的无损结果不能替代单候选评价。
```

### P07：sections/problem3.typ:13

```typst
现有分支保留了这一配对流程和 500 对统计记录；候选标签及缓存模拟前逻辑 COPY 字节对应一致。由于历史原始 plan 未完整提供，目前不能仅凭标签相同独立证明每一对计划逐字节相等。下文按分支所记录的同方案配对关系报告结果。
```

### P08：sections/problem3.typ:25

```typst
固定分支记录中，1 至 5 核的平均 L2 加速比见下表。其中 1 核为 #fmt(stat(3,1).mean_l2_speedup,digits:6)，5 核为 #fmt(stat(3,5).mean_l2_speedup,digits:6)；对应“平均加速比减 1”的幅度约为 #fmt(100*(stat(3,1).mean_l2_speedup - 1),digits:3)% 至 #fmt(100*(stat(3,5).mean_l2_speedup - 1),digits:3)%。这一幅度不是平均耗时降低率，也不是命中字节率。
```

### P09：sections/problem3.typ:32

```typst
500 对已报组合中有 5 个有 L2 时更慢的组合，涉及 case_028、case_067、case_006，共 3 个不同算例。所有退化组合在下图及附录中保留，不按结果好坏筛除。
```

### P10：sections/evaluation.typ:20

```typst
固定分支中的统计结果已完成一致性复算；由于部分原始逐实例执行计划未随仓库保存，跨环境完全重生成一致性仍需进一步核验。
```

### P11：sections/conclusion.typ:7

```typst
依据固定分支保存的 100 例统计，五核时问题一、二 portfolio 的平均单核加速比分别为 #fmt(stat(1,5).mean_speedup,digits:6) 与 #fmt(stat(2,5).mean_speedup,digits:6)，相对各自场景 Topological64 的平均降低率分别为 #fmt(stat(1,5).mean_reduction_pct,digits:6)% 与 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。这些结果属于给定候选集合的已报表现，不构成纯 CABP 单候选的无损保证。
```

### P12：sections/conclusion.typ:9

```typst
问题二通过 B 的官方执行机制选择候选，尚未构造完整的 B 专用代价；问题三沿用问题二计划，分析只读 FIFO L2 的影响。已报 L2 平均加速幅度较小且存在退化组合，说明命中率不能代替最终执行时间评价。模型后续改进应同时完善代价函数与原始实验归档，以支持更细的因果分析和跨环境重放。
```

### P13：sections/appendix_results.typ:14

```typst
初始分区数与 seed 敏感性仅来自前 10 图的校准记录，不能替代全量组件消融，也不能证明泛化稳定性。全量组件消融另见正文第 7 章实测：METIS 分区为主导组件，层次化修复与 rank/EFT 调度为次要或小幅贡献，保守热点合并平均略负。
```

### P14：sections/appendix_results.typ:17

```typst
最终两个 CABP 候选的合并审计共记录 1421 个筛选事件，其中 156 个接受。事件可能来自同一算例的不同候选或多个对子，不能解释为 156 个获益算例。全量配对消融显示关闭保守热点合并后平均 Makespan 略降（问题一 −0.58%，42 个算例变快、7 个变慢），因此当前合并规则不作为性能来源。
```

## 其余受同一证据边界限制的内容

- 摘要与结论中对“已报 L2 平均加速幅度较小且存在退化”的概括，与上述 L2 统计同级，未独立重放。
- 问题一 §4.10、问题二 §5.4、问题三 §6.4–6.5 及附录 C 中所有实验表题、图题和结果解释，都限定于固定分支记录；机制与代码规则单独按 CONFIRMED 处理。
- 表 1–7、图 5–12、逐例附件 500 行（1500 条原记录）均不是原始计划重放证明。
- 敏感性来自已存汇总；组件消融为 2026-09-27 新完成的全量实测（100 算例×2–5 核×三问），来源 `03_implementation/cabp/reports/ablation_20260927/ABLATION_REPORT.md`。

## 禁止主张逐项审查

|风险|实际处理|审查结果|
|---|---|---|
|UNSUPPORTED 肯定结论进入正文|全文逐节核对，未把最优性、单候选无损、全量重放、合并显著收益写成已实现事实|未发现|
|B 专用生成器|§5.3、§5.5、摘要、局限明确仍用 A 近似生成+B 官方评分|保留限定|
|L2 改为 LRU/pin|§6.1 明确 FIFO、只读、命中不更新、不能主动 pin|无误写|
|portfolio 冒充纯 CABP|§4.8 和单候选表分开；三候选比较范围清楚|无混淆|
|L2 夸大至 12%–18%|报告加速比减 1 的 0.862%–2.204%，保留 5 对退化|未夸大|
|消融与因果|§7 组件消融给出全量配对实测；附录明确事件接受数不等于收益|已实测，结论为 METIS 主导、合并略负|
|复现差异混入图表|正式图仅使用固定提交核验表；本机 recheck 单列|未混入|
|DNS 成绩混入|仅复用必要官方附件和拓扑基准，主方法为 CABP|未混入|

## 数字与图表来源

- 主结果：data/paper_tables.csv 与 data/recomputed_aggregate.json，45 组；正文数字通过 stat/fmt 动态读取。
- 单候选：data/candidate_tables.csv，16 组全量对照；未以 portfolio 代替。
- 逐例：data/per_case_verified.csv，1500 行；所有 case 保留。
- L2：data/l2_tables.csv、data/l2_slower_cases.csv；5 个退化组合实际涉及 3 个不同算例，此前审计计数笔误已在 claims_evidence_matrix 中更正。
- 选择比例：data/selection_shares.csv，含名称平局规则。
- 敏感性：固定分支 figures/calibration_data.json；只来自前 10 图。
- 合并事件：固定分支 reports/merge_audit.json，1421 次、156 次接受；全量配对消融见 03_implementation/cabp/reports/ablation_20260927/，显示合并平均无正收益。
- 每张图的具体路径、公式及源文件 SHA256：figures/source/figure_index.json（备核验表格见 scienceplots_manifest.json）；文件清单见 figure_plan.md。
- 固定参数来自官方 config 与代码；公式来自 paper_audit §5 的逐项实现核对。

## 参考文献核验

7 条引用按正文首次出现顺序排列：DAG 综述、NPU 调度、METIS、HEFT、CABP 固定源码、memory-aware 预印本、FIFO/替换研究。Crossref 元数据快照保存在 data/reference_metadata.json；memory-aware 按 arXiv 记录作为在线来源，不虚构会议页码。CABP 按固定提交 URL 引用。正文 cite keys 与编号由脚本检查。

bibliography.bib 和 bibliography.typ 同源生成，未使用原模板示例 refs.bib。为匹配官方“作者、标题、期刊、卷期、页码、年份/网址及访问日期”格式，使用生成的 bibliography.typ；没有默认采用 IEEE 样式。没有发现不真实文献。

## 排版与人工确认

已核验：匿名 PDF 50 页；封面 1 页、摘要 1 页、目录 2 页、正文 20 页（打印页 4–23）、参考文献 2 页、附录 24 页；正文连续页码、底部居中、无页眉；A4；题目 16pt 黑体、一级标题 14pt 黑体、正文 12pt 宋体；原模板页边距与单倍行距近似设置保留。公式连续编号 1–19，图 1–10（正文 9、附录 C 1），结果表 1–4。无 EEG 示例、学校或队员信息。

生成文字、表格边界与页码自动检查；上一版 45 页论文与 15 页逐例附件曾逐页看过缩略渲染，公式、图例、首页和参考文献作了放大检查。本轮新增第 7 章后重编译为 50 页，打印页 17–21（图 8、表 4、图 9）已重新渲染复查；未对全部 50 页重新逐页缩略复查。9 张插图均已嵌入渲染；`figures/svg/` 下无未被正文引用的图（旧版插图与 drawio 源已移出工程）。

补充核验（2026-09-27，图表排版规范调整后）：按 GB/T 7713.1、CY/T 170-2019 与“华为杯”排版规范，`figure.caption` 改为 10.5pt 居中、表内文字 10.5pt、`raw` 12pt。重编译后为 **54 页**（封面 1、摘要 1、目录 2、正文 21、参考文献 2、附录 26，另有 1 页空白尾页）：图注字号与居中已实测生效，但中文图注的 `weight: "bold"` 不生效——`songti` 字体栈无粗体字面（Adobe Song Std 为 Light 档），中文图注实测仍为 `AdobeSongStd-Light`。`scripts/check_pdf.py` 以 pdfplumber 0.11.10 复跑，54 页安全区越界字符 0、页脚 1–53 连续；提交快照 MD5 随之为 `57163d37da89770a78cc6fc0ef44b869`。本轮未对全部 54 页重新逐页缩略复查。

封面为单独空白填写预览，不拼入匿名正文；不是对官方 Word 封面逐像素复刻的认证。最终身份填写与提交格式由参赛者按提供的官方文件核对。工作目录选项默认关闭；开启后只用于工作版。

AI 型号/版本、版本发布日期仍待参赛队确认；人工独立理解与自身语言改写尚未完成。详见 AI_REVISION_CHECKLIST.md。

## 语言整理后的事实 diff

humanizer 仅修改 4 处过渡或冗余表达；数字、公式、引用、英文技术名称、代码片段以及 ptext 限定段落的序列均保持相同。data/humanizer_fact_diff.json 保存前后文本及保护项结果，另作人工结论强度复核。


## 最后一次公式渲染复核

Typst 的 bar 符号在初次渲染中显示为竖线；已按官方 math.overline 文档将式 (15)、(16)、(18)、(19) 的均值记号改为上横线。均值定义、分子分母、求和范围和数值均未改变。这是 humanizer 之后独立的排版修复，已在事实 diff 记录中单列，并放大复查第 8、11、12 页。文档参考：https://typst.app/docs/reference/math/underover/ 。

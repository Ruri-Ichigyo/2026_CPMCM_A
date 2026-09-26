# 附录 C 数据审计报告

审计日期：2026-09-26。仅生成独立附录与本报告；未修改现有论文或 `.typ`，未执行搜索、候选生成或 evaluator 重评。所有统计均为既有证据的只读核验与复算。

## 1. 结论与采用范围

最终仅采用实验家族 B：固定 10 候选。唯一数值来源为本地 Git 历史提交 `add3dca6c68e0d3735b11f85a17d3336a486fa98` 的 `cabp/code/outputs/cabp_plus_full/`。该目录名称含 plus，但 manifest、候选记录和生成代码证明它是固定 10 候选，不是下载目录内的 CABP++ search。

| 检查 | 结果 |
| --- | --- |
| P1 主表 | 400 / 400 行 |
| P2 主表 | 400 / 400 行 |
| P3 配对表 | 500 / 500 行 |
| 审计完整数据 | 1500 行，P1/P2/P3 各 500 行，1–5 核 |
| P3 exact same P2 plan | VERIFIED，500 对 plan 文件逐字节相同，SHA256 相同 |
| 正文数字一致性 | PASS（按正文显示精度）；旧附件数据与现正文存在实验版本冲突 |
| 原始完整 result JSON | 固定 10 候选的完整 result/timeline 未在所检归档或该 Git 树中找到；采用带逐候选校验收据的历史审计汇总，不冒充重新检验了原始时间线 |
| DATA_NOT_VERIFIED | 最终表所需字段无缺失；原始完整 timeline 的独立重验未完成，且未按要求重新运行 evaluator |

## 2. 当前论文方法及版式

读取目录 `/Users/huangtingting/Documents/2026_CPMCM_A/2026huaweicup/paper` 下所有现有 `.typ`（审计开始共 19 个），包括 main、helpers、全部 sections、generated_tables 和 supplementary_results。当前正文以固定 10 候选为准：CABP-N、CABP-2N、CABP-3N、CABP-N-s2、CABP-N-s3、CABP-2N-s2、CABP-2N-i3、CABP-2N-i10、Topo48、Topological64。单核采用 whole_graph。

正文入口 main.typ 引用当前 problem1/problem2/problem3、摘要、结论与 appendix_results；generated_tables 中仍有旧 3-candidate 数字，其定义被 helpers 导入，但当前正文三问汇总表直接写入固定 10 候选数值。supplementary_results.typ 是旧横版独立附件，不是本次数值证据。

现有正文 A4 纵向，左右边距 2.55 cm，正文 Songti SC/STSong、12 pt；result-table 用 figure 包裹，不适合长表。本片段不调用 result-table，不使用第三方包、不设页面方向；局部字号 7.5 pt，水平 inset 2 pt、垂直 2.5 pt，原生 table.header(repeat: true)，三张连续跨页长表。局部关闭 heading 自动编号，避免与现有中文章号叠加；正文全局样式不变。

## 3. GitHub / 本地 Git 检查

远端：`ssh://git@ssh.github.com:443/lanshi17/2026_CPMCM_A.git`。只读 ls-remote 首次受网络沙箱限制，允许联网后 SSH 返回 `Permission denied (publickey)`，故未执行 fetch，未刷新远端引用。下述 origin/master 是本地缓存，不能宣称已核验当前线上最新 HEAD。

| 引用 | 提交 | 用途 |
| --- | --- | --- |
| 当前 paper/draft HEAD | 0888e258805c5eaf9036acd51df0f616a209e8ed | 论文当前工作区有既存改动；原样保留 |
| 本地 origin/master | 3ffc601c0898a8f85bd3cd46674951b857630c7a | 发现 latest_20260926 adaptive 报告及旧 3 候选汇总 |
| 历史固定 10 候选 | add3dca6c68e0d3735b11f85a17d3336a486fa98 | 最终唯一数值来源 |
| 相关历史 | c21b7e0、3db3c4a、2339127、4506fc7 等 | 检查路径重排与后续 adaptive 报告历史 |

搜索覆盖 `03_implementation/cabp/reports/`、`04_delivery/paper/data/`、`2026huaweicup/` 及 reports/results/plans；发现 all_cases.csv、aggregate.json/CSV、candidate_scores*.csv、audit.json、run_manifest.json、per_case_verified.csv、recomputed_aggregate.json，以及历史 completed.json/manifest/plan。固定家族的 all_results.json 共 1500 行，与 500 个 completed.json 中每条原始 row 的共有字段逐项一致。

## 4. 压缩包清单与两个主要压缩包

递归扫描 Downloads 与 Documents 中 .zip/.tar.gz/.tgz，共登记 127 个压缩包；只读检查内部清单，另读取相关 CSV/manifest。未仅凭名称确定身份。

本次实际用于实验身份和冲突审计的两个主要压缩包如下。**没有压缩包被用于最终附录的数值填充**：找到的完整适配来源来自 Git 历史，不能为满足“两包”措辞而伪称它们提供了固定 10 候选数值。

- `/Users/huangtingting/Downloads/2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac.zip`；SHA256 `5de8823537e70b3d2af21ebd118f29d833d908ac8e37f19947d4404bef135d17`。包含旧 3-candidate 和 latest_20260926 adaptive 两组汇总，均排除。
- `/Users/huangtingting/Downloads/cabp_plus_full.zip`；SHA256 `572e9414d5450bbb94e229593717312a0285c10bc525e6f1c6f99dfcdeb39fe6`。包含 1500 组 CABP++ 独立选优结果、plans 和 details；不同方法家族，且原 P3 独立选优，排除。

补充证据源：paper.zip、cabp.zip 及既有论文项目包，用于确认旧 3 候选身份与追溯；DNS 包仅含较早 baseline/pilot 官方结果，不补入最终表。未找到比 Git 固定家族审计记录更完整且身份匹配的逐例官方 result 压缩包。

- `/Users/huangtingting/Downloads/2026_CPMCM_A-codex-cabp-results-delivery 2.zip`：内部条目 182；相关报告条目 18。 清单读取后该路径已不存在；不继续引用未保存的内容、不用于数值证据。
- `/Users/huangtingting/Downloads/2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac.zip`：内部条目 590；相关报告条目 13。
- `/Users/huangtingting/Downloads/DNS_Phase0_编程交付 (1).zip`：内部条目 318；相关报告条目 1。
- `/Users/huangtingting/Downloads/DNS_Phase0_编程交付.zip`：内部条目 318；相关报告条目 1。
- `/Users/huangtingting/Downloads/cabp_plus_full.zip`：内部条目 4508；相关报告条目 1。
- `/Users/huangtingting/Downloads/2026_CPMCM_A-codex-cabp-results-delivery.zip`：内部条目 428；相关报告条目 10。 清单读取后该路径已不存在；不继续引用未保存的内容、不用于数值证据。
- `/Users/huangtingting/Downloads/paper.zip`：内部条目 138；相关报告条目 2。
- `/Users/huangtingting/Documents/2026huaweicup.zip`：内部条目 33；相关报告条目 0。
- `/Users/huangtingting/Documents/2026_CPMCM_A/DNS_Phase0_编程交付.zip`：内部条目 318；相关报告条目 1。
- `/Users/huangtingting/Documents/2026_CPMCM_A/2026huaweicup/paper.zip`：内部条目 296；相关报告条目 4。
- `/Users/huangtingting/Documents/2026_CPMCM_A/2026huaweicup/evidence/cabp-results-delivery/DNS_Phase0_编程交付.zip`：内部条目 318；相关报告条目 1。
- `/Users/huangtingting/Documents/2026_CPMCM_A/2026huaweicup_副本/evidence/cabp-results-delivery/DNS_Phase0_编程交付.zip`：内部条目 318；相关报告条目 1。
- `/Users/huangtingting/Documents/2026_CPMCM_A/06_论文/evidence/cabp-results-delivery/DNS_Phase0_编程交付.zip`：内部条目 318；相关报告条目 1。
- `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/work/cabp-audit/cabp.zip`：内部条目 428；相关报告条目 10。
- `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/2026huaweicup 2.zip`：内部条目 466；相关报告条目 11。
- `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/paper_editable.zip`：内部条目 115；相关报告条目 2。
- `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/2026huaweicup_paper_project.zip`：内部条目 420；相关报告条目 11。
- `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/2026huaweicup/evidence/cabp-results-delivery/DNS_Phase0_编程交付.zip`：内部条目 318；相关报告条目 1。

部分包在初始扫描后已从原路径消失；本次仅删除了自己的 work 临时副本，没有删除原始压缩包。无关软件依赖归档不作为实验源。

## 5. SOURCE_IDENTITY

| 源 | 家族 / 候选 | cases / cores / problems | selected plan | Makespan / official extra / cache | P3 same-plan |
| --- | --- | --- | --- | --- | --- |
| Git add3dca: cabp/code/outputs/cabp_plus_full | B，固定 10 候选；单核 whole_graph | 100 / 1–5 / 1–3 | 1500 文件存在 | 有 / 有官方字段映射与审计收据 / 有官方 hit_rate 映射 | 500 对逐字节 VERIFIED |
| 当前 paper/data/per_case_verified.csv；旧 reports/all_cases.csv | A，CABP-N、CABP-2N、Topological64；单核 whole_graph | 100 / 1–5 / 1–3 | 汇总本身不含完整 plan；不据此认定全覆盖 | 有 / 有审计字段 / 有 | 本次未逐 plan 独立复核；不采用 |
| origin/master: latest_20260926 | D，adaptive_operation_threshold=2000；候选池 10，实际预算 1/3/10 | 100 / 1–5 / 1–3 | 报告保存 artifact hashes；原 artifact_dir 是外部 Linux 路径 | 有 / 有 / 有 | audit 声明 identical_problem_2_3_plans=true；不采用 |
| Downloads/cabp_plus_full 及其 ZIP | C，CABP++ N/1.5N/2N/3N/N_seed1/2N_seed1 + Topological64 | 100 / 1–5 / 1–3 | 有 | 有 / results与details未保存官方搬运字段 / 未保存官方缓存字段 | 原结果为 separate-best，不认定全体 same-plan |
| 当前 paper/data/cabp_plus_p3_same_plan | C 的 P2-plan 重评扩展 | 100 / 1–5 / P3（含 no-L2 baseline） | 来源 P2 plan 文件存在 | 有 / L2 added_copy_bytes 有；独立 no-L2 extra 未在该 CSV 存储 / 有 | p2_plan 来源记录与脚本明确，但非 B，不采用 |
| DNS_Phase0 类压缩包 | E，DNS / Topological baseline 与 pilot | 以包内 pilot 为限，不认定 100 全覆盖 | 部分存在 | 部分官方 result 存在 | 不是目标 P2→P3 实验 |

下表逐项列出实际读到的压缩包 CSV，路径相同但成员不同视为不同数据源；A/B/C/D 绝不跨家族合并。

### `/Users/huangtingting/Downloads/2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac.zip :: 2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac/03_implementation/cabp/reports/all_cases.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Downloads/2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac.zip :: 2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac/03_implementation/cabp/reports/latest_20260926/all_cases.csv`

- family：D adaptive-budget；candidate set：cabp_2N, cabp_2N_i10, cabp_2N_i3, cabp_2N_s2, cabp_3N, cabp_N, cabp_N_s2, cabp_N_s3, topo_48, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`4366f275123d7caaf95385eda195bc76d3c2b48223249367fc1ad8d8b67ee430`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：D audit 有声明；未逐文件复核。

### `/Users/huangtingting/Downloads/2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac.zip :: 2026_CPMCM_A-2339127dfaf943345d1d2c52e506c74aa7701eac/04_delivery/paper/data/per_case_verified.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Downloads/cabp_plus_full.zip :: cabp_plus_full/results.csv`

- family：C CABP++ search；candidate set：cabp++_1.5N, cabp++_2N, cabp++_3N, cabp++_N, topological64。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`14b3483ddb4bdee9fcd9512ae2b5fc8d6a932f57e06d08bf0e3f32dda79cf59d`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：该 CSV 缺失。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Downloads/paper.zip :: paper/data/per_case_verified.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Documents/2026_CPMCM_A/2026huaweicup/paper.zip :: paper/data/per_case_verified.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/work/cabp-audit/cabp.zip :: lanshi17-2026_CPMCM_A-9d457c6e7cf0ec68e82918bfe41f96c1cd673309/03_CABP新方案/reports/all_cases.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/2026huaweicup 2.zip :: 2026huaweicup 2/paper/data/per_case_verified.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/2026huaweicup 2.zip :: 2026huaweicup 2/evidence/cabp-results-delivery/03_CABPµû░µû╣µíê/reports/all_cases.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/paper_editable.zip :: paper/data/per_case_verified.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/2026huaweicup_paper_project.zip :: 2026huaweicup/paper/data/per_case_verified.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

### `/Users/huangtingting/Documents/Codex/2026-09-24/npx-skills-add-jihe520-sci-box/outputs/2026huaweicup_paper_project.zip :: 2026huaweicup/evidence/cabp-results-delivery/03_CABP新方案/reports/all_cases.csv`

- family：A old 3-candidate；candidate set：cabp_2N, cabp_N, topological64, whole_graph。
- coverage：1500 行 / 100 cases / cores=1,2,3,4,5 / problems=1,2,3。
- SHA256：`dcb404f9f0c647eed814172fb8879ee7f0afc75148230eb4d0d9fb1c328d2170`。
- selected plan：包内发现 plan 文件，但是否该 CSV 最终 plan 全覆盖未独立验证。
- Makespan：有；official extra / cache：有汇总字段，按上列家族审计边界解释。
- P3 exact same P2 plan：本次不对排除的实验家族作全部逐文件 VERIFIED 声明。

## 6. 字段链路与真实性

固定家族优先寻找原始 result，但 Git 保存的是 completed.json 的逐候选校验收据和 plan，没有完整 result.json.gz。因此使用允许的“有完整 provenance/audit 的 Git 历史汇总”层级：每个最终字段同时匹配 all_results.json、completed.json.rows 与 selection_audit 中选中候选。1500 条最终记录均 status=ok，official_execution_validation、capacity_valid、traffic_accounting_valid、makespan_timeline_valid 四项收据均 true。该检查是验证已有审计收据，未重新独立验证官方时间线。

| 输出字段 | 官方原字段与映射 | 本次核验 |
| --- | --- | --- |
| Makespan | full_suite.py:70 metrics: result["makespan"] → makespan_cycles | 1500 行 >0，整数且三处一致 |
| 总额外搬运量 | data_movement_bytes.added_copy_bytes → extra_traffic_bytes | 1500 行 ≥0；并用原图 COPY 字节数验证 scheduled_copy_bytes − original_graph_copy_bytes |
| Cache 命中率 | full_suite.py:74 result.cache_stats.hit_rate → cache_hit_rate | P3 500 行均非空且∈[0,1]；显示为百分数两位小数 |
| 单核 baseline | full_suite.py summary：每 case 的 P1 whole_graph 1-core Makespan | 逐 case ratio 后取 100 项算术平均 |
| P3 no-L2 | 同 case/core 的 P2 selected row | 未使用 P3 独立最优候选 |
| P3 with-L2 | 同 case/core 的 P3 selected row | 与 P2 的 plan 字节及 SHA256 完全相等 |

不存在以 partition_added_copy_bytes 或 spill_added_copy_bytes 替代总额外量。没有把 scheduled_copy_bytes 当作 L2 后物理 DDR 服务字节。未从论文数字、图片、摘要或旧表反推任何附录数字。缓存采用官方 hit_rate 的已审计映射，未改用 hit/miss 重估。

原图字节数核验仅静态读取 tensor/edge/COPY 类型，按官方 _copy_traffic_bytes 定义累计 COPY_IN 输出与 COPY_OUT 输入 tensor 字节；没有调度、搜索或 evaluator 重跑。100 个图文件 SHA256 与 B manifest 完全一致，1500 个 scheduled−original 与审计 added 全部相等且非负。

代码哈希：full_suite.py、run_experiment.py 与 manifest 一致；add3dca 中 official.py 因目录重排与 manifest 哈希不同，差异仅为 PROJECT/ROOT/LEGACY/ATTACHMENT 路径。已在本地 `03_CABP新方案/code/official.py` 找到与 manifest 完全同 SHA256 的原版本；评价函数无差异。当前 official/code 中 10 个官方 Python 文件均与 manifest 的 official_hashes 一致。

## 7. 覆盖、选择与 same-plan

| 检查 | 数量 / 状态 |
| --- | --- |
| case_001–case_100 | 三问各 100 cases，全覆盖 |
| P1/P2 2–5 核 | 各 400 行；额外各 100 单核行用于审计 |
| P3 1–5 核 | 500 对 no-L2/L2，缺对 0 |
| 重复 case/core/problem | 0 |
| 缺 case/core | 0 |
| Makespan ≤0 | 0 |
| 负 extra movement | 0 |
| 无效 cache hit rate | 0 |
| P2 plan ≠ P3 plan | 0 / 500 |
| 候选预算 | P1/P2 的每个多核配置均 10 项；单核 1 项 |
| 选优复核 | 逐 case/core 以 Makespan、extra、候选名破同分重新比较已有收据，800 组多核选择均匹配 |

P3 证据同时满足 manifest 明确声明、500 对 identical plan JSON/bytes/SHA256。full_suite.py:177–185 明确 key=selected[2] 后 score(key,3)，将同一 candidates[key] 保存为 problem_3.plan.json。无需也没有重新生成计划。

## 8. 当前正文交叉复算

CURRENT_TEXT_VALUE 来自当前 problem1/problem2/problem3、摘要和结论；RECOMPUTED_VALUE 仅来自 B 逐例记录。加速比均为 mean(T_single_i / T_multi_i)，绝不是 sum(T_single)/sum(T_multi)。表内 PASS 使用当前显示小数位四舍五入。

| 指标 | CURRENT_TEXT_VALUE | RECOMPUTED_VALUE | STATUS |
| --- | --- | --- | --- |
| P1 1核平均单核加速比 | 单核基准定义=1 | 1.000000000000 | PASS |
| P1 2核平均单核加速比 | 1.8089 | 1.808869890091 | PASS |
| P1 2核相对Topological64平均降低率 | 28.37% | 28.3655446948% | PASS |
| P1 3核平均单核加速比 | 2.5086 | 2.508594926914 | PASS |
| P1 3核相对Topological64平均降低率 | 38.81% | 38.8141916991% | PASS |
| P1 4核平均单核加速比 | 3.1300 | 3.130034338075 | PASS |
| P1 4核相对Topological64平均降低率 | 44.85% | 44.8454917885% | PASS |
| P1 5核平均单核加速比 | 3.6776 | 3.677595826032 | PASS |
| P1 5核相对Topological64平均降低率 | 48.58% | 48.5803346475% | PASS |
| P2 1核平均单核加速比 | 单核基准定义=1 | 1.000000000000 | PASS |
| P2 2核平均单核加速比 | 1.8281 | 1.828106998594 | PASS |
| P2 2核相对Topological64平均降低率 | 25.75% | 25.7508713023% | PASS |
| P2 3核平均单核加速比 | 2.5426 | 2.542583979717 | PASS |
| P2 3核相对Topological64平均降低率 | 36.33% | 36.3346118551% | PASS |
| P2 4核平均单核加速比 | 3.1947 | 3.194660740493 | PASS |
| P2 4核相对Topological64平均降低率 | 42.37% | 42.3705003026% | PASS |
| P2 5核平均单核加速比 | 3.7443 | 3.744322325266 | PASS |
| P2 5核相对Topological64平均降低率 | 45.97% | 45.9697978444% | PASS |
| P3 1核 L2 incremental speedup | 1.0086 | 1.008621715666 | PASS |
| P3 1核 mean cache hit rate | 9.20% | 9.2037118093% | PASS |
| P3 1核 faster/equal/slower | 25/75/0 | 25/75/0 | PASS |
| P3 2核 L2 incremental speedup | 1.0104 | 1.010391053042 | PASS |
| P3 2核 mean cache hit rate | 15.77% | 15.7679958252% | PASS |
| P3 2核 faster/equal/slower | 38/60/2 | 38/60/2 | PASS |
| P3 3核 L2 incremental speedup | 1.0136 | 1.013642836237 | PASS |
| P3 3核 mean cache hit rate | 18.65% | 18.6496390232% | PASS |
| P3 3核 faster/equal/slower | 41/55/4 | 41/55/4 | PASS |
| P3 4核 L2 incremental speedup | 1.0155 | 1.015496321707 | PASS |
| P3 4核 mean cache hit rate | 19.96% | 19.9557112106% | PASS |
| P3 4核 faster/equal/slower | 48/49/3 | 48/49/3 | PASS |
| P3 5核 L2 incremental speedup | 1.0251 | 1.025115235300 | PASS |
| P3 5核 mean cache hit rate | 21.86% | 21.8576985811% | PASS |
| P3 5核 faster/equal/slower | 60/38/2 | 60/38/2 | PASS |

| 摘要/结论/附录检查 | CURRENT_TEXT_VALUE | RECOMPUTED_VALUE | STATUS |
| --- | --- | --- | --- |
| P1 五核速度/降低率 | 3.6776 / 48.58% | 3.677595826032 / 48.580334647486% | PASS |
| P2 五核速度/降低率 | 3.7443 / 45.97% | 3.744322325266 / 45.969797844418% | PASS |
| P3 全部 faster/equal/slower | 212 / 277 / 11 | 212 / 277 / 11 | PASS |
| P3 性能不降比例 | 97.8% | (212+277)/500=97.8% | PASS |
| P3 1核至5核附加收益 | 0.86%–2.51% | 0.862171566632%–2.511523529970% | PASS |

C.4 两问各 400 次候选选择已重新计数，结果与现附录完全一致，故保留生成：

| 候选 | P1 | P2 |
| --- | --- | --- |
| CABP-N | 92 | 47 |
| CABP-2N | 30 | 67 |
| CABP-3N | 127 | 116 |
| CABP-N-s2 | 23 | 29 |
| CABP-N-s3 | 28 | 36 |
| CABP-2N-s2 | 43 | 39 |
| CABP-2N-i3 | 27 | 22 |
| CABP-2N-i10 | 26 | 30 |
| Topo48 | 1 | 12 |
| Topological64 | 3 | 2 |

尚不能独立验证的内容：原始 evaluator result 的逐操作时间线、原始 cache hit_bytes/miss_bytes 未保存在 B 历史树，因此不能从原始缓存计数再算命中率；这里接受官方 hit_rate 的可追溯审计字段。该限制不代表用其他实验补缺。本文指定的正文三问汇总、摘要、结论数值均已通过；未声称核验所有其他方法、理论或运行时间结论。旧 generated_tables/supplementary_results 和 paper/data 不是当前 B 实验，不能作为本次附录证据。

## 9. 不同来源冲突与排除规则

固定 B 与其他家族同 case/core 的差异如下；只按论文方法身份选 B，未对冲突取更好结果。差异清单包含全部检测到的 Makespan/extra/cache 数值冲突，来源 A=当前旧 CSV，D=origin/master latest CSV，C=Downloads/cabp_plus_full/results.csv（与主要包内 CSV 对应）。

| 排除家族 | Makespan 差异 | extra 差异 | cache 差异 |
| --- | --- | --- | --- |
| A old 3-candidate | 811 | 763 | 249 |
| D adaptive-budget | 493 | 482 | 151 |
| C CABP++ search | 891 | 缺字段 | 缺字段 |

旧 3-candidate 的 P1 五核平均加速比约 3.5226、P2 约 3.5638，与现正文固定 B 的 3.6776/3.7443 不一致；不能据旧 CSV 判定当前正文错，更不能将旧 extra/cache 搬到 B 的 Makespan 行上。CABP++ same-plan 扩展五核 L2 speedup 为 1.024036655165，与当前 B 的 1.025115235300 亦非同一结果。

## 10. 可复核指纹与逐组定位

每一行的原始定位规则：`git show add3dca6c68e0d3735b11f85a17d3336a486fa98:cabp/code/outputs/cabp_plus_full/case_NNN/Ncores/completed.json`，选择 rows 中 problem=1/2/3，并核对 selection_audit 的 p{problem}_{selected_candidate}。P3 no-L2 取同文件 problem=2；附录三表按 case 后 core 升序。下表提供所有 500 个 completed.json 的 SHA256 及对应 P2=P3 的共享 plan SHA256。

| Case | core | completed.json SHA256 | P2=P3 plan SHA256 |
| --- | --- | --- | --- |
| 001 | 1 | 0f180183f7f15db8c8a7b138be5cfa619b7acecfa59bcb762f153fb9ae5e0b32 | d5753ab9908d0b6f0e08f468483eb9df898272d3f675fa9253ec80f9a325a92e |
| 001 | 2 | f64676112f51120057d148d74dea2dabe95581798f216a5ec0313bf9d9ab2e59 | d711cd95a0b1633cdf06e746c8d9d308349aa0a4233c7fdb4b2a1053c99ff4bf |
| 001 | 3 | a69abd79711432669b230f4f9c03df36d54db33ea92f43cb33b5ef5b83b1bce9 | 22e01f80ac1d0319675e1e4ff81e26426b4cdba3289610bff9f476c62259ba9e |
| 001 | 4 | b5ad839a2a81c9dfd1b71715748db4dfe3258568504db32f49f8ca12b896d304 | e983ed0f7f7a9ae95c0b1aaabfc87d4f3d388077410d53be79754ef154d19b38 |
| 001 | 5 | c550f5cd26d10da112ecb6dc3de4278e7b63657003cf94a6a2ac23da41051570 | 88435155cae375a94d658eda16b8ce257c3e22a9918124ed6d7f377e58b4a393 |
| 002 | 1 | 07c6f7bb87f13ffb7fc4bf592d303b36eabc6187f6e2174bc7c99b4d563e4b87 | dddf63d4ee08a357e8b9541eeccd32b08633fec4729541de8e48c5ce1f422907 |
| 002 | 2 | 78115ef7e55d528691aa71fead46bbed53db6745d7ca5247f5f1652dfe985010 | 4a101fff02d7a170281335d0f766ebc478e3863086d8787457930b02f8b1d8da |
| 002 | 3 | 5ec293444c61f8fa2553e860a28d9fcc68ee79f129ba95bb60d1dda81fcfffff | cca345861560c211c14c6d9991723025920fd7b021c5e4cfa4a459c873fb847b |
| 002 | 4 | efe3a97a47448f8f23e8718a676515a918635d647bbcd2ba1c4ce7f424ca589d | 0bf7d4f3630211766fb5b42a298c9357a6ff3fdd19306d1e155e18654cff574a |
| 002 | 5 | fac1197af95f46ca0fd2dedaefa60ffc7968cf20a65cbde370b4f0014adadcc9 | d004e8e3c40fbc7b01541c6696f3b9d44c195ac422c8379a4f26b690bb417d6c |
| 003 | 1 | 84b2dc954711e53ab516faed8a90bc71704872c2f868c52b632576517787d9a3 | 59e61548feaac7f30e65f6e04ca4e46b9086de91c1484308305fc0f77f4d4eae |
| 003 | 2 | 4d1cc437f72fdf050a7dea3226d78496fea8563c118e77a0e93c49e1fa4547ad | 2f969a485610ed1e059aae72d00f54ebea8ee3c1e63ebee6c802567db362e72a |
| 003 | 3 | f7c127cd3902951cfa397b0d113b7af26e81282864200fedd59b3f1667662d92 | 40dd4e75e9fde58fe6304c248fb502687146ed936b846810cab184f092ec3070 |
| 003 | 4 | 4dfce81511e6e54e260e1133ed2bb6988ee50c74585c5b615a16463233fb7253 | b6c132785755fad40ee78b137b7b228bf6ca51e2785929c321275505b60f01ed |
| 003 | 5 | d3f15ab46a9acb261753b309ef9a22ee425575aaf35082a18f5d694cc14142d5 | 9ba983da1ef43f6c43d47fcf45c4697bdfc838fa580b0c3fd36b67c27cbe9d13 |
| 004 | 1 | c158bd099be875b8dd9edd249479b8f75a72eee0f9b80cd0cc19ef1550c63cc9 | 2be095fa21b5a684c0942382e4142aacda3287bbe85f3ede09ab7a5f720f5245 |
| 004 | 2 | 8c9fd9505a3c3976f2072d02de0b1be2a3e9c2d3fcd8355b8357cacdd15f4a16 | f728b0cf4a6fbf6a1c3323796856e1925c3d5e356caf6302d2ece9ab32ef44b7 |
| 004 | 3 | 9fe7584dae0511db526377f1a77ddbcb7866c00f91f3676d714d7bd38a561885 | f4b810ebec29114ffb5cf5a5762754ded903f5e74ba5f8318008a12013455547 |
| 004 | 4 | b29e6cf65c4d8d8e114e8325fd979c81041dee64be73541f93c473676b0b23ce | c5f389bce6f52f196c6f27def7b22f25f29c8cc1ed7eb18e5a1cd2f948b5fdce |
| 004 | 5 | ab46ad9be7930dfa3551260e4d28e59d69fb41bd575597a960e047346d2af985 | 9a586c6cce5fda6543c8682ac7f0ede65b74f22ae300eb6ac29ead345ea6ea57 |
| 005 | 1 | c720b92c1d9d95f7e4cc2dddea27716ddef6e2e429a6be185b33d6924af0c37d | 211f957dba459390e4ce523f4c2fef4afd01dd3b8380d80aabdd3d6e313d3a13 |
| 005 | 2 | 7de4b77e5d6ae3fda07bb0933fc05486e4d05e80321ef5d9248c2db950df3ddf | 415449391acd684800dda2fb608c116ff53328468ef6a12d50f78a921aaeeaa0 |
| 005 | 3 | 2950ad957ec87fce097f969f460b6c97211d9ecd5bfc7a5096a41eb7ac757201 | 6cb2421a6e9ffa2f3dfe11b9e19f99e5fd146ecc38675aeef97e0c3d3a4c2cdd |
| 005 | 4 | a6619e79da375f3cd5ee9e64a990d0e3619bf0f7b05e13c79be87a4f4618784d | 5da3f9b473e3c87654b0a278838f4c537aa83f5d952706b4f5bdd8ab878306e1 |
| 005 | 5 | 3efa3ab22d6c8d3d0b58c2a4f79f269c09755f72efe43903d4d7b0d02c01f669 | e65792d8ce42b103ab5812c984eec5940384eebeaf93dffc6526a84070590612 |
| 006 | 1 | 9fe23f23ce2bd71538ab1376207983261af3e0f17bc9cbfe365c67d2470a5320 | f88394e2c9cc3a1bd23c7d4e85f870f94e95b020d1b8db96ceeeb36638bb08b9 |
| 006 | 2 | de3886fb26fb86565e7984a190b7505b91983c247854e1654918a73920e79d95 | a8fa821b08720003037ea67c360137b61c995d35ae0b798409b8f011e0511c6b |
| 006 | 3 | ec7d1851a9d94f2449f7221a919a3ffae3ff8da0cae6700d92136ba09905c1ad | 03f97570744668ca09adddb2dc37e2beccb00b8aafc3eb50af4e29e51b0ea21f |
| 006 | 4 | 8ca9bc2038b5b354cf5663d391b0ea02acafcfe63c5b2b6638d6e817148b4d8d | c1273812c1bdfff5df6a130145b729566bb3520f1f30b81f0ae57331037d3c00 |
| 006 | 5 | c45e070a39c394a18daf9b70c3204072b43594a93ce2b600eaa5df1773c30552 | f0acabbeaa0a257e18ee9ab176494368f8dd5edcedc05b36aec9e7cbb3948996 |
| 007 | 1 | 8423c8c143a309f1fc7dc9c91a798378e60b18f85830fad821010b3493dd380e | daec296d7670a2cdf14726837593f233992cb2924cc05aea99b64cd3d98ba3dc |
| 007 | 2 | 780d23fb87e5b6cadf07b77edc2902f4a034a171acbbb58559928f0ea5403619 | 72c6def2ae5e5529d2bf028464dadb29eb45f8fbd37e84813b965ac68d06144e |
| 007 | 3 | adda37c28e88cc63c72806a368be0ed6583954bc763919e968f06160121b72f5 | aee3fae705dd5a249170363e4f870d54ee3b60c3d05d25541b559ac199f8fd55 |
| 007 | 4 | ed09ed46211193cef851225ac8fe7e3e59d04dfe6eda61b8be380a8cb23aaaa2 | bc33523f33cd733bedbd5c89e1285b369607a8ce2a1faf36739ed80ff91a1b97 |
| 007 | 5 | f8fd4a90d8c2edef1f39b120b275f6dd3a9cd27444d42840df274742cb7fe68a | 7e09dd0dedbfec0a99b2e75da164a947e3e81b896c5599aa97600a2225513c81 |
| 008 | 1 | e6a29ffdc2dfd80a6eabce54e18cf21309b7e570a9d9408db428fa536379c35e | 9e837531d5fc299623938b51cd3f5363fd3b18cedeafa36ff575eb419ad17f94 |
| 008 | 2 | a5986891381a6dc4f09238a3cae59d127a2b23e963b9b88f4f4052354dd3264a | c0283b80e611b83639f0608f89247b876734cfd9a35db596b1e5151bad5413e2 |
| 008 | 3 | 2ff5f37f7c3e81ec7dfe94309b93638ade58df0ca9dfaf495c405727efd58aa9 | 98f5b074f2d5d9ccd51db83ae68e2862c1e7932569c0c54d969bb8da2d51be63 |
| 008 | 4 | 90c2890d63a78c7c035292d2b27f8e85e9618cd846bf4e74b504698c8a597d70 | 28c3d51f101726a59f896a01eb6dba95514966d632435a3aa20c3a9ad1dcea18 |
| 008 | 5 | 0790a34a15ccaa88a3e8e449c7b90d8f421e6a35c633e8212d69b48082b76b91 | 8fd749f2d8c20becfc295c8a9a2ccd1b5b4607115f59df865ee026e9d9497ee8 |
| 009 | 1 | e369f9548c2d9acc5fc158767479025a8e8b06f64dfc4346a9a6839149a29fa8 | 3eb4d1451332199a40830977b5bfaadeb4b0199ac5531752766b9415c783fab2 |
| 009 | 2 | c626a1928021c2d008d3278dcc2fe70afb768643ba463b9100498bc05dc8f048 | 62e2684a1710160939f92136341a671e36857e8cad59734e97acf174e37a2949 |
| 009 | 3 | 14b95ed2cb76073b8831189b1536092ef9281ac0097edc3bbd6f01bd934adb08 | 3933b3b3a9cc4bc1bc3f1defec2e3263168c6dbb22ecc3bb94957b59ec4ce5e0 |
| 009 | 4 | 6cc3dbefad956cb2a8eff559d3fce39f68601a998ff28a3f6f735984975b1a3a | fc212c8e70fa7861002db0c5977c6eda678e4a3db4c1b37245be4bd30277cbe4 |
| 009 | 5 | 7ead809e9797f2d0a8703eb6c2723e92dd9731b8e1a23c6c341934fc6b6a54a9 | 28703b7a2d39c275171ef2aa681c4f0ff01f71f6d73418f3a578a2c0ad2821f1 |
| 010 | 1 | 2ce80e71b14fb08884d262e5635c36a45b7750b38e6d6b7030734f72bbabd106 | 04cf08aa1e3b9223bb51277aea1d2486a7135d2448de77afd4863cc503d17534 |
| 010 | 2 | 3d559f2f8af89a7be8d9f555fc309218a25c148b79cec3ffb314243bd46d266c | b5304eb90da8dcca3ce026e07cfb4807c34d843f31d98f2afafd1dfa7e4724a5 |
| 010 | 3 | a999c8c11e75dc11664681fb24c12e1ba186b6eca7193ab32c2881957083393a | 9c87bcb58ef8338518b2d3d7d7c893164a3b6e4caa5cb8d69487e9a0848d8782 |
| 010 | 4 | 125d28a6af7619c4d9592bb8d72c7833f0458d50dd012e301c3566e724ec0510 | 638ed974a6f5a588fa3c6e3afcd71a7f3f8f6c6523f0be714f92f3e96cf885fc |
| 010 | 5 | e46c8d74c30c7a434538f32d747bde3cc8c2917275d093c00baf268d4f559ff9 | b9eeb903a0c52378131d1cf387e44b11495c59e0a8f37f0b6044495db5c8c206 |
| 011 | 1 | 86e366763b60e99ba73c8f7d36a55171a140f0dc8a45c52d13d4a1bf70d1daba | 938fe72d4f151dd8a5f60e6b9fc9fd81bc6e81b270b6fed741da49cc97d4c51e |
| 011 | 2 | cd18217c1945e6bace2e0f4ba72413ba0f6d7bdd41e65df46a2f77aaf251324d | f76a2b6116956639a3280c86e67ade463fb7a32e2a5b8fe87952622aa476de0b |
| 011 | 3 | cd6f2ea3fb9ac09b900127a69f3bd973e5762807d81568933ea8fd4e7461190b | 8bfb84039f115bb94554e9936047cedb569de32682466b9334eacf358bf8a418 |
| 011 | 4 | 1232d9a1a10e8dcdef7d81ff3ed5b6c3b1a4b9f4eb0f28da184a60530dd5e3d2 | 7aaf2bc709bb8c747e533fdf0fa5e5dee74d9c736e6c0ed671d5772e7aeed85f |
| 011 | 5 | eee3e29ca7231a9d77757633e8c6e9778e40c5ca7ac396f8dbdf8653a8d10376 | b3eaae309e7f035a560a2740840d0fdf08091c82a69c8af55a385a5e8fece62d |
| 012 | 1 | 767680deaa6cc5eb7023a35dcc4f23db0f92dd6a5b2d1b93657619166dea0934 | b1e544818b255ab54c5868e649c86d35f523cf071e352e0a343d241a43bb9976 |
| 012 | 2 | f35b0131c58d869044a4a04c0ebab061935ad5768eebc8aa9c85a6eb16e7b31f | 12cd969699018b3afc2bdb7f5aeb3a726ebf773ce1ebf6849210e978f9b21711 |
| 012 | 3 | 3202db5cd36599fd81f8ff54add0b8864080fc9386d63f36f55ee42b9e00a507 | ff21ce10434adf8a1de63e0ef1c155a54ea3ed9fd88b4845ccb77c92bd9fba23 |
| 012 | 4 | c922df7746df60116c05fd7b3f75c13fd4da94e332c408ae10008f10232923ca | eadf23b17d767f2e7e358ea968e7a74172184e573c4a849a6ce0d46660d6108b |
| 012 | 5 | 98d867c1b963f86e3fd4ef38b716a7e20dd9d8bcd6905d591f3adfc5920cda84 | 8154e6d4f7cf28d3f7f1e69ed14b07cb5ae3830c065c1629d99616305d23ee1f |
| 013 | 1 | 976b4aca83cfc64cd52ea577c895bd523bda32056f2c56e38b4cb66866d82f94 | 98a0668cad932fa3f39cf3e83cffe8c6d06e58eac83dfdc2a7e398400296a4d8 |
| 013 | 2 | dede7a9da386495be2b9319b52f6f9e3cd3760194f2d29ccf89a6bf45eebd4b5 | a1587f2d6323a417810c5480fba6ab23da436db8b9c1632a0424cd8f199b4442 |
| 013 | 3 | d816501d1ae594bf833561ceff60e63e070b170420e032e7d5664d197f0cc296 | bd1d19eef09fcea9898e9f184ffefcc8a7d190b5f3e01880533e40b2dbe25b67 |
| 013 | 4 | 47100a3b81cae82813883b02bccf717b755e7b7c6205c66f385dfa5e010fff0a | d47a6be3d9457ac8665e589db58542d762eff8e8a5a5f868fc63b50af6d7ea28 |
| 013 | 5 | 1b7eea2deb6b8af0758fcf4bf83b97f8664fd80634162d5e5e697f9d9fadac59 | bed16c392d97f21d880599578e71ef11e04691387620a74c89d0bc6973f62f5c |
| 014 | 1 | ebcd1428b0290389ab75ae6ef0f14e8ad54ed60f2a03d4b9ab6d9847424e9170 | c623ac4e30dda9460f0d4aae5e350a7afd8481b58e14bd20816733a7f1450e54 |
| 014 | 2 | 8f3b201ebbf775084a99271ce5d9b64ce6482489ebd1ed77e1ad79253a32cd94 | 9a87f1fbcbd04f8ce102f289583396df8550eca800f0dff1b32505d35f678a9b |
| 014 | 3 | cc2154dd6425d14b264afabb621892e0954deaa52a3cf9f4dc5e1e0811233090 | 166b1265adee0171c5933e6be600ab288c3f9ab918f1867953d52f6104f28fc5 |
| 014 | 4 | 53bf50c53f6741536a58ac578bf612adc16e19aec0f124df207524575494a09c | ea236477d5e8231303dc62733b322ab5dc1cd0c26405db69f4835380b5b36cab |
| 014 | 5 | 126071fc5fd7be2774b1e96bfd222f9ecbe203f59f0e6fd7e5f1fe34950c67ed | 2f0ebf49c81b631316b6cad077c7e8584215cb49a0f0e4f9b8e488180828ee18 |
| 015 | 1 | db424efbb07f4d1edef16126868670085d7668e3e9f328c9ee6f8d040ac88851 | 192472c06a1727349dfc6dd1658dac61ace67d2c8749562f39e0d37b55dbf02c |
| 015 | 2 | ac43584cde813b0121a630f9bc231c53971cf42e8e520318bdb44f161f7532f3 | 5485e2d6229b714efef4dc3bb676f98cbd31f778812707660547fb1a10baac99 |
| 015 | 3 | c56f72c0d409dda1760b45230b5c8883cd991ad42ee32f4eb6840f6d6899c306 | eb149b519dd84af4938be2e5acb0792407eceef66408a1f4b248beeedd3e481e |
| 015 | 4 | cc2d142c141e23d135cbf7a43b4d0521660ef7502ef820a131a0f7d2e0f44f23 | 0fb90634a4ff0763cb50ff6c9c4bbaf79685e58abd3d09918b67649e0370e851 |
| 015 | 5 | 7f84b74af3e888cfcd9f02d6eb40aade6a763fad4b93b97398cca5a76b541760 | 79a44ae6471a92a1d3c537410ff3c3e3c7ec9ca1b16602502bd586f12fe744a2 |
| 016 | 1 | 0de829f15a371fc877f597f01c7e6290a9131ff16fab7d3e16133674b192ce1a | 19d365422ae9ccef1999767d13ce89179d5ab1c75a35ee55f2d898297a4e7d23 |
| 016 | 2 | 507531a1b0f4a374b24329b0d06f3f6f23dd3bdb7a898010f34e4222e66b9a0b | f1e3c58d801232440c178500638b60cc44fdfc45656f6f768600cb4e8b311c3b |
| 016 | 3 | d3f40d7ff51bda2fda14c680d17def8e484281ec151b1413387d2401642fccc1 | 90e3bf39927995e0bcae5c098dbc1ea60eaa76aee3e9786c7ca128ff549d731f |
| 016 | 4 | c056718597e926de6c2d9d7696ba03098b914a226d594fcc6eaebcc92ab18c7e | 7bba7190b612590e34a2f63e76fb0587eba3510f49d492e85d57539014d11fbc |
| 016 | 5 | 5ccc65bb20046e52d20b224d4f070333d74fcb76586e2edd77b72126c20c2b85 | e174229e44211c4fe85b2b018dfd1da15a210812dfd603505ec1345f3660e937 |
| 017 | 1 | 2f67f52c5d9a9c8e9abdc1b43caf799cd51c23179301d3d856868fee83388b98 | 11a9cba3896d9529e81ee2fbba62f805bc189c615225dbff3efd738ec6cdd340 |
| 017 | 2 | bed2dc786303adfc182e540ee59b16dffcd1eb7faaeb507ec1f7876c1e21688d | 245d5781d20ba986380bdb15a20629bdc02dd1dced7f9e60f793b7d420388cf3 |
| 017 | 3 | 5fbbc784dbc0cc604a5d127929b14231c59fbb3157b8b945b7127458a69038aa | 51f6fb3d79a92a9e43b2d573e62d77864dcf6a33ffa6d6fe7f381b7d9e0302a9 |
| 017 | 4 | 756fdfd1e44e5e666201629b02accf68169699d2033f60ed2151d88ac3656c0a | d133944c7c43deced49e1522bd3aa41d920a9652a68a9fc98ab16148ceb96eeb |
| 017 | 5 | e89572f723159323f22073a7f3bf63945bfb0458a867131b4cbda0757b54e381 | 33ec748d8e715257add78d92ce3b1e7e012b7d896ef8d4248c0bee0430b5a44a |
| 018 | 1 | 5c0871d1e9e8f9c53d14fbd4653192ed20b9ae84009e21efdfc5abc29d097836 | 890ceb0b49b4b6001da4358bccb39342fc92672fd85ec2418c40c0c47eea5675 |
| 018 | 2 | 512ed5395e514622705d2ddc4bba0c079a34c5da9d00f7265832a73547b45ec1 | 04c644b318469fe7ebdb800b79b89aefd5eedb33c41af77cdf965c0f760e2f6e |
| 018 | 3 | cfbb3aa75ba8175ddad6e85c12e5831cbde5b70b14abfdf5a7aa2a7dd9b64d4d | 9472578bff566e832e2812c0be855adfcc386c742dddc7548a9a785351cdda57 |
| 018 | 4 | d74f8277651dcb4120e0cba62fe36836efd4e67803a7485caaaa013e7767b4b3 | 8e37b8a73bc67e0e061e6758e9041fd5c0d2b23b9de4c0fa74f1e5a0d71da602 |
| 018 | 5 | c44b3bb1914855fd8bd1f3af8d7bb40334655ea68815fd540719772e55f6b2b7 | 7949a31c00cb1ec9efc313f6801c1b6ac7a836182f8419b478cc363d5974805f |
| 019 | 1 | 27219f6e8c56c16da1806e393c8318888974bce351538b8c7edf72443ab88216 | 6edfe829f9c086542ff575000b32c8fd979560192429da428b1387bc6d93cca7 |
| 019 | 2 | a79d705d5e6130e193e8ec486afdd25362ef715dc7cd8d30a8fddde5bf383484 | 9f5b23ef120b67ca437ca67b3234d46b629401a10697236a77f5abbe1a2363cc |
| 019 | 3 | 8b9a7b38c3c7a7f9d87a4a2de8de5e2d43a4234973038a4bb9f4915918d45a8e | 23ff56dd99cb4aef99923905934a66b7c3a650579d845a752b76e5476d4ea4a7 |
| 019 | 4 | fd495228487c9fcc40ffd6ce48ad910e04245f982c3d4f03c6d91a6fc878bb84 | 9e25a3f33d8cac0879162d83545710d27aa512db5a64278455476edd71cd1795 |
| 019 | 5 | 3a1976010042935c09b9b603dd0094d5a61ad725f21c023c10dc676bb122ed13 | 88811b24ee717a2606a9f2a2265b008668b07f77eb3ff9dd32f6ed5d0cba2fd5 |
| 020 | 1 | 22e3a62880357595ae521b6455c7bf208ba8f6bfc498d6f8dda024e763ee8647 | bbd6b9684fa70e119fd0e3f4f7d4a94282385196530028c52aa36ef7ca17c648 |
| 020 | 2 | b90a66cedffe0f0fcaa237f608ef2527fd3b1f20af994b76d3c640213d5c2e24 | f1f333fe81ffcba9e341a78dd0206e518a6c7885b90eb334c00be7282561fdc9 |
| 020 | 3 | e0da37add92e6f91b296b00223401ff95f1d6c4576d5a3c831992e66ea5c765c | 9280ba967ef4a6c64edba1cfa57a2412453691958bcf8bc5211e4c4b0ad1eb8d |
| 020 | 4 | bfd066bc7c58922dfb5b4036dbba251dcaf2276682481f7ec7b646c6d0d8ded3 | 31a8a992dc88d9601e442b0e160f4de78ebc46d711590af083c6c6d97e7f50cf |
| 020 | 5 | 5daa8031e52860463b00d57d36cadc3c8828abf6bdf6dcd78083a152f570018c | a18ac8bb381d3f6d10079bd613292e7a73301d1f15449845f100e42f77d1d151 |
| 021 | 1 | e82322afb06846002a1170dcfacdd9db70c8dfd4592294e86d7c8b734eea4640 | f348d8199a95196945fe11a61f21e5764ab4819e1e2976958b4ced376a8e9830 |
| 021 | 2 | 3c91622cde4acb8cfa202b0f33b71a1c6b25c90883bb1669a7fbb5171647a45a | 9a827099c91f08f1b259076aa51fd36d01d52cb49c7afd6efee7a325a18e597a |
| 021 | 3 | c58866a1e2aa431e2f4248055eb6df212440ac9f43b3da3d6eca6cf187966145 | 9ced0e576f63383dde2cfc875b30e782acaeb5595567842dc317a9951fbc3dbc |
| 021 | 4 | 71e6104af0c0c0b29419df704fe2d8dbb8d8ea298f4a0809293b48c5baee7adf | b7bcde996fff64f742d5db6ed03d334a5e1dafd3fe18b79c3d428f0f5180e5dd |
| 021 | 5 | 870c623cfd849973698180e85a183eb7c8ff0be191f76aca1d4ad68b6e5164c3 | e013285a6cbc0c9b2bebd5390e1150379a3d1ff89b91d070e396a9e5aa34386e |
| 022 | 1 | 58a70e65b6f822fe5b4e81fe190c26f6bb1c47be3ee7ddae57896c85d28b715c | bdc9c153727b9f7ea40409a9ffa15959f9bc5fe680e565eb6da09692918d3411 |
| 022 | 2 | 2d866317e85f40fc69836ea0f94c736c5ea2249f86edb6a4024c51146eb413fa | 1fd36a4dcd3a5df94049e49f7ffd3602627d5e0cae8781fe7278b22930dfd4fe |
| 022 | 3 | 1321824c4e869289f88bb13a566ab2ba68b1896e80d987618212ac79b8da9a93 | cb49be73c5d9d15fe0e67d5d0a80f3cbc9bb3ae4e1921a74624d1e538331b74f |
| 022 | 4 | 158897570b80ff2e29b76fa22618c6847a2d4e83cef06c1d1711e38e8b37c7a6 | 2d7b2303e29cc87adf819c7a334d4fe49edc5f0efd65693259ec160fcd592c5e |
| 022 | 5 | e6a77b72d2eb4a7bfe647ee5e2211546d3be43d5820745fd985ffa10dccf62b4 | 87faa03fa651130709b0d17afef3f3ddc990bd37541b0452ae98e8dc2719b542 |
| 023 | 1 | 2226ad888df9a0aca928c3aee7f9d8a426a927286d98379e232d5544a5dc7485 | aa6e813822e96d6a1e60ea550fc498a806911951f3abc724b7d89438f2f8be11 |
| 023 | 2 | c9f035290058c3dd3ede8828dcf3d89a13cf4316c089610fa93cc2f989dc74b3 | 439c13393aba2f457b76f25240ad982ac311acea8588c348640268ce7e811112 |
| 023 | 3 | 089dfb17bdaa6db996f9b9134c343ef3faef7828ac242d4366579e92a7d94ed2 | 7355727f54de51d1cbd711c4398821c9f80f868020e5465b1a16e4cc02f84461 |
| 023 | 4 | 9dc5a2901f6d55ac9c2a4b8060f28551a3281e36df0258d54e83d668478dbfa8 | 0b88b67348110d640384bd43203c227c7285dc9e2be96f08c0fda3d5353825f5 |
| 023 | 5 | 1c9d059a6dbd8ac5cde7493375a91a03d2759bba146dd9a3b8c851cb16516698 | 91a7a9ecf6f63f48db3a51c61f0c04c9217aa945e1686b0b984732ccc018305a |
| 024 | 1 | 78da1eefacba1b7ac611523f6f56e18df1e34c80dd5e30f4932a3d792a0fa271 | 3f6ba4b0f374750256c442f6bff12ee90e8c8c76c00655298e84b9a94fbfee98 |
| 024 | 2 | 98e36a1b94ff59b0969a82d573c630dac6601b42193f448acf6794f792228927 | 1deea522eb21ffee0639d22812780be6ea37d7ee06a34622416e22602c44c48f |
| 024 | 3 | 9044e2ed58696375b6500f5708066b1c7f291a3ecbe7b7c19c4a07ba2b4436cb | 439245a4e4a64abc6203ad09c35c9efbebf848e3d1a23b78d6ed513135c91032 |
| 024 | 4 | 6644ac20e80487de28cd7b73214f1e9564c8409718635c1ee106d0854f3ba9cb | a6de3afe5288fb623d30049e620d69e683b1b3f8db6670d34cb4790fdcdddd63 |
| 024 | 5 | 69ac5171eb38539c12ad612afdb572db1e4d9dcc9731927edb665af881088a35 | 41aadbce1686cfb268f31bdccc596a2fbddf931eb41a3556e7e869e138aff58d |
| 025 | 1 | 92bf4041d4544d2260d79262415932049904f9cd0b7bd7a3103be5a2df9bf7dc | 866297d2cabe14158ebe6e57cc86e522d8f888041f24e5804988ac43e71152bd |
| 025 | 2 | ec1f4aa0135926776cec37ca76b14308c6885a3e55a294ea3d0fa0e76dec1850 | 6abeb5a38b90e5515acb2912c070fed553df2a6672d3a8efc3be3c925fc9788b |
| 025 | 3 | edd4236e912f39ffea3c81ab40d310bdd48531d6fbccf725c22a57e768fb0008 | ed28edc08b49ac49abe9eed04b4b4d047b4d08408958ed2fa4306ac5e8e95b8c |
| 025 | 4 | d201cb5e3cf1464f033270dfb7b4b47c30ee1e6776dca9acc6f1a664212db9c4 | 56ca26bacc40689b7ea8dff60132e6b962da8daf4e60f97c928da5c6fa1f3d6f |
| 025 | 5 | f502733efaa006f7464cfa7dc7d4a5300571bdf2ff7ed8aba72f904a46384bb2 | 9755602462f0827fcc3b0158de6ee7117ee1d790b95ffa9c9c7b52e98587c2f3 |
| 026 | 1 | 3b741a51ebf7d3face64c57199a80c4ae8d4b41184f201d290771b5fd9cfd2ed | 72df6606789136b3baf9eec24a43a369cf39c1f1f97d61801ffdf8d829ab4062 |
| 026 | 2 | 05b0416c265288dd0f5dc96b652be3f9d1684b984f715ad847d8d7d85d2472f1 | 2101daba3dea7b55126ec9ac4992829a99603477e3092ea0fadd32bab0010596 |
| 026 | 3 | 6cfd1b18ddd13640158272f236cd977f990c1321752ef106515b13fe1faa76b7 | e012de663ff357f4992cc64a2cca89b323f83ac8c444ffab1438203d83aec768 |
| 026 | 4 | 8ed9ada3efc11a516ac85df2aa8726c00662a769d1ba78867e7be2ea18045de0 | 4fde6cb6b779cc2d0b12cb829bc62b3d9317a3c298c899f08144d52cf9aebcea |
| 026 | 5 | 8165462d9140284c59b739d440bc0fc018527b314c7db9ede5ac853a3213babc | e1ab1a7adda0964e1d9ad4095f6ce9097dd536390fdb2d6c54796c4846be2920 |
| 027 | 1 | e1dcdf56d59c9ca40c2788f70cf7bc352c1b43a03c584121cac3be8ccb158c73 | 795174b3004f23842aeac7961da65580892080295f6415d4f180741be99b0bec |
| 027 | 2 | 35f14eeae45e810d9520817de7a975a086584f9bdef720b3f1ec11135505a0cd | 937b2fe566b34ba68b52febe13ca344a7687b9dcb9190bbf7c07c378735b83c4 |
| 027 | 3 | 703ae0f2b7da5853c6ba62626858949c68528431e38c312d228f74019e6ba1a0 | a498259e4718a936ffedfbcf504c8c4e53a305c031f15579957d9274191f5ff8 |
| 027 | 4 | 2b3a70539050087c7d6001e161b00f1ca3531c1b2c55507d5c93a6b19ea3a2d3 | 8595a9c997bbc0b67726e581da21d41e29408fb9ec4e81fe93e3cbadebec574f |
| 027 | 5 | 8eb64e1daffbf25be6dd4f20c1ad8d2855659a08d245e425c8291747cdc379a9 | a1727056677a1841ef2132b206f0c363895fe84308a35979c52661afe0879014 |
| 028 | 1 | 9d49d724e2371b20732065e3fa66f8f730a48a75587b608c78be8db7eb6f76d9 | d987ac1dfa4f0a2dfb2368b3f01660689355e74c99c9b7c2c84696b3fdadeb73 |
| 028 | 2 | b5235b0c80faea397f60b01163c6f5291929857d0832b37acd6a1fcbcfb863df | 7f8463afcdb8ce2c07af456661b74e6c98268435fa009113b2bc444b41372158 |
| 028 | 3 | 4fe190edefa87ffef3be402f70a2eb996acb9cbfeadb9694a41b403a81941ae1 | a6add626a8528b4569b39afab4fe2213cab5a1851caa6857730c3555fef281bc |
| 028 | 4 | c06b5df20671e950dc3363ce5ee3b37df393255bf22ab16b085935d9532cd750 | 997589ae997c2f8dfe8d2f65731e1bb8b0c6c9740933462add9dd0d0afc7edec |
| 028 | 5 | fcba3d9cbbb0e96d4617a6a9767c8c62eb75b55c17399d0e48f8df2f3f3de228 | 5c14718e80195db6831948427f25dd9b45bba6926a6dca76da798ba8118a2042 |
| 029 | 1 | a7ec90e488378677f0c4d587264e7e27262e0316124da67e7ffa33fa7551ba06 | 1eea4b77c66f467cece1e811b06292dc0f6cb97aa26070c30fb25bafdc46c74e |
| 029 | 2 | 30a8af32cdf3b7e8c4c3d274a16a9b523d6747256e0c792dc836cca78e318d08 | d5bcc838d64e2fb28a9e5d4d9a0841a358f4c3e00634c2332022ac4a8bba1017 |
| 029 | 3 | fb0d5733cfdc901cab94a890e95281898f88bb3b33c0f1558031b043c28b9e16 | e16e63a40d322502aa54be36769ae5408a0482f5a36a63236ac8a2c9a4a9040f |
| 029 | 4 | 7fb17127d2a48dc984107bd901b09407b9560e70153e3a7da225d933e68d0fdd | bf2c29f388946027efe588190f308ac8f4737d5b6fb83661b890ee1a5528829b |
| 029 | 5 | 27afdde5b575705879efa4ddc76a9ccf12fc01d6f87a5ef2e66d2b94113fd284 | 3f50a3779c41b05a4d8244096177931af55d24f581c304f2dccf29aa90ec583a |
| 030 | 1 | 8ffb552e4728df32e5c0aef7c21938b1ca0f1f1a060364f251cddc26b16ec35f | bed511cb0f432bf02c1b67f94a49cfadb6964d628e4100e6b9c991961e17474e |
| 030 | 2 | f37eeaaa02607005d856aa8fb37f9ff830eb91ecc2b06bbee8769bf4182b7a49 | 72786da850ea04c3d6c0d6be503d23a4f0288a813e9c8a12a72c4a0fba385d4e |
| 030 | 3 | 940ea0ca251fe331b54b3405a5611b2b4b2b0cd7cd1eedd45df3a1a8ed1ed036 | e1e8e84c10a68f455e2ee2e4bdbf83f60c5d43c649dacb15bc913b8d544e527a |
| 030 | 4 | 1eea42bb1ff47c21694fc6ff37a1ce2ffa5ea4631f6392a1a04e3f35e77403ed | 59e1c98887e8b41078c7f81a2bf53321650c576c8fae04a339f35d0ff657d9aa |
| 030 | 5 | 54835cf173df241bbcfb40f4666db19e131a2afb4288ed8e199b70f47cd8d536 | 4a4210cfb10434390e8e12e23c21ce90b2aa2ac16384bcb4dac5af0564c7cd82 |
| 031 | 1 | 9d03531421c3ff0970ada610862eae0923621b198892cd56daaa56825eeada79 | 126e96eff01b3c1db5de662ecd8bd02dcd72d548ac3255120608e40d19b693e1 |
| 031 | 2 | 933fe3ab26c6011c4578d2ca1038d6a7527f9ed74302eeebe1bb2241ce7d724e | 097cc7c0b995acc7bbf50b0c7e8aee4d4ffeba63d062e989fdd1601def37d485 |
| 031 | 3 | 1401982ebf18bf32aface216c39044b6ebec97118a398ad941afb889d4a20437 | a084ca1583fea59647bcde83b024b5ef853d1502f6d61ea440882e69874307bb |
| 031 | 4 | 15455265358cd23d897febf430d58e7a8f3be31100868cb9225f981a79cd341e | 29b8149490f97e38776850fb120e71d17ddef27b85a94f7f251613e9cf81055b |
| 031 | 5 | b23e152ec01ab2abb95a207af2848a46d92c51e7b456cd5e3a65f2c2255210bd | 8b5bbad8e3b0f746a97f6582683496a2f4ad94abaf5d85bd3a498679ae52aed5 |
| 032 | 1 | 0f8dbd7a774d4f6da68678893417f3a32bdb9ae1424200dbbdd6fa870c20806e | 83348b05eee2296608cd724ec5b2cadb54c269a971f8e8b65a9a7a8855313104 |
| 032 | 2 | fb30da97a276e5b22106f912a6d788511a0fe17e392dbef24918affec04d2e09 | 57091da94a13421ca63f07546de476d984db9b440a2680293a1b2897dba5ed2e |
| 032 | 3 | f2492656147ccc8641d7cd366c870e92765fc70a86fa2b8de40ae40b7444ed27 | 1c9fc3e7d7179a2ae020f053bc321bd0e03750ed4cc640a70426405814ea5856 |
| 032 | 4 | f5e5b0a397ce6b01e4f8b1602fa5056a82eeb8078de5fa9c1518ba8e29ed5b09 | f017805310ab4a28f0676725315e448b98097ff5a321f7ed2b679610d7c94658 |
| 032 | 5 | a0573a58a727a6710779615d1eeb49af1a16524f34181e98b43367e1b3fa7218 | bc0bbf1272d771103173bb3d183e63b7d2f4fd82e556c84f11c085a39f3e9503 |
| 033 | 1 | d54376a7f7de91aa8d231ababf5e5678f1bebc35ffb29c142d9ac767f1909d8e | 0461256ec7a6fe061d3a7e2175171d1040703f624033a8efa72bc3be0f2267e1 |
| 033 | 2 | 3aa07bad964a2d6020765c73e4e084d186e7a06be6d919b018de62f6dd243d41 | 4be54effc70418078732d3d8fea319ecec5fc8ff34b81434cc8ebcc45a7c3275 |
| 033 | 3 | 0fa48c977dc0f6359e491706d81c8e36dbd8e755e37180018d1c6d4ec00f8437 | 8ce5600ba7c0c4fde9f9772c3e3fa49a9167582ba118beca7a36ed40518f2cba |
| 033 | 4 | 9b3090a872467077d28eabdfc9b4a904a2e6db0d1e2e4050a76889d9ab68e9e4 | fc0405ff04957df76a53719d1f7e2b6718db9b26be75ebdda0e1b0460a039ad0 |
| 033 | 5 | 60b16a5eaf8b66e90e57ecf2724cb712be9768b2f8f65d8d4f4ef0d3b0edd70a | f8498174d8141016325d456fb75bdfde594e0ed508fb66112832418223756640 |
| 034 | 1 | 37fcb2ded4451b2ce91b73a56829ab065b7c8183440b4c841a9b045d699d549c | 19cc9b471b4253917b1c1297fdd194752c0b66e79fb6ba807872ddea5abcb489 |
| 034 | 2 | 66cb52be3bea788032ac5def264861ab51dd2cfff712da0104e4633f105d62e8 | 191ab6a3202b1e6eea2e59784b6341141166cf2f34829d235a46815cd2265570 |
| 034 | 3 | 37642a0991da13a9fad7072d32f6893966446fcaa7cb9e668726545098e7ca2f | 95e96094b0345903563ca8864df90ad8000a1be9e25bcb1d569559066b6ed80c |
| 034 | 4 | 8d2ca32ea144c8937d3ba29600f277167723d695ce73aa61b5c9929233d50042 | dd23542b4f6284a8207eba36e7a54dd4b4f13e17d5b936c329dd606c5166badd |
| 034 | 5 | 2be7e33fdf1e41c3934a33407ffe1a9a1d0e9e5a55120463f33e06555057a841 | 98b556f695da9cf0fdd1705cac166c8d16ff2efd26a0fb867f1787e51ea5a640 |
| 035 | 1 | a18a6d25b6873652748a5e57a125c6f7994a55201e2383a9a494c1ded508c3c0 | 43201822fd833e40039e2a07a60c49325d3a15aa5f121c0c1082f55e586f5f29 |
| 035 | 2 | aae2dc395a07c6d8aaa3d610377473ee5c7b800db15ff1d514ad8c9a36a332c8 | 09c06c1aab3683f3b7255c1dd6ed63efddba7c92bbae9a814fbea41cba5fd4bf |
| 035 | 3 | 456da07f88edb6512017fe88722e7f0b506c95e9e6fe91175fca97a007c69464 | 9bd916ad533f5378f8ad20008ea9230454351f2652febc851ce5be65bb0d94f2 |
| 035 | 4 | 1ccdc28f49142a1d52c5ec0ec101161046f5938f78d8cd9012217eb61c619a6e | 7de2630ca1cfc26d2d8dd77f7865e311e2b41b6d385deeaa0a21ea7f2e522cfc |
| 035 | 5 | 2619e87c9d6148fa72a632bef5deb95ee7873f5dc1f1dd18c3bdd18e864d6caa | e37971a6adb699c21481e6e488705fe2c3cc5e9a8bbbb421267061e4579a3f76 |
| 036 | 1 | b02a1c509039a27b66b66b8808580ad5048791d6f8027153af4d29ac98d612a0 | 8c131ad0dfb252dc26f956f6fa867096f91862e58a5cb371718e576432bc8999 |
| 036 | 2 | 45fbc51d4127f1489d42c5b6928ab8a768e3d0fa1201a30c888d78628ed3a766 | c461d5ed2d14e298a1fb47b285896d31d670d8a81b917a2c9c7323d1cbf79310 |
| 036 | 3 | 99576fc3ba3583578dfed579be140ddd4d23b7e4505e17513fca53d06720ac42 | f991c7247f83a56dbc4b392d057cec35706d42d345ae543da0a276b957f31d48 |
| 036 | 4 | ea62a0840b83b083f01bc2dc293d5f54d9a1887f4521e2644c52ce39f769ad11 | 32824b8f92d216ed1521d381d28948c20953bf9165556da8eeac6d02831b4565 |
| 036 | 5 | b3224f871c13028e0d0239f7f3925b6011c60c67cbc8db25fa959fe6793b4388 | 2437b13d259b9e9bdf6dddec59cc19ad3f954dfa3b00779c5b8181512368182c |
| 037 | 1 | 971279cfdf246a020ed0c445ba9df68fc6e0316b1bde01b761eff5e5514530e4 | 63d46275baf2c0ca59542635cd8214bd79425c5056d8f109b3090fcd1ad93847 |
| 037 | 2 | 78d73c1c534c2424ac7a7bb51fb25fe89bc3e4fca57dad70b78e7985e74237a1 | 60cf6efdc907d5e853fcca14bc3e83ad0eaa75573107cbb7671f73adf5901e2c |
| 037 | 3 | 3c399f3f897c9d684f17ffc506502d3781c3c2dac1181e2117257d6a374b15e0 | e7fb382547644b724f3350d0161ba8279205d4b40d4e91081c02c86aa360dd2e |
| 037 | 4 | 651912fc0ee3ec1221cbb467a22f49fca59f750dc2053a2458165de7b8ff3099 | 6def83ea82c8b90c0ce4fbf6faf14a1cfccf729f11cc07c3cb242d4301a31d00 |
| 037 | 5 | b40e99b7f915444dcdea47a7e3b897e5f6749366b1a9facc762d35011e9d2ea6 | df1ede230ff55c82206ae6a9a6518a1e634b6163a609f0a096c2fd0877513bfb |
| 038 | 1 | 81ef0a0b67b377765fe58dca6ce41d0034504d0701ffce2624de33c34b590b21 | 8f5c3e3c84763a2a5e2ebb7436efdc0d8ec7a8cc8d35564e8f26bb776d9f4e48 |
| 038 | 2 | 54e689982d34d736a75e9c6f6bd378e66a14b989c8f1d9a0013b41f6c66acd8d | 2e74c55404dcf61f54f5f5a3df2642ff1de4fc0d7a07340ea8022900a2b7071a |
| 038 | 3 | 7319a499f8ba4d6c1bc2f852a237f877b0215ed16c9fa37e1fc475c7ff9b5ff0 | eecf885dddcebf1570a9591149dc28da8005bce6d516bb0190156b7b8bf33551 |
| 038 | 4 | ee55358f2c4f4f0e2dda18ad8aee1c14a7eb76e3024133a7709d485e86330d18 | 1dc570d090281c52132733d4da16c7091403b53fe024fa38a5fba1b0d94950aa |
| 038 | 5 | a3b51de10ac4eafc26ce33172cc1ddba1806c29d06965a18ecc577f95b6f66a2 | c55e7ed30350f13c84ab9a02ee401f6f637ce20605498a2d551ca6df90e9d8bb |
| 039 | 1 | e80db55f9ca1076e7c9b57dcb054e07cf67655834551d33afa2a88784c4b32d8 | dac9aa0dddfc1796efda0c933d0a650fee6dbc3977c653a543b26b2ae2e70179 |
| 039 | 2 | 8c171978bf0663642b44950020960422ebe3b4e222c2299b1c2f146c9351e868 | 6f7802cdb6bc26bf420255191d1cfd49d30049d74a90615fd956612c6afce54d |
| 039 | 3 | 2f2fe00fa7b225f96ba8b5112d40ae8dbb853ba201836fa918b06d7068bfea69 | aeaa231bba516e4388f9063aebc940ff2f6b63d613bd76ee313c497312c9053a |
| 039 | 4 | fa0430585ee6b22789002c9f23ef8b7464963405638baaeebddeb0cabb4bc0a5 | 78826d4e4a28198c03dd883c740ebfa167c1751b5883c715747d0da34db9aea6 |
| 039 | 5 | c42c0390e5d8b471c3a1d641432f631bf03007c4af7e3af596f2f48a4ee38ee6 | 8ee3be64da023a1d91bd1c7d2c56ef905e2c7801c8525e6a110d3744062848ae |
| 040 | 1 | 49a9c9bf98cf73a8ead39b3332d994cb9f8ffcbf222e2ba7a85c9a870b531687 | 2f3989071fd3e245c82304c86e2c391712466180edb5a6cf8553661950ff9992 |
| 040 | 2 | ec357276d451bda38f250834de48d62ca6b7dc79457b3c61220ab5fa82fb8fa6 | e365a72bb492a02b0531b012d00e633a59dda58b404d2bc3937cbcb1bdf6bc13 |
| 040 | 3 | a3498f6ed69f56a028dc9d98cb887efe18e721b1bbbf16b285534cdea65774d4 | 998aab9b750f55d9883189cdb4ba65ea1692edf052b524a07677b95c20d07193 |
| 040 | 4 | 2c9f855700eb021a38e9cf30105ec9e090aa4dca0699ddac28b9c35fdd085ed6 | 1ae312a0b83142cfa9f722df865e88ee247951b4af6168bb7b387f1d0e7f2e69 |
| 040 | 5 | 03fb99cc1bae3fff94364ef638884f54ca8d27ea0b579d6eca4ad2232ee5dfe9 | 3cebe8cb3a820a2ca1377f0fd2a9b13ad330c24cf38f38a6f6d63cac500b2a0e |
| 041 | 1 | 2db69cfffc7c6adc370c4a11eadf2f2d20ee8f98823a60b18714e88c6b476775 | ab5c67b7b2f8e6bf5fc8e0b879f66cfc4fd5c823fa6c1a4930e6b7dec827e636 |
| 041 | 2 | 2e51ce741a030bc271931f704c56a6e595986f55793b983f1096834d5ac59cc0 | e79bd7631969422b4359e17d8a40bc522aacac231ee63bf3b74104b2f40660d0 |
| 041 | 3 | e515525ace90fdcd226af5b53579798734505bc8b336e8c13b0b0007874b7af5 | c83f8483f97a513020477dff49aba52bed936999612bf0dab220d605f31fad9a |
| 041 | 4 | aa415614583e2fb07d0e067037f684cc9c248e16599fe5d51440637b4f5c38be | 34aae2a1ac073e041d2031a8a303c32ba532378e4fc0b474f21c12f76c0f7d31 |
| 041 | 5 | 6e217cb0f77dd35544da4f7fe36d5b30b295461634d40a867cec80a94b82705d | 2cd16f49725f78a9f4c72ec78469f498b9c1f162c3afbf35cba886b68f130ad0 |
| 042 | 1 | dd31de3cf6204be7d0dba3b402f3c259e21a57af17e0c97c421d01d0851511c8 | d2081ece83d9033de97343585d9baf2b53075a3d221e902604363fffe703b529 |
| 042 | 2 | c334c7c4054b6447b0c645b3c0c3fd86e4fd42bf43b3d2c5b45fd1fed8b37a2a | 86be22edb0703234e358b765cc9ddb31bc9015f5f4d94192ef245c1f7b62e8c7 |
| 042 | 3 | f7c0daa9fff3833f3fe802c4ee1986c39bac15fec78629d95d31e9215ef700f5 | bfbd351918776072b487ae9a90c2809fe799261e6b59eb41724f4ea6f519333f |
| 042 | 4 | a66feb8f708c0736ae5afbaf7a78b583780d8dcf802f2bea27863aee0c651220 | 49130f53febd1b68aca7007f2ef6467c3cf157cbf89962c0ff4e33576954cb49 |
| 042 | 5 | 7142e31e6309a39e3568f0007e2fd8264ba2231399cb81d7a4e692e494ca8c71 | e305491ff42c3d4ba2ff55233d9e7709262847874678dae20186facb9ec6c269 |
| 043 | 1 | 33db47e737d68cfe01bbfb4c009e4d4c22108a575319a4ddfd0be3d9e05563b8 | 206834cfb1ea06a7ceafe7103b66b688311a31506fa5a9031848087f753ccc84 |
| 043 | 2 | e6a9f333781c726d7d28e3d6f97124512777896413eee4dcce2e4d1f0d89b867 | 89620d30dd789bef12ad2cca35239148c98df0073a9f4dd277133816977b9334 |
| 043 | 3 | 876c93d24339377e01f07a477f0aeb8c3a1a903c2e2b905ec0e23a74febd5a38 | fe977bcc61b2b6d82fe866ea08c5b0617b06a19cfde792d40762c5caec3091a3 |
| 043 | 4 | 97d7d90dfc0d4e82054819847a83240691de705b335174a88f7b9fddc4c9071b | bccd27f6dd723014d60d6e836e2b318ca5eaf114929a8ef25520f65def9b0028 |
| 043 | 5 | dfa2e291c7ae50e84aace3662276d58e359ceb1470da77fd3afd6c4c77e708f8 | 9e9ce05416bc6b734fc9077ce7e7a5a959906c0ece43beacb92d4ccda7f68c4e |
| 044 | 1 | b62277221169e1924b7eea6de18eadcaa24231c7965f5b0b757d725c700c1224 | b3a3d432d31479494edec684578b81a56b8d294b44a2049ede0aaefb991fe351 |
| 044 | 2 | d07960b1a401f5feb102b8aea7f22cfbaa23bee3a3909758417db0acbe653f27 | 522e0d46d5f6722d48cf49327246bed84c669f1cd7e2947677c597a7c6f24c06 |
| 044 | 3 | 72226bd4574383f707049f28c43a497bc64c6468090cd8b5f39e0b1a031814ab | ecbbe6bd0486e76d55a7375fce40c1f70987cbc611440b06d582bddbdce98e62 |
| 044 | 4 | bec743ce48b83340083da220d969a6206fee96986293e363b71d0443740614f3 | 7430ca9fd497eb51f79e8c73512944306d4e7cb283c6100f4f0e996c136406ed |
| 044 | 5 | a9c5820dbc7fc15806792f2cdd3198189e0f6b716868b0e7576b0d12867241cf | 32bef6319ff710a42399517dd96c08140a37c3cd8162fe248e26513bcbfdb187 |
| 045 | 1 | fa6f52075225e82502af1f4e28f19b9076de319dfd14aebbe411e87197d9df28 | 76de6b75aa4cb0989adacd898da2af6cc98a843c5ec4f1d68a15b1d0bba7448c |
| 045 | 2 | eddbdf4026c7935aa0e58737f26105d7d57c540e730b8290aacbcebb6b19cb28 | 47b6d877fcb3cb33379f00960435c076f930b9baedc7380ccba79605b061cf70 |
| 045 | 3 | f12cc246064ede6742c08ddf4879ad922579bc72b2354f1f7a488ad5a2869a08 | 1cc4ca476b193c1448f2966c25a688464bc0a7691db7d05a094ecca92f882fd6 |
| 045 | 4 | 6ff5d31c133f2c34fc7ff913139a30dbc5b67622383eecc7c32bad7b58127cd8 | 90ec1482c616f5a8b0139eda7ad5c303c028a7fb4be9e5fd4d2efb7f57549c0f |
| 045 | 5 | bd750e6afc54f09b071984d3838bbb5ede2621352c8a030a0cdd16b2aeb637fa | 013509cfd6e21465c5639cf1540576a609356a341d7353faa87d3ce661d53a62 |
| 046 | 1 | 7b0c14d73ac0e4cb0783537a19c3b3336a67c4b865c417ad94593480ae809690 | d1b4a409de9ead0c25c6c667f834ab2bb78ce217c637479ee300c71065e42062 |
| 046 | 2 | fd73364022bbff96fa828978c66c5c64dff39972fefc73980c184daf7b204cc1 | ab05f2381fde92bd77a3f066570082817995c8f1a56ffd225fcf2302058bf0c9 |
| 046 | 3 | 1ef30be4fd2f1a5550400d24d2842d21b1031114e8da8906c2ffa6ab60ba2682 | 0627fb24537b2a8e73ae8559331d84326846d1dcfb79e2e0700ff8c3ed50458e |
| 046 | 4 | e84d76bbfae053c80e4daea6f370e55fbe445d1f1c8bd58f772d211d370b0dbf | b13ddc86375927f682752fbfe96bc1296fd51a9d8bc18dedd68aae78f8f9d167 |
| 046 | 5 | b732854b00875b57f9ca1b339ed39e17e99e40b51275523e05e92e714f2445c9 | ad6b30a38a47b89dae20550f910ef6212e434c2923ef5acc07b6c125194047bc |
| 047 | 1 | 8cc1ea501b3053f2fcafcebbeb364032abc14e089cac2baafab8f53efed63dc7 | f7e1451d3131a66cc5afa7e72d3c97a91aed2d8c45f1d862e42f266e9478e13c |
| 047 | 2 | a531777137985f84425440541c2c3b139ba0786b57dcc4f6fb97ee3510ae8e9b | 2322265a702b74c4ae1039460f195c9976db8201b247b27ea78f02d567ffc0a1 |
| 047 | 3 | 711422c1b88659c9efa7b929db732334a89ef6838e7d213c61e91ac5d3ae11fd | 358a4153e2a0882608b14747c00e486b31be0355caece1576e90cea67e460a23 |
| 047 | 4 | b86ff93098037db1cf6193a8acb2abb2856d8ad27be83fcffd432e3aaacbda5d | 4d80424f7ed033c6737d7d1f3aded274ed2e5744184d5b451eaecc0766c307b4 |
| 047 | 5 | 7d6dff67ce3d978e5baa55d662a07fcde902af05c259b67dcca268d867184d8e | 45dcadb115450437a22ce7fc1bd6694736071982c1c2ec59cdc636542671ac27 |
| 048 | 1 | d3467dfc4c3ae9d9079a1ac01b9c4fd740a25c471c87f5b4def60f352f84bfd5 | d32b77f9856f8edd942e118b95e1add14c4d2f74b57071e96654e1e5164d715a |
| 048 | 2 | 8e30cb34ca3fd3896d252338142ac28a134ab414f6223600720d9304c32584fb | 770d87eede31b1fada89eb0e8a84e9a622da49c7910302e3a29218440629659a |
| 048 | 3 | c045e80fd4af81916045f585bbb4082d61cae96bffbf53e0b8d81fb3d01b042e | 5e869a08af7bf07b74bbb4c2678e9260eaac7399a12cdc59652fe0bf9988a635 |
| 048 | 4 | e38de1803e561eb1b798c6844fddc9c65eadd5c0db301f4af02c42187f05943e | ae267723f5b4c8451c8e8befc90a6bc65fe9aca477bd332bac0de08d14b83da9 |
| 048 | 5 | 5fb3e82cc114cd7fae182c4ca28c1e597546e30956277654362d2108f2142de8 | eb975d1881ecc2d55395027e980cf59b95bc0cd4696251f258796991e4e5a3a6 |
| 049 | 1 | c0af3a25605da5603a4db5241e06368dd71859a4769a4435c693168aecf22d85 | 2186478cd6f24e1941a013639c9a52be08c5349cdf117842cedcedee1ff4f6dc |
| 049 | 2 | 28da3823f5cbbd5da0a202bb3bd0477eab440fd0067f894b5e886062167afe86 | 2b756e69dd82433cfa1037dd8519d9ef441550230c3b4ee998219833391e1828 |
| 049 | 3 | 02c9416b7c402a15fc85f8e58ce0b108b8461174bd9386e1bdc4348f548fa32f | 391ccff7b8b9151cb51402e73ed67bb7df2ec795025ec7c6e1fcae96be761837 |
| 049 | 4 | 885e3331b24865398b3f3df9e2416e85b608301d3ebbcbe946f73fed5e8cf092 | 438d8700b83e4d453b0f4667ea29174146adbf11b4f9ed8f23b9c804b3213a22 |
| 049 | 5 | e3b12dddf2f8452f14914009c8bd856b42e61da92b89ca2de57784aafa50ea30 | d883dca3019cc3e6d67e2ffcbc028fc27885ce95ef9b0a08ea844177263c4c3c |
| 050 | 1 | c1fd19f63f69d58a1b7a816dd44d7a274f618ce405d6fad07b66f7ec2ac060e3 | f13b23adc8986223c3ed16bd5199b6a24e63786f325ffabaacedaa6a1d3a2149 |
| 050 | 2 | c4e33e2a07a90beac0e71f38660e463b4ce86e35e7f99aa6bec137dc63fb19e5 | 73e6a3bbc52c4a5731242576c0cb94461fa7826f35dc0c19ae4e1236320265ed |
| 050 | 3 | 855df20273b0f743100561dcd585830c2aff76e9678d1a61f47a27fc378e8399 | 25e367fcb53dc63bddc420cbe0c61b93432204aac6f22d9269acd31bd735e09f |
| 050 | 4 | 3fd7296f4b8f3733eae4cf42731b943bd0f669cc46b6c60c076e3130a762cfb1 | f80d5057adf1114c1cca78425a9c20cf6ec61bd669a68fca5dcc1fbcae4737cb |
| 050 | 5 | 4f6953c27ba4a0a26b04f852503de68a09b4b9efc2fd17ed65c6cd0e0e99176f | 99f3f8d624ddb53e5023287486edf83df460f21353f6d5bd9e8588ae14907ad6 |
| 051 | 1 | 724bd560fa816cdf1d77eb869fbd643d4f04e0e2f8a185c0e9d95f2e5fe16163 | d2a74eed1ca12d1890a92f6146eeff44c75d533e1a44afdef3274970662eddd5 |
| 051 | 2 | ecd7c8811c53088ba5caaed0e3a9a28973adc2f8f4b129d059ca43e62dec6ed9 | 9643ac80afea18086018f9b28eed1e89189312a87b7cc915a9554eb36b6164cb |
| 051 | 3 | aa2c6f74d6dff494e504a9f3b841c9a182aa9b5b5ffb70706e499c4c3995f2e3 | 13db3675a2ce260d888fac5036de1b17ab74bbacbed22692ca14298471ee24f1 |
| 051 | 4 | 7164cdcb8063587e8feab43c68127c6997d4ce909317fd332bad0f1799df6932 | 82f42e596a427bd9800e5c392ff603addb214c165363ea6629c2f607438648d2 |
| 051 | 5 | 80ab308fcfa83de48286bd1c60042553a99a2151ef6e399c1100b716495bab7d | 964303a28bad554c7502e8bceca067d9395eeebcbe2d04a89965eb6cdafe1040 |
| 052 | 1 | c77b7ebf45d6910f92e2e64562b6d56dc9f0565f54afdcbfeb029aa668e0af5e | 6b8c8232d352f6d96992aafb05307949def8c3395f86a8e75b0dae291f2ecf40 |
| 052 | 2 | 2c2eca9d359a74c74053ca98b17e17f1912a82983edd82d2ed280088f0819d76 | d5b9dd9a47abe83c28b78aceb64095f5f3d3f47040af4773b5ef8a70cfa2e27d |
| 052 | 3 | 1dfe9f9df1541b3e190a3097fc7abd2e0d3236e834c1dbfe3055df8db54d28b0 | 84e24a7b7f7e461228ff7f375eea878bb183de1cb90840668bff40fec91ea18c |
| 052 | 4 | e9c8f3335ae1b93e2b75d3ec8577b6bd481f4c06374c117ce0a345e5be1db8c7 | 566c6af07a8f1f6f338c295443e53f83747fb4e020369f42c2a85606bbdc77d6 |
| 052 | 5 | 1e3002984b15b105aeff4b9a684cbf702363af07e58b2d2ac4bb3d661b8e7afd | 3a012fb8bac1f79bba1d1b0a45d102fd2cbbc4866250018721e53edc42f841c2 |
| 053 | 1 | 11341d598e16dcc562023f32c382df924de607eb183692bc0065cbe24eaf6951 | e2bb9a691fab82cc8d387e8f4d9ef4bf8f24904673bd061b5b5dc897b003f67f |
| 053 | 2 | 814759f6e2e71d98c44e95eb3f91923680cef6efcf7ce52aa173b319e935a041 | 749c83aad8f789d0b1e1adacb1a9d4f24d37032a4c81cff56ef57e5f323a5d39 |
| 053 | 3 | 22b238e93bf7731861598cdb9617e5fbfa8bd68ac9c215e8f561ed2b82526ffa | 8a2ed5bc92b9e553c3d91a78e251b354265169ef58021b3bb93d1283add69c8d |
| 053 | 4 | b6bdd4512e89933016626bf66e6e9c05ae66c0c92cd4eccac81d0326a77b1dc7 | 7d23cce4cc5b320a980db37f35c8d53d7a40091c849aef303158b570dbdfe38c |
| 053 | 5 | ecd20b4fed72c8430f18dd1f4bbaa2b56bef044e1c5b96119d4322443808a2ee | 90d850ca268238b7834a48addd244a7600057f5168fd41968e5434cb37c731dd |
| 054 | 1 | bdd8ecf8a513ff0d97b0777e227a8180945e8ff4969a6a1c831a0f21aa0759fd | 303a13c8a7504a734bd51ced21a3f240b1e1d0d0dd0176ce18e01c0cf16bce7c |
| 054 | 2 | 37efbd929be9d4f699ee1da2c5d2e87fc52a5f63a47bdcd1c8d0cc261e889ae5 | 264aaf8af0814424a7936b474c996e678393fdecc6fa2b5ab27d52812e663d84 |
| 054 | 3 | 1ba36742b88e05ee568114cd89bca3db329d2184656aa3aee764753ffb8973ca | e57cce90f38cdd909144044638955f77c69332b1330608a302ef8aeb447c279e |
| 054 | 4 | 005a6bef422ccb5cb0d4ff7930b978493e5b3f9d6b120e058d1deedeb04d50c8 | 692b7e1a3ade5eed11fdb9d5f0dc221b6bbac52340d3438e5554f106705e3145 |
| 054 | 5 | 47b40ef3125c4e9938be3bca9989667ac293c00def44fa586e23d7a3a048fba5 | 9ef8a7931b8b9e70ec65767e02f355f436a83bd7a1cd365743188fdce374c480 |
| 055 | 1 | c046ca827436cb0a2b84d61cb75bde1880a6e2dd9cf877e15fa8ebfa09a63979 | f087e910c4e28eb6ef3e4b108ff1ef3d4c9cca3208706fec7e6958edc9c8564c |
| 055 | 2 | 819b541050f7fc8bff8d2ccef94debd9da500fe6ca07032ca282af5c6f55a629 | eac08450ba85d065daa39613f7abf13a3931f42e6e39dccdb95aa3e46ab47f13 |
| 055 | 3 | 2eb3ccdad6863c89ff39be9db9d80485e810bad2ca7f191760b85567019c3d46 | 0a275b4bff020d9b47d65dbb472eb77095a3f48b580fdea95c9e83f804466408 |
| 055 | 4 | f8234cd84bf6908c7dc149a504e78740a4a0c8a334fc936e0011bdb0cbf6bd81 | 2bf7c68f3e51a9c89e1e535cd0683ceb508cbe0aefaf586e6c21f1b148f34968 |
| 055 | 5 | 218ff29eeb96c410317ae3a6dec44568fed4c62b86097d2cffffe0cbb846d089 | 4ed7103254d9bab7fe0d616651256bbe0b9dcfc9207deda2c53f57500f2c7874 |
| 056 | 1 | 7c52beea899ab53d1c5dfa33a5f97d5c043ec3c5d7c18ea470c9c90eeeac14f5 | 7355144407cb6625ff18a853daf1c1966f13bef12d0b903a1f604f5ab1eb5919 |
| 056 | 2 | 483bb1aba01f85e6f3853611a352df423c08d853753c67d393539896011e0607 | ddea1492691491083ce7497934435bddff75440e8892bb6672769fcb86a49c27 |
| 056 | 3 | edd0607893e2dcf2384c94c72ad13ea2711df44d01020fbc565965113e4e8e00 | 1e65a7f847025d44a56186dc92ed892691d278eb0d1afdb2ec181f3c0aa2e01c |
| 056 | 4 | 7b153ca67c71be1e13938876817b865c943bb77b89bea63d1bba0e6914703f19 | 769358e3a5b926159aae01681248001a306322ae9222db163029667c87355d1d |
| 056 | 5 | 545db686e223e733f84e40f263cbabe5b973cffa4a49b286dcffd95704acad9d | a352eee8ed7c95d4e87f67b0ed9a3101fe8815336cb55650b501498330ad8d7c |
| 057 | 1 | e98f6d87530e988c7003f7fa5af612a32363e335b791624c8dcc0bb1c0adef07 | 2c4423f6c876f78c022c3d94f14a2ec636aed690a97260d808c7dd1ebd3c651e |
| 057 | 2 | 339c242f356f18bc3f1e9481a5dbbd0aed855718fe4785b0de01420595fafafa | bd300c6f7bc05a49db32d0ee4538e356e2a6ee1542460520924f8d5d4d95446e |
| 057 | 3 | 4eb6d7f2f2e1566b90c4778601816f32e4b170f94fc0ccef61400ab0e8dd4fd6 | 3bbcb13c42d727d99aecd1d0433e78873335fe38342e0e61a833b4659b5cfdbd |
| 057 | 4 | 0cb1b4fcb460b937e813686ecc80c28e0af1b1fb674c318a23e9821e1d250410 | 6a3f911e6c81ecb92c446839557045b66ed6d62b4c0aac417c662703d0e29388 |
| 057 | 5 | 45efe436ee0255054bd0b7ffaefaef70dc8c924b3ddad0c1143c3b08eb03ec14 | 26a7f3a56986e40e736feb435ee5adab3eb47491f6bfc0b04ca63952e01d1135 |
| 058 | 1 | 3e2e43d43f6965efc7059769797168ce10f065807de0f86caf5a4f76b5471c34 | a38a496ab67cfc079e5e35f0a019de892e18ee2a1e3c5c60acea35545ae93189 |
| 058 | 2 | a398cfa729db3fffa256afd9e1c052e9dde29b4cf69727bfca6e54889a3fe32e | b356313bfd5ab96aa39d8d1f42b366f58ea3c82c32191b54fff544bbbd17e0ea |
| 058 | 3 | 40bc46d84497b21fa0ecf3a9bd04aaa6711e25ca16365b99107e735c7d6a7771 | cf7da146e7af3a50cbd46f4c7c27ce6778c2719435496643ba4cf89a0e552010 |
| 058 | 4 | 7813d3529c6837b5d3d0fff24741f85fba642efe7f7e1e746af5a6ff0b40ec51 | 2d6615d25e636717bd1273c14f117505fe3f0ca4e24b3575b0a138f59a0f6888 |
| 058 | 5 | d367ce40a1c7e71e4279d3e9459311b9a79f3befc00c2eb1b7b73fa68d85245f | 07113380b6519242c700db437272cca0ad13190476f13856114b2738d85e1250 |
| 059 | 1 | 5e8d3ab890bad5fd59e47108b4fe418b03113d74234a5ae3e2156522e324f804 | 195a633562363c88b80ad7c2e4fe2a1785941603a05262e519452f9a1bc3f6cf |
| 059 | 2 | e629f60d62560df8e0293b86424138c3b1e3d861697b796043e6a3758266d6ff | 37ae2b133a3df89bbe21fedef8f45e1fdfadc14684922650678856dc6ee97216 |
| 059 | 3 | 0ad8cb5abce7e3c5ddc1001a70c23d7419a2e236a0a5f64e763630c5dd0314d3 | 4148dbe0ee91552f581969f92fc3f57ce042f9fbf03835fbf07104ef77afc120 |
| 059 | 4 | 337a4e348b5c59e6a297e1d4ec7f565987745d873bff3bb929938c704ff7c9af | c735428372f9b652ebd8c4d3f2297e221f3cf0b42944f39f426dc9643246cab7 |
| 059 | 5 | 77720918859188a5acc684abb3d7163565e2cb2046beebbed66efe1d573f97df | 99a49d3edd08e23ef8db69cfad0b7d7f13f815cf3334a17b0b102aa300aab545 |
| 060 | 1 | 39b30ddc64006708322e1c048fc00eb11ed6ebfa7eb01b73bf48c92aea5db6b5 | d25f48fa82c8cb2bb3b332205dd2448506d5dcd85391ed5aeff6c8ae79636c18 |
| 060 | 2 | 15b85e4ca063238f05f6a0967aef732b3b19a00e18f51470b6271f6427704c52 | 0d47214b19e687a127705abed276060db7987859f918f9b8c3a0be063216a7e4 |
| 060 | 3 | 1f730d65beec0396403bfe85ba34cb51d526161874bb5ad3cb8a69bca1b7a88b | 23a9b26e66929a1d04165f3b546b71b0e9a131f67cde5fdcc2b157cd4a657d52 |
| 060 | 4 | 0f3c4b237a7c1a583af5e80df280ad76830109af37cdd15bce503d8d46539b0e | 5f0c727cc77a5d1390538ed32754a7869357fb30d89655016f40f1dd9dc8be78 |
| 060 | 5 | c147dc0f8e26e582f2b1717e0232490ddade82160a5e8323591c229f02b97a0f | 33c444826a09230c7ccf0f1957531f2e720849e1e996d7b3aeaf8e65bcbf803d |
| 061 | 1 | 7ec6e5b9d7a67d75909c2462d23b90272f40046d3a1c04d9846ac15a7bdb0896 | cba797eaafca9c3f1de1d713316b8d86836a0782c649a5d5709688be1562f445 |
| 061 | 2 | da69b499518ee622c7c85b948ebf7b7bc744e88cbbf33cbf6b5bca504125f99c | 63549cddca47e023a3807377120331298e3651a2927bc3c86440c42aa9b87b4c |
| 061 | 3 | 1c316e7e99166711258ce3e74d0dc17eceb64fcf50cbfa613a7bb6ca53346156 | 77d85fc40ff3d44063faa645a9c6bb2f9679c5bb1b233dab9bd48fddd35becfd |
| 061 | 4 | 138349abd51203c3f569ff3223e8f0f7b13b82480283cb8a434ca41ca86dc7a4 | d8bc61768d5df1a28fc29e646a226ba3363d158ec0e2a3f2fa2427c5c8643bcd |
| 061 | 5 | 8a7f4ad910c62475c895b7a0c1e8ba4504dd88f7f30aa685ab3a0102c740561a | fe58f044032ddfc57d70a46699f3616d10d54174b7722b3ed104b33272bf89cb |
| 062 | 1 | f616a935a330b2f32cf5b4cf3e1ca42c53a0aeee8d88441c5a6e235bc687c021 | 0058b0b0a1310dc2400dc166519f401b1beb42c5139f8d5d11c82d707a3088da |
| 062 | 2 | 0d59c72e0c8933b2780d95f5c41e454f219361828f1f1bc446ae74c4e57d73ca | 2b47f44af2fff66bb5dc7e3c5ee4cf3ed7ffc84fd9e3cfe45e13e0ff04f19e31 |
| 062 | 3 | b7b25775de5bdf4dbbd09c62b23d8c3e5523fa4f8e2d7e04100360f09734bba9 | df44ffd40a1d97c14ab2694d0376c6fbf5402e5076f52a7826b063ba07b9de3e |
| 062 | 4 | dfaeca65d44199e3e9a81ebe95690341ee5ebe57cef2d133a26d09da3f46d9f5 | b3553739920bf8c67c9b15e284fbc4517790a1be764757a3550ec46122eac116 |
| 062 | 5 | 9ee1c5ba53a8f068dd6bb6834af1137e2aa5eab2165b4a4ae6d73559af782b5c | bb2d24dd786032583411af0da0306bb92ac902e45268afad5f4f01987558d5e8 |
| 063 | 1 | a2537103cc3812c6066d243d8a1e14ff050cb35ae5b26e70a6e99a684c6eb1cd | 2e9f6e5c6ad286a9ccd480a1b0c777a45fe34b171855633bb43d327ee48bdec9 |
| 063 | 2 | 048e7167c8491c92c516d06c49fa91634b0e175e8c7953342bfbd120b247c782 | f375d3094898bc2e9ba10c1ce12f9eb734284f868564ca74bfd60f8358948ba6 |
| 063 | 3 | 953f1a00b3a20a3ae7596c833442c4f6943c35e99397be67ab60a480143c4954 | 6dacc23c9af8728f3f52b7ddd68967cc8e44189a4bff010011ce338b48d5b31e |
| 063 | 4 | d788cd701839ae941457f00240f51fbfb617b97ff90a1f468966da986401bedf | c7d9fd9fc39363b14487a6f9dab217f5448ff974ac7c75a2e26749ff9397c2ad |
| 063 | 5 | aedca893ee22a5ff9014195b2d94bab1cf27ffddcf42ab4d8e9ec4a3dc5090d7 | e7b1ae9d76bc9f1f9bd6bd5420d01097595c54a93157d05b3427f1eb63aa3112 |
| 064 | 1 | 87e9c700a9d70e5b3185a7ef9eb7d75a59e73af3953149e4f66feca4a42e422b | 8e255667637d48dc008148e4b6ee94f9f40ae6b096eb559a555827f5c82c0b70 |
| 064 | 2 | 500c0bafc1bdde11156856ad60ce5d9ed30d80e68c8bd36faa711c5d713f589f | 4cc845588b7ac8ada7f3272f39af49e11097046c07e84f487f1a257520e6d157 |
| 064 | 3 | 65000df05614e2d4a568ad3fc8b1d8c682afff27256b259396ecc4f2fa43af5a | f6f4e5b8a81ed3f2fc3c7afd441090bee381674a1d1387b66ea2d86e362cd25a |
| 064 | 4 | 5e70807769e97846a5adfdd75f1449f317e3d0501eccb3ffbd526107cb9a0109 | 5bc767922e9ec27fe2d638415f56ed48cf3a7781dd75132d1f537ef151aea13d |
| 064 | 5 | e14f3298e3e8374ef5bbad0f53e7dde2e0fa61a9aba5c3588a99f33fb397ba73 | 00cc7ee45f5903324ad4996a4c697180e96c3b424cdd5fa0bc3112fb6bb626ad |
| 065 | 1 | 3d2e80ba64083fa2bd9e92781a732e79bf745e6ec7b4a35298e7aa6a15cab9bb | 462655786e4d45971797edaace468c25751908e507fc4c24313fcc47205031f2 |
| 065 | 2 | eaa6c931acc5d33f3cf59a07c8611513b4c8cf94c881487d4fc73c2587d23a5b | d83807a4d2309d37a5f112034e0d717538073004452f092ba3fdf9d962eebaf5 |
| 065 | 3 | 204a1328e320ed5eeb6e7c3b789f355c689852de7483873ccf4be9b4d42ef545 | 42817c1c007ce9e4b687788aeb6b95accde00cdf8c0629261ac594ed1ddae2d6 |
| 065 | 4 | 95b3f91798bda3dc2fb27b8e6a515efff699732ad4fa411d182c27acd113bd00 | dd8c1c8c773fd0c987977166c14131822ad881073568828a534881e9a3b55024 |
| 065 | 5 | b92747ff7172d1b14c4bea60c99054ac0fe808dd179395e8694c58d1bc66be1a | df367a6aa607302ef569ec7d96e4d8bd96ff993490eb3041621e120bcb976eec |
| 066 | 1 | f06f927e776c43e06571e69ea667dbbc3a1629729764408f8f401206bcd4c2d7 | 6cc57264c628daf6a00c579335d674f65bd9bc44d5521949cf85c18b3590ace4 |
| 066 | 2 | f69e55ec81720cb803357010e67d034f7ef53718f5ef0d5e42329ad19e16a30d | a41b9d336869629b4a9a4b9905050fe00dd80b5248c3c512575e50cc7e3569e7 |
| 066 | 3 | 5fd0a9fa3683c461981c7efd68ccd151b33474861dd6fe4f817a02ba4cfc9090 | 69ed0a361268355f9eb6e8450b37d94b2376e94c4a9ec1b56446ad0b9fab644b |
| 066 | 4 | 639f1a291d6883df637371ceacdc3dcfd169006f5924610b4caab41dcb2c2052 | 1ce204894d960fcdc1ca711e3f83125750bce647873f2c9ecf6490d35db3fb63 |
| 066 | 5 | 28061cf758946607f77f3dbdb065e1dfedb618f773406e9d8a0cbbaf60c76b08 | bc30d0ffcb529aca7d425e02f3ccf34595de1745864e738c6f48549aa5a50b14 |
| 067 | 1 | fd877d43057e2ebc74a019e54da1c19cc6b3ac8ce62040bd8e05762173741c3c | 7e1066d4c23ce36241e0ef0b25bf2d814fcd59851bebdae8830017511176f488 |
| 067 | 2 | c411d45bc0de1d893e04941f53a594b1752771753e9a5196ddae4ca2d2535a82 | 84a463c178de69936625326987fcb20653fa70ff374d70d2460fe27ce50b098f |
| 067 | 3 | 70fdcb38ca03f52ba4600da2a33136010168b1262117334fd5d4d9b140b0d67b | d188a15edd7702ff45ae3dfc4d7b57a0f8fb7fcd0091832ea1dc54a9a13e71d4 |
| 067 | 4 | 97b55cf37b7264664dac003b1227bd369b7cd37e7f8f36a24c0308519c5050e6 | 6b19d097f5a6558caf040e4ec69412b73722c13938b9d81a2cae4bacf71a34e9 |
| 067 | 5 | 8e9c650955141a8209b3db86ed17eba6de39e7069eac8b3efcb181b65221c81d | f84a883a0a1e8f6db2e69f58a27849fa6b6905b2693654c6d182988c168fdc91 |
| 068 | 1 | 2ea84413992b979c2a241cf2cb69787931889a27f94414a18468280d7470ebbf | 0a7c7b63e8a12964e4e020363366b8c87e6f80b097ed19bca06d80fb49aae469 |
| 068 | 2 | 14356ecebf1c256911d67f1c23453b7f4afa5453981569fc57658473e4c9bbf0 | 12ee0ce462f35aeff0d387c602c1348d38f09556273a82b489939e25fa9bb105 |
| 068 | 3 | 0fe5d781b65921daa54323162995b23409f1b780cd81b524d98f15ae1f90027d | 4bf930bbf405d72bfb15c5368da7484bb53c5f2e91d0ffca9e6c708f093e972a |
| 068 | 4 | cec351427f925cccec31fe815cbca7681f97e5872b94391bd5953c9b896f3ec3 | 6d1d8deb45896117a537d0cccf634fb5897721f8a2bf9ce164b1826e295824a0 |
| 068 | 5 | 055f197300b94f49853907022f757ea9038c1990af994c570aca274d97f901fa | 68427086e95855e0397a05e21e9c7d215ec3275901a9930b140e3cb83e8e2f28 |
| 069 | 1 | a200f619231a153ba9e8bf1fcbcd21fd64a6ce547ad1c142b445930457a6f0dc | 9a4617c063a728654291de0a0ccbe2c26b0a04bb90eb8f4f99f56e9018790af7 |
| 069 | 2 | 305817b81495e78f83dd57b9694bdc9e1193c4f98cbb080c1bf7c3d01e101e7f | 98076481e53b5111a3415b3125d143dffb5cc342d9af15416855de81a76bfe51 |
| 069 | 3 | 97619fe6d0183574439e40ef0728cf421672e23dd48642673ef2145be48e573e | ea70361e9e8237d1eb19861d637f9609d35e69507bb1a53d00c36e74143e8792 |
| 069 | 4 | 0693dc6be27c5b4832beeda1c9f655efa77319ca0984f9b482bd534a57ff45a6 | 19a4a687ee807bb87743b94392405048a698f21d690c2932c0d80d00b42900d0 |
| 069 | 5 | b48ef6db3959e70dd4436416aedeb1b897347689e1b5e143e7b83aef959ffe74 | 35870754bc176ec33581cff1373f5d9080d6033e548116e87dacd32822a7d4a6 |
| 070 | 1 | fb2c5e011c13152e61ac2ac6fa630433d974edc1b5269ac2cd78ec1f55f7680b | 35503e8a606ef5a291c9918249aab3d458cd03475cbbc72620b0ae2c93d4de5d |
| 070 | 2 | 2583f6c460402eafa14bb0e6280d328bdf890d18cec86bf70efbc582d03d250e | 2d915335ddbca646b96a393d8879d44efb50d5b8e2b3bd90486931191490c44a |
| 070 | 3 | 3e7bd77c59bf829ed022410878a9ff8adf36f1aeb0b313fa17b6da1767b03357 | 1aa5e8d6b066959e7a7700917a0c9f7a83109638e7e4a93ebdebf1344ffd3bf9 |
| 070 | 4 | 48dd5b59c370112d297b4ee8d5ccc0c1bfea0bf796cd90938f64beb02c323ae4 | fc53879745e9091ee058867e1dc78aba37da62c6eb23e9948992124ee04df044 |
| 070 | 5 | 1023d819416dce7f2ac798e384d8569f659364d9ac7806fd0240d715f704ebec | 1aac40d56b23ec4640c612796f4f77556262a7cd3e98687165a0bc7a51008332 |
| 071 | 1 | 43d0a7e8347f18afc7d387d4fe192f0335f20bd89558cf833e329c575282a132 | f82d04a4b9d570fa5e42fc7121974485d556bb64fcf661523a3561120b3e4572 |
| 071 | 2 | 86bb3008fde6764ec2372208b69b58dd135e566df2b4dd7db5db941bd101c712 | 12fb7f07b8980922e55567cf7bdc5a254fb07e8907c3517e4128c9c6a7ca0fc9 |
| 071 | 3 | 8f11ad68ebc3fdfe10f101d04f6ef2e6dbe040fc7da73065d72b0fc0285a0b2b | bf880ff687e9edb198bf8de48cf796594dcbefd06f6f10335ed5f310c4573993 |
| 071 | 4 | f9e6dbc2a1e33ba29698e4f4ca99566cc531e09659fcef6e6424d95a23cc4eb0 | e90d9141b7e83e96ba7ac31266f9874bbe33507cf38de5d1a6d42081c66a161b |
| 071 | 5 | ccd727bbff478f8c29e61265e58e47308590a56533c40cfc6b3a7838f91182aa | 596bdaeef51a32b1cad8e8e2540f8dbef7cdbef232b819a9927548b607332854 |
| 072 | 1 | dca921e20fada5fb1be5f2f66b5ca10d81b5125f3179f6e02a7248aafe93e5c2 | 0fd024830f492dc03333049ae974ba60fec3388291f09ed82ca798f152e15c07 |
| 072 | 2 | d69c13691c3038ac93345c619ace1a2f735ecd010fe59a2a5197e18b87c261ca | 9a9d3b27e01dedfe9804c0ee58b02a0af52cc20e83a6bf0accdd4bed64e82797 |
| 072 | 3 | 6825a1ecf8da1f97c51cbc6e82e7eefa82e87f291b3c87911553d4a4eb5e73f4 | 8fb12b13f9018900e665286f24121618b202e15111d664326feb1187e69d008f |
| 072 | 4 | 80bc6ee7cdd4991af6f947314d8aabac8621c1b406c3432f7c76f2ba7065f605 | 30ea51e313815557cc36a5c60f824b45f7fc303c47c74918802d5da76c9cee50 |
| 072 | 5 | 6f8ef10a353c838d2d7a12554f16dcea860be5bdc6bd7442d83ddc4c41c16278 | 87a1de0b361a94cda4fab0eb046ae7e43a20096203dba1b57649dd9cc3888222 |
| 073 | 1 | 8259877e7c9850137b335efe90da0b6977b659c47ea7e87e8799cfac4320df03 | 7116f5343d2950424bff808dabe9fc6e571b40be367cff74ab106678902556dd |
| 073 | 2 | adab68e4fba9ea0fcef54fde6c6532751a5fbe83ce02f4a4afe784bb9c5f0458 | 44854f310f54b72a54c59cfe88e2cb0049f78c93727eb26b3605ab748f6bdfd1 |
| 073 | 3 | 0efbf89224b6aa2932ae500f639540fc8087f3bc4b7d89f1df8e90a09130179b | 77ea7471ef8b965c5214a78ee0f2776dcf5e21b8c91104a56b7dda9d87eab94f |
| 073 | 4 | 68b2f6019e354d1a23830a849bda60b5e2c5bfac87f1edb243f48ebec491e633 | d1ded0eaeafb1daeccc235bda7f716752ca05937a4a026e2730836134b3a3d4f |
| 073 | 5 | e612e98ab405b786d74d955fd093ef8920c133fa35bcc92e55ba930e32905cab | fae84aae4634937eb07d3af7b8ef228b552a4354ec6c067d57cc5d1392757ecb |
| 074 | 1 | 139e1f5463eda62c515ca6d3f3c2a01fb9a31a92172af0c6bf8d7af53e657b1e | 50162acfddc34ebe39d098811889ed0570e5908c33bafc78408aecfd4cd049d5 |
| 074 | 2 | bf947075bf510604975246a9af539795a6327fa848d95462c23c3427af89d6f5 | 08ca8e39eb78f5816bd316c3d80fa767c0cf9d7f39b0c8a79f30b7bc162c664a |
| 074 | 3 | ec092157b9bbbd7a9ace859fe011e341d738b68c9fe46ef7aafc6e645d86ef45 | 25426bd166881e30bfeaab51e60c28005a8f32e5962820e1fb3d270208e4d44f |
| 074 | 4 | bacb1cae5989103dde956b165b948e57ae0d95a84bce78ca4e7b72121e4a636a | f8ba53a6e303853427fac62468ce636279eb7ea24f352bc86801e8d428cb88b5 |
| 074 | 5 | f1aaf70884f4eb244275be59132eeb4af80fc6d5cab30c36593c23c8d19026bb | 71b4e4dd90b95eeb653311db6eabe286db842c3832be78334b75f041f38c498a |
| 075 | 1 | 43bf80a412ac8dd1cd5bdb37f2b7af54ee8151318467f467ab5414bedce088e2 | ed02a53377dab05accf5e971d7e7d48b35e69d472a4f2ad4c4ff128b3c91a4fc |
| 075 | 2 | 94cd2d4b31d463bdac5ea6f7e553365cb244abaa66b88f031de15fc805db9cda | 69329b0fc57d0591bd88c6757841dd7feff6277c1cd76dac3ad8f91466de692c |
| 075 | 3 | ea2d7081a56347101bd7967eb4217254fd331dfefc18c5fac32471b7cafc11c2 | 3c09e0e7ccb629db5fce7e3ef216e35cc499a5ab8a2eb3ff719c4b118c0b1d7a |
| 075 | 4 | aa9d831862392518bf2103d1d89b43ee1d7d17718ced965d2d3455bc0d9945c5 | 743ecd7dca56e77b9aaf2eab5de613500d5713632dea8fad4da5d4d3fe5c81fa |
| 075 | 5 | 6e13f25d29a467a422c8c2e1caa6eced5a97c72730b05e745c73c4e3a13b9778 | 94e95914add3bc90e165511504f3349dc6424f8a84269620e18b593d1e3c4fe1 |
| 076 | 1 | 4f31a44f96c2c89f6b52cc5be5a2e3b031fc347f014725aa3b7e35a09ed2d6ea | 42404e20f9ca22bd1c4f6e9e730238514cfe0cca06eedc8cf026a94f7359be29 |
| 076 | 2 | 088e478ef5d21a103bf08e40e254eac55e6ea2c0af4734e6a931115bedb11477 | 3fb49bed6eabcb5063b8948ab105a5237015047984b85cf6a4ca7e7c922adca5 |
| 076 | 3 | ab7cc4ee198a04bf9fe1b4a38599412afeba01ac9c952f8370e811528a02630a | 7a8e499baf3abf1b9cc3e79a4266ff56cf75db3ca5db2b94b9b6f79cdaabb5ae |
| 076 | 4 | bdcbe7656c3d402b2e31250b17dff77a6fd0eb1e8fc22f8b489f557932a9eb03 | 407645d1ab50b4a9f74ba3c48d04d2eee5dce41298e7ad8de6939529bb0e9605 |
| 076 | 5 | 53504ae55fb73b8690af214aeefda4158f1cd70ee058582cb578a1ba9da47a26 | 78cecca93aba5bf3f9f756b62922eaccfd8a0f0043f3448da56196595a999830 |
| 077 | 1 | 3f3ab49d461c6ba89ed818845251d05256b694b28562cb6f7e6ff3378257f2fe | 954c5ccc3c2558a22a3b7ade097361d59c996622f923a3e2857ebf856764000f |
| 077 | 2 | 64383f1c5d40a70a3927d79bc3082c4f5c05207a891255ce8ee6c58b97579114 | e44749add6f65d04d35e170e0129e53eb02420798940de9ddcf5f59ec3d7f284 |
| 077 | 3 | 34694e29984fe4869e0c7e7d520248ff944fca4a19449ed4185fe22bbaa81bba | 26bc70dbb27af51031ee7d823872fcfb3640082752261eb7d9f2fcc256bdec9b |
| 077 | 4 | 8d27e6540d2720e541f7d2484144940f2f379ec8ea571bedeb046accfe053b68 | a1c16d1f67e11770b529b48bf100d67e00938a0dbbc133c02e8f0001ee999812 |
| 077 | 5 | aeabcd73e0b788b9d57a95bb217d1b23cf528bc4a7c067c8ba309207edb6c16b | 54d7dc74bb17e290bc8baf61c5c95910ea19d247e5261924ec825e502e6f6a45 |
| 078 | 1 | 7519d05fc31e0d3579efd5c2d3a6bb9cfeb786ff0217f1f256c57c937739ae5b | 7395af0f84e8df20ccc8d47ee4ad7a012b77bbb4c064bbe6f87ba64d9ae77700 |
| 078 | 2 | 9b9f739848ca6bf1c32c53b33c7e599adf254bf554bdd97094e3448fc8953437 | 58d473b8369fcce808c8ba0fc856d92e4f35c9dc045993f960c3762f42a9e0b9 |
| 078 | 3 | 472bbf952b5434f41cc623f1d3f47b58681843df970f6644c3fad6b39db2954a | 03f0d3e75d13dd77ad7fa28cd0351a80aab3601d04672b5e8c74cdc9ede31b39 |
| 078 | 4 | 274413c72d5c4f3dd296aeef6b4daad64e0b390a7e577f8c7d3d10ce03f1bb65 | 028462e33c9c127de3447ea50ff71cad6fd20c94b5c1d1c3505623c700773d0b |
| 078 | 5 | 95cc9a98dc6171f9e1da0e602b28affd260339dc1b698fbaa45a68e0bc90e25d | ae96b69b5e022617b239d3820f4f8cbfc07bf88bbbbfc20382c2a19d80da9b8a |
| 079 | 1 | 6df4dadd470e9468fa8ca470db221decf067f6acc82f1a083c3993aa960836e5 | 6bcfd48508248d8c3fa3b67dbd85d671359da77cd2ea2a932edeebf9ef77d31a |
| 079 | 2 | 3c051eadfff127240d27d4d786f2a9bae4e53e3b9d454067f5fbec166d1d96c1 | eca1b92fe70d375759c20584d3e1d98e9cf07ea1a1c7b75c796e0d31b0c734f0 |
| 079 | 3 | 7a60d9db0e3ed98ea8c36052bfe14b7e8b53f9b05409ad7cc244525513d665b4 | 1e1d29cfde3af8556763838cb6c9938b78086706a0d471ed215482120fd34a97 |
| 079 | 4 | c247c6afd57ac5c6b5ee531ef8cb0d2b1f9c0a8928d787f143c2c4b7d61016cf | 43c4b1036710c6a57eb6f9549259af84036266f1921ae5ba282969163190a98e |
| 079 | 5 | f4753e227f489971f8a565ee20088c74896377137b14e21e2581aaa8306ee23f | 3dcb4102afd2098bf5a4218fb2e29005d73ce5cc4c7e569918f89d5a575f87e6 |
| 080 | 1 | 718e89dcbe2c8b00b092651beb2568e2161a36f7df85ee75870c01e360c8cc2d | c5c67eb6e7810bb4f0652235585b7066576e77f2cb7aab78ce3b23bfd347f0d9 |
| 080 | 2 | 83944178dface70a91a1accad1f9978643d5314008354daaf67053dee26ef14b | 329e6a9adbbd0a895308479f9bf0a0ef161d04c3b4f1503b60a4479d0c3d5e63 |
| 080 | 3 | 88d16d52efdbea9e59919ccdc262265fa09d2629a0dafca80637f8d05dd39cfe | 6562e7e262b98944949ec9569a7ac8ba96d1f55485f3052df42427d685b22119 |
| 080 | 4 | a3b26e241de6216173667c0b24b43cf85c846285b893f6a55943ce8755e3f966 | 4970095838e3f09129d3c6c19e3c49983aac7cb7e947d135b71840678cc5c394 |
| 080 | 5 | 121b82e9aadfc6592d95e66d6db55642e38c059ad5071ffac5b9b283511755f1 | 6a4df92b0164690ada72a1b0ddb4220771a905e64a121a4d31aadd52b90da252 |
| 081 | 1 | 95589f3da0cb07cccf143c5df9ec2150805e07af018c00894d26194e0ac40a46 | 60f6a58b2ad79a0387989c34d0acd20d3cf083d5f7ec0a8ddf4c665b1c48b61e |
| 081 | 2 | 669c9663e79bab1c511fe29647f267a14afae904a8895270c716e295e1c4302e | 79e9d12a7116c25b6ffa48f9d9f48796a3ccb596eb03a3a87638a1e714047992 |
| 081 | 3 | e635a45678a79382b5f44285dcc82612ea2ba19e2f4395f3f5de8bb188b69709 | 8eca0a32024b7c8b8856d5aa658151ba30e4ffc86938a52f0527409d1139b917 |
| 081 | 4 | 0bf3244f4dfcdf7f243f2b2a6e17f320f1c0d0015483127800b96603f7d8877c | ad8925dd70c3ebcfab1037ed523d07ad57f3dabd3a3ae08828ce381970331b1c |
| 081 | 5 | 8917bfe8805ff57f4fe16062bcb3b1aa7bdb29164368d2dffd4329f867be1f5c | 06909f40ba62e2e3bf75298fe19369a4bd4a790e90d8da984d616b72d1818589 |
| 082 | 1 | cd53e054ff6ed6597e1d5589d4ff6ebc07d26a276c5a01a57ae9d7c21581d5b4 | 211f957dba459390e4ce523f4c2fef4afd01dd3b8380d80aabdd3d6e313d3a13 |
| 082 | 2 | 127b2a1d57071680756e16daaa70fc471bfeeed5a23df0c18cdee94a4c83b00a | 20dd5eabaf745df3485c6a52928939ae550bb821fa0592705487da5194533680 |
| 082 | 3 | f4bc166c13e5b8fb1acaf66d9ccda6ab12fe709af097a67757fdd2103dc040f8 | 65b1b0fe05be88b69eed0e992a4eb27c2490759c2ea4cf31ffea42fe6c4edfe0 |
| 082 | 4 | 39beb8bf2dad4b8367330dce3974471affa4fdaa7a1d4da59072f902c7afd348 | a477a41d333067c8c4f7e25e932aaed39022c5cff18d4a343aac81b5fafd828d |
| 082 | 5 | 65ccf808457ff7237def0f91285b229ecbfc701e8a2e6bc88c02bf3f71f9d929 | c83daa0ab0e782d5c47e9f43955c93e8234dca5a373f95905c452a9ed3174cfc |
| 083 | 1 | 8b89597a8d923e302fd8daf6aed2cd0f6d803215d761fbac582b399c60573c3c | 2e3f9f587077b06c39a9fa8e44a2a5fb3986913711e0c2eb20bb2e9e32e4bd56 |
| 083 | 2 | 4845f8d49aad25376f719afba44766051dc3ab02b3383324f92484bb0bc0991a | 1519505aa5085e45053c48ec222b848e7819d50fb0b86e7389c67c5ed928a195 |
| 083 | 3 | 3f981aaea463ed1ee71773aa461cf53dd0cfc8ea7e4a7c379356cf30fdc62759 | e91c0865b09fe77bddc3c3861b90a13e5a90c59fc109e24c3904b3004da480af |
| 083 | 4 | 2450e91c1d1430cc23a6cf98ff6d73eabde98ecf9f55ddb9b4796ff07f4c9321 | a789b09ea9bdbbf37ed50579349ffb0ae13ed62b21895999f6dff098b1575e4f |
| 083 | 5 | 7a465d69824110813aeb716ed3ea12dba147e508fbeaf7eb008c8f3500b41d08 | 004aa7ffa4695bb4a5ad7056513d5148a6b30fc64edcd9e6cba400d6fe5a4290 |
| 084 | 1 | d610708b30ac1d02d1f15990fc01117a8b88c5e283c516713d1706980931e076 | 1f8ee2c4cb58dffd7f353047816d76ac7024f988f6d3512479e3b6418d5f0e20 |
| 084 | 2 | 5b12f028ef5723380a8a02f0a43b241b34fe4822e7b4c34515ecda17e0e0e672 | 686898b7125a7d77e47abec44462e2c8bfeea769e5255756cc8e06b3aca57ca8 |
| 084 | 3 | 98dd07d793f00b641a0896cff760ad5bf50ed0efd9e6c648d8fa6f8181ff0050 | 1e1cb50a9795cac73c7115ce9fea42eea0b6b0aefbd0d4d436924c807104d17c |
| 084 | 4 | 0819c9939d1cfb9b8a7f8bc24af646367db9ff197f76cf5a4ece9424c9b1fb12 | 4a81c0f9c6201803057cefa550e2d06a6528e61e8d19c4c2586ce6895d4a3da4 |
| 084 | 5 | 0bdd6b84e5f479818410960db687a52756bc5403371d3f0a015ef0ea14076543 | 3c3d8895054a1d247859125bfb422278ccc9623ef6d277755ba85812f263d8c7 |
| 085 | 1 | 42af07b21577b238b7ed11554b015034ac0ff414c8ce950afdf7b1f37163cd44 | a0023ff55bf1c1cd9c262b3209d319923d8fa7556249ad0f1e7288e7d44c2d64 |
| 085 | 2 | ee3b84e33c1d49b4d714181d91923166cfaf20461f59584130d633e0ee1e502a | 4dc4e817ee3026cc57418357caf6710872c44ce11daa8f6bd95c4ee28f386d92 |
| 085 | 3 | a2a145f51161668f44cd57949b76ced2831bb341fc618265f46bf84958b7d4b3 | fc46f0622a5c3d7d1698804dc80db41e6eb4b57aa59a2dae29bbfade034fdd7c |
| 085 | 4 | ccfcc3ee06ff3706b9b8a08bcce7d6a3a962cbfd128751e4f3cb22b22f6f144a | c9a7696a9bc4b68c4ed366be50e5c67889a8320d3414a08a99edc7d13f082fce |
| 085 | 5 | 1de74c68479d6aa4d0ab6ea6688d0412fcbc2fd26b9bea4e8b077a5f6fc09c5e | 375c514cc03dae38621d0590243f44eb83f899c8760b25d8cecc493cfddf359a |
| 086 | 1 | 68bc3d890661a1ee3a8086cd18833d153c8666cd312b8cbf3b03ea6f17e25c25 | ca06a209093f4c06dc42dce2de0f1de94249bc05d4d0e32764fc6a929fe5a42b |
| 086 | 2 | fa7d47464d277d308ea7ef50623a350f71e07c486c0c9e0e4f4c654966352f14 | 446b1acbee3700a35f7e8f8dd02abea04c6c419237fee94d490afc22bc518bf8 |
| 086 | 3 | fe347bb3e028b602071844fb01a311b6dd45e166da053afa7ece3b1726ee58ca | a54d7e66157b0b696c17f8806b1ab1e4bac6b83781ac90eb5c391926e11015c5 |
| 086 | 4 | 42b3b68739fadfd2f80f057f4184d509ba19979f5be3914a486e3ee9ebf2b0ae | bdb11af388237b7525dd996908217a08a3dc843bf1a8efad95e53ddba95847d6 |
| 086 | 5 | 4722ab3cb37f1129a6c15a3b35798b286c6cc9fbf9e95901f3c50dc5e2a6bd61 | 26310abf7fd61d1e796bd059063d09082a9fbc1bda895bd79d39d73c8ed39c1c |
| 087 | 1 | f50ca05e245c9494cb2966d88b8dce25ac9c289bcb0c174dc7b31dc23284e6ba | 795f398b72807e931429c714134052cd499ee676c3f5439284a9270f9e93a1a9 |
| 087 | 2 | 861b885e814e286ad8354a6f7d9dd38e6e6498c0576904dc4759bac21670f896 | a9cb65578fb12d0fb259f36d80a0959f7fad25857f0ad3ee6974d35e1940d352 |
| 087 | 3 | 6965b042726e2a49866412391ad27ee7844b01829ef3101ae4e69c9c040872e8 | 101bde96db01b1af91ea81e30615f3fb17df1464ab51d8a8c4db4a76bf441932 |
| 087 | 4 | 90384fc715587cdef36ebfd7e0ba3e03e40ee9ae1872f523f7c33012329ede41 | ebd331ef7bdaac1e99c890cdd955765cd961ad4d4637b8d8544e7a99e8bfb95a |
| 087 | 5 | 5540431924037f9141b0fe46a1b904382b7b853ecc5bd113a3cbd47f5a6e41d9 | 97d75590633994bbb129bdae141de9a11453120bf4d0e632f2ca0788d87c9057 |
| 088 | 1 | 180b7c3b3a2afd51f56c576b6e750b72825095d8dbee0f607b394d866367827b | e4a76454d8084136fa297dd748542420e09ee0df4ab8bbf2eb2aa505357853f5 |
| 088 | 2 | b92600b3f94195681ff878ef3cd89a4c13dddac36d8447bb978afcf21de2f1d1 | 4aa2b887eccd0ed8883f2fb797ab5e0cfe6294324e6c835e8ebbe8d74086c922 |
| 088 | 3 | 7045682a23fdc1d831876b52f858697f5bfb92abfe408eba380cf5dc6712f474 | b93b8c42b6960ad52cf922b2604b3a26875e76e55be2d76057883575cca944eb |
| 088 | 4 | dcb56ec8b7b42d6caedb5e411ce6c124657739b8d90467af3adc3572a0bec4a7 | 51323d0f5141e43b984ceebdf6c38e57c2f0247427918099a1579ee26461bebb |
| 088 | 5 | 9156f8da157b59c38334c4b7d57665ec3b23d7362e3b6bfa74d27eee164a930d | 88b8be04fb11d0c7369941ba5d369a566a33d135881d81a1677e0d1f51e5ea52 |
| 089 | 1 | 3a362bba65b5295cb191bb4186ce95ff24f499020315b82ca3fa7e59e7ea4d47 | 137963c26643e06da4dac2fdc3998fececcc67d6a8201593698ea4c92d8b37f4 |
| 089 | 2 | 15615dc8a457aad7c37a76442b5e3430c09d9d78d8470a9b355235d63fa9db9e | ef451bcabb93003dfcbc7d63a0417d5016acc2fc805978a511a6122b9b6a4d1f |
| 089 | 3 | c2f5e720360501aa1b49665664dd695bee5b580ed610bc0ef401f9054f830716 | b3b17c1950fb33b1be8b20904d194cc860c5330461c9fdb2170dbd66c9ec183e |
| 089 | 4 | 1245eda7d956c064ec244fb426855d3999384bf65e54782cadc77263901cff34 | 639a66561b280d1213acaa448a6ddfe1544ea36b4779c1c61157bf5cbaa07a1d |
| 089 | 5 | f880cbd8c08a73e5212c4ee4666c830e7f271aae2a2fbab7bd23f9e0ce012447 | 4c78885fbce1cebdddf7842185d9877c218b2988c2dcb4614a813391269da0b8 |
| 090 | 1 | f5bf69e5970a35b8a8508c8345975bcbc0d772e6bced2af4b0e7bdaa64b5ef88 | 52828aaeac47b2ef8da5b3993a2c969b3366f0cf3a44bf11f2fe6f166b7128e9 |
| 090 | 2 | 3bb5d862798fc36c84db9e9237a9434746d840633bb3370a2cd8970e412ba779 | 2624488e74486aabc9b0803f0f9c238b2662cc98aa5b6df21047137a32f75075 |
| 090 | 3 | e5b8d1da2dc00e5d09cc0f88dfffd55ef7ff47c9f64d5136e21a56e3970c6c22 | 004aae4313f02b2b11635e7789d1bcaa7262be3aa0032e3334389763f357334e |
| 090 | 4 | d453c33560ba7c83d1719cab4665fa22fe66f9bf8727800b770b5be70ce94396 | c212582ef4df670a0729ac0e90880c0dcd2db997546451934c8cd80b13b1fe3f |
| 090 | 5 | 039ec3b909c0b472be219a3324bb70f4438688d0b5665547e52f06e926373b8f | b5142b1fe6227d2e70d42cfa00cfdad30d0847ad604db268f7c581c6a68e945b |
| 091 | 1 | 30d45ff5130323578f8ba542b3fafdd869d3a8963c788a7052c1011d6af0cc57 | 83059801f17b3e1453a3883bd33063fd1742348321deba9e6d65bcaa13888b7b |
| 091 | 2 | 162e4049930e333b900110037939a4ef8416d409190afe4b019f3d0d3b895363 | 652b655fdac379d55d32e9fa23f2d0a586da3f1d106cb50ac92d9455d0d33fc7 |
| 091 | 3 | e4dfe933afc932c4ef7629d491d593fab4184c414328e485c312da2f1c34ec04 | c7af22576bdffcfbec79fa88f2acacaef2afb7ce193454edcb1e49f036ca8244 |
| 091 | 4 | 964ee42dd929cef5f9a05dc41eece622d33522eab8c8806102d16949f56ba38c | 654981fff2ef4ff42bccb9d6aaf30d2b9772ff46ed83c0c24d8251403adb5e90 |
| 091 | 5 | 53c1f5a63b346c6d2f2203f12e1a54cfa09ab21bd588d4d9b9dc081ec958c4c9 | 995f38d2533552d91c84cbf5f3efd99a9b9d14ff73a91fe363c40701a8cf87a4 |
| 092 | 1 | 3f2a11d5cc02c5e1e3563b53b6541ab078490f7e41bf8d3c802b50dc638e25ab | 35b11588f2a2679e2c867d9bb4df228a8dd6e831edddf66fa52151ea365eee72 |
| 092 | 2 | e48ccc0922fc8e72ec694c34b94bbb878235f75fd3b7c79c97b8887519eaec32 | a9aa09f84f625d34b28dfcf14c89bb879a617ac391591e1a974a3f8fbd2b1faa |
| 092 | 3 | 0c03627ac8598ac193095c3e0b0282aec3d3c843997373dad5eb3d8230f28e69 | d77a6922f5a87bfc702bcf94037312813607bd38dd5965fe7f4ee7c00cad1674 |
| 092 | 4 | 434e385ef4cf5c4f9fb2503b36e0bfbc980b011a0105f0ef43ef2dd54a838baa | 466ebcec3a64b2b9ab01cd655274c1a33ecd6f17d3f005f06cdb38ded45b2c71 |
| 092 | 5 | 23d5083af16eece32eb517616e7ab67e897821e80a5da037a2c8388ddd9be11f | 7e5d4e64594746755f6a4e0cb496fa1f93bfeeacd3ffade9fba7668155754b32 |
| 093 | 1 | 2be7cbee4959529bb131cd449a3817099a9b5f76e909b1ed46bce6950bf89105 | 4adf08b30954139c59001036b4da46d5c350f7c5749f8889fa068577b5aadb38 |
| 093 | 2 | 8d758a569fe2bb056b22c73e70bccd0160c1bf985a50ab8160c862873a98ba92 | bb36b58341942e8b06be10f678e39c82e4113e017854449980cf488583183095 |
| 093 | 3 | 0393b37a0ae6f3eecab757c34a3cdc68945cadde3c4aed65da8a7556ee2de626 | 419c0b809a3a38c0ebe43a13cbbc4b37aba05c2641385bb16c7ee47ac5342a45 |
| 093 | 4 | d65a360454a50ed7a86837fcd0c2a716739e41c3daa56952814fb4c6430af838 | 4149071bf0abf2a73e696aa15ac1209b18aeb5885fdfeed6626486e5bb571f92 |
| 093 | 5 | b8986081abfb4c2ca3ab2f083e53c5f2e73b58fab8dad2f4bb15ccb2e3ed803c | 329b7f7cd9db20612be70de214c9f932afde0fd02f1d966fa3c7d5e43c2bc9ab |
| 094 | 1 | 26a117fcd40e6df9c474755a8ff5d1ecbc78664b7144ab4b3ae7609b189ba7f6 | 31327749f59682cc9fb9dcd47995cc217c277a372b6a72d33032903ba56c38ac |
| 094 | 2 | 10d4805ebe82205d34a518f4500af3aca45f9d7ddfda7ba4e86183b044a57031 | 9df249ae7456699868b53da3412f692e6e8ae36797bd4759b7a498cef06935dd |
| 094 | 3 | 7415fae2347b6d3d6937ebf1a0476cb2bd95c554ab2c715280d98b8330cda189 | 9f0706f15d7e8c522e30c228e22adeda5671c493fd117294567eeb7615a05d26 |
| 094 | 4 | 406b04b3f9b6e292b49a56ce48949de86e4674f5f744499978e2f4473ddbff34 | 60b49cdd9108e5ebdf94d536556dfa7e5bcd7a85a2d5887ee58a3b4b3f034f33 |
| 094 | 5 | f3def42f0c98cc79f4eb8e25e55364d98273c2851faf829ea75cc605d8dd56d7 | ad3790e3643dfec80b2dc77c37533cddeffd1e5659ee8fe25b259689f0a1cf90 |
| 095 | 1 | b6298821ed9a809392f6527ca6918ecbbd67931499b23e7413a64ef1cc96e1b9 | ced999421ac154875d392b1953369f09dbeb2c2f92fa816820d4f797e1dd3884 |
| 095 | 2 | bb56baf5c4f1660fc5c814be8dd60034ad5c59b6b5f04e5d7cc9db160e760e2c | ee14442ba5eda8a75c95ce174f49abc8b7b12b8c87e1abd7f01bdc4c5734a96c |
| 095 | 3 | b680b97c30b4cead362e3f80d2dbede84400bebcecb0473d220e17ba88733105 | 31d79b2aade22e29f88df101bd305579ce0c6338d7fcc358991754bd631b0a80 |
| 095 | 4 | aff230e6b6e7e3ce61602cd19f1eb5733ea2464f3fad2277ddc132f9fd24edf7 | 3166dd7ad8c81aeed9ab2dc2dbe13d313b0ae19eaa95ea3ddedd4f79657d3f43 |
| 095 | 5 | 97d0e442ac880ec4f117e61d003297bacd8629859cac2931b1e4ced2679cbe87 | b17de9b6e4d552982a5a499762cc378c6134b1bbe4c1fc393935d969bb45dd5a |
| 096 | 1 | e7b5340f5fe018f7c56c4144ecce93738b391d1d524dd2af8b8957af5979fc33 | 27a0553484623870c985b92430303b88ee9fbedac73dd55d6f763ace1bd395d2 |
| 096 | 2 | 0065c1976879b86147013a49c986794fe1daed1bc7bbd79747b31d912eacbc8a | 4d6603ff5c6fe6f6dac201f116a3c24aaa7d32364bca6f05286ec991128fe02e |
| 096 | 3 | 63a5510f02dcfe29d15098b4687d7d581dc3661f2d43f70080c8a8c481784447 | 50149328920ef2d8ebb14d4f374cc84c5f2c6929d59b4c1d97164e36dd02b6c3 |
| 096 | 4 | e019bc3dc02288a8e091350aa34ae9e78f0633254c76cbd7daeefd1e2ab036d7 | a1056fd21039470be8774757f2c36fdc66b762874d186c57f78021bd720cb45d |
| 096 | 5 | 8c175eeb943921d3e4e25bd75511d927b7586e5bb9668ee8f9465954f6d8f813 | f9912a7a4d56ab7146c9bcf8c40613e9b58de523d9550d8bcf3e344d3edbee7a |
| 097 | 1 | 2ca02fb85706d1ca981c76fad30dbcc78454713a08badc87d0587b9561d71ce5 | 6870d240f6c009c4debc04d95df8c193bb5e950a2d1e9474b8c1f5a83df04df0 |
| 097 | 2 | 643e77ed864d55d2ee4895e5cfc61cd00f5e31749f1b5d1da03d6c7274588db2 | 1de3950e0a16b3f393bdef09991255a16e89bf7ca09066d635744b39eccb0c08 |
| 097 | 3 | 137f25df07a52a569ab1c7424219e0c6bb9d15c47988f22564315d804e490043 | 8d7ceca68a45e1c0c19ec0ce7ae80627a5e42d148f08a993872fd277bdcf084c |
| 097 | 4 | 7c7195254c61017d68b571f2b143ae72256c7839b35fd22de8b73a71a9003dde | 0a3009ec0b9d89abe2874c961fcf46a8c901e5aa68c80edcb48500b63f32d6da |
| 097 | 5 | a6979fea7ff5a3e0fd00177ce55702e455abdf65a284234fb64cf97dc88da932 | eb3e4e4eb34d2fbbb2365d998a30e04253d1b1774ea47d1664d396895d620c89 |
| 098 | 1 | 24c47db89b53839644b90d8f777507bc9b6f736290f5133538c50050eb5fe6b1 | 21cae230b73bb9036a1b412890435d228f774fbd547c4a6db88a6204dec5c54d |
| 098 | 2 | a6d8dd293f95573574f149de1567f1683f16c0604f6d668ebd7adfba427555d8 | 112861adcdcd72ab3f7715194bd8a0421a8b42f590184e607460be561a24503b |
| 098 | 3 | 057a5446e584ec3dd4dd1915e4543f32b93b77e8222d865fcfd316694120e585 | cf4bf7ef7a906c93e2e3f220573a77f9edcd3b4beef3d2e0d22dc6e0f87c1817 |
| 098 | 4 | 5d8c8cb3e3940952e19158f97fe93b4693d7613bbf6e3f408af84ba84ed9cc63 | b60ba6c8341c9ed93300aa03f5fe91911e38464dca096ff5de8351e7559cc6df |
| 098 | 5 | 08200aef62e87741a513e985d925d017e3899c955f9b70b8da51c974b5884b58 | 641f4f0b4d85355086adc25b85e046419fff62ee2d133cfbdca5514aba4e8c5c |
| 099 | 1 | cb26ea940f7837c70657910a32d90ec4397df9c88ca473b06aa834738ff2ca72 | b828830aa8d610f075c3adba7874285e31ec9e7fbc1cbbd5cc77d56d668477cc |
| 099 | 2 | 993c4f1194673b919140dbfe12a46bda29c2c07b23e340c4f7cfc7bd6619ee33 | efea6c963ab683d9c65bea41dd3d1ce61a2de540e797138a34f83b6cc01e0bd3 |
| 099 | 3 | e02115ed6193f62ef8711b0745cec36f1247538f973adb25087404b024dfbc3b | 28cbdd38347e47403d2d003ef9501521f221da2fcc6ee2caf03cfd07c30edabe |
| 099 | 4 | 4b638334800593994c3b612f3b1f5dd2fdccf45dfa95a85bfdb3087cbf6902a8 | 03e8590b48cab9cae17c94bc76ade0109159dc5c873d0f839b88618ccbb2f76e |
| 099 | 5 | 9f14cf98732e7c7669c036b09c765463c3a956081b24739b1f2e67eeeb90fb3a | 58f840784487c12dd8898598807f1afdaed02f956079c5be830586258536e0be |
| 100 | 1 | 6996fbd555f0b22797cbb98b57427fdafe26ef0f5588a6315776d82c8dfc79fc | f3ec5d77b463d7f83f226af99c6343b3021c804cf3d2b88142c661d52e4f7da9 |
| 100 | 2 | c4c3b2ffd7768d1f604987da2cb5e4b36d3d2096d5199f67dce37b6756bc8fc4 | 717792edf5235319867ee284716e1ad343598e5dd981d9539d2c0d49b43586d8 |
| 100 | 3 | 77891aa4db516c6ecce8e14c0e23a1593d8ad65aed4ce46f34ca91e3ad8af3a5 | dc2ea61a07c0e24b3840ecf7e4a81f536a624a8df6808ae6127ce72ac3f3bc44 |
| 100 | 4 | b8a382ac680fb99b5e295c0a9aed1d2d0cf365d229422ceec5e425918e721333 | d8732a41fe900a2ad543e4f43815c30a68ef6921b1bf8f9722b51696530483d5 |
| 100 | 5 | 4caedc91243fc477ef855ebc293244aae14b678f4135392b77da08e8f6ee5cc3 | 3f37d560880feb6072e06c8e845ce702e3ce594a2fcadbca03486394ea7d91b4 |

原图 COPY 字节数（所有输入图的 SHA256 已与固定 B manifest 逐一匹配）：

| case | original_graph_copy_bytes |
| --- | --- |
| case_001 | 1639552 |
| case_002 | 1224192 |
| case_003 | 1284264 |
| case_004 | 792576 |
| case_005 | 333414 |
| case_006 | 543348 |
| case_007 | 1732608 |
| case_008 | 2654424 |
| case_009 | 495332 |
| case_010 | 384150 |
| case_011 | 606208 |
| case_012 | 554898 |
| case_013 | 2527232 |
| case_014 | 9932740 |
| case_015 | 884614 |
| case_016 | 393218 |
| case_017 | 643862 |
| case_018 | 1592848 |
| case_019 | 186984 |
| case_020 | 2359296 |
| case_021 | 3338240 |
| case_022 | 213686 |
| case_023 | 443444 |
| case_024 | 393218 |
| case_025 | 8217600 |
| case_026 | 528854 |
| case_027 | 2039808 |
| case_028 | 5908608 |
| case_029 | 430164 |
| case_030 | 2394060 |
| case_031 | 2185040 |
| case_032 | 293088 |
| case_033 | 2972910 |
| case_034 | 2280386 |
| case_035 | 410854 |
| case_036 | 6554752 |
| case_037 | 614400 |
| case_038 | 2802950 |
| case_039 | 4489216 |
| case_040 | 911238 |
| case_041 | 4949980 |
| case_042 | 2388964 |
| case_043 | 1431122 |
| case_044 | 975456 |
| case_045 | 557056 |
| case_046 | 1061472 |
| case_047 | 463942 |
| case_048 | 414790 |
| case_049 | 152540 |
| case_050 | 319376 |
| case_051 | 393218 |
| case_052 | 810204 |
| case_053 | 2995288 |
| case_054 | 1606276 |
| case_055 | 625810 |
| case_056 | 221600 |
| case_057 | 342460 |
| case_058 | 7667712 |
| case_059 | 1343488 |
| case_060 | 2099006 |
| case_061 | 544188 |
| case_062 | 13401600 |
| case_063 | 5021184 |
| case_064 | 37414 |
| case_065 | 316202 |
| case_066 | 1107034 |
| case_067 | 6048128 |
| case_068 | 2771250 |
| case_069 | 126054 |
| case_070 | 419964 |
| case_071 | 121446 |
| case_072 | 11103184 |
| case_073 | 4041088 |
| case_074 | 3776728 |
| case_075 | 1837190 |
| case_076 | 4270674 |
| case_077 | 2141360 |
| case_078 | 2345088 |
| case_079 | 9351168 |
| case_080 | 1978368 |
| case_081 | 1741140 |
| case_082 | 592006 |
| case_083 | 1438304 |
| case_084 | 13236330 |
| case_085 | 1689734 |
| case_086 | 338022 |
| case_087 | 5919098 |
| case_088 | 1829798 |
| case_089 | 566400 |
| case_090 | 2228352 |
| case_091 | 6577656 |
| case_092 | 3256928 |
| case_093 | 714752 |
| case_094 | 526692 |
| case_095 | 11355036 |
| case_096 | 219558 |
| case_097 | 5046272 |
| case_098 | 697994 |
| case_099 | 2534036 |
| case_100 | 454598 |

## 11. 文件与版式验证

VALIDATION_PLACEHOLDER

## 12. 完整数值冲突清单

| 被排除家族 | Case | core | problem | 字段 | 采用的 B 值 | 其他来源值 |
| --- | --- | --- | --- | --- | --- | --- |
| A old 3-candidate | case_002 | 4 | 1 | makespan_cycles | 68661 | 69495 |
| A old 3-candidate | case_002 | 4 | 1 | extra_traffic_bytes | 129024 | 101376 |
| A old 3-candidate | case_002 | 2 | 2 | makespan_cycles | 132232 | 132476 |
| A old 3-candidate | case_002 | 2 | 2 | extra_traffic_bytes | 21504 | 24576 |
| A old 3-candidate | case_002 | 4 | 2 | makespan_cycles | 67188 | 67304 |
| A old 3-candidate | case_002 | 4 | 2 | extra_traffic_bytes | 67584 | 55296 |
| A old 3-candidate | case_002 | 5 | 2 | makespan_cycles | 54429 | 54709 |
| A old 3-candidate | case_002 | 5 | 2 | extra_traffic_bytes | 70656 | 104448 |
| A old 3-candidate | case_002 | 2 | 3 | makespan_cycles | 132232 | 132476 |
| A old 3-candidate | case_002 | 2 | 3 | extra_traffic_bytes | 21504 | 24576 |
| A old 3-candidate | case_002 | 4 | 3 | makespan_cycles | 67188 | 67304 |
| A old 3-candidate | case_002 | 4 | 3 | extra_traffic_bytes | 67584 | 55296 |
| A old 3-candidate | case_002 | 5 | 3 | makespan_cycles | 54429 | 54709 |
| A old 3-candidate | case_002 | 5 | 3 | extra_traffic_bytes | 70656 | 104448 |
| A old 3-candidate | case_003 | 2 | 1 | makespan_cycles | 524516 | 525218 |
| A old 3-candidate | case_003 | 2 | 1 | extra_traffic_bytes | 1147368 | 1327080 |
| A old 3-candidate | case_003 | 3 | 1 | makespan_cycles | 454424 | 546524 |
| A old 3-candidate | case_003 | 3 | 1 | extra_traffic_bytes | 2182020 | 1524656 |
| A old 3-candidate | case_003 | 4 | 1 | makespan_cycles | 443418 | 471793 |
| A old 3-candidate | case_003 | 4 | 1 | extra_traffic_bytes | 4023246 | 1751436 |
| A old 3-candidate | case_003 | 5 | 1 | makespan_cycles | 429272 | 448260 |
| A old 3-candidate | case_003 | 5 | 1 | extra_traffic_bytes | 3548770 | 3145660 |
| A old 3-candidate | case_003 | 2 | 2 | makespan_cycles | 523841 | 524843 |
| A old 3-candidate | case_003 | 2 | 2 | extra_traffic_bytes | 87944 | 71304 |
| A old 3-candidate | case_003 | 3 | 2 | makespan_cycles | 447125 | 544159 |
| A old 3-candidate | case_003 | 3 | 2 | extra_traffic_bytes | 855120 | 318986 |
| A old 3-candidate | case_003 | 4 | 2 | makespan_cycles | 415422 | 467935 |
| A old 3-candidate | case_003 | 4 | 2 | extra_traffic_bytes | 1549786 | 677454 |
| A old 3-candidate | case_003 | 5 | 2 | makespan_cycles | 410992 | 428631 |
| A old 3-candidate | case_003 | 5 | 2 | extra_traffic_bytes | 1771294 | 1156116 |
| A old 3-candidate | case_003 | 2 | 3 | makespan_cycles | 523841 | 524843 |
| A old 3-candidate | case_003 | 2 | 3 | extra_traffic_bytes | 87944 | 71304 |
| A old 3-candidate | case_003 | 2 | 3 | cache_hit_rate | 0.024467297114792525 | 0.02461963045111544 |
| A old 3-candidate | case_003 | 3 | 3 | makespan_cycles | 447118 | 544150 |
| A old 3-candidate | case_003 | 3 | 3 | extra_traffic_bytes | 855120 | 318986 |
| A old 3-candidate | case_003 | 3 | 3 | cache_hit_rate | 0.25147061527805303 | 0.1054284717154732 |
| A old 3-candidate | case_003 | 4 | 3 | makespan_cycles | 415413 | 467922 |
| A old 3-candidate | case_003 | 4 | 3 | extra_traffic_bytes | 1549786 | 677454 |
| A old 3-candidate | case_003 | 4 | 3 | cache_hit_rate | 0.2148974679854715 | 0.20634510108194318 |
| A old 3-candidate | case_003 | 5 | 3 | makespan_cycles | 410824 | 428611 |
| A old 3-candidate | case_003 | 5 | 3 | extra_traffic_bytes | 1771294 | 1156116 |
| A old 3-candidate | case_003 | 5 | 3 | cache_hit_rate | 0.3072619207768225 | 0.1882140783717021 |
| A old 3-candidate | case_005 | 2 | 1 | makespan_cycles | 81892 | 93613 |
| A old 3-candidate | case_005 | 2 | 1 | extra_traffic_bytes | 1020258 | 208208 |
| A old 3-candidate | case_005 | 3 | 1 | makespan_cycles | 74538 | 79778 |
| A old 3-candidate | case_005 | 3 | 1 | extra_traffic_bytes | 1121198 | 1020258 |
| A old 3-candidate | case_005 | 4 | 1 | makespan_cycles | 68665 | 71504 |
| A old 3-candidate | case_005 | 4 | 1 | extra_traffic_bytes | 1008126 | 1197244 |
| A old 3-candidate | case_005 | 5 | 1 | makespan_cycles | 68804 | 75668 |
| A old 3-candidate | case_005 | 5 | 1 | extra_traffic_bytes | 1924394 | 1880832 |
| A old 3-candidate | case_005 | 2 | 2 | makespan_cycles | 74702 | 90499 |
| A old 3-candidate | case_005 | 2 | 2 | extra_traffic_bytes | 390950 | 0 |
| A old 3-candidate | case_005 | 3 | 2 | makespan_cycles | 68494 | 73341 |
| A old 3-candidate | case_005 | 3 | 2 | extra_traffic_bytes | 566924 | 500074 |
| A old 3-candidate | case_005 | 4 | 2 | makespan_cycles | 58074 | 65363 |
| A old 3-candidate | case_005 | 4 | 2 | extra_traffic_bytes | 1095184 | 629772 |
| A old 3-candidate | case_005 | 5 | 2 | makespan_cycles | 54151 | 62299 |
| A old 3-candidate | case_005 | 5 | 2 | extra_traffic_bytes | 1263250 | 1023476 |
| A old 3-candidate | case_005 | 2 | 3 | makespan_cycles | 74698 | 90499 |
| A old 3-candidate | case_005 | 2 | 3 | extra_traffic_bytes | 390950 | 0 |
| A old 3-candidate | case_005 | 2 | 3 | cache_hit_rate | 0.2417316804671421 | 0.0 |
| A old 3-candidate | case_005 | 3 | 3 | makespan_cycles | 68459 | 73336 |
| A old 3-candidate | case_005 | 3 | 3 | extra_traffic_bytes | 566924 | 500074 |
| A old 3-candidate | case_005 | 3 | 3 | cache_hit_rate | 0.2601919956498726 | 0.29041662663335893 |
| A old 3-candidate | case_005 | 4 | 3 | makespan_cycles | 57364 | 65307 |
| A old 3-candidate | case_005 | 4 | 3 | extra_traffic_bytes | 1095184 | 629772 |
| A old 3-candidate | case_005 | 4 | 3 | cache_hit_rate | 0.31487307624532984 | 0.2641435015899884 |
| A old 3-candidate | case_005 | 5 | 3 | makespan_cycles | 53679 | 61704 |
| A old 3-candidate | case_005 | 5 | 3 | extra_traffic_bytes | 1263250 | 1023476 |
| A old 3-candidate | case_005 | 5 | 3 | cache_hit_rate | 0.317447654136538 | 0.3415988858733884 |
| A old 3-candidate | case_006 | 2 | 1 | makespan_cycles | 40313 | 40551 |
| A old 3-candidate | case_006 | 4 | 1 | makespan_cycles | 26504 | 27957 |
| A old 3-candidate | case_006 | 4 | 1 | extra_traffic_bytes | 323258 | 227616 |
| A old 3-candidate | case_006 | 5 | 1 | makespan_cycles | 22041 | 24018 |
| A old 3-candidate | case_006 | 5 | 1 | extra_traffic_bytes | 379360 | 264622 |
| A old 3-candidate | case_006 | 2 | 2 | makespan_cycles | 41108 | 41677 |
| A old 3-candidate | case_006 | 2 | 2 | extra_traffic_bytes | 8 | 60304 |
| A old 3-candidate | case_006 | 4 | 2 | makespan_cycles | 23694 | 26856 |
| A old 3-candidate | case_006 | 4 | 2 | extra_traffic_bytes | 177432 | 79244 |
| A old 3-candidate | case_006 | 5 | 2 | makespan_cycles | 20598 | 22111 |
| A old 3-candidate | case_006 | 5 | 2 | extra_traffic_bytes | 246066 | 181780 |
| A old 3-candidate | case_006 | 2 | 3 | makespan_cycles | 41108 | 41677 |
| A old 3-candidate | case_006 | 2 | 3 | extra_traffic_bytes | 8 | 60304 |
| A old 3-candidate | case_006 | 2 | 3 | cache_hit_rate | 0.0 | 0.09988733514480748 |
| A old 3-candidate | case_006 | 4 | 3 | makespan_cycles | 23694 | 26856 |
| A old 3-candidate | case_006 | 4 | 3 | extra_traffic_bytes | 177432 | 79244 |
| A old 3-candidate | case_006 | 4 | 3 | cache_hit_rate | 0.2461661421649433 | 0.12213936662050885 |
| A old 3-candidate | case_006 | 5 | 3 | makespan_cycles | 20676 | 22111 |
| A old 3-candidate | case_006 | 5 | 3 | extra_traffic_bytes | 246066 | 181780 |
| A old 3-candidate | case_006 | 5 | 3 | cache_hit_rate | 0.27925544719031653 | 0.25069169169997546 |
| A old 3-candidate | case_009 | 2 | 1 | makespan_cycles | 96996 | 107230 |
| A old 3-candidate | case_009 | 2 | 1 | extra_traffic_bytes | 175778 | 139666 |
| A old 3-candidate | case_009 | 3 | 1 | makespan_cycles | 93066 | 94523 |
| A old 3-candidate | case_009 | 3 | 1 | extra_traffic_bytes | 428884 | 175778 |
| A old 3-candidate | case_009 | 4 | 1 | makespan_cycles | 92742 | 94945 |
| A old 3-candidate | case_009 | 4 | 1 | extra_traffic_bytes | 258162 | 211732 |
| A old 3-candidate | case_009 | 5 | 1 | makespan_cycles | 91899 | 92478 |
| A old 3-candidate | case_009 | 5 | 1 | extra_traffic_bytes | 240876 | 313114 |
| A old 3-candidate | case_009 | 2 | 2 | makespan_cycles | 93902 | 107039 |
| A old 3-candidate | case_009 | 2 | 2 | extra_traffic_bytes | 34212 | 34340 |
| A old 3-candidate | case_009 | 3 | 2 | makespan_cycles | 88523 | 93911 |
| A old 3-candidate | case_009 | 3 | 2 | extra_traffic_bytes | 41544 | 58822 |
| A old 3-candidate | case_009 | 4 | 2 | makespan_cycles | 91701 | 93470 |
| A old 3-candidate | case_009 | 4 | 2 | extra_traffic_bytes | 55270 | 67626 |
| A old 3-candidate | case_009 | 2 | 3 | makespan_cycles | 93902 | 107039 |
| A old 3-candidate | case_009 | 2 | 3 | extra_traffic_bytes | 34212 | 34340 |
| A old 3-candidate | case_009 | 2 | 3 | cache_hit_rate | 0.050720088275022356 | 0.046909485962605066 |
| A old 3-candidate | case_009 | 3 | 3 | makespan_cycles | 88523 | 93911 |
| A old 3-candidate | case_009 | 3 | 3 | extra_traffic_bytes | 41544 | 58822 |
| A old 3-candidate | case_009 | 3 | 3 | cache_hit_rate | 0.008041694817102596 | 0.07822768246583309 |
| A old 3-candidate | case_009 | 4 | 3 | makespan_cycles | 91701 | 93470 |
| A old 3-candidate | case_009 | 4 | 3 | extra_traffic_bytes | 55270 | 67626 |
| A old 3-candidate | case_009 | 4 | 3 | cache_hit_rate | 0.07500511456628478 | 0.048191684996213895 |
| A old 3-candidate | case_010 | 3 | 1 | makespan_cycles | 32060 | 32982 |
| A old 3-candidate | case_010 | 4 | 1 | makespan_cycles | 25036 | 28910 |
| A old 3-candidate | case_010 | 4 | 1 | extra_traffic_bytes | 423848 | 423860 |
| A old 3-candidate | case_010 | 5 | 1 | makespan_cycles | 26238 | 26401 |
| A old 3-candidate | case_010 | 5 | 1 | extra_traffic_bytes | 413472 | 423832 |
| A old 3-candidate | case_010 | 3 | 2 | makespan_cycles | 32060 | 32982 |
| A old 3-candidate | case_010 | 4 | 2 | makespan_cycles | 24235 | 28304 |
| A old 3-candidate | case_010 | 4 | 2 | extra_traffic_bytes | 178696 | 178700 |
| A old 3-candidate | case_010 | 3 | 3 | makespan_cycles | 32060 | 32982 |
| A old 3-candidate | case_010 | 4 | 3 | makespan_cycles | 24235 | 28292 |
| A old 3-candidate | case_010 | 4 | 3 | extra_traffic_bytes | 178696 | 178700 |
| A old 3-candidate | case_010 | 4 | 3 | cache_hit_rate | 0.26633971249355864 | 0.26224474565188033 |
| A old 3-candidate | case_011 | 3 | 1 | makespan_cycles | 64732 | 69625 |
| A old 3-candidate | case_011 | 3 | 1 | extra_traffic_bytes | 1587200 | 856064 |
| A old 3-candidate | case_011 | 4 | 1 | extra_traffic_bytes | 946176 | 1351680 |
| A old 3-candidate | case_011 | 5 | 1 | makespan_cycles | 49589 | 76011 |
| A old 3-candidate | case_011 | 5 | 1 | extra_traffic_bytes | 1904640 | 1472512 |
| A old 3-candidate | case_011 | 3 | 2 | makespan_cycles | 64037 | 69625 |
| A old 3-candidate | case_011 | 3 | 2 | extra_traffic_bytes | 929792 | 856064 |
| A old 3-candidate | case_011 | 4 | 2 | extra_traffic_bytes | 946176 | 1351680 |
| A old 3-candidate | case_011 | 5 | 2 | makespan_cycles | 49447 | 74445 |
| A old 3-candidate | case_011 | 5 | 2 | extra_traffic_bytes | 1445888 | 925696 |
| A old 3-candidate | case_011 | 3 | 3 | makespan_cycles | 63861 | 69625 |
| A old 3-candidate | case_011 | 3 | 3 | extra_traffic_bytes | 929792 | 856064 |
| A old 3-candidate | case_011 | 3 | 3 | cache_hit_rate | 0.5957746478873239 | 0.5161290322580645 |
| A old 3-candidate | case_011 | 4 | 3 | extra_traffic_bytes | 946176 | 1351680 |
| A old 3-candidate | case_011 | 4 | 3 | cache_hit_rate | 0.39669421487603307 | 0.5346320346320347 |
| A old 3-candidate | case_011 | 5 | 3 | makespan_cycles | 42733 | 74323 |
| A old 3-candidate | case_011 | 5 | 3 | extra_traffic_bytes | 1445888 | 925696 |
| A old 3-candidate | case_011 | 5 | 3 | cache_hit_rate | 0.49562363238512036 | 0.5786516853932584 |
| A old 3-candidate | case_012 | 2 | 1 | makespan_cycles | 29958 | 30600 |
| A old 3-candidate | case_012 | 2 | 1 | extra_traffic_bytes | 10944 | 29376 |
| A old 3-candidate | case_012 | 3 | 1 | makespan_cycles | 20295 | 21400 |
| A old 3-candidate | case_012 | 3 | 1 | extra_traffic_bytes | 18432 | 25920 |
| A old 3-candidate | case_012 | 4 | 1 | makespan_cycles | 15881 | 16176 |
| A old 3-candidate | case_012 | 4 | 1 | extra_traffic_bytes | 43200 | 29952 |
| A old 3-candidate | case_012 | 5 | 1 | makespan_cycles | 13672 | 13696 |
| A old 3-candidate | case_012 | 5 | 1 | extra_traffic_bytes | 49536 | 42048 |
| A old 3-candidate | case_012 | 2 | 2 | makespan_cycles | 29958 | 30284 |
| A old 3-candidate | case_012 | 2 | 2 | extra_traffic_bytes | 10944 | 9792 |
| A old 3-candidate | case_012 | 3 | 2 | makespan_cycles | 19844 | 21381 |
| A old 3-candidate | case_012 | 4 | 2 | makespan_cycles | 15881 | 16176 |
| A old 3-candidate | case_012 | 4 | 2 | extra_traffic_bytes | 43200 | 29952 |
| A old 3-candidate | case_012 | 5 | 2 | makespan_cycles | 13512 | 13696 |
| A old 3-candidate | case_012 | 5 | 2 | extra_traffic_bytes | 34560 | 42048 |
| A old 3-candidate | case_012 | 2 | 3 | makespan_cycles | 29958 | 30284 |
| A old 3-candidate | case_012 | 2 | 3 | extra_traffic_bytes | 10944 | 9792 |
| A old 3-candidate | case_012 | 2 | 3 | cache_hit_rate | 0.022107304460245638 | 0.019826357392769212 |
| A old 3-candidate | case_012 | 3 | 3 | makespan_cycles | 19844 | 21381 |
| A old 3-candidate | case_012 | 4 | 3 | makespan_cycles | 15881 | 16176 |
| A old 3-candidate | case_012 | 4 | 3 | extra_traffic_bytes | 43200 | 29952 |
| A old 3-candidate | case_012 | 4 | 3 | cache_hit_rate | 0.08192741837601651 | 0.05826693227091633 |
| A old 3-candidate | case_012 | 5 | 3 | makespan_cycles | 13512 | 13696 |
| A old 3-candidate | case_012 | 5 | 3 | extra_traffic_bytes | 34560 | 42048 |
| A old 3-candidate | case_012 | 5 | 3 | cache_hit_rate | 0.06663376110562685 | 0.0799172850018246 |
| A old 3-candidate | case_014 | 2 | 1 | makespan_cycles | 8837096 | 8851950 |
| A old 3-candidate | case_014 | 2 | 1 | extra_traffic_bytes | 83584680 | 82607784 |
| A old 3-candidate | case_014 | 3 | 1 | makespan_cycles | 5951383 | 5983450 |
| A old 3-candidate | case_014 | 3 | 1 | extra_traffic_bytes | 95654184 | 79230120 |
| A old 3-candidate | case_014 | 4 | 1 | makespan_cycles | 4542574 | 4547323 |
| A old 3-candidate | case_014 | 4 | 1 | extra_traffic_bytes | 93006744 | 91491624 |
| A old 3-candidate | case_014 | 5 | 1 | makespan_cycles | 3683767 | 3727105 |
| A old 3-candidate | case_014 | 5 | 1 | extra_traffic_bytes | 94873896 | 87768120 |
| A old 3-candidate | case_014 | 3 | 2 | makespan_cycles | 5980121 | 5983450 |
| A old 3-candidate | case_014 | 3 | 2 | extra_traffic_bytes | 78573072 | 79230120 |
| A old 3-candidate | case_014 | 4 | 2 | makespan_cycles | 4558538 | 4560193 |
| A old 3-candidate | case_014 | 4 | 2 | extra_traffic_bytes | 82049040 | 82607784 |
| A old 3-candidate | case_014 | 3 | 3 | makespan_cycles | 5962635 | 5947146 |
| A old 3-candidate | case_014 | 3 | 3 | extra_traffic_bytes | 78573072 | 79230120 |
| A old 3-candidate | case_014 | 3 | 3 | cache_hit_rate | 0.18093170904646338 | 0.24614322176272938 |
| A old 3-candidate | case_014 | 4 | 3 | makespan_cycles | 4540973 | 4515853 |
| A old 3-candidate | case_014 | 4 | 3 | extra_traffic_bytes | 82049040 | 82607784 |
| A old 3-candidate | case_014 | 4 | 3 | cache_hit_rate | 0.2159020528754742 | 0.24041109464754126 |
| A old 3-candidate | case_015 | 2 | 1 | makespan_cycles | 87600 | 91231 |
| A old 3-candidate | case_015 | 2 | 1 | extra_traffic_bytes | 432384 | 224256 |
| A old 3-candidate | case_015 | 3 | 1 | makespan_cycles | 58916 | 61975 |
| A old 3-candidate | case_015 | 3 | 1 | extra_traffic_bytes | 455680 | 293384 |
| A old 3-candidate | case_015 | 4 | 1 | makespan_cycles | 49548 | 50257 |
| A old 3-candidate | case_015 | 4 | 1 | extra_traffic_bytes | 816132 | 224256 |
| A old 3-candidate | case_015 | 5 | 1 | makespan_cycles | 43392 | 43764 |
| A old 3-candidate | case_015 | 5 | 1 | extra_traffic_bytes | 338944 | 320256 |
| A old 3-candidate | case_015 | 2 | 2 | makespan_cycles | 87358 | 90973 |
| A old 3-candidate | case_015 | 3 | 2 | makespan_cycles | 58152 | 61975 |
| A old 3-candidate | case_015 | 3 | 2 | extra_traffic_bytes | 236032 | 293384 |
| A old 3-candidate | case_015 | 4 | 2 | makespan_cycles | 47283 | 50257 |
| A old 3-candidate | case_015 | 4 | 2 | extra_traffic_bytes | 329472 | 224256 |
| A old 3-candidate | case_015 | 5 | 2 | makespan_cycles | 41221 | 43764 |
| A old 3-candidate | case_015 | 5 | 2 | extra_traffic_bytes | 329472 | 320256 |
| A old 3-candidate | case_015 | 2 | 3 | makespan_cycles | 87358 | 90973 |
| A old 3-candidate | case_015 | 3 | 3 | makespan_cycles | 58152 | 61975 |
| A old 3-candidate | case_015 | 3 | 3 | extra_traffic_bytes | 236032 | 293384 |
| A old 3-candidate | case_015 | 3 | 3 | cache_hit_rate | 0.20447758796409504 | 0.2490750189750582 |
| A old 3-candidate | case_015 | 4 | 3 | makespan_cycles | 47239 | 50138 |
| A old 3-candidate | case_015 | 4 | 3 | extra_traffic_bytes | 329472 | 224256 |
| A old 3-candidate | case_015 | 4 | 3 | cache_hit_rate | 0.21741845242900473 | 0.20226239201686963 |
| A old 3-candidate | case_015 | 5 | 3 | makespan_cycles | 40894 | 43700 |
| A old 3-candidate | case_015 | 5 | 3 | extra_traffic_bytes | 329472 | 320256 |
| A old 3-candidate | case_015 | 5 | 3 | cache_hit_rate | 0.13074630504944998 | 0.21143186319349103 |
| A old 3-candidate | case_016 | 5 | 1 | makespan_cycles | 7718071 | 7718084 |
| A old 3-candidate | case_016 | 5 | 1 | extra_traffic_bytes | 1572896 | 1572904 |
| A old 3-candidate | case_016 | 4 | 2 | makespan_cycles | 7709769 | 7715523 |
| A old 3-candidate | case_016 | 4 | 2 | extra_traffic_bytes | 98312 | 0 |
| A old 3-candidate | case_016 | 4 | 3 | makespan_cycles | 7709769 | 7715523 |
| A old 3-candidate | case_016 | 4 | 3 | extra_traffic_bytes | 98312 | 0 |
| A old 3-candidate | case_016 | 4 | 3 | cache_hit_rate | 0.1999983724090787 | 0.0 |
| A old 3-candidate | case_017 | 2 | 1 | makespan_cycles | 81580 | 81886 |
| A old 3-candidate | case_017 | 2 | 1 | extra_traffic_bytes | 251136 | 243072 |
| A old 3-candidate | case_017 | 3 | 1 | makespan_cycles | 53931 | 55534 |
| A old 3-candidate | case_017 | 3 | 1 | extra_traffic_bytes | 327168 | 93312 |
| A old 3-candidate | case_017 | 2 | 2 | makespan_cycles | 81141 | 81680 |
| A old 3-candidate | case_017 | 2 | 2 | extra_traffic_bytes | 84096 | 86400 |
| A old 3-candidate | case_017 | 3 | 2 | makespan_cycles | 53607 | 55534 |
| A old 3-candidate | case_017 | 3 | 2 | extra_traffic_bytes | 167040 | 93312 |
| A old 3-candidate | case_017 | 2 | 3 | makespan_cycles | 81102 | 81680 |
| A old 3-candidate | case_017 | 2 | 3 | extra_traffic_bytes | 84096 | 86400 |
| A old 3-candidate | case_017 | 2 | 3 | cache_hit_rate | 0.048991140381192934 | 0.13901447745680737 |
| A old 3-candidate | case_017 | 3 | 3 | makespan_cycles | 53607 | 55534 |
| A old 3-candidate | case_017 | 3 | 3 | extra_traffic_bytes | 167040 | 93312 |
| A old 3-candidate | case_017 | 3 | 3 | cache_hit_rate | 0.12633054098934998 | 0.14848431806247314 |
| A old 3-candidate | case_018 | 2 | 1 | makespan_cycles | 501011 | 503188 |
| A old 3-candidate | case_018 | 2 | 1 | extra_traffic_bytes | 3689472 | 3142656 |
| A old 3-candidate | case_018 | 4 | 1 | makespan_cycles | 252000 | 252288 |
| A old 3-candidate | case_018 | 4 | 1 | extra_traffic_bytes | 6119808 | 5948288 |
| A old 3-candidate | case_018 | 3 | 2 | makespan_cycles | 335064 | 340246 |
| A old 3-candidate | case_018 | 3 | 2 | extra_traffic_bytes | 3729408 | 3903104 |
| A old 3-candidate | case_018 | 4 | 2 | makespan_cycles | 254139 | 254573 |
| A old 3-candidate | case_018 | 4 | 2 | extra_traffic_bytes | 3689472 | 3851648 |
| A old 3-candidate | case_018 | 3 | 3 | makespan_cycles | 333713 | 338565 |
| A old 3-candidate | case_018 | 3 | 3 | extra_traffic_bytes | 3729408 | 3903104 |
| A old 3-candidate | case_018 | 3 | 3 | cache_hit_rate | 0.5937733229813431 | 0.5015237367396328 |
| A old 3-candidate | case_018 | 4 | 3 | makespan_cycles | 251447 | 252432 |
| A old 3-candidate | case_018 | 4 | 3 | extra_traffic_bytes | 3689472 | 3851648 |
| A old 3-candidate | case_018 | 4 | 3 | cache_hit_rate | 0.6046601444737175 | 0.5878472750302889 |
| A old 3-candidate | case_019 | 2 | 1 | makespan_cycles | 40352 | 40413 |
| A old 3-candidate | case_019 | 3 | 1 | makespan_cycles | 27231 | 28102 |
| A old 3-candidate | case_019 | 3 | 1 | extra_traffic_bytes | 106560 | 27168 |
| A old 3-candidate | case_019 | 4 | 1 | makespan_cycles | 21674 | 22230 |
| A old 3-candidate | case_019 | 4 | 1 | extra_traffic_bytes | 114240 | 111648 |
| A old 3-candidate | case_019 | 5 | 1 | makespan_cycles | 17692 | 26863 |
| A old 3-candidate | case_019 | 5 | 1 | extra_traffic_bytes | 247924 | 173664 |
| A old 3-candidate | case_019 | 3 | 2 | makespan_cycles | 27151 | 28102 |
| A old 3-candidate | case_019 | 3 | 2 | extra_traffic_bytes | 54336 | 27168 |
| A old 3-candidate | case_019 | 4 | 2 | makespan_cycles | 20970 | 21016 |
| A old 3-candidate | case_019 | 4 | 2 | extra_traffic_bytes | 57408 | 84000 |
| A old 3-candidate | case_019 | 5 | 2 | makespan_cycles | 17976 | 26074 |
| A old 3-candidate | case_019 | 5 | 2 | extra_traffic_bytes | 119408 | 106080 |
| A old 3-candidate | case_019 | 3 | 3 | makespan_cycles | 27151 | 28102 |
| A old 3-candidate | case_019 | 3 | 3 | extra_traffic_bytes | 54336 | 27168 |
| A old 3-candidate | case_019 | 3 | 3 | cache_hit_rate | 0.16247409969690224 | 0.05224299970933049 |
| A old 3-candidate | case_019 | 4 | 3 | makespan_cycles | 20970 | 21016 |
| A old 3-candidate | case_019 | 4 | 3 | extra_traffic_bytes | 57408 | 84000 |
| A old 3-candidate | case_019 | 4 | 3 | cache_hit_rate | 0.23109508174410098 | 0.21531736691681058 |
| A old 3-candidate | case_019 | 5 | 3 | makespan_cycles | 17976 | 26074 |
| A old 3-candidate | case_019 | 5 | 3 | extra_traffic_bytes | 119408 | 106080 |
| A old 3-candidate | case_019 | 5 | 3 | cache_hit_rate | 0.19242372534298 | 0.2282253655390913 |
| A old 3-candidate | case_020 | 4 | 1 | makespan_cycles | 133635 | 133649 |
| A old 3-candidate | case_020 | 5 | 1 | makespan_cycles | 107104 | 107166 |
| A old 3-candidate | case_020 | 4 | 2 | makespan_cycles | 133635 | 133649 |
| A old 3-candidate | case_020 | 5 | 2 | makespan_cycles | 107104 | 107166 |
| A old 3-candidate | case_020 | 4 | 3 | makespan_cycles | 133635 | 133649 |
| A old 3-candidate | case_020 | 5 | 3 | makespan_cycles | 107104 | 107166 |
| A old 3-candidate | case_021 | 2 | 1 | makespan_cycles | 3119000 | 3129745 |
| A old 3-candidate | case_021 | 2 | 1 | extra_traffic_bytes | 7143424 | 7032832 |
| A old 3-candidate | case_021 | 3 | 1 | makespan_cycles | 2098853 | 2113906 |
| A old 3-candidate | case_021 | 3 | 1 | extra_traffic_bytes | 9861120 | 8439808 |
| A old 3-candidate | case_021 | 4 | 1 | makespan_cycles | 1555172 | 1561630 |
| A old 3-candidate | case_021 | 4 | 1 | extra_traffic_bytes | 12544000 | 9959424 |
| A old 3-candidate | case_021 | 5 | 1 | makespan_cycles | 1243902 | 1253282 |
| A old 3-candidate | case_021 | 5 | 1 | extra_traffic_bytes | 12032000 | 11520000 |
| A old 3-candidate | case_021 | 2 | 2 | makespan_cycles | 3139935 | 3151705 |
| A old 3-candidate | case_021 | 2 | 2 | extra_traffic_bytes | 7796736 | 6893568 |
| A old 3-candidate | case_021 | 3 | 2 | makespan_cycles | 2117524 | 2123191 |
| A old 3-candidate | case_021 | 3 | 2 | extra_traffic_bytes | 6389760 | 8265728 |
| A old 3-candidate | case_021 | 4 | 2 | makespan_cycles | 1570045 | 1570119 |
| A old 3-candidate | case_021 | 4 | 2 | extra_traffic_bytes | 6989824 | 7032832 |
| A old 3-candidate | case_021 | 2 | 3 | makespan_cycles | 3139732 | 3150850 |
| A old 3-candidate | case_021 | 2 | 3 | extra_traffic_bytes | 7796736 | 6893568 |
| A old 3-candidate | case_021 | 2 | 3 | cache_hit_rate | 0.2677022392576155 | 0.3697962798937112 |
| A old 3-candidate | case_021 | 3 | 3 | makespan_cycles | 2117177 | 2121474 |
| A old 3-candidate | case_021 | 3 | 3 | extra_traffic_bytes | 6389760 | 8265728 |
| A old 3-candidate | case_021 | 3 | 3 | cache_hit_rate | 0.5559718969555035 | 0.3661781720015426 |
| A old 3-candidate | case_021 | 4 | 3 | makespan_cycles | 1569812 | 1569557 |
| A old 3-candidate | case_021 | 4 | 3 | extra_traffic_bytes | 6989824 | 7032832 |
| A old 3-candidate | case_021 | 4 | 3 | cache_hit_rate | 0.5439403900942362 | 0.5342495636998255 |
| A old 3-candidate | case_022 | 2 | 1 | makespan_cycles | 28399 | 28494 |
| A old 3-candidate | case_022 | 2 | 1 | extra_traffic_bytes | 20736 | 6912 |
| A old 3-candidate | case_022 | 3 | 1 | makespan_cycles | 19087 | 19202 |
| A old 3-candidate | case_022 | 3 | 1 | extra_traffic_bytes | 13824 | 20736 |
| A old 3-candidate | case_022 | 4 | 1 | makespan_cycles | 14335 | 14707 |
| A old 3-candidate | case_022 | 5 | 1 | makespan_cycles | 11927 | 12044 |
| A old 3-candidate | case_022 | 2 | 2 | makespan_cycles | 28261 | 28375 |
| A old 3-candidate | case_022 | 3 | 2 | makespan_cycles | 18951 | 19065 |
| A old 3-candidate | case_022 | 4 | 2 | makespan_cycles | 14335 | 14535 |
| A old 3-candidate | case_022 | 5 | 2 | makespan_cycles | 11635 | 12044 |
| A old 3-candidate | case_022 | 5 | 2 | extra_traffic_bytes | 31000 | 13824 |
| A old 3-candidate | case_022 | 2 | 3 | makespan_cycles | 28261 | 28375 |
| A old 3-candidate | case_022 | 3 | 3 | makespan_cycles | 18951 | 19065 |
| A old 3-candidate | case_022 | 3 | 3 | cache_hit_rate | 0.0506676518710086 | 0.060801182245210326 |
| A old 3-candidate | case_022 | 4 | 3 | makespan_cycles | 14335 | 14535 |
| A old 3-candidate | case_022 | 5 | 3 | makespan_cycles | 11635 | 12044 |
| A old 3-candidate | case_022 | 5 | 3 | extra_traffic_bytes | 31000 | 13824 |
| A old 3-candidate | case_022 | 5 | 3 | cache_hit_rate | 0.10783223189164431 | 0.060801182245210326 |
| A old 3-candidate | case_023 | 2 | 1 | makespan_cycles | 60200 | 60422 |
| A old 3-candidate | case_023 | 2 | 1 | extra_traffic_bytes | 280704 | 206976 |
| A old 3-candidate | case_023 | 3 | 1 | makespan_cycles | 39332 | 41386 |
| A old 3-candidate | case_023 | 5 | 1 | makespan_cycles | 24970 | 26512 |
| A old 3-candidate | case_023 | 5 | 1 | extra_traffic_bytes | 270336 | 147456 |
| A old 3-candidate | case_023 | 2 | 2 | makespan_cycles | 60050 | 60212 |
| A old 3-candidate | case_023 | 2 | 2 | extra_traffic_bytes | 84384 | 122880 |
| A old 3-candidate | case_023 | 3 | 2 | makespan_cycles | 38988 | 41237 |
| A old 3-candidate | case_023 | 5 | 2 | makespan_cycles | 24970 | 25724 |
| A old 3-candidate | case_023 | 5 | 2 | extra_traffic_bytes | 270336 | 280992 |
| A old 3-candidate | case_023 | 2 | 3 | makespan_cycles | 60050 | 60212 |
| A old 3-candidate | case_023 | 2 | 3 | extra_traffic_bytes | 84384 | 122880 |
| A old 3-candidate | case_023 | 2 | 3 | cache_hit_rate | 0.1627445005457989 | 0.22060962079130775 |
| A old 3-candidate | case_023 | 3 | 3 | makespan_cycles | 38988 | 41237 |
| A old 3-candidate | case_023 | 3 | 3 | cache_hit_rate | 0.26661891456315273 | 0.14206701286941714 |
| A old 3-candidate | case_023 | 5 | 3 | makespan_cycles | 24970 | 25724 |
| A old 3-candidate | case_023 | 5 | 3 | extra_traffic_bytes | 270336 | 280992 |
| A old 3-candidate | case_023 | 5 | 3 | cache_hit_rate | 0.34886394930570735 | 0.1523673148616864 |
| A old 3-candidate | case_024 | 4 | 1 | makespan_cycles | 2557904 | 2560428 |
| A old 3-candidate | case_024 | 4 | 1 | extra_traffic_bytes | 1572904 | 3145804 |
| A old 3-candidate | case_024 | 5 | 1 | makespan_cycles | 2557917 | 2559191 |
| A old 3-candidate | case_024 | 5 | 1 | extra_traffic_bytes | 1572900 | 2359356 |
| A old 3-candidate | case_026 | 3 | 1 | makespan_cycles | 40086 | 41510 |
| A old 3-candidate | case_026 | 3 | 1 | extra_traffic_bytes | 816124 | 94080 |
| A old 3-candidate | case_026 | 4 | 1 | makespan_cycles | 41065 | 47626 |
| A old 3-candidate | case_026 | 4 | 1 | extra_traffic_bytes | 607216 | 730468 |
| A old 3-candidate | case_026 | 2 | 2 | makespan_cycles | 47643 | 48233 |
| A old 3-candidate | case_026 | 3 | 2 | makespan_cycles | 38433 | 41510 |
| A old 3-candidate | case_026 | 3 | 2 | extra_traffic_bytes | 160916 | 94080 |
| A old 3-candidate | case_026 | 4 | 2 | makespan_cycles | 39668 | 46529 |
| A old 3-candidate | case_026 | 4 | 2 | extra_traffic_bytes | 162500 | 318380 |
| A old 3-candidate | case_026 | 2 | 3 | makespan_cycles | 47643 | 48233 |
| A old 3-candidate | case_026 | 3 | 3 | makespan_cycles | 38433 | 41510 |
| A old 3-candidate | case_026 | 3 | 3 | extra_traffic_bytes | 160916 | 94080 |
| A old 3-candidate | case_026 | 3 | 3 | cache_hit_rate | 0.24763311788242537 | 0.1613816243142825 |
| A old 3-candidate | case_026 | 4 | 3 | makespan_cycles | 39668 | 46525 |
| A old 3-candidate | case_026 | 4 | 3 | extra_traffic_bytes | 162500 | 318380 |
| A old 3-candidate | case_026 | 4 | 3 | cache_hit_rate | 0.21998698156540536 | 0.19189852092262716 |
| A old 3-candidate | case_027 | 3 | 1 | makespan_cycles | 755227 | 857941 |
| A old 3-candidate | case_027 | 3 | 1 | extra_traffic_bytes | 4589568 | 2992128 |
| A old 3-candidate | case_027 | 4 | 1 | extra_traffic_bytes | 3041280 | 3317760 |
| A old 3-candidate | case_027 | 5 | 1 | makespan_cycles | 472886 | 895260 |
| A old 3-candidate | case_027 | 5 | 1 | extra_traffic_bytes | 8462336 | 4941824 |
| A old 3-candidate | case_027 | 2 | 2 | makespan_cycles | 1122899 | 1124837 |
| A old 3-candidate | case_027 | 2 | 2 | extra_traffic_bytes | 1609728 | 1978368 |
| A old 3-candidate | case_027 | 3 | 2 | makespan_cycles | 765445 | 857941 |
| A old 3-candidate | case_027 | 3 | 2 | extra_traffic_bytes | 3059712 | 2992128 |
| A old 3-candidate | case_027 | 4 | 2 | extra_traffic_bytes | 3041280 | 3317760 |
| A old 3-candidate | case_027 | 5 | 2 | makespan_cycles | 494011 | 936183 |
| A old 3-candidate | case_027 | 5 | 2 | extra_traffic_bytes | 6090752 | 3008512 |
| A old 3-candidate | case_027 | 2 | 3 | makespan_cycles | 1122778 | 1124638 |
| A old 3-candidate | case_027 | 2 | 3 | extra_traffic_bytes | 1609728 | 1978368 |
| A old 3-candidate | case_027 | 2 | 3 | cache_hit_rate | 0.18149466192170818 | 0.3553054662379421 |
| A old 3-candidate | case_027 | 3 | 3 | makespan_cycles | 765118 | 855664 |
| A old 3-candidate | case_027 | 3 | 3 | extra_traffic_bytes | 3059712 | 2992128 |
| A old 3-candidate | case_027 | 3 | 3 | cache_hit_rate | 0.4604377104377104 | 0.33883947479881404 |
| A old 3-candidate | case_027 | 4 | 3 | extra_traffic_bytes | 3041280 | 3317760 |
| A old 3-candidate | case_027 | 4 | 3 | cache_hit_rate | 0.48553459119496856 | 0.40555555555555556 |
| A old 3-candidate | case_027 | 5 | 3 | makespan_cycles | 492257 | 934412 |
| A old 3-candidate | case_027 | 5 | 3 | extra_traffic_bytes | 6090752 | 3008512 |
| A old 3-candidate | case_027 | 5 | 3 | cache_hit_rate | 0.30579531442663377 | 0.3559609673313534 |
| A old 3-candidate | case_028 | 3 | 1 | makespan_cycles | 15035856 | 15132314 |
| A old 3-candidate | case_028 | 3 | 1 | extra_traffic_bytes | 337692672 | 334089216 |
| A old 3-candidate | case_028 | 4 | 2 | makespan_cycles | 12329804 | 13608312 |
| A old 3-candidate | case_028 | 4 | 2 | extra_traffic_bytes | 281284320 | 277760640 |
| A old 3-candidate | case_028 | 5 | 2 | makespan_cycles | 10667109 | 11491035 |
| A old 3-candidate | case_028 | 5 | 2 | extra_traffic_bytes | 281427072 | 277818912 |
| A old 3-candidate | case_028 | 4 | 3 | makespan_cycles | 12658078 | 13585418 |
| A old 3-candidate | case_028 | 4 | 3 | extra_traffic_bytes | 281284320 | 277760640 |
| A old 3-candidate | case_028 | 4 | 3 | cache_hit_rate | 0.1389214997559146 | 0.0026682384304864775 |
| A old 3-candidate | case_028 | 5 | 3 | makespan_cycles | 10124775 | 11450794 |
| A old 3-candidate | case_028 | 5 | 3 | extra_traffic_bytes | 281427072 | 277818912 |
| A old 3-candidate | case_028 | 5 | 3 | cache_hit_rate | 0.28967314532071275 | 0.010627459809132753 |
| A old 3-candidate | case_029 | 4 | 1 | makespan_cycles | 11337 | 12289 |
| A old 3-candidate | case_029 | 4 | 1 | extra_traffic_bytes | 124994 | 57372 |
| A old 3-candidate | case_029 | 2 | 2 | makespan_cycles | 19216 | 19393 |
| A old 3-candidate | case_029 | 2 | 2 | extra_traffic_bytes | 73754 | 24590 |
| A old 3-candidate | case_029 | 4 | 2 | makespan_cycles | 10322 | 10855 |
| A old 3-candidate | case_029 | 4 | 2 | extra_traffic_bytes | 122934 | 92238 |
| A old 3-candidate | case_029 | 5 | 2 | makespan_cycles | 8887 | 10431 |
| A old 3-candidate | case_029 | 5 | 2 | extra_traffic_bytes | 16396 | 49164 |
| A old 3-candidate | case_029 | 2 | 3 | makespan_cycles | 19216 | 19393 |
| A old 3-candidate | case_029 | 2 | 3 | extra_traffic_bytes | 73754 | 24590 |
| A old 3-candidate | case_029 | 2 | 3 | cache_hit_rate | 0.09270465624474701 | 0.029848027859130714 |
| A old 3-candidate | case_029 | 4 | 3 | makespan_cycles | 10322 | 10426 |
| A old 3-candidate | case_029 | 4 | 3 | extra_traffic_bytes | 122934 | 92238 |
| A old 3-candidate | case_029 | 4 | 3 | cache_hit_rate | 0.13527202563484134 | 0.1304084206441599 |
| A old 3-candidate | case_029 | 5 | 3 | makespan_cycles | 8887 | 10431 |
| A old 3-candidate | case_029 | 5 | 3 | extra_traffic_bytes | 16396 | 49164 |
| A old 3-candidate | case_029 | 5 | 3 | cache_hit_rate | 0.05969605571826143 | 0.0 |
| A old 3-candidate | case_030 | 3 | 1 | makespan_cycles | 930502 | 933099 |
| A old 3-candidate | case_030 | 3 | 1 | extra_traffic_bytes | 12285952 | 10675712 |
| A old 3-candidate | case_030 | 5 | 1 | makespan_cycles | 559146 | 560495 |
| A old 3-candidate | case_030 | 5 | 1 | extra_traffic_bytes | 13308928 | 13615104 |
| A old 3-candidate | case_030 | 3 | 2 | makespan_cycles | 931754 | 933762 |
| A old 3-candidate | case_030 | 3 | 2 | extra_traffic_bytes | 8598528 | 8150016 |
| A old 3-candidate | case_030 | 4 | 2 | makespan_cycles | 699433 | 700713 |
| A old 3-candidate | case_030 | 4 | 2 | extra_traffic_bytes | 9180160 | 9427968 |
| A old 3-candidate | case_030 | 5 | 2 | makespan_cycles | 559349 | 560647 |
| A old 3-candidate | case_030 | 5 | 2 | extra_traffic_bytes | 10025984 | 10333184 |
| A old 3-candidate | case_030 | 3 | 3 | makespan_cycles | 931427 | 933439 |
| A old 3-candidate | case_030 | 3 | 3 | extra_traffic_bytes | 8598528 | 8150016 |
| A old 3-candidate | case_030 | 3 | 3 | cache_hit_rate | 0.4719582634618968 | 0.496989121989122 |
| A old 3-candidate | case_030 | 4 | 3 | makespan_cycles | 699230 | 700294 |
| A old 3-candidate | case_030 | 4 | 3 | extra_traffic_bytes | 9180160 | 9427968 |
| A old 3-candidate | case_030 | 4 | 3 | cache_hit_rate | 0.513050787471244 | 0.5323111573111573 |
| A old 3-candidate | case_030 | 5 | 3 | makespan_cycles | 559065 | 560286 |
| A old 3-candidate | case_030 | 5 | 3 | extra_traffic_bytes | 10025984 | 10333184 |
| A old 3-candidate | case_030 | 5 | 3 | cache_hit_rate | 0.4458278364116095 | 0.5495654972642421 |
| A old 3-candidate | case_031 | 2 | 1 | makespan_cycles | 703386 | 709228 |
| A old 3-candidate | case_031 | 2 | 1 | extra_traffic_bytes | 4999680 | 5908992 |
| A old 3-candidate | case_031 | 3 | 1 | makespan_cycles | 467394 | 472205 |
| A old 3-candidate | case_031 | 3 | 1 | extra_traffic_bytes | 7464960 | 7683072 |
| A old 3-candidate | case_031 | 4 | 1 | makespan_cycles | 353203 | 362688 |
| A old 3-candidate | case_031 | 4 | 1 | extra_traffic_bytes | 7581696 | 5908992 |
| A old 3-candidate | case_031 | 2 | 2 | makespan_cycles | 704028 | 714931 |
| A old 3-candidate | case_031 | 2 | 2 | extra_traffic_bytes | 5031936 | 5250048 |
| A old 3-candidate | case_031 | 4 | 2 | makespan_cycles | 353891 | 362688 |
| A old 3-candidate | case_031 | 4 | 2 | extra_traffic_bytes | 4999680 | 5908992 |
| A old 3-candidate | case_031 | 2 | 3 | makespan_cycles | 703252 | 713874 |
| A old 3-candidate | case_031 | 2 | 3 | extra_traffic_bytes | 5031936 | 5250048 |
| A old 3-candidate | case_031 | 2 | 3 | cache_hit_rate | 0.37800030928023615 | 0.4404586604631044 |
| A old 3-candidate | case_031 | 4 | 3 | makespan_cycles | 353142 | 362398 |
| A old 3-candidate | case_031 | 4 | 3 | extra_traffic_bytes | 4999680 | 5908992 |
| A old 3-candidate | case_031 | 4 | 3 | cache_hit_rate | 0.4233112951492797 | 0.3283100719413794 |
| A old 3-candidate | case_032 | 2 | 1 | makespan_cycles | 19231 | 20821 |
| A old 3-candidate | case_032 | 2 | 1 | extra_traffic_bytes | 61516 | 18432 |
| A old 3-candidate | case_032 | 3 | 1 | makespan_cycles | 13616 | 14217 |
| A old 3-candidate | case_032 | 3 | 1 | extra_traffic_bytes | 51276 | 61516 |
| A old 3-candidate | case_032 | 4 | 1 | makespan_cycles | 10959 | 11043 |
| A old 3-candidate | case_032 | 4 | 1 | extra_traffic_bytes | 12360 | 18432 |
| A old 3-candidate | case_032 | 5 | 1 | makespan_cycles | 10451 | 10495 |
| A old 3-candidate | case_032 | 5 | 1 | extra_traffic_bytes | 114898 | 12360 |
| A old 3-candidate | case_032 | 2 | 2 | makespan_cycles | 19998 | 20685 |
| A old 3-candidate | case_032 | 2 | 2 | extra_traffic_bytes | 6216 | 6144 |
| A old 3-candidate | case_032 | 3 | 2 | makespan_cycles | 13480 | 14004 |
| A old 3-candidate | case_032 | 3 | 2 | extra_traffic_bytes | 12288 | 12360 |
| A old 3-candidate | case_032 | 4 | 2 | makespan_cycles | 10658 | 11043 |
| A old 3-candidate | case_032 | 4 | 2 | extra_traffic_bytes | 22552 | 18432 |
| A old 3-candidate | case_032 | 5 | 2 | makespan_cycles | 10182 | 10495 |
| A old 3-candidate | case_032 | 5 | 2 | extra_traffic_bytes | 47280 | 12360 |
| A old 3-candidate | case_032 | 2 | 3 | makespan_cycles | 19998 | 20685 |
| A old 3-candidate | case_032 | 2 | 3 | extra_traffic_bytes | 6216 | 6144 |
| A old 3-candidate | case_032 | 2 | 3 | cache_hit_rate | 0.0217820949497498 | 0.02153522607781283 |
| A old 3-candidate | case_032 | 3 | 3 | makespan_cycles | 13480 | 14004 |
| A old 3-candidate | case_032 | 3 | 3 | extra_traffic_bytes | 12288 | 12360 |
| A old 3-candidate | case_032 | 3 | 3 | cache_hit_rate | 0.04216247375138963 | 0.04239904499238464 |
| A old 3-candidate | case_032 | 4 | 3 | makespan_cycles | 10649 | 11043 |
| A old 3-candidate | case_032 | 4 | 3 | extra_traffic_bytes | 22552 | 18432 |
| A old 3-candidate | case_032 | 4 | 3 | cache_hit_rate | 0.07467119219346627 | 0.02064599379007218 |
| A old 3-candidate | case_032 | 5 | 3 | makespan_cycles | 10182 | 10478 |
| A old 3-candidate | case_032 | 5 | 3 | extra_traffic_bytes | 47280 | 12360 |
| A old 3-candidate | case_032 | 5 | 3 | cache_hit_rate | 0.1447460327185834 | 0.04239904499238464 |
| A old 3-candidate | case_033 | 2 | 1 | makespan_cycles | 877639 | 882636 |
| A old 3-candidate | case_033 | 2 | 1 | extra_traffic_bytes | 7389216 | 6781440 |
| A old 3-candidate | case_033 | 4 | 1 | makespan_cycles | 441747 | 442110 |
| A old 3-candidate | case_033 | 4 | 1 | extra_traffic_bytes | 7534656 | 7750176 |
| A old 3-candidate | case_033 | 5 | 1 | makespan_cycles | 352398 | 358823 |
| A old 3-candidate | case_033 | 5 | 1 | extra_traffic_bytes | 9319488 | 7673376 |
| A old 3-candidate | case_033 | 2 | 2 | makespan_cycles | 883867 | 885097 |
| A old 3-candidate | case_033 | 2 | 2 | extra_traffic_bytes | 6005280 | 6315552 |
| A old 3-candidate | case_033 | 3 | 2 | makespan_cycles | 589067 | 589153 |
| A old 3-candidate | case_033 | 3 | 2 | extra_traffic_bytes | 6530592 | 6754368 |
| A old 3-candidate | case_033 | 4 | 2 | makespan_cycles | 442923 | 451059 |
| A old 3-candidate | case_033 | 4 | 2 | extra_traffic_bytes | 6673408 | 6781440 |
| A old 3-candidate | case_033 | 2 | 3 | makespan_cycles | 883661 | 883092 |
| A old 3-candidate | case_033 | 2 | 3 | extra_traffic_bytes | 6005280 | 6315552 |
| A old 3-candidate | case_033 | 2 | 3 | cache_hit_rate | 0.30904358556033823 | 0.2992944955356289 |
| A old 3-candidate | case_033 | 3 | 3 | makespan_cycles | 588583 | 589065 |
| A old 3-candidate | case_033 | 3 | 3 | extra_traffic_bytes | 6530592 | 6754368 |
| A old 3-candidate | case_033 | 3 | 3 | cache_hit_rate | 0.257243453758919 | 0.35936750840717435 |
| A old 3-candidate | case_033 | 4 | 3 | makespan_cycles | 442968 | 450966 |
| A old 3-candidate | case_033 | 4 | 3 | extra_traffic_bytes | 6673408 | 6781440 |
| A old 3-candidate | case_033 | 4 | 3 | cache_hit_rate | 0.2855751808184387 | 0.29683795708833305 |
| A old 3-candidate | case_034 | 2 | 1 | makespan_cycles | 412069 | 416709 |
| A old 3-candidate | case_034 | 2 | 1 | extra_traffic_bytes | 3942400 | 2888192 |
| A old 3-candidate | case_034 | 3 | 1 | makespan_cycles | 272162 | 276427 |
| A old 3-candidate | case_034 | 3 | 1 | extra_traffic_bytes | 3618816 | 3942400 |
| A old 3-candidate | case_034 | 4 | 1 | makespan_cycles | 209365 | 212357 |
| A old 3-candidate | case_034 | 4 | 1 | extra_traffic_bytes | 5003776 | 4352512 |
| A old 3-candidate | case_034 | 5 | 1 | makespan_cycles | 168250 | 173469 |
| A old 3-candidate | case_034 | 5 | 1 | extra_traffic_bytes | 4588032 | 4382720 |
| A old 3-candidate | case_034 | 2 | 2 | makespan_cycles | 413943 | 419310 |
| A old 3-candidate | case_034 | 2 | 2 | extra_traffic_bytes | 2327040 | 1697280 |
| A old 3-candidate | case_034 | 3 | 2 | makespan_cycles | 275050 | 277540 |
| A old 3-candidate | case_034 | 3 | 2 | extra_traffic_bytes | 2322432 | 2561024 |
| A old 3-candidate | case_034 | 4 | 2 | makespan_cycles | 209563 | 211155 |
| A old 3-candidate | case_034 | 4 | 2 | extra_traffic_bytes | 2910720 | 3025920 |
| A old 3-candidate | case_034 | 2 | 3 | makespan_cycles | 413585 | 419208 |
| A old 3-candidate | case_034 | 2 | 3 | extra_traffic_bytes | 2327040 | 1697280 |
| A old 3-candidate | case_034 | 2 | 3 | cache_hit_rate | 0.2877276089727338 | 0.41245640219004825 |
| A old 3-candidate | case_034 | 3 | 3 | makespan_cycles | 275019 | 277540 |
| A old 3-candidate | case_034 | 3 | 3 | extra_traffic_bytes | 2322432 | 2561024 |
| A old 3-candidate | case_034 | 3 | 3 | cache_hit_rate | 0.33718638210887497 | 0.36636336895125976 |
| A old 3-candidate | case_034 | 4 | 3 | makespan_cycles | 209022 | 210941 |
| A old 3-candidate | case_034 | 4 | 3 | extra_traffic_bytes | 2910720 | 3025920 |
| A old 3-candidate | case_034 | 4 | 3 | cache_hit_rate | 0.3432597967443337 | 0.43625968355251055 |
| A old 3-candidate | case_035 | 2 | 1 | makespan_cycles | 100605 | 105111 |
| A old 3-candidate | case_035 | 2 | 1 | extra_traffic_bytes | 166654 | 93746 |
| A old 3-candidate | case_035 | 3 | 1 | makespan_cycles | 97060 | 100661 |
| A old 3-candidate | case_035 | 3 | 1 | extra_traffic_bytes | 371352 | 166654 |
| A old 3-candidate | case_035 | 4 | 1 | makespan_cycles | 96115 | 100079 |
| A old 3-candidate | case_035 | 4 | 1 | extra_traffic_bytes | 289268 | 93746 |
| A old 3-candidate | case_035 | 5 | 1 | makespan_cycles | 92193 | 97576 |
| A old 3-candidate | case_035 | 5 | 1 | extra_traffic_bytes | 328450 | 248056 |
| A old 3-candidate | case_035 | 2 | 2 | makespan_cycles | 100470 | 104810 |
| A old 3-candidate | case_035 | 2 | 2 | extra_traffic_bytes | 4002 | 1250 |
| A old 3-candidate | case_035 | 3 | 2 | makespan_cycles | 93264 | 100488 |
| A old 3-candidate | case_035 | 3 | 2 | extra_traffic_bytes | 47564 | 4036 |
| A old 3-candidate | case_035 | 4 | 2 | makespan_cycles | 95132 | 99985 |
| A old 3-candidate | case_035 | 4 | 2 | extra_traffic_bytes | 17000 | 7812 |
| A old 3-candidate | case_035 | 5 | 2 | makespan_cycles | 87801 | 94069 |
| A old 3-candidate | case_035 | 5 | 2 | extra_traffic_bytes | 85326 | 22952 |
| A old 3-candidate | case_035 | 2 | 3 | makespan_cycles | 100470 | 104810 |
| A old 3-candidate | case_035 | 2 | 3 | extra_traffic_bytes | 4002 | 1250 |
| A old 3-candidate | case_035 | 2 | 3 | cache_hit_rate | 8.523524928803498e-05 | 8.553028778426243e-05 |
| A old 3-candidate | case_035 | 3 | 3 | makespan_cycles | 93264 | 100488 |
| A old 3-candidate | case_035 | 3 | 3 | extra_traffic_bytes | 47564 | 4036 |
| A old 3-candidate | case_035 | 3 | 3 | cache_hit_rate | 0.04536921732988867 | 0.00017045596971899832 |
| A old 3-candidate | case_035 | 4 | 3 | makespan_cycles | 95132 | 99985 |
| A old 3-candidate | case_035 | 4 | 3 | extra_traffic_bytes | 17000 | 7812 |
| A old 3-candidate | case_035 | 4 | 3 | cache_hit_rate | 0.011556554027871112 | 0.011599466166569922 |
| A old 3-candidate | case_035 | 5 | 3 | makespan_cycles | 87801 | 94069 |
| A old 3-candidate | case_035 | 5 | 3 | extra_traffic_bytes | 85326 | 22952 |
| A old 3-candidate | case_035 | 5 | 3 | cache_hit_rate | 0.022201423698917377 | 0.006424432370156657 |
| A old 3-candidate | case_037 | 2 | 1 | extra_traffic_bytes | 491520 | 532480 |
| A old 3-candidate | case_037 | 5 | 1 | makespan_cycles | 43013 | 43328 |
| A old 3-candidate | case_037 | 5 | 1 | extra_traffic_bytes | 1187840 | 1392640 |
| A old 3-candidate | case_037 | 2 | 2 | extra_traffic_bytes | 491520 | 532480 |
| A old 3-candidate | case_037 | 5 | 2 | makespan_cycles | 43013 | 43328 |
| A old 3-candidate | case_037 | 5 | 2 | extra_traffic_bytes | 1187840 | 1392640 |
| A old 3-candidate | case_037 | 2 | 3 | extra_traffic_bytes | 491520 | 532480 |
| A old 3-candidate | case_037 | 2 | 3 | cache_hit_rate | 0.41 | 0.45576923076923076 |
| A old 3-candidate | case_037 | 5 | 3 | extra_traffic_bytes | 1187840 | 1392640 |
| A old 3-candidate | case_037 | 5 | 3 | cache_hit_rate | 0.44285714285714284 | 0.6297872340425532 |
| A old 3-candidate | case_038 | 2 | 1 | makespan_cycles | 676042 | 677654 |
| A old 3-candidate | case_038 | 2 | 1 | extra_traffic_bytes | 7515648 | 6531072 |
| A old 3-candidate | case_038 | 3 | 1 | makespan_cycles | 451430 | 453171 |
| A old 3-candidate | case_038 | 3 | 1 | extra_traffic_bytes | 10374144 | 8643072 |
| A old 3-candidate | case_038 | 4 | 1 | makespan_cycles | 337421 | 338543 |
| A old 3-candidate | case_038 | 4 | 1 | extra_traffic_bytes | 9987072 | 9455616 |
| A old 3-candidate | case_038 | 5 | 1 | makespan_cycles | 277065 | 277088 |
| A old 3-candidate | case_038 | 5 | 1 | extra_traffic_bytes | 8343552 | 8197632 |
| A old 3-candidate | case_038 | 3 | 2 | makespan_cycles | 451582 | 455230 |
| A old 3-candidate | case_038 | 3 | 2 | extra_traffic_bytes | 7859712 | 7182336 |
| A old 3-candidate | case_038 | 4 | 2 | makespan_cycles | 340412 | 341063 |
| A old 3-candidate | case_038 | 4 | 2 | extra_traffic_bytes | 8205312 | 7667712 |
| A old 3-candidate | case_038 | 5 | 2 | makespan_cycles | 277065 | 277088 |
| A old 3-candidate | case_038 | 5 | 2 | extra_traffic_bytes | 8343552 | 8197632 |
| A old 3-candidate | case_038 | 3 | 3 | makespan_cycles | 451490 | 453001 |
| A old 3-candidate | case_038 | 3 | 3 | extra_traffic_bytes | 7859712 | 7182336 |
| A old 3-candidate | case_038 | 3 | 3 | cache_hit_rate | 0.3258202525985483 | 0.34070580650670823 |
| A old 3-candidate | case_038 | 4 | 3 | makespan_cycles | 339777 | 340182 |
| A old 3-candidate | case_038 | 4 | 3 | extra_traffic_bytes | 8205312 | 7667712 |
| A old 3-candidate | case_038 | 4 | 3 | cache_hit_rate | 0.3405787259389201 | 0.39859999093882387 |
| A old 3-candidate | case_038 | 5 | 3 | makespan_cycles | 271624 | 274545 |
| A old 3-candidate | case_038 | 5 | 3 | extra_traffic_bytes | 8343552 | 8197632 |
| A old 3-candidate | case_038 | 5 | 3 | cache_hit_rate | 0.3215957395804547 | 0.31049391847154756 |
| A old 3-candidate | case_039 | 2 | 1 | makespan_cycles | 694925 | 696365 |
| A old 3-candidate | case_039 | 2 | 1 | extra_traffic_bytes | 15314944 | 13033472 |
| A old 3-candidate | case_039 | 3 | 2 | makespan_cycles | 485729 | 488730 |
| A old 3-candidate | case_039 | 3 | 2 | extra_traffic_bytes | 11325440 | 11722752 |
| A old 3-candidate | case_039 | 3 | 3 | makespan_cycles | 484128 | 486159 |
| A old 3-candidate | case_039 | 3 | 3 | extra_traffic_bytes | 11325440 | 11722752 |
| A old 3-candidate | case_039 | 3 | 3 | cache_hit_rate | 0.28857821155367974 | 0.22376543209876543 |
| A old 3-candidate | case_040 | 2 | 1 | makespan_cycles | 135082 | 137518 |
| A old 3-candidate | case_040 | 3 | 1 | makespan_cycles | 107139 | 117747 |
| A old 3-candidate | case_040 | 3 | 1 | extra_traffic_bytes | 743930 | 424514 |
| A old 3-candidate | case_040 | 4 | 1 | makespan_cycles | 99382 | 110412 |
| A old 3-candidate | case_040 | 4 | 1 | extra_traffic_bytes | 1215932 | 975698 |
| A old 3-candidate | case_040 | 5 | 1 | makespan_cycles | 105356 | 112320 |
| A old 3-candidate | case_040 | 5 | 1 | extra_traffic_bytes | 1033456 | 949276 |
| A old 3-candidate | case_040 | 2 | 2 | makespan_cycles | 132130 | 137518 |
| A old 3-candidate | case_040 | 2 | 2 | extra_traffic_bytes | 12312 | 12288 |
| A old 3-candidate | case_040 | 3 | 2 | makespan_cycles | 105912 | 116121 |
| A old 3-candidate | case_040 | 3 | 2 | extra_traffic_bytes | 46168 | 89424 |
| A old 3-candidate | case_040 | 4 | 2 | makespan_cycles | 94030 | 109230 |
| A old 3-candidate | case_040 | 4 | 2 | extra_traffic_bytes | 234592 | 115634 |
| A old 3-candidate | case_040 | 5 | 2 | makespan_cycles | 103195 | 112456 |
| A old 3-candidate | case_040 | 5 | 2 | extra_traffic_bytes | 252080 | 96924 |
| A old 3-candidate | case_040 | 2 | 3 | makespan_cycles | 132130 | 137492 |
| A old 3-candidate | case_040 | 2 | 3 | extra_traffic_bytes | 12312 | 12288 |
| A old 3-candidate | case_040 | 2 | 3 | cache_hit_rate | 0.013306276083571383 | 0.013306448993028408 |
| A old 3-candidate | case_040 | 3 | 3 | makespan_cycles | 105912 | 116121 |
| A old 3-candidate | case_040 | 3 | 3 | extra_traffic_bytes | 46168 | 89424 |
| A old 3-candidate | case_040 | 3 | 3 | cache_hit_rate | 0.008802329100542633 | 0.06284350124025227 |
| A old 3-candidate | case_040 | 4 | 3 | makespan_cycles | 94021 | 109223 |
| A old 3-candidate | case_040 | 4 | 3 | extra_traffic_bytes | 234592 | 115634 |
| A old 3-candidate | case_040 | 4 | 3 | cache_hit_rate | 0.11280558853374387 | 0.10803069353327086 |
| A old 3-candidate | case_040 | 5 | 3 | makespan_cycles | 103186 | 112432 |
| A old 3-candidate | case_040 | 5 | 3 | extra_traffic_bytes | 252080 | 96924 |
| A old 3-candidate | case_040 | 5 | 3 | cache_hit_rate | 0.1745523283852141 | 0.08622765454013576 |
| A old 3-candidate | case_041 | 3 | 1 | makespan_cycles | 1982517 | 1993930 |
| A old 3-candidate | case_041 | 3 | 1 | extra_traffic_bytes | 37364736 | 33884160 |
| A old 3-candidate | case_041 | 4 | 1 | makespan_cycles | 1492544 | 1498591 |
| A old 3-candidate | case_041 | 4 | 1 | extra_traffic_bytes | 38648832 | 38565888 |
| A old 3-candidate | case_041 | 2 | 2 | makespan_cycles | 2985027 | 2995740 |
| A old 3-candidate | case_041 | 2 | 2 | extra_traffic_bytes | 32415744 | 32126976 |
| A old 3-candidate | case_041 | 3 | 2 | makespan_cycles | 1989201 | 1993930 |
| A old 3-candidate | case_041 | 3 | 2 | extra_traffic_bytes | 34560000 | 33884160 |
| A old 3-candidate | case_041 | 4 | 2 | makespan_cycles | 1496190 | 1499081 |
| A old 3-candidate | case_041 | 4 | 2 | extra_traffic_bytes | 34633728 | 35297280 |
| A old 3-candidate | case_041 | 2 | 3 | makespan_cycles | 2980350 | 2991531 |
| A old 3-candidate | case_041 | 2 | 3 | extra_traffic_bytes | 32415744 | 32126976 |
| A old 3-candidate | case_041 | 2 | 3 | cache_hit_rate | 0.18605607169283894 | 0.1927251636423896 |
| A old 3-candidate | case_041 | 3 | 3 | makespan_cycles | 1987041 | 1992542 |
| A old 3-candidate | case_041 | 3 | 3 | extra_traffic_bytes | 34560000 | 33884160 |
| A old 3-candidate | case_041 | 3 | 3 | cache_hit_rate | 0.20379441723038644 | 0.22142235582627956 |
| A old 3-candidate | case_041 | 4 | 3 | makespan_cycles | 1493262 | 1493518 |
| A old 3-candidate | case_041 | 4 | 3 | extra_traffic_bytes | 34633728 | 35297280 |
| A old 3-candidate | case_041 | 4 | 3 | cache_hit_rate | 0.2564221963523477 | 0.24822532631096864 |
| A old 3-candidate | case_042 | 2 | 1 | makespan_cycles | 832002 | 833786 |
| A old 3-candidate | case_042 | 2 | 1 | extra_traffic_bytes | 8786208 | 8282688 |
| A old 3-candidate | case_042 | 3 | 1 | makespan_cycles | 551079 | 563120 |
| A old 3-candidate | case_042 | 3 | 1 | extra_traffic_bytes | 10752576 | 9219648 |
| A old 3-candidate | case_042 | 4 | 1 | makespan_cycles | 414919 | 423952 |
| A old 3-candidate | case_042 | 4 | 1 | extra_traffic_bytes | 10150176 | 8282688 |
| A old 3-candidate | case_042 | 5 | 1 | makespan_cycles | 333530 | 343111 |
| A old 3-candidate | case_042 | 5 | 1 | extra_traffic_bytes | 11256096 | 8820000 |
| A old 3-candidate | case_042 | 2 | 2 | makespan_cycles | 841646 | 847193 |
| A old 3-candidate | case_042 | 2 | 2 | extra_traffic_bytes | 7357728 | 8267328 |
| A old 3-candidate | case_042 | 3 | 2 | makespan_cycles | 561887 | 568113 |
| A old 3-candidate | case_042 | 3 | 2 | extra_traffic_bytes | 8202528 | 7287072 |
| A old 3-candidate | case_042 | 4 | 2 | makespan_cycles | 421944 | 423952 |
| A old 3-candidate | case_042 | 4 | 2 | extra_traffic_bytes | 8045568 | 8282688 |
| A old 3-candidate | case_042 | 5 | 2 | makespan_cycles | 335527 | 343111 |
| A old 3-candidate | case_042 | 5 | 2 | extra_traffic_bytes | 9068832 | 8820000 |
| A old 3-candidate | case_042 | 2 | 3 | makespan_cycles | 839810 | 843261 |
| A old 3-candidate | case_042 | 2 | 3 | extra_traffic_bytes | 7357728 | 8267328 |
| A old 3-candidate | case_042 | 2 | 3 | cache_hit_rate | 0.3709983213192456 | 0.38577813896789925 |
| A old 3-candidate | case_042 | 3 | 3 | makespan_cycles | 558868 | 566395 |
| A old 3-candidate | case_042 | 3 | 3 | extra_traffic_bytes | 8202528 | 7287072 |
| A old 3-candidate | case_042 | 3 | 3 | cache_hit_rate | 0.41750704097392566 | 0.31419221357948557 |
| A old 3-candidate | case_042 | 4 | 3 | makespan_cycles | 418555 | 420156 |
| A old 3-candidate | case_042 | 4 | 3 | extra_traffic_bytes | 8045568 | 8282688 |
| A old 3-candidate | case_042 | 4 | 3 | cache_hit_rate | 0.3919029833540831 | 0.41612190613588207 |
| A old 3-candidate | case_042 | 5 | 3 | makespan_cycles | 335319 | 340901 |
| A old 3-candidate | case_042 | 5 | 3 | extra_traffic_bytes | 9068832 | 8820000 |
| A old 3-candidate | case_042 | 5 | 3 | cache_hit_rate | 0.46836112650511363 | 0.5043261059895967 |
| A old 3-candidate | case_043 | 2 | 1 | makespan_cycles | 350079 | 352592 |
| A old 3-candidate | case_043 | 3 | 1 | makespan_cycles | 260182 | 299608 |
| A old 3-candidate | case_043 | 3 | 1 | extra_traffic_bytes | 2830078 | 2012196 |
| A old 3-candidate | case_043 | 4 | 1 | makespan_cycles | 247497 | 267976 |
| A old 3-candidate | case_043 | 4 | 1 | extra_traffic_bytes | 2655436 | 2767554 |
| A old 3-candidate | case_043 | 5 | 1 | makespan_cycles | 239046 | 242132 |
| A old 3-candidate | case_043 | 5 | 1 | extra_traffic_bytes | 2377390 | 2269582 |
| A old 3-candidate | case_043 | 2 | 2 | makespan_cycles | 349268 | 352592 |
| A old 3-candidate | case_043 | 2 | 2 | extra_traffic_bytes | 513154 | 460800 |
| A old 3-candidate | case_043 | 3 | 2 | makespan_cycles | 257642 | 300442 |
| A old 3-candidate | case_043 | 3 | 2 | extra_traffic_bytes | 488188 | 1022428 |
| A old 3-candidate | case_043 | 4 | 2 | makespan_cycles | 242308 | 267478 |
| A old 3-candidate | case_043 | 4 | 2 | extra_traffic_bytes | 969256 | 826930 |
| A old 3-candidate | case_043 | 5 | 2 | makespan_cycles | 236549 | 240396 |
| A old 3-candidate | case_043 | 5 | 2 | extra_traffic_bytes | 1235348 | 1123192 |
| A old 3-candidate | case_043 | 2 | 3 | makespan_cycles | 349268 | 352592 |
| A old 3-candidate | case_043 | 2 | 3 | extra_traffic_bytes | 513154 | 460800 |
| A old 3-candidate | case_043 | 2 | 3 | cache_hit_rate | 0.2612002196717494 | 0.24357806021368056 |
| A old 3-candidate | case_043 | 3 | 3 | makespan_cycles | 257642 | 300442 |
| A old 3-candidate | case_043 | 3 | 3 | extra_traffic_bytes | 488188 | 1022428 |
| A old 3-candidate | case_043 | 3 | 3 | cache_hit_rate | 0.19971453844111764 | 0.37714666436271316 |
| A old 3-candidate | case_043 | 4 | 3 | makespan_cycles | 242294 | 267464 |
| A old 3-candidate | case_043 | 4 | 3 | extra_traffic_bytes | 969256 | 826930 |
| A old 3-candidate | case_043 | 4 | 3 | cache_hit_rate | 0.27319806481098374 | 0.3180639905869575 |
| A old 3-candidate | case_043 | 5 | 3 | makespan_cycles | 236533 | 240381 |
| A old 3-candidate | case_043 | 5 | 3 | extra_traffic_bytes | 1235348 | 1123192 |
| A old 3-candidate | case_043 | 5 | 3 | cache_hit_rate | 0.3740947858562481 | 0.3777678522759908 |
| A old 3-candidate | case_044 | 4 | 1 | makespan_cycles | 127064 | 129589 |
| A old 3-candidate | case_044 | 4 | 1 | extra_traffic_bytes | 6075360 | 6168480 |
| A old 3-candidate | case_044 | 5 | 1 | makespan_cycles | 140061 | 140084 |
| A old 3-candidate | case_044 | 5 | 1 | extra_traffic_bytes | 7094144 | 7219072 |
| A old 3-candidate | case_044 | 2 | 2 | makespan_cycles | 117465 | 131105 |
| A old 3-candidate | case_044 | 2 | 2 | extra_traffic_bytes | 4612384 | 4672992 |
| A old 3-candidate | case_044 | 3 | 2 | makespan_cycles | 116156 | 123553 |
| A old 3-candidate | case_044 | 3 | 2 | extra_traffic_bytes | 5466880 | 5161216 |
| A old 3-candidate | case_044 | 4 | 2 | makespan_cycles | 106480 | 120378 |
| A old 3-candidate | case_044 | 4 | 2 | extra_traffic_bytes | 4722336 | 5649120 |
| A old 3-candidate | case_044 | 5 | 2 | makespan_cycles | 114256 | 135279 |
| A old 3-candidate | case_044 | 5 | 2 | extra_traffic_bytes | 5560384 | 6654528 |
| A old 3-candidate | case_044 | 2 | 3 | makespan_cycles | 80438 | 85335 |
| A old 3-candidate | case_044 | 2 | 3 | extra_traffic_bytes | 4612384 | 4672992 |
| A old 3-candidate | case_044 | 2 | 3 | cache_hit_rate | 0.6596683174018196 | 0.6652408850463568 |
| A old 3-candidate | case_044 | 3 | 3 | makespan_cycles | 79295 | 83153 |
| A old 3-candidate | case_044 | 3 | 3 | extra_traffic_bytes | 5466880 | 5161216 |
| A old 3-candidate | case_044 | 3 | 3 | cache_hit_rate | 0.592299596474514 | 0.53980017480779 |
| A old 3-candidate | case_044 | 4 | 3 | makespan_cycles | 76304 | 86416 |
| A old 3-candidate | case_044 | 4 | 3 | extra_traffic_bytes | 4722336 | 5649120 |
| A old 3-candidate | case_044 | 4 | 3 | cache_hit_rate | 0.37914541539159013 | 0.4320326669964404 |
| A old 3-candidate | case_044 | 5 | 3 | makespan_cycles | 91121 | 87251 |
| A old 3-candidate | case_044 | 5 | 3 | extra_traffic_bytes | 5560384 | 6654528 |
| A old 3-candidate | case_044 | 5 | 3 | cache_hit_rate | 0.2967833449075784 | 0.5235258630509161 |
| A old 3-candidate | case_045 | 3 | 1 | makespan_cycles | 42228 | 42466 |
| A old 3-candidate | case_045 | 4 | 1 | makespan_cycles | 31864 | 31878 |
| A old 3-candidate | case_045 | 3 | 2 | makespan_cycles | 42214 | 42228 |
| A old 3-candidate | case_045 | 4 | 2 | makespan_cycles | 31864 | 31871 |
| A old 3-candidate | case_045 | 3 | 3 | makespan_cycles | 42214 | 42228 |
| A old 3-candidate | case_045 | 4 | 3 | makespan_cycles | 31864 | 31871 |
| A old 3-candidate | case_046 | 3 | 1 | makespan_cycles | 141041 | 148014 |
| A old 3-candidate | case_046 | 3 | 1 | extra_traffic_bytes | 6254752 | 6513632 |
| A old 3-candidate | case_046 | 4 | 1 | makespan_cycles | 121593 | 124612 |
| A old 3-candidate | case_046 | 4 | 1 | extra_traffic_bytes | 4743328 | 4513952 |
| A old 3-candidate | case_046 | 5 | 1 | makespan_cycles | 109899 | 109903 |
| A old 3-candidate | case_046 | 2 | 2 | makespan_cycles | 155330 | 166578 |
| A old 3-candidate | case_046 | 2 | 2 | extra_traffic_bytes | 3738016 | 3521632 |
| A old 3-candidate | case_046 | 3 | 2 | makespan_cycles | 110840 | 133351 |
| A old 3-candidate | case_046 | 3 | 2 | extra_traffic_bytes | 4122464 | 4140320 |
| A old 3-candidate | case_046 | 4 | 2 | makespan_cycles | 105480 | 124612 |
| A old 3-candidate | case_046 | 4 | 2 | extra_traffic_bytes | 4257568 | 4513952 |
| A old 3-candidate | case_046 | 5 | 2 | makespan_cycles | 109988 | 111470 |
| A old 3-candidate | case_046 | 5 | 2 | extra_traffic_bytes | 4387200 | 4447616 |
| A old 3-candidate | case_046 | 2 | 3 | makespan_cycles | 131835 | 137552 |
| A old 3-candidate | case_046 | 2 | 3 | extra_traffic_bytes | 3738016 | 3521632 |
| A old 3-candidate | case_046 | 2 | 3 | cache_hit_rate | 0.7419306225339763 | 0.573590037825662 |
| A old 3-candidate | case_046 | 3 | 3 | makespan_cycles | 92395 | 106861 |
| A old 3-candidate | case_046 | 3 | 3 | extra_traffic_bytes | 4122464 | 4140320 |
| A old 3-candidate | case_046 | 3 | 3 | cache_hit_rate | 0.6955980861244019 | 0.7333875728449255 |
| A old 3-candidate | case_046 | 4 | 3 | makespan_cycles | 90975 | 105932 |
| A old 3-candidate | case_046 | 4 | 3 | extra_traffic_bytes | 4257568 | 4513952 |
| A old 3-candidate | case_046 | 4 | 3 | cache_hit_rate | 0.2781703328256473 | 0.3126655206058635 |
| A old 3-candidate | case_046 | 5 | 3 | makespan_cycles | 96864 | 100492 |
| A old 3-candidate | case_046 | 5 | 3 | extra_traffic_bytes | 4387200 | 4447616 |
| A old 3-candidate | case_046 | 5 | 3 | cache_hit_rate | 0.315889813786027 | 0.2834036694501811 |
| A old 3-candidate | case_047 | 2 | 1 | makespan_cycles | 318546 | 323712 |
| A old 3-candidate | case_047 | 2 | 1 | extra_traffic_bytes | 562252 | 577364 |
| A old 3-candidate | case_047 | 3 | 1 | makespan_cycles | 311977 | 317686 |
| A old 3-candidate | case_047 | 3 | 1 | extra_traffic_bytes | 1065004 | 562252 |
| A old 3-candidate | case_047 | 4 | 1 | makespan_cycles | 286641 | 314008 |
| A old 3-candidate | case_047 | 4 | 1 | extra_traffic_bytes | 1329886 | 1115170 |
| A old 3-candidate | case_047 | 5 | 1 | makespan_cycles | 276399 | 317135 |
| A old 3-candidate | case_047 | 5 | 1 | extra_traffic_bytes | 1742728 | 804692 |
| A old 3-candidate | case_047 | 2 | 2 | makespan_cycles | 302273 | 309439 |
| A old 3-candidate | case_047 | 2 | 2 | extra_traffic_bytes | 35142 | 0 |
| A old 3-candidate | case_047 | 3 | 2 | makespan_cycles | 302273 | 309439 |
| A old 3-candidate | case_047 | 3 | 2 | extra_traffic_bytes | 35142 | 0 |
| A old 3-candidate | case_047 | 4 | 2 | makespan_cycles | 275206 | 307442 |
| A old 3-candidate | case_047 | 4 | 2 | extra_traffic_bytes | 493742 | 266670 |
| A old 3-candidate | case_047 | 5 | 2 | makespan_cycles | 259712 | 309439 |
| A old 3-candidate | case_047 | 5 | 2 | extra_traffic_bytes | 781942 | 0 |
| A old 3-candidate | case_047 | 2 | 3 | makespan_cycles | 302273 | 309439 |
| A old 3-candidate | case_047 | 2 | 3 | extra_traffic_bytes | 35142 | 0 |
| A old 3-candidate | case_047 | 2 | 3 | cache_hit_rate | 0.021478629700924144 | 0.0 |
| A old 3-candidate | case_047 | 3 | 3 | makespan_cycles | 302273 | 309439 |
| A old 3-candidate | case_047 | 3 | 3 | extra_traffic_bytes | 35142 | 0 |
| A old 3-candidate | case_047 | 3 | 3 | cache_hit_rate | 0.021478629700924144 | 0.0 |
| A old 3-candidate | case_047 | 4 | 3 | makespan_cycles | 275198 | 307429 |
| A old 3-candidate | case_047 | 4 | 3 | extra_traffic_bytes | 493742 | 266670 |
| A old 3-candidate | case_047 | 4 | 3 | cache_hit_rate | 0.19179331931887686 | 0.10272204736066323 |
| A old 3-candidate | case_047 | 5 | 3 | makespan_cycles | 259699 | 309439 |
| A old 3-candidate | case_047 | 5 | 3 | extra_traffic_bytes | 781942 | 0 |
| A old 3-candidate | case_047 | 5 | 3 | cache_hit_rate | 0.2562298960686104 | 0.0 |
| A old 3-candidate | case_048 | 3 | 1 | makespan_cycles | 214506 | 218649 |
| A old 3-candidate | case_048 | 3 | 1 | extra_traffic_bytes | 286528 | 246642 |
| A old 3-candidate | case_048 | 4 | 1 | makespan_cycles | 206736 | 216051 |
| A old 3-candidate | case_048 | 4 | 1 | extra_traffic_bytes | 329242 | 287482 |
| A old 3-candidate | case_048 | 5 | 1 | makespan_cycles | 205554 | 216206 |
| A old 3-candidate | case_048 | 5 | 1 | extra_traffic_bytes | 330994 | 247148 |
| A old 3-candidate | case_048 | 2 | 2 | makespan_cycles | 212039 | 216170 |
| A old 3-candidate | case_048 | 3 | 2 | makespan_cycles | 212039 | 216170 |
| A old 3-candidate | case_048 | 4 | 2 | makespan_cycles | 202752 | 215154 |
| A old 3-candidate | case_048 | 4 | 2 | extra_traffic_bytes | 82568 | 32968 |
| A old 3-candidate | case_048 | 5 | 2 | makespan_cycles | 196381 | 211938 |
| A old 3-candidate | case_048 | 5 | 2 | extra_traffic_bytes | 103088 | 38796 |
| A old 3-candidate | case_048 | 2 | 3 | makespan_cycles | 212039 | 216170 |
| A old 3-candidate | case_048 | 3 | 3 | makespan_cycles | 212039 | 216170 |
| A old 3-candidate | case_048 | 4 | 3 | makespan_cycles | 202752 | 215154 |
| A old 3-candidate | case_048 | 4 | 3 | extra_traffic_bytes | 82568 | 32968 |
| A old 3-candidate | case_048 | 4 | 3 | cache_hit_rate | 0.041248920838340496 | 0.01918015513087717 |
| A old 3-candidate | case_048 | 5 | 3 | makespan_cycles | 196381 | 211938 |
| A old 3-candidate | case_048 | 5 | 3 | extra_traffic_bytes | 103088 | 38796 |
| A old 3-candidate | case_048 | 5 | 3 | cache_hit_rate | 0.06037824602371283 | 0.0001768618197219546 |
| A old 3-candidate | case_049 | 2 | 1 | makespan_cycles | 149161 | 174908 |
| A old 3-candidate | case_049 | 2 | 1 | extra_traffic_bytes | 1194200 | 268762 |
| A old 3-candidate | case_049 | 3 | 1 | makespan_cycles | 140130 | 148460 |
| A old 3-candidate | case_049 | 3 | 1 | extra_traffic_bytes | 1479426 | 1194200 |
| A old 3-candidate | case_049 | 4 | 1 | makespan_cycles | 127783 | 147767 |
| A old 3-candidate | case_049 | 4 | 1 | extra_traffic_bytes | 1498282 | 1492882 |
| A old 3-candidate | case_049 | 5 | 1 | makespan_cycles | 108015 | 140362 |
| A old 3-candidate | case_049 | 5 | 1 | extra_traffic_bytes | 1587654 | 1381642 |
| A old 3-candidate | case_049 | 2 | 2 | makespan_cycles | 140268 | 173274 |
| A old 3-candidate | case_049 | 2 | 2 | extra_traffic_bytes | 482470 | 20260 |
| A old 3-candidate | case_049 | 3 | 2 | makespan_cycles | 127586 | 139540 |
| A old 3-candidate | case_049 | 3 | 2 | extra_traffic_bytes | 642188 | 536396 |
| A old 3-candidate | case_049 | 4 | 2 | makespan_cycles | 112552 | 136129 |
| A old 3-candidate | case_049 | 4 | 2 | extra_traffic_bytes | 596496 | 415372 |
| A old 3-candidate | case_049 | 5 | 2 | makespan_cycles | 96867 | 130715 |
| A old 3-candidate | case_049 | 5 | 2 | extra_traffic_bytes | 970226 | 450164 |
| A old 3-candidate | case_049 | 2 | 3 | makespan_cycles | 140268 | 173274 |
| A old 3-candidate | case_049 | 2 | 3 | extra_traffic_bytes | 482470 | 20260 |
| A old 3-candidate | case_049 | 2 | 3 | cache_hit_rate | 0.04955144622060623 | 0.025088038858530663 |
| A old 3-candidate | case_049 | 3 | 3 | makespan_cycles | 127586 | 139540 |
| A old 3-candidate | case_049 | 3 | 3 | extra_traffic_bytes | 642188 | 536396 |
| A old 3-candidate | case_049 | 3 | 3 | cache_hit_rate | 0.07135878519916872 | 0.07592969967450137 |
| A old 3-candidate | case_049 | 4 | 3 | makespan_cycles | 112549 | 136129 |
| A old 3-candidate | case_049 | 4 | 3 | extra_traffic_bytes | 596496 | 415372 |
| A old 3-candidate | case_049 | 4 | 3 | cache_hit_rate | 0.1467155150379143 | 0.07236110961254194 |
| A old 3-candidate | case_049 | 5 | 3 | makespan_cycles | 96842 | 130703 |
| A old 3-candidate | case_049 | 5 | 3 | extra_traffic_bytes | 970226 | 450164 |
| A old 3-candidate | case_049 | 5 | 3 | cache_hit_rate | 0.15645314017604595 | 0.12201522578804154 |
| A old 3-candidate | case_050 | 2 | 1 | makespan_cycles | 99705 | 117041 |
| A old 3-candidate | case_050 | 2 | 1 | extra_traffic_bytes | 361216 | 269798 |
| A old 3-candidate | case_050 | 3 | 1 | makespan_cycles | 96718 | 96874 |
| A old 3-candidate | case_050 | 3 | 1 | extra_traffic_bytes | 376672 | 361216 |
| A old 3-candidate | case_050 | 4 | 1 | makespan_cycles | 90629 | 101613 |
| A old 3-candidate | case_050 | 4 | 1 | extra_traffic_bytes | 743926 | 710852 |
| A old 3-candidate | case_050 | 5 | 1 | makespan_cycles | 85570 | 96409 |
| A old 3-candidate | case_050 | 5 | 1 | extra_traffic_bytes | 905880 | 702100 |
| A old 3-candidate | case_050 | 2 | 2 | makespan_cycles | 95729 | 116045 |
| A old 3-candidate | case_050 | 2 | 2 | extra_traffic_bytes | 64650 | 25260 |
| A old 3-candidate | case_050 | 3 | 2 | makespan_cycles | 92171 | 92680 |
| A old 3-candidate | case_050 | 3 | 2 | extra_traffic_bytes | 358512 | 118480 |
| A old 3-candidate | case_050 | 4 | 2 | makespan_cycles | 82315 | 95894 |
| A old 3-candidate | case_050 | 4 | 2 | extra_traffic_bytes | 299706 | 305946 |
| A old 3-candidate | case_050 | 5 | 2 | makespan_cycles | 74031 | 89985 |
| A old 3-candidate | case_050 | 5 | 2 | extra_traffic_bytes | 482042 | 206012 |
| A old 3-candidate | case_050 | 2 | 3 | makespan_cycles | 95729 | 116045 |
| A old 3-candidate | case_050 | 2 | 3 | extra_traffic_bytes | 64650 | 25260 |
| A old 3-candidate | case_050 | 2 | 3 | cache_hit_rate | 0.03128114397052731 | 0.027115057713110565 |
| A old 3-candidate | case_050 | 3 | 3 | makespan_cycles | 92151 | 92680 |
| A old 3-candidate | case_050 | 3 | 3 | extra_traffic_bytes | 358512 | 118480 |
| A old 3-candidate | case_050 | 3 | 3 | cache_hit_rate | 0.09968452319196437 | 0.04092659296981741 |
| A old 3-candidate | case_050 | 4 | 3 | makespan_cycles | 82299 | 95867 |
| A old 3-candidate | case_050 | 4 | 3 | extra_traffic_bytes | 299706 | 305946 |
| A old 3-candidate | case_050 | 4 | 3 | cache_hit_rate | 0.11219436517365407 | 0.07616471001097685 |
| A old 3-candidate | case_050 | 5 | 3 | makespan_cycles | 74005 | 89985 |
| A old 3-candidate | case_050 | 5 | 3 | extra_traffic_bytes | 482042 | 206012 |
| A old 3-candidate | case_050 | 5 | 3 | cache_hit_rate | 0.12656429981549502 | 0.08098639735063087 |
| A old 3-candidate | case_051 | 2 | 1 | makespan_cycles | 602313 | 608265 |
| A old 3-candidate | case_051 | 2 | 1 | extra_traffic_bytes | 1572900 | 393224 |
| A old 3-candidate | case_051 | 3 | 1 | makespan_cycles | 608915 | 609655 |
| A old 3-candidate | case_051 | 3 | 1 | extra_traffic_bytes | 786456 | 819232 |
| A old 3-candidate | case_051 | 4 | 1 | makespan_cycles | 609539 | 610176 |
| A old 3-candidate | case_051 | 4 | 1 | extra_traffic_bytes | 1179672 | 1572896 |
| A old 3-candidate | case_051 | 2 | 2 | makespan_cycles | 599752 | 607628 |
| A old 3-candidate | case_051 | 2 | 2 | extra_traffic_bytes | 131076 | 0 |
| A old 3-candidate | case_051 | 3 | 2 | makespan_cycles | 599752 | 607628 |
| A old 3-candidate | case_051 | 3 | 2 | extra_traffic_bytes | 131096 | 0 |
| A old 3-candidate | case_051 | 5 | 2 | makespan_cycles | 597669 | 599752 |
| A old 3-candidate | case_051 | 5 | 2 | extra_traffic_bytes | 163856 | 131076 |
| A old 3-candidate | case_051 | 2 | 3 | makespan_cycles | 599752 | 607628 |
| A old 3-candidate | case_051 | 2 | 3 | extra_traffic_bytes | 131076 | 0 |
| A old 3-candidate | case_051 | 2 | 3 | cache_hit_rate | 0.24999904632932157 | 0.0 |
| A old 3-candidate | case_051 | 3 | 3 | makespan_cycles | 599752 | 607628 |
| A old 3-candidate | case_051 | 3 | 3 | extra_traffic_bytes | 131096 | 0 |
| A old 3-candidate | case_051 | 3 | 3 | cache_hit_rate | 0.2499942780850658 | 0.0 |
| A old 3-candidate | case_051 | 5 | 3 | makespan_cycles | 597669 | 599752 |
| A old 3-candidate | case_051 | 5 | 3 | extra_traffic_bytes | 163856 | 131076 |
| A old 3-candidate | case_051 | 5 | 3 | cache_hit_rate | 0.29411342323323714 | 0.24999904632932157 |
| A old 3-candidate | case_052 | 3 | 1 | makespan_cycles | 60276 | 61623 |
| A old 3-candidate | case_052 | 3 | 1 | extra_traffic_bytes | 402432 | 176640 |
| A old 3-candidate | case_052 | 5 | 1 | makespan_cycles | 37820 | 38297 |
| A old 3-candidate | case_052 | 5 | 1 | extra_traffic_bytes | 299520 | 253440 |
| A old 3-candidate | case_052 | 3 | 2 | makespan_cycles | 60104 | 61623 |
| A old 3-candidate | case_052 | 3 | 2 | extra_traffic_bytes | 181248 | 176640 |
| A old 3-candidate | case_052 | 3 | 3 | makespan_cycles | 60064 | 61623 |
| A old 3-candidate | case_052 | 3 | 3 | extra_traffic_bytes | 181248 | 176640 |
| A old 3-candidate | case_052 | 3 | 3 | cache_hit_rate | 0.14100386162704834 | 0.17902388201288355 |
| A old 3-candidate | case_053 | 2 | 1 | makespan_cycles | 744372 | 779550 |
| A old 3-candidate | case_053 | 2 | 1 | extra_traffic_bytes | 6464054 | 6408758 |
| A old 3-candidate | case_053 | 3 | 1 | makespan_cycles | 637639 | 659540 |
| A old 3-candidate | case_053 | 3 | 1 | extra_traffic_bytes | 10064604 | 7100460 |
| A old 3-candidate | case_053 | 4 | 1 | makespan_cycles | 488697 | 523623 |
| A old 3-candidate | case_053 | 4 | 1 | extra_traffic_bytes | 9187422 | 9756686 |
| A old 3-candidate | case_053 | 5 | 1 | makespan_cycles | 430485 | 489443 |
| A old 3-candidate | case_053 | 5 | 1 | extra_traffic_bytes | 12490542 | 7041746 |
| A old 3-candidate | case_053 | 2 | 2 | makespan_cycles | 774983 | 785005 |
| A old 3-candidate | case_053 | 2 | 2 | extra_traffic_bytes | 6534774 | 5879680 |
| A old 3-candidate | case_053 | 3 | 2 | makespan_cycles | 648337 | 657129 |
| A old 3-candidate | case_053 | 3 | 2 | extra_traffic_bytes | 6641286 | 6489120 |
| A old 3-candidate | case_053 | 4 | 2 | makespan_cycles | 480077 | 525514 |
| A old 3-candidate | case_053 | 4 | 2 | extra_traffic_bytes | 7286886 | 7196152 |
| A old 3-candidate | case_053 | 5 | 2 | makespan_cycles | 411964 | 488410 |
| A old 3-candidate | case_053 | 5 | 2 | extra_traffic_bytes | 8681478 | 6237202 |
| A old 3-candidate | case_053 | 2 | 3 | makespan_cycles | 747747 | 760542 |
| A old 3-candidate | case_053 | 2 | 3 | extra_traffic_bytes | 6534774 | 5879680 |
| A old 3-candidate | case_053 | 2 | 3 | cache_hit_rate | 0.47542833002076973 | 0.45723602779612965 |
| A old 3-candidate | case_053 | 3 | 3 | makespan_cycles | 642956 | 656427 |
| A old 3-candidate | case_053 | 3 | 3 | extra_traffic_bytes | 6641286 | 6489120 |
| A old 3-candidate | case_053 | 3 | 3 | cache_hit_rate | 0.5068387823165222 | 0.40030084011201494 |
| A old 3-candidate | case_053 | 4 | 3 | makespan_cycles | 480056 | 502727 |
| A old 3-candidate | case_053 | 4 | 3 | extra_traffic_bytes | 7286886 | 7196152 |
| A old 3-candidate | case_053 | 4 | 3 | cache_hit_rate | 0.4146977343711269 | 0.47651566988636396 |
| A old 3-candidate | case_053 | 5 | 3 | makespan_cycles | 411758 | 488395 |
| A old 3-candidate | case_053 | 5 | 3 | extra_traffic_bytes | 8681478 | 6237202 |
| A old 3-candidate | case_053 | 5 | 3 | cache_hit_rate | 0.4806475572231561 | 0.28489772256220736 |
| A old 3-candidate | case_054 | 2 | 1 | makespan_cycles | 554699 | 564367 |
| A old 3-candidate | case_054 | 2 | 1 | extra_traffic_bytes | 927776 | 570774 |
| A old 3-candidate | case_054 | 3 | 1 | makespan_cycles | 498800 | 503612 |
| A old 3-candidate | case_054 | 3 | 1 | extra_traffic_bytes | 1910194 | 187888 |
| A old 3-candidate | case_054 | 4 | 1 | makespan_cycles | 451203 | 538077 |
| A old 3-candidate | case_054 | 4 | 1 | extra_traffic_bytes | 2453204 | 1251384 |
| A old 3-candidate | case_054 | 5 | 1 | makespan_cycles | 435724 | 488784 |
| A old 3-candidate | case_054 | 5 | 1 | extra_traffic_bytes | 3863922 | 1732140 |
| A old 3-candidate | case_054 | 2 | 2 | makespan_cycles | 550959 | 566015 |
| A old 3-candidate | case_054 | 2 | 2 | extra_traffic_bytes | 135464 | 62022 |
| A old 3-candidate | case_054 | 3 | 2 | makespan_cycles | 491873 | 502595 |
| A old 3-candidate | case_054 | 3 | 2 | extra_traffic_bytes | 261296 | 56902 |
| A old 3-candidate | case_054 | 4 | 2 | makespan_cycles | 439333 | 535857 |
| A old 3-candidate | case_054 | 4 | 2 | extra_traffic_bytes | 801584 | 214476 |
| A old 3-candidate | case_054 | 5 | 2 | makespan_cycles | 411989 | 484280 |
| A old 3-candidate | case_054 | 5 | 2 | extra_traffic_bytes | 1378678 | 299634 |
| A old 3-candidate | case_054 | 2 | 3 | makespan_cycles | 550959 | 566015 |
| A old 3-candidate | case_054 | 2 | 3 | extra_traffic_bytes | 135464 | 62022 |
| A old 3-candidate | case_054 | 2 | 3 | cache_hit_rate | 0.006650666885734572 | 0.029616676515223542 |
| A old 3-candidate | case_054 | 3 | 3 | makespan_cycles | 491873 | 502595 |
| A old 3-candidate | case_054 | 3 | 3 | extra_traffic_bytes | 261296 | 56902 |
| A old 3-candidate | case_054 | 3 | 3 | cache_hit_rate | 0.053721304972422744 | 3.977643234330195e-05 |
| A old 3-candidate | case_054 | 4 | 3 | makespan_cycles | 439238 | 535850 |
| A old 3-candidate | case_054 | 4 | 3 | extra_traffic_bytes | 801584 | 214476 |
| A old 3-candidate | case_054 | 4 | 3 | cache_hit_rate | 0.0892157665523473 | 0.08302244619946043 |
| A old 3-candidate | case_054 | 5 | 3 | makespan_cycles | 411958 | 484266 |
| A old 3-candidate | case_054 | 5 | 3 | extra_traffic_bytes | 1378678 | 299634 |
| A old 3-candidate | case_054 | 5 | 3 | cache_hit_rate | 0.13674694774559762 | 0.07997712153857653 |
| A old 3-candidate | case_055 | 2 | 1 | makespan_cycles | 57272 | 58754 |
| A old 3-candidate | case_055 | 2 | 1 | extra_traffic_bytes | 90624 | 132096 |
| A old 3-candidate | case_055 | 3 | 1 | makespan_cycles | 39669 | 40928 |
| A old 3-candidate | case_055 | 3 | 1 | extra_traffic_bytes | 148480 | 74240 |
| A old 3-candidate | case_055 | 4 | 1 | makespan_cycles | 29487 | 30135 |
| A old 3-candidate | case_055 | 4 | 1 | extra_traffic_bytes | 90624 | 231424 |
| A old 3-candidate | case_055 | 5 | 1 | makespan_cycles | 24400 | 26078 |
| A old 3-candidate | case_055 | 5 | 1 | extra_traffic_bytes | 115712 | 132096 |
| A old 3-candidate | case_055 | 2 | 2 | makespan_cycles | 57102 | 58584 |
| A old 3-candidate | case_055 | 3 | 2 | makespan_cycles | 39293 | 40928 |
| A old 3-candidate | case_055 | 4 | 2 | makespan_cycles | 29487 | 29879 |
| A old 3-candidate | case_055 | 4 | 2 | extra_traffic_bytes | 90624 | 173568 |
| A old 3-candidate | case_055 | 5 | 2 | makespan_cycles | 24400 | 26078 |
| A old 3-candidate | case_055 | 5 | 2 | extra_traffic_bytes | 115712 | 132096 |
| A old 3-candidate | case_055 | 2 | 3 | makespan_cycles | 57102 | 58584 |
| A old 3-candidate | case_055 | 2 | 3 | cache_hit_rate | 0.04419294621592046 | 0.08464072749828834 |
| A old 3-candidate | case_055 | 3 | 3 | makespan_cycles | 39293 | 40928 |
| A old 3-candidate | case_055 | 4 | 3 | makespan_cycles | 29487 | 29879 |
| A old 3-candidate | case_055 | 4 | 3 | extra_traffic_bytes | 90624 | 173568 |
| A old 3-candidate | case_055 | 4 | 3 | cache_hit_rate | 0.12651399661601864 | 0.16527287741160573 |
| A old 3-candidate | case_055 | 5 | 3 | makespan_cycles | 24400 | 26078 |
| A old 3-candidate | case_055 | 5 | 3 | extra_traffic_bytes | 115712 | 132096 |
| A old 3-candidate | case_055 | 5 | 3 | cache_hit_rate | 0.11878004434829054 | 0.1526970603915607 |
| A old 3-candidate | case_056 | 2 | 1 | makespan_cycles | 256252 | 257325 |
| A old 3-candidate | case_056 | 2 | 1 | extra_traffic_bytes | 525904 | 1341502 |
| A old 3-candidate | case_056 | 3 | 1 | makespan_cycles | 224353 | 256414 |
| A old 3-candidate | case_056 | 3 | 1 | extra_traffic_bytes | 1748850 | 525904 |
| A old 3-candidate | case_056 | 4 | 1 | makespan_cycles | 202173 | 242968 |
| A old 3-candidate | case_056 | 4 | 1 | extra_traffic_bytes | 2230978 | 1611992 |
| A old 3-candidate | case_056 | 5 | 1 | makespan_cycles | 180198 | 243910 |
| A old 3-candidate | case_056 | 5 | 1 | extra_traffic_bytes | 2437046 | 1117654 |
| A old 3-candidate | case_056 | 2 | 2 | makespan_cycles | 255269 | 255465 |
| A old 3-candidate | case_056 | 2 | 2 | extra_traffic_bytes | 54312 | 60010 |
| A old 3-candidate | case_056 | 3 | 2 | makespan_cycles | 212572 | 255287 |
| A old 3-candidate | case_056 | 3 | 2 | extra_traffic_bytes | 675536 | 89496 |
| A old 3-candidate | case_056 | 4 | 2 | makespan_cycles | 181667 | 233569 |
| A old 3-candidate | case_056 | 4 | 2 | extra_traffic_bytes | 998452 | 292212 |
| A old 3-candidate | case_056 | 5 | 2 | makespan_cycles | 161580 | 230172 |
| A old 3-candidate | case_056 | 5 | 2 | extra_traffic_bytes | 1098712 | 474644 |
| A old 3-candidate | case_056 | 2 | 3 | makespan_cycles | 255269 | 255465 |
| A old 3-candidate | case_056 | 2 | 3 | extra_traffic_bytes | 54312 | 60010 |
| A old 3-candidate | case_056 | 2 | 3 | cache_hit_rate | 0.038507043586629014 | 0.012288313063543617 |
| A old 3-candidate | case_056 | 3 | 3 | makespan_cycles | 212572 | 255287 |
| A old 3-candidate | case_056 | 3 | 3 | extra_traffic_bytes | 675536 | 89496 |
| A old 3-candidate | case_056 | 3 | 3 | cache_hit_rate | 0.09081438939642116 | 0.1280344199714573 |
| A old 3-candidate | case_056 | 4 | 3 | makespan_cycles | 181644 | 233569 |
| A old 3-candidate | case_056 | 4 | 3 | extra_traffic_bytes | 998452 | 292212 |
| A old 3-candidate | case_056 | 4 | 3 | cache_hit_rate | 0.13234450218382376 | 0.06781852683147344 |
| A old 3-candidate | case_056 | 5 | 3 | makespan_cycles | 161555 | 230172 |
| A old 3-candidate | case_056 | 5 | 3 | extra_traffic_bytes | 1098712 | 474644 |
| A old 3-candidate | case_056 | 5 | 3 | cache_hit_rate | 0.13540142183151346 | 0.07435910418037905 |
| A old 3-candidate | case_057 | 2 | 1 | makespan_cycles | 30347 | 30804 |
| A old 3-candidate | case_057 | 2 | 1 | extra_traffic_bytes | 56104 | 46880 |
| A old 3-candidate | case_057 | 3 | 1 | makespan_cycles | 20744 | 21594 |
| A old 3-candidate | case_057 | 3 | 1 | extra_traffic_bytes | 14112 | 56104 |
| A old 3-candidate | case_057 | 4 | 1 | makespan_cycles | 16511 | 16678 |
| A old 3-candidate | case_057 | 4 | 1 | extra_traffic_bytes | 27936 | 81726 |
| A old 3-candidate | case_057 | 2 | 2 | makespan_cycles | 29856 | 30804 |
| A old 3-candidate | case_057 | 2 | 2 | extra_traffic_bytes | 15872 | 46880 |
| A old 3-candidate | case_057 | 3 | 2 | makespan_cycles | 20190 | 20420 |
| A old 3-candidate | case_057 | 3 | 2 | extra_traffic_bytes | 31744 | 29984 |
| A old 3-candidate | case_057 | 4 | 2 | makespan_cycles | 15592 | 15807 |
| A old 3-candidate | case_057 | 4 | 2 | extra_traffic_bytes | 32320 | 22312 |
| A old 3-candidate | case_057 | 2 | 3 | makespan_cycles | 29856 | 30804 |
| A old 3-candidate | case_057 | 2 | 3 | extra_traffic_bytes | 15872 | 46880 |
| A old 3-candidate | case_057 | 2 | 3 | cache_hit_rate | 0.039335753878373306 | 0.12225270426737042 |
| A old 3-candidate | case_057 | 3 | 3 | makespan_cycles | 20190 | 20420 |
| A old 3-candidate | case_057 | 3 | 3 | extra_traffic_bytes | 31744 | 29984 |
| A old 3-candidate | case_057 | 3 | 3 | cache_hit_rate | 0.08084768096529343 | 0.07642224824099708 |
| A old 3-candidate | case_057 | 4 | 3 | makespan_cycles | 15592 | 15807 |
| A old 3-candidate | case_057 | 4 | 3 | extra_traffic_bytes | 32320 | 22312 |
| A old 3-candidate | case_057 | 4 | 3 | cache_hit_rate | 0.007132683128377423 | 0.0451558098985112 |
| A old 3-candidate | case_058 | 2 | 1 | makespan_cycles | 2212238 | 2213546 |
| A old 3-candidate | case_058 | 2 | 1 | extra_traffic_bytes | 43200512 | 36646912 |
| A old 3-candidate | case_058 | 3 | 1 | makespan_cycles | 1479908 | 1481725 |
| A old 3-candidate | case_058 | 3 | 1 | extra_traffic_bytes | 48578560 | 43200512 |
| A old 3-candidate | case_058 | 3 | 2 | makespan_cycles | 1485936 | 1499125 |
| A old 3-candidate | case_058 | 3 | 2 | extra_traffic_bytes | 33419264 | 33636352 |
| A old 3-candidate | case_058 | 3 | 3 | makespan_cycles | 1481361 | 1492873 |
| A old 3-candidate | case_058 | 3 | 3 | extra_traffic_bytes | 33419264 | 33636352 |
| A old 3-candidate | case_058 | 3 | 3 | cache_hit_rate | 0.21859656301145663 | 0.24804150981788584 |
| A old 3-candidate | case_059 | 3 | 1 | extra_traffic_bytes | 2084864 | 2355200 |
| A old 3-candidate | case_059 | 4 | 1 | makespan_cycles | 185216 | 185237 |
| A old 3-candidate | case_059 | 4 | 1 | extra_traffic_bytes | 2703360 | 2777088 |
| A old 3-candidate | case_059 | 5 | 1 | makespan_cycles | 151039 | 151296 |
| A old 3-candidate | case_059 | 5 | 1 | extra_traffic_bytes | 3063808 | 3379200 |
| A old 3-candidate | case_059 | 2 | 2 | makespan_cycles | 375562 | 380899 |
| A old 3-candidate | case_059 | 2 | 2 | extra_traffic_bytes | 1736704 | 1646592 |
| A old 3-candidate | case_059 | 3 | 2 | extra_traffic_bytes | 2084864 | 2355200 |
| A old 3-candidate | case_059 | 4 | 2 | makespan_cycles | 185216 | 185237 |
| A old 3-candidate | case_059 | 4 | 2 | extra_traffic_bytes | 2703360 | 2777088 |
| A old 3-candidate | case_059 | 5 | 2 | makespan_cycles | 151039 | 151296 |
| A old 3-candidate | case_059 | 5 | 2 | extra_traffic_bytes | 3063808 | 3379200 |
| A old 3-candidate | case_059 | 2 | 3 | makespan_cycles | 374627 | 379815 |
| A old 3-candidate | case_059 | 2 | 3 | extra_traffic_bytes | 1736704 | 1646592 |
| A old 3-candidate | case_059 | 2 | 3 | cache_hit_rate | 0.5973837209302325 | 0.5780780780780781 |
| A old 3-candidate | case_059 | 3 | 3 | extra_traffic_bytes | 2084864 | 2355200 |
| A old 3-candidate | case_059 | 3 | 3 | cache_hit_rate | 0.6131953428201811 | 0.6460071513706794 |
| A old 3-candidate | case_059 | 4 | 3 | makespan_cycles | 185216 | 185237 |
| A old 3-candidate | case_059 | 4 | 3 | extra_traffic_bytes | 2703360 | 2777088 |
| A old 3-candidate | case_059 | 4 | 3 | cache_hit_rate | 0.6406926406926406 | 0.6295116772823779 |
| A old 3-candidate | case_059 | 5 | 3 | extra_traffic_bytes | 3063808 | 3379200 |
| A old 3-candidate | case_059 | 5 | 3 | cache_hit_rate | 0.6847826086956522 | 0.6850321395775941 |
| A old 3-candidate | case_060 | 2 | 1 | makespan_cycles | 432927 | 438334 |
| A old 3-candidate | case_060 | 2 | 1 | extra_traffic_bytes | 4040832 | 3268744 |
| A old 3-candidate | case_060 | 3 | 1 | makespan_cycles | 291304 | 294411 |
| A old 3-candidate | case_060 | 3 | 1 | extra_traffic_bytes | 4782464 | 4040832 |
| A old 3-candidate | case_060 | 4 | 1 | makespan_cycles | 218187 | 219887 |
| A old 3-candidate | case_060 | 4 | 1 | extra_traffic_bytes | 4901248 | 3268744 |
| A old 3-candidate | case_060 | 3 | 2 | makespan_cycles | 292305 | 294815 |
| A old 3-candidate | case_060 | 3 | 2 | extra_traffic_bytes | 2609408 | 3210504 |
| A old 3-candidate | case_060 | 4 | 2 | makespan_cycles | 215594 | 219887 |
| A old 3-candidate | case_060 | 4 | 2 | extra_traffic_bytes | 3512576 | 3268744 |
| A old 3-candidate | case_060 | 5 | 2 | makespan_cycles | 177512 | 178764 |
| A old 3-candidate | case_060 | 5 | 2 | extra_traffic_bytes | 3613068 | 3406080 |
| A old 3-candidate | case_060 | 3 | 3 | makespan_cycles | 292324 | 293944 |
| A old 3-candidate | case_060 | 3 | 3 | extra_traffic_bytes | 2609408 | 3210504 |
| A old 3-candidate | case_060 | 3 | 3 | cache_hit_rate | 0.38455983429535595 | 0.43957878621901336 |
| A old 3-candidate | case_060 | 4 | 3 | makespan_cycles | 214504 | 219827 |
| A old 3-candidate | case_060 | 4 | 3 | extra_traffic_bytes | 3512576 | 3268744 |
| A old 3-candidate | case_060 | 4 | 3 | cache_hit_rate | 0.4920125518061399 | 0.41093789473919545 |
| A old 3-candidate | case_060 | 5 | 3 | makespan_cycles | 176232 | 178614 |
| A old 3-candidate | case_060 | 5 | 3 | extra_traffic_bytes | 3613068 | 3406080 |
| A old 3-candidate | case_060 | 5 | 3 | cache_hit_rate | 0.45935582365598177 | 0.4446091489476109 |
| A old 3-candidate | case_061 | 2 | 1 | makespan_cycles | 40811 | 40961 |
| A old 3-candidate | case_061 | 2 | 1 | extra_traffic_bytes | 62208 | 34560 |
| A old 3-candidate | case_061 | 3 | 1 | makespan_cycles | 28162 | 29378 |
| A old 3-candidate | case_061 | 3 | 1 | extra_traffic_bytes | 133632 | 112896 |
| A old 3-candidate | case_061 | 4 | 1 | makespan_cycles | 22660 | 23700 |
| A old 3-candidate | case_061 | 4 | 1 | extra_traffic_bytes | 228356 | 103680 |
| A old 3-candidate | case_061 | 5 | 1 | makespan_cycles | 19791 | 29730 |
| A old 3-candidate | case_061 | 5 | 1 | extra_traffic_bytes | 244224 | 127744 |
| A old 3-candidate | case_061 | 2 | 2 | makespan_cycles | 40692 | 40846 |
| A old 3-candidate | case_061 | 3 | 2 | makespan_cycles | 27853 | 29378 |
| A old 3-candidate | case_061 | 3 | 2 | extra_traffic_bytes | 52992 | 59904 |
| A old 3-candidate | case_061 | 4 | 2 | makespan_cycles | 21824 | 23700 |
| A old 3-candidate | case_061 | 4 | 2 | extra_traffic_bytes | 113412 | 59136 |
| A old 3-candidate | case_061 | 5 | 2 | makespan_cycles | 19210 | 28832 |
| A old 3-candidate | case_061 | 5 | 2 | extra_traffic_bytes | 129536 | 96000 |
| A old 3-candidate | case_061 | 2 | 3 | makespan_cycles | 40692 | 40846 |
| A old 3-candidate | case_061 | 3 | 3 | makespan_cycles | 27847 | 29378 |
| A old 3-candidate | case_061 | 3 | 3 | extra_traffic_bytes | 52992 | 59904 |
| A old 3-candidate | case_061 | 3 | 3 | cache_hit_rate | 0.06045947593747697 | 0.0678213067523264 |
| A old 3-candidate | case_061 | 4 | 3 | makespan_cycles | 21824 | 23674 |
| A old 3-candidate | case_061 | 4 | 3 | extra_traffic_bytes | 113412 | 59136 |
| A old 3-candidate | case_061 | 4 | 3 | cache_hit_rate | 0.1307371607379964 | 0.08743111417638749 |
| A old 3-candidate | case_061 | 5 | 3 | makespan_cycles | 19210 | 28832 |
| A old 3-candidate | case_061 | 5 | 3 | extra_traffic_bytes | 129536 | 96000 |
| A old 3-candidate | case_061 | 5 | 3 | cache_hit_rate | 0.12275018642803878 | 0.11999325037966614 |
| A old 3-candidate | case_062 | 2 | 1 | makespan_cycles | 1430845 | 1645302 |
| A old 3-candidate | case_062 | 2 | 1 | extra_traffic_bytes | 113664 | 13208064 |
| A old 3-candidate | case_062 | 3 | 1 | makespan_cycles | 957850 | 958955 |
| A old 3-candidate | case_062 | 3 | 1 | extra_traffic_bytes | 202752 | 64512 |
| A old 3-candidate | case_062 | 4 | 1 | makespan_cycles | 719150 | 924638 |
| A old 3-candidate | case_062 | 4 | 1 | extra_traffic_bytes | 187392 | 13208064 |
| A old 3-candidate | case_062 | 5 | 1 | makespan_cycles | 577726 | 588623 |
| A old 3-candidate | case_062 | 5 | 1 | extra_traffic_bytes | 205824 | 89088 |
| A old 3-candidate | case_062 | 2 | 2 | makespan_cycles | 1429336 | 1575256 |
| A old 3-candidate | case_062 | 2 | 2 | extra_traffic_bytes | 64512 | 10773504 |
| A old 3-candidate | case_062 | 3 | 2 | makespan_cycles | 956987 | 958607 |
| A old 3-candidate | case_062 | 3 | 2 | extra_traffic_bytes | 135168 | 30720 |
| A old 3-candidate | case_062 | 4 | 2 | makespan_cycles | 717906 | 852344 |
| A old 3-candidate | case_062 | 4 | 2 | extra_traffic_bytes | 113664 | 10844160 |
| A old 3-candidate | case_062 | 5 | 2 | makespan_cycles | 576709 | 587653 |
| A old 3-candidate | case_062 | 5 | 2 | extra_traffic_bytes | 116736 | 46080 |
| A old 3-candidate | case_062 | 2 | 3 | makespan_cycles | 1429336 | 1575256 |
| A old 3-candidate | case_062 | 2 | 3 | extra_traffic_bytes | 64512 | 10773504 |
| A old 3-candidate | case_062 | 3 | 3 | makespan_cycles | 956987 | 958607 |
| A old 3-candidate | case_062 | 3 | 3 | extra_traffic_bytes | 135168 | 30720 |
| A old 3-candidate | case_062 | 4 | 3 | makespan_cycles | 717906 | 852344 |
| A old 3-candidate | case_062 | 4 | 3 | extra_traffic_bytes | 113664 | 10844160 |
| A old 3-candidate | case_062 | 5 | 3 | makespan_cycles | 576709 | 587653 |
| A old 3-candidate | case_062 | 5 | 3 | extra_traffic_bytes | 116736 | 46080 |
| A old 3-candidate | case_063 | 2 | 1 | makespan_cycles | 538198 | 538211 |
| A old 3-candidate | case_063 | 2 | 1 | extra_traffic_bytes | 86016 | 104448 |
| A old 3-candidate | case_063 | 3 | 1 | makespan_cycles | 360818 | 435044 |
| A old 3-candidate | case_063 | 3 | 1 | extra_traffic_bytes | 110592 | 4819968 |
| A old 3-candidate | case_063 | 4 | 1 | makespan_cycles | 271516 | 272713 |
| A old 3-candidate | case_063 | 4 | 1 | extra_traffic_bytes | 125952 | 141312 |
| A old 3-candidate | case_063 | 5 | 1 | makespan_cycles | 218963 | 220063 |
| A old 3-candidate | case_063 | 5 | 1 | extra_traffic_bytes | 172032 | 181248 |
| A old 3-candidate | case_063 | 3 | 2 | makespan_cycles | 359053 | 396427 |
| A old 3-candidate | case_063 | 3 | 2 | extra_traffic_bytes | 70656 | 3047424 |
| A old 3-candidate | case_063 | 4 | 2 | makespan_cycles | 269634 | 271090 |
| A old 3-candidate | case_063 | 4 | 2 | extra_traffic_bytes | 36864 | 101376 |
| A old 3-candidate | case_063 | 5 | 2 | makespan_cycles | 216433 | 218209 |
| A old 3-candidate | case_063 | 5 | 2 | extra_traffic_bytes | 153600 | 113664 |
| A old 3-candidate | case_063 | 3 | 3 | makespan_cycles | 359053 | 396427 |
| A old 3-candidate | case_063 | 3 | 3 | extra_traffic_bytes | 70656 | 3047424 |
| A old 3-candidate | case_063 | 4 | 3 | makespan_cycles | 269634 | 271090 |
| A old 3-candidate | case_063 | 4 | 3 | extra_traffic_bytes | 36864 | 101376 |
| A old 3-candidate | case_063 | 5 | 3 | makespan_cycles | 216433 | 218209 |
| A old 3-candidate | case_063 | 5 | 3 | extra_traffic_bytes | 153600 | 113664 |
| A old 3-candidate | case_064 | 2 | 1 | makespan_cycles | 19216 | 19281 |
| A old 3-candidate | case_064 | 2 | 1 | extra_traffic_bytes | 28620 | 20108 |
| A old 3-candidate | case_064 | 3 | 1 | makespan_cycles | 18067 | 18159 |
| A old 3-candidate | case_064 | 3 | 1 | extra_traffic_bytes | 74718 | 70408 |
| A old 3-candidate | case_064 | 4 | 1 | makespan_cycles | 17008 | 19680 |
| A old 3-candidate | case_064 | 4 | 1 | extra_traffic_bytes | 130452 | 32374 |
| A old 3-candidate | case_064 | 5 | 1 | makespan_cycles | 18691 | 19975 |
| A old 3-candidate | case_064 | 5 | 1 | extra_traffic_bytes | 142240 | 59610 |
| A old 3-candidate | case_064 | 2 | 2 | makespan_cycles | 16354 | 17920 |
| A old 3-candidate | case_064 | 2 | 2 | extra_traffic_bytes | 24742 | 14502 |
| A old 3-candidate | case_064 | 3 | 2 | makespan_cycles | 15604 | 16130 |
| A old 3-candidate | case_064 | 3 | 2 | extra_traffic_bytes | 19402 | 28428 |
| A old 3-candidate | case_064 | 4 | 2 | makespan_cycles | 13845 | 15648 |
| A old 3-candidate | case_064 | 4 | 2 | extra_traffic_bytes | 49420 | 39728 |
| A old 3-candidate | case_064 | 5 | 2 | makespan_cycles | 14362 | 15277 |
| A old 3-candidate | case_064 | 5 | 2 | extra_traffic_bytes | 41356 | 38636 |
| A old 3-candidate | case_064 | 2 | 3 | makespan_cycles | 16354 | 17920 |
| A old 3-candidate | case_064 | 2 | 3 | extra_traffic_bytes | 24742 | 14502 |
| A old 3-candidate | case_064 | 2 | 3 | cache_hit_rate | 0.13441361622755887 | 0.0008859460971742982 |
| A old 3-candidate | case_064 | 3 | 3 | makespan_cycles | 15603 | 16130 |
| A old 3-candidate | case_064 | 3 | 3 | extra_traffic_bytes | 19402 | 28428 |
| A old 3-candidate | case_064 | 3 | 3 | cache_hit_rate | 0.1658443869297962 | 0.13943371460716295 |
| A old 3-candidate | case_064 | 4 | 3 | makespan_cycles | 13842 | 15645 |
| A old 3-candidate | case_064 | 4 | 3 | extra_traffic_bytes | 49420 | 39728 |
| A old 3-candidate | case_064 | 4 | 3 | cache_hit_rate | 0.23700169574339666 | 0.17450238526073367 |
| A old 3-candidate | case_064 | 5 | 3 | makespan_cycles | 14358 | 15273 |
| A old 3-candidate | case_064 | 5 | 3 | extra_traffic_bytes | 41356 | 38636 |
| A old 3-candidate | case_064 | 5 | 3 | cache_hit_rate | 0.18172333974505264 | 0.1483328245310539 |
| A old 3-candidate | case_065 | 2 | 1 | makespan_cycles | 26333 | 27183 |
| A old 3-candidate | case_065 | 2 | 1 | extra_traffic_bytes | 55584 | 13968 |
| A old 3-candidate | case_065 | 3 | 1 | makespan_cycles | 17973 | 18148 |
| A old 3-candidate | case_065 | 4 | 1 | makespan_cycles | 13724 | 13981 |
| A old 3-candidate | case_065 | 4 | 1 | extra_traffic_bytes | 69264 | 41760 |
| A old 3-candidate | case_065 | 2 | 2 | makespan_cycles | 25940 | 27183 |
| A old 3-candidate | case_065 | 3 | 2 | makespan_cycles | 17848 | 18148 |
| A old 3-candidate | case_065 | 4 | 2 | makespan_cycles | 13256 | 13981 |
| A old 3-candidate | case_065 | 4 | 2 | extra_traffic_bytes | 41616 | 41760 |
| A old 3-candidate | case_065 | 2 | 3 | makespan_cycles | 25940 | 27183 |
| A old 3-candidate | case_065 | 3 | 3 | makespan_cycles | 17848 | 18148 |
| A old 3-candidate | case_065 | 4 | 3 | makespan_cycles | 13256 | 13981 |
| A old 3-candidate | case_065 | 4 | 3 | extra_traffic_bytes | 41616 | 41760 |
| A old 3-candidate | case_065 | 4 | 3 | cache_hit_rate | 0.09492113342864508 | 0.12229120299871149 |
| A old 3-candidate | case_066 | 2 | 1 | makespan_cycles | 228501 | 229176 |
| A old 3-candidate | case_066 | 2 | 1 | extra_traffic_bytes | 709152 | 657118 |
| A old 3-candidate | case_066 | 3 | 1 | makespan_cycles | 203544 | 239781 |
| A old 3-candidate | case_066 | 3 | 1 | extra_traffic_bytes | 1911426 | 1556016 |
| A old 3-candidate | case_066 | 4 | 1 | makespan_cycles | 169291 | 198536 |
| A old 3-candidate | case_066 | 4 | 1 | extra_traffic_bytes | 2063764 | 2040402 |
| A old 3-candidate | case_066 | 5 | 1 | makespan_cycles | 135420 | 173010 |
| A old 3-candidate | case_066 | 5 | 1 | extra_traffic_bytes | 1804704 | 2132480 |
| A old 3-candidate | case_066 | 2 | 2 | makespan_cycles | 227406 | 227804 |
| A old 3-candidate | case_066 | 2 | 2 | extra_traffic_bytes | 99900 | 98844 |
| A old 3-candidate | case_066 | 3 | 2 | makespan_cycles | 195668 | 228406 |
| A old 3-candidate | case_066 | 3 | 2 | extra_traffic_bytes | 789938 | 432958 |
| A old 3-candidate | case_066 | 4 | 2 | makespan_cycles | 162301 | 192482 |
| A old 3-candidate | case_066 | 4 | 2 | extra_traffic_bytes | 940440 | 688136 |
| A old 3-candidate | case_066 | 5 | 2 | makespan_cycles | 130826 | 165129 |
| A old 3-candidate | case_066 | 5 | 2 | extra_traffic_bytes | 1000852 | 1112998 |
| A old 3-candidate | case_066 | 2 | 3 | makespan_cycles | 227398 | 227796 |
| A old 3-candidate | case_066 | 2 | 3 | extra_traffic_bytes | 99900 | 98844 |
| A old 3-candidate | case_066 | 2 | 3 | cache_hit_rate | 0.01719430857340626 | 0.017202669176463653 |
| A old 3-candidate | case_066 | 3 | 3 | makespan_cycles | 195663 | 228212 |
| A old 3-candidate | case_066 | 3 | 3 | extra_traffic_bytes | 789938 | 432958 |
| A old 3-candidate | case_066 | 3 | 3 | cache_hit_rate | 0.20357464555853066 | 0.10597837743490525 |
| A old 3-candidate | case_066 | 4 | 3 | makespan_cycles | 162298 | 192480 |
| A old 3-candidate | case_066 | 4 | 3 | extra_traffic_bytes | 940440 | 688136 |
| A old 3-candidate | case_066 | 4 | 3 | cache_hit_rate | 0.21758326776659595 | 0.18847695742575415 |
| A old 3-candidate | case_066 | 5 | 3 | makespan_cycles | 130799 | 164547 |
| A old 3-candidate | case_066 | 5 | 3 | extra_traffic_bytes | 1000852 | 1112998 |
| A old 3-candidate | case_066 | 5 | 3 | cache_hit_rate | 0.2314749002769793 | 0.19151444312354726 |
| A old 3-candidate | case_067 | 5 | 1 | makespan_cycles | 14150223 | 15233731 |
| A old 3-candidate | case_067 | 5 | 1 | extra_traffic_bytes | 258600064 | 260625920 |
| A old 3-candidate | case_067 | 2 | 2 | makespan_cycles | 32375490 | 33768704 |
| A old 3-candidate | case_067 | 2 | 2 | extra_traffic_bytes | 267725696 | 264024576 |
| A old 3-candidate | case_067 | 4 | 2 | makespan_cycles | 18187034 | 18193726 |
| A old 3-candidate | case_067 | 5 | 2 | makespan_cycles | 14169096 | 15905690 |
| A old 3-candidate | case_067 | 5 | 2 | extra_traffic_bytes | 272336000 | 266451200 |
| A old 3-candidate | case_067 | 2 | 3 | makespan_cycles | 32733490 | 33768704 |
| A old 3-candidate | case_067 | 2 | 3 | extra_traffic_bytes | 267725696 | 264024576 |
| A old 3-candidate | case_067 | 2 | 3 | cache_hit_rate | 0.2083113664995452 | 0.0 |
| A old 3-candidate | case_067 | 4 | 3 | makespan_cycles | 18231052 | 18231326 |
| A old 3-candidate | case_067 | 5 | 3 | makespan_cycles | 14318334 | 13665555 |
| A old 3-candidate | case_067 | 5 | 3 | extra_traffic_bytes | 272336000 | 266451200 |
| A old 3-candidate | case_067 | 5 | 3 | cache_hit_rate | 0.04934579647952718 | 0.7136533347276058 |
| A old 3-candidate | case_068 | 3 | 1 | makespan_cycles | 261689 | 304576 |
| A old 3-candidate | case_068 | 3 | 1 | extra_traffic_bytes | 1337104 | 1000182 |
| A old 3-candidate | case_068 | 4 | 1 | makespan_cycles | 254155 | 279302 |
| A old 3-candidate | case_068 | 4 | 1 | extra_traffic_bytes | 992036 | 1204280 |
| A old 3-candidate | case_068 | 3 | 2 | makespan_cycles | 257289 | 300499 |
| A old 3-candidate | case_068 | 3 | 2 | extra_traffic_bytes | 589010 | 226566 |
| A old 3-candidate | case_068 | 4 | 2 | makespan_cycles | 247604 | 276457 |
| A old 3-candidate | case_068 | 4 | 2 | extra_traffic_bytes | 562034 | 399050 |
| A old 3-candidate | case_068 | 3 | 3 | makespan_cycles | 257195 | 300488 |
| A old 3-candidate | case_068 | 3 | 3 | extra_traffic_bytes | 589010 | 226566 |
| A old 3-candidate | case_068 | 3 | 3 | cache_hit_rate | 0.11660654569648882 | 0.05048082504414904 |
| A old 3-candidate | case_068 | 4 | 3 | makespan_cycles | 247586 | 276439 |
| A old 3-candidate | case_068 | 4 | 3 | extra_traffic_bytes | 562034 | 399050 |
| A old 3-candidate | case_068 | 4 | 3 | cache_hit_rate | 0.12122160059106095 | 0.0722650038320968 |
| A old 3-candidate | case_069 | 2 | 1 | makespan_cycles | 21450 | 22446 |
| A old 3-candidate | case_069 | 2 | 1 | extra_traffic_bytes | 479606 | 425352 |
| A old 3-candidate | case_069 | 3 | 1 | makespan_cycles | 19451 | 20336 |
| A old 3-candidate | case_069 | 3 | 1 | extra_traffic_bytes | 459486 | 479606 |
| A old 3-candidate | case_069 | 4 | 1 | makespan_cycles | 17575 | 18463 |
| A old 3-candidate | case_069 | 4 | 1 | extra_traffic_bytes | 517538 | 497022 |
| A old 3-candidate | case_069 | 5 | 1 | makespan_cycles | 16521 | 18048 |
| A old 3-candidate | case_069 | 5 | 1 | extra_traffic_bytes | 532614 | 528550 |
| A old 3-candidate | case_069 | 2 | 2 | makespan_cycles | 17334 | 17699 |
| A old 3-candidate | case_069 | 2 | 2 | extra_traffic_bytes | 135556 | 145284 |
| A old 3-candidate | case_069 | 3 | 2 | makespan_cycles | 15375 | 15809 |
| A old 3-candidate | case_069 | 3 | 2 | extra_traffic_bytes | 299816 | 279144 |
| A old 3-candidate | case_069 | 4 | 2 | makespan_cycles | 12262 | 13689 |
| A old 3-candidate | case_069 | 4 | 2 | extra_traffic_bytes | 330860 | 329838 |
| A old 3-candidate | case_069 | 5 | 2 | makespan_cycles | 12226 | 14048 |
| A old 3-candidate | case_069 | 5 | 2 | extra_traffic_bytes | 408788 | 377136 |
| A old 3-candidate | case_069 | 2 | 3 | makespan_cycles | 17332 | 17698 |
| A old 3-candidate | case_069 | 2 | 3 | extra_traffic_bytes | 135556 | 145284 |
| A old 3-candidate | case_069 | 2 | 3 | cache_hit_rate | 0.1882640586797066 | 0.2551538915039163 |
| A old 3-candidate | case_069 | 3 | 3 | makespan_cycles | 15239 | 15573 |
| A old 3-candidate | case_069 | 3 | 3 | extra_traffic_bytes | 299816 | 279144 |
| A old 3-candidate | case_069 | 3 | 3 | cache_hit_rate | 0.1350500809890582 | 0.2675074539908839 |
| A old 3-candidate | case_069 | 4 | 3 | makespan_cycles | 11974 | 13776 |
| A old 3-candidate | case_069 | 4 | 3 | extra_traffic_bytes | 330860 | 329838 |
| A old 3-candidate | case_069 | 4 | 3 | cache_hit_rate | 0.35973830678257535 | 0.20571432182716737 |
| A old 3-candidate | case_069 | 5 | 3 | makespan_cycles | 11590 | 13469 |
| A old 3-candidate | case_069 | 5 | 3 | extra_traffic_bytes | 408788 | 377136 |
| A old 3-candidate | case_069 | 5 | 3 | cache_hit_rate | 0.3751529056001512 | 0.30186911081524315 |
| A old 3-candidate | case_070 | 4 | 1 | makespan_cycles | 30256 | 30857 |
| A old 3-candidate | case_070 | 4 | 1 | extra_traffic_bytes | 305152 | 319488 |
| A old 3-candidate | case_070 | 5 | 1 | makespan_cycles | 25463 | 27001 |
| A old 3-candidate | case_070 | 5 | 1 | extra_traffic_bytes | 392704 | 407040 |
| A old 3-candidate | case_070 | 4 | 2 | makespan_cycles | 30256 | 30857 |
| A old 3-candidate | case_070 | 4 | 2 | extra_traffic_bytes | 305152 | 319488 |
| A old 3-candidate | case_070 | 5 | 2 | makespan_cycles | 25463 | 27001 |
| A old 3-candidate | case_070 | 5 | 2 | extra_traffic_bytes | 392704 | 407040 |
| A old 3-candidate | case_070 | 4 | 3 | makespan_cycles | 30256 | 30857 |
| A old 3-candidate | case_070 | 4 | 3 | extra_traffic_bytes | 305152 | 319488 |
| A old 3-candidate | case_070 | 4 | 3 | cache_hit_rate | 0.25352477896856596 | 0.2389138508898405 |
| A old 3-candidate | case_070 | 5 | 3 | makespan_cycles | 25463 | 26722 |
| A old 3-candidate | case_070 | 5 | 3 | extra_traffic_bytes | 392704 | 407040 |
| A old 3-candidate | case_070 | 5 | 3 | cache_hit_rate | 0.2677949498007537 | 0.3436457700949815 |
| A old 3-candidate | case_071 | 2 | 1 | makespan_cycles | 16664 | 18168 |
| A old 3-candidate | case_071 | 2 | 1 | extra_traffic_bytes | 149582 | 307952 |
| A old 3-candidate | case_071 | 3 | 1 | makespan_cycles | 15886 | 15952 |
| A old 3-candidate | case_071 | 3 | 1 | extra_traffic_bytes | 410182 | 362402 |
| A old 3-candidate | case_071 | 5 | 1 | makespan_cycles | 15766 | 17036 |
| A old 3-candidate | case_071 | 5 | 1 | extra_traffic_bytes | 420574 | 397402 |
| A old 3-candidate | case_071 | 2 | 2 | makespan_cycles | 13088 | 14541 |
| A old 3-candidate | case_071 | 2 | 2 | extra_traffic_bytes | 157124 | 149476 |
| A old 3-candidate | case_071 | 3 | 2 | makespan_cycles | 11414 | 12377 |
| A old 3-candidate | case_071 | 3 | 2 | extra_traffic_bytes | 211400 | 161768 |
| A old 3-candidate | case_071 | 5 | 2 | makespan_cycles | 11153 | 12454 |
| A old 3-candidate | case_071 | 5 | 2 | extra_traffic_bytes | 271986 | 259726 |
| A old 3-candidate | case_071 | 2 | 3 | makespan_cycles | 13068 | 14506 |
| A old 3-candidate | case_071 | 2 | 3 | extra_traffic_bytes | 157124 | 149476 |
| A old 3-candidate | case_071 | 2 | 3 | cache_hit_rate | 0.1839597847797624 | 0.15986915573827196 |
| A old 3-candidate | case_071 | 3 | 3 | makespan_cycles | 11240 | 12318 |
| A old 3-candidate | case_071 | 3 | 3 | extra_traffic_bytes | 211400 | 161768 |
| A old 3-candidate | case_071 | 3 | 3 | cache_hit_rate | 0.21443738526483203 | 0.1961386072762169 |
| A old 3-candidate | case_071 | 5 | 3 | makespan_cycles | 10626 | 12161 |
| A old 3-candidate | case_071 | 5 | 3 | extra_traffic_bytes | 271986 | 259726 |
| A old 3-candidate | case_071 | 5 | 3 | cache_hit_rate | 0.21843423914539797 | 0.2156772862709145 |
| A old 3-candidate | case_072 | 2 | 1 | makespan_cycles | 11790610 | 11835407 |
| A old 3-candidate | case_072 | 2 | 1 | extra_traffic_bytes | 122399520 | 120122144 |
| A old 3-candidate | case_072 | 3 | 1 | makespan_cycles | 7897845 | 7929842 |
| A old 3-candidate | case_072 | 3 | 1 | extra_traffic_bytes | 124431136 | 122399520 |
| A old 3-candidate | case_072 | 4 | 1 | makespan_cycles | 5954067 | 6011369 |
| A old 3-candidate | case_072 | 4 | 1 | extra_traffic_bytes | 116346928 | 120122144 |
| A old 3-candidate | case_072 | 2 | 2 | makespan_cycles | 11835743 | 11901851 |
| A old 3-candidate | case_072 | 2 | 2 | extra_traffic_bytes | 99029326 | 111889184 |
| A old 3-candidate | case_072 | 3 | 2 | makespan_cycles | 7909857 | 7935778 |
| A old 3-candidate | case_072 | 3 | 2 | extra_traffic_bytes | 116460320 | 115583776 |
| A old 3-candidate | case_072 | 4 | 2 | makespan_cycles | 5954067 | 6011369 |
| A old 3-candidate | case_072 | 4 | 2 | extra_traffic_bytes | 116346928 | 120122144 |
| A old 3-candidate | case_072 | 2 | 3 | makespan_cycles | 11831244 | 11882519 |
| A old 3-candidate | case_072 | 2 | 3 | extra_traffic_bytes | 99029326 | 111889184 |
| A old 3-candidate | case_072 | 2 | 3 | cache_hit_rate | 0.35432793373198007 | 0.1241634093521997 |
| A old 3-candidate | case_072 | 3 | 3 | makespan_cycles | 7896298 | 7924025 |
| A old 3-candidate | case_072 | 3 | 3 | extra_traffic_bytes | 116460320 | 115583776 |
| A old 3-candidate | case_072 | 3 | 3 | cache_hit_rate | 0.11977798211235982 | 0.10411631706905848 |
| A old 3-candidate | case_072 | 4 | 3 | makespan_cycles | 5947105 | 5987720 |
| A old 3-candidate | case_072 | 4 | 3 | extra_traffic_bytes | 116346928 | 120122144 |
| A old 3-candidate | case_072 | 4 | 3 | cache_hit_rate | 0.13293365327700185 | 0.12193689524418484 |
| A old 3-candidate | case_073 | 2 | 1 | makespan_cycles | 5883623 | 5980423 |
| A old 3-candidate | case_073 | 2 | 1 | extra_traffic_bytes | 139323392 | 141121024 |
| A old 3-candidate | case_073 | 3 | 1 | makespan_cycles | 4021177 | 4515227 |
| A old 3-candidate | case_073 | 3 | 1 | extra_traffic_bytes | 137451136 | 140671616 |
| A old 3-candidate | case_073 | 4 | 1 | makespan_cycles | 3714664 | 3875416 |
| A old 3-candidate | case_073 | 4 | 1 | extra_traffic_bytes | 135693440 | 138425600 |
| A old 3-candidate | case_073 | 5 | 1 | makespan_cycles | 3171316 | 3481185 |
| A old 3-candidate | case_073 | 5 | 1 | extra_traffic_bytes | 134198656 | 137526784 |
| A old 3-candidate | case_073 | 2 | 2 | makespan_cycles | 5276540 | 5980423 |
| A old 3-candidate | case_073 | 2 | 2 | extra_traffic_bytes | 144855936 | 141121024 |
| A old 3-candidate | case_073 | 3 | 2 | makespan_cycles | 3869811 | 4515227 |
| A old 3-candidate | case_073 | 3 | 2 | extra_traffic_bytes | 146096384 | 140671616 |
| A old 3-candidate | case_073 | 5 | 2 | makespan_cycles | 2973848 | 3149519 |
| A old 3-candidate | case_073 | 5 | 2 | extra_traffic_bytes | 142841088 | 147097344 |
| A old 3-candidate | case_073 | 2 | 3 | makespan_cycles | 5276348 | 5980423 |
| A old 3-candidate | case_073 | 2 | 3 | extra_traffic_bytes | 144855936 | 141121024 |
| A old 3-candidate | case_073 | 2 | 3 | cache_hit_rate | 0.0069920482588428845 | 0.0 |
| A old 3-candidate | case_073 | 3 | 3 | makespan_cycles | 3903741 | 4515227 |
| A old 3-candidate | case_073 | 3 | 3 | extra_traffic_bytes | 146096384 | 140671616 |
| A old 3-candidate | case_073 | 3 | 3 | cache_hit_rate | 0.0361232026252765 | 0.0 |
| A old 3-candidate | case_073 | 5 | 3 | makespan_cycles | 2843913 | 3065829 |
| A old 3-candidate | case_073 | 5 | 3 | extra_traffic_bytes | 142841088 | 147097344 |
| A old 3-candidate | case_073 | 5 | 3 | cache_hit_rate | 0.08891429430484576 | 0.05145860388162661 |
| A old 3-candidate | case_074 | 2 | 1 | makespan_cycles | 815336 | 833808 |
| A old 3-candidate | case_074 | 2 | 1 | extra_traffic_bytes | 7553024 | 7598080 |
| A old 3-candidate | case_074 | 3 | 1 | makespan_cycles | 545623 | 552198 |
| A old 3-candidate | case_074 | 3 | 1 | extra_traffic_bytes | 9977856 | 6914048 |
| A old 3-candidate | case_074 | 2 | 2 | makespan_cycles | 832338 | 841800 |
| A old 3-candidate | case_074 | 2 | 2 | extra_traffic_bytes | 6946816 | 6668288 |
| A old 3-candidate | case_074 | 4 | 2 | makespan_cycles | 427535 | 433507 |
| A old 3-candidate | case_074 | 4 | 2 | extra_traffic_bytes | 7553024 | 7598080 |
| A old 3-candidate | case_074 | 2 | 3 | makespan_cycles | 831982 | 833771 |
| A old 3-candidate | case_074 | 2 | 3 | extra_traffic_bytes | 6946816 | 6668288 |
| A old 3-candidate | case_074 | 2 | 3 | cache_hit_rate | 0.18792929673482694 | 0.25843077872829645 |
| A old 3-candidate | case_074 | 4 | 3 | makespan_cycles | 421697 | 428817 |
| A old 3-candidate | case_074 | 4 | 3 | extra_traffic_bytes | 7553024 | 7598080 |
| A old 3-candidate | case_074 | 4 | 3 | cache_hit_rate | 0.2465649151423356 | 0.2524301479715887 |
| A old 3-candidate | case_075 | 2 | 1 | makespan_cycles | 1350898 | 1441790 |
| A old 3-candidate | case_075 | 2 | 1 | extra_traffic_bytes | 2057546 | 404044 |
| A old 3-candidate | case_075 | 3 | 1 | makespan_cycles | 1348638 | 1350729 |
| A old 3-candidate | case_075 | 3 | 1 | extra_traffic_bytes | 2546918 | 2057546 |
| A old 3-candidate | case_075 | 4 | 1 | makespan_cycles | 1250437 | 1333066 |
| A old 3-candidate | case_075 | 4 | 1 | extra_traffic_bytes | 2311838 | 3014292 |
| A old 3-candidate | case_075 | 5 | 1 | makespan_cycles | 1220624 | 1383549 |
| A old 3-candidate | case_075 | 5 | 1 | extra_traffic_bytes | 2675546 | 1723922 |
| A old 3-candidate | case_075 | 2 | 2 | makespan_cycles | 1335431 | 1387144 |
| A old 3-candidate | case_075 | 2 | 2 | extra_traffic_bytes | 227462 | 0 |
| A old 3-candidate | case_075 | 3 | 2 | makespan_cycles | 1335431 | 1348833 |
| A old 3-candidate | case_075 | 3 | 2 | extra_traffic_bytes | 227462 | 489928 |
| A old 3-candidate | case_075 | 4 | 2 | makespan_cycles | 1244661 | 1322456 |
| A old 3-candidate | case_075 | 4 | 2 | extra_traffic_bytes | 801132 | 617582 |
| A old 3-candidate | case_075 | 5 | 2 | makespan_cycles | 1204696 | 1387144 |
| A old 3-candidate | case_075 | 5 | 2 | extra_traffic_bytes | 963504 | 0 |
| A old 3-candidate | case_075 | 2 | 3 | makespan_cycles | 1335431 | 1387144 |
| A old 3-candidate | case_075 | 2 | 3 | extra_traffic_bytes | 227462 | 0 |
| A old 3-candidate | case_075 | 2 | 3 | cache_hit_rate | 6.930150291169747e-05 | 0.0 |
| A old 3-candidate | case_075 | 3 | 3 | makespan_cycles | 1335431 | 1348833 |
| A old 3-candidate | case_075 | 3 | 3 | extra_traffic_bytes | 227462 | 489928 |
| A old 3-candidate | case_075 | 3 | 3 | cache_hit_rate | 6.930150291169747e-05 | 0.07649997810692949 |
| A old 3-candidate | case_075 | 4 | 3 | makespan_cycles | 1244646 | 1322456 |
| A old 3-candidate | case_075 | 4 | 3 | extra_traffic_bytes | 801132 | 617582 |
| A old 3-candidate | case_075 | 4 | 3 | cache_hit_rate | 0.12010036166441844 | 0.12331814838917901 |
| A old 3-candidate | case_075 | 5 | 3 | makespan_cycles | 1204683 | 1387144 |
| A old 3-candidate | case_075 | 5 | 3 | extra_traffic_bytes | 963504 | 0 |
| A old 3-candidate | case_075 | 5 | 3 | cache_hit_rate | 0.17816263569145713 | 0.0 |
| A old 3-candidate | case_076 | 2 | 1 | makespan_cycles | 3057851 | 3061666 |
| A old 3-candidate | case_076 | 2 | 1 | extra_traffic_bytes | 37695488 | 34103296 |
| A old 3-candidate | case_076 | 4 | 1 | makespan_cycles | 1530846 | 1533087 |
| A old 3-candidate | case_076 | 4 | 1 | extra_traffic_bytes | 41675776 | 34103296 |
| A old 3-candidate | case_076 | 2 | 2 | makespan_cycles | 3070358 | 3076717 |
| A old 3-candidate | case_076 | 2 | 2 | extra_traffic_bytes | 29739008 | 30089216 |
| A old 3-candidate | case_076 | 3 | 2 | makespan_cycles | 2051831 | 2052408 |
| A old 3-candidate | case_076 | 3 | 2 | extra_traffic_bytes | 32468992 | 32430080 |
| A old 3-candidate | case_076 | 2 | 3 | makespan_cycles | 3068853 | 3073325 |
| A old 3-candidate | case_076 | 2 | 3 | extra_traffic_bytes | 29739008 | 30089216 |
| A old 3-candidate | case_076 | 2 | 3 | cache_hit_rate | 0.27704676161512753 | 0.26242064793014036 |
| A old 3-candidate | case_076 | 3 | 3 | makespan_cycles | 2048788 | 2049250 |
| A old 3-candidate | case_076 | 3 | 3 | extra_traffic_bytes | 32468992 | 32430080 |
| A old 3-candidate | case_076 | 3 | 3 | cache_hit_rate | 0.32182177997045464 | 0.2876475348084489 |
| A old 3-candidate | case_077 | 2 | 1 | makespan_cycles | 248876 | 250183 |
| A old 3-candidate | case_077 | 2 | 1 | extra_traffic_bytes | 264086 | 114688 |
| A old 3-candidate | case_077 | 4 | 1 | makespan_cycles | 131315 | 131727 |
| A old 3-candidate | case_077 | 5 | 1 | makespan_cycles | 130164 | 145919 |
| A old 3-candidate | case_077 | 5 | 1 | extra_traffic_bytes | 737626 | 634508 |
| A old 3-candidate | case_077 | 2 | 2 | makespan_cycles | 249053 | 250935 |
| A old 3-candidate | case_077 | 4 | 2 | makespan_cycles | 131315 | 131727 |
| A old 3-candidate | case_077 | 5 | 2 | makespan_cycles | 129054 | 144410 |
| A old 3-candidate | case_077 | 5 | 2 | extra_traffic_bytes | 375818 | 229376 |
| A old 3-candidate | case_077 | 2 | 3 | makespan_cycles | 249053 | 250935 |
| A old 3-candidate | case_077 | 2 | 3 | cache_hit_rate | 0.026082004763022353 | 0.0 |
| A old 3-candidate | case_077 | 4 | 3 | makespan_cycles | 131315 | 131727 |
| A old 3-candidate | case_077 | 4 | 3 | cache_hit_rate | 0.050838051231677325 | 0.0 |
| A old 3-candidate | case_077 | 5 | 3 | makespan_cycles | 129043 | 144410 |
| A old 3-candidate | case_077 | 5 | 3 | extra_traffic_bytes | 375818 | 229376 |
| A old 3-candidate | case_077 | 5 | 3 | cache_hit_rate | 0.07434794386777685 | 0.062201029597120774 |
| A old 3-candidate | case_078 | 2 | 1 | makespan_cycles | 1079272 | 1105900 |
| A old 3-candidate | case_078 | 2 | 1 | extra_traffic_bytes | 14914176 | 15432576 |
| A old 3-candidate | case_078 | 3 | 1 | makespan_cycles | 782459 | 795081 |
| A old 3-candidate | case_078 | 3 | 1 | extra_traffic_bytes | 14915712 | 14914176 |
| A old 3-candidate | case_078 | 5 | 1 | makespan_cycles | 515234 | 588880 |
| A old 3-candidate | case_078 | 5 | 1 | extra_traffic_bytes | 15027072 | 13842816 |
| A old 3-candidate | case_078 | 2 | 2 | makespan_cycles | 1177307 | 1260358 |
| A old 3-candidate | case_078 | 2 | 2 | extra_traffic_bytes | 13844520 | 12535344 |
| A old 3-candidate | case_078 | 3 | 2 | makespan_cycles | 817172 | 858992 |
| A old 3-candidate | case_078 | 3 | 2 | extra_traffic_bytes | 10757832 | 13934616 |
| A old 3-candidate | case_078 | 4 | 2 | makespan_cycles | 639031 | 690924 |
| A old 3-candidate | case_078 | 4 | 2 | extra_traffic_bytes | 12299136 | 13146912 |
| A old 3-candidate | case_078 | 5 | 2 | makespan_cycles | 490435 | 591602 |
| A old 3-candidate | case_078 | 5 | 2 | extra_traffic_bytes | 12686208 | 12528384 |
| A old 3-candidate | case_078 | 2 | 3 | makespan_cycles | 1165830 | 1260358 |
| A old 3-candidate | case_078 | 2 | 3 | extra_traffic_bytes | 13844520 | 12535344 |
| A old 3-candidate | case_078 | 2 | 3 | cache_hit_rate | 0.09887301943210051 | 0.0 |
| A old 3-candidate | case_078 | 3 | 3 | makespan_cycles | 786999 | 857949 |
| A old 3-candidate | case_078 | 3 | 3 | extra_traffic_bytes | 10757832 | 13934616 |
| A old 3-candidate | case_078 | 3 | 3 | cache_hit_rate | 0.4058783031171463 | 0.10327565421209962 |
| A old 3-candidate | case_078 | 4 | 3 | makespan_cycles | 594375 | 690924 |
| A old 3-candidate | case_078 | 4 | 3 | extra_traffic_bytes | 12299136 | 13146912 |
| A old 3-candidate | case_078 | 4 | 3 | cache_hit_rate | 0.4309902102391269 | 0.0 |
| A old 3-candidate | case_078 | 5 | 3 | makespan_cycles | 454908 | 565488 |
| A old 3-candidate | case_078 | 5 | 3 | extra_traffic_bytes | 12686208 | 12528384 |
| A old 3-candidate | case_078 | 5 | 3 | cache_hit_rate | 0.5585839721526908 | 0.15346549279130228 |
| A old 3-candidate | case_079 | 2 | 1 | makespan_cycles | 14962693 | 15076686 |
| A old 3-candidate | case_079 | 2 | 1 | extra_traffic_bytes | 40947712 | 36161536 |
| A old 3-candidate | case_079 | 3 | 1 | makespan_cycles | 9925689 | 9981099 |
| A old 3-candidate | case_079 | 3 | 1 | extra_traffic_bytes | 46718976 | 40947712 |
| A old 3-candidate | case_079 | 4 | 1 | makespan_cycles | 7422580 | 7435555 |
| A old 3-candidate | case_079 | 4 | 1 | extra_traffic_bytes | 50405376 | 47175680 |
| A old 3-candidate | case_079 | 5 | 1 | makespan_cycles | 5982880 | 6004818 |
| A old 3-candidate | case_079 | 5 | 1 | extra_traffic_bytes | 53643264 | 48928768 |
| A old 3-candidate | case_079 | 2 | 2 | makespan_cycles | 14999920 | 15045698 |
| A old 3-candidate | case_079 | 2 | 2 | extra_traffic_bytes | 40857600 | 37812224 |
| A old 3-candidate | case_079 | 3 | 2 | makespan_cycles | 10002297 | 10032767 |
| A old 3-candidate | case_079 | 3 | 2 | extra_traffic_bytes | 40857600 | 43892736 |
| A old 3-candidate | case_079 | 4 | 2 | makespan_cycles | 7460652 | 7491327 |
| A old 3-candidate | case_079 | 4 | 2 | extra_traffic_bytes | 52236288 | 49080320 |
| A old 3-candidate | case_079 | 5 | 2 | makespan_cycles | 6012577 | 6047610 |
| A old 3-candidate | case_079 | 5 | 2 | extra_traffic_bytes | 54767616 | 51308544 |
| A old 3-candidate | case_079 | 2 | 3 | makespan_cycles | 14999920 | 15044196 |
| A old 3-candidate | case_079 | 2 | 3 | extra_traffic_bytes | 40857600 | 37812224 |
| A old 3-candidate | case_079 | 2 | 3 | cache_hit_rate | 0.05766192733017378 | 0.17632974977700577 |
| A old 3-candidate | case_079 | 3 | 3 | makespan_cycles | 10002297 | 10029997 |
| A old 3-candidate | case_079 | 3 | 3 | extra_traffic_bytes | 40857600 | 43892736 |
| A old 3-candidate | case_079 | 3 | 3 | cache_hit_rate | 0.05608214849921011 | 0.180675731355583 |
| A old 3-candidate | case_079 | 4 | 3 | makespan_cycles | 7455149 | 7485840 |
| A old 3-candidate | case_079 | 4 | 3 | extra_traffic_bytes | 52236288 | 49080320 |
| A old 3-candidate | case_079 | 4 | 3 | cache_hit_rate | 0.21637736381597517 | 0.2309442972801552 |
| A old 3-candidate | case_079 | 5 | 3 | makespan_cycles | 6012125 | 6042177 |
| A old 3-candidate | case_079 | 5 | 3 | extra_traffic_bytes | 54767616 | 51308544 |
| A old 3-candidate | case_079 | 5 | 3 | cache_hit_rate | 0.21085192697768762 | 0.26413538417410637 |
| A old 3-candidate | case_080 | 2 | 1 | makespan_cycles | 145746 | 146100 |
| A old 3-candidate | case_080 | 2 | 1 | extra_traffic_bytes | 1540096 | 3006464 |
| A old 3-candidate | case_080 | 3 | 1 | makespan_cycles | 101133 | 104160 |
| A old 3-candidate | case_080 | 3 | 1 | extra_traffic_bytes | 2428928 | 2555904 |
| A old 3-candidate | case_080 | 4 | 1 | makespan_cycles | 112958 | 128140 |
| A old 3-candidate | case_080 | 4 | 1 | extra_traffic_bytes | 4689920 | 4136960 |
| A old 3-candidate | case_080 | 5 | 1 | makespan_cycles | 112296 | 120385 |
| A old 3-candidate | case_080 | 5 | 1 | extra_traffic_bytes | 4624384 | 3506176 |
| A old 3-candidate | case_080 | 2 | 2 | makespan_cycles | 145746 | 146106 |
| A old 3-candidate | case_080 | 2 | 2 | extra_traffic_bytes | 1540096 | 1548288 |
| A old 3-candidate | case_080 | 3 | 2 | makespan_cycles | 101133 | 104160 |
| A old 3-candidate | case_080 | 3 | 2 | extra_traffic_bytes | 2428928 | 2555904 |
| A old 3-candidate | case_080 | 4 | 2 | makespan_cycles | 100291 | 128317 |
| A old 3-candidate | case_080 | 4 | 2 | extra_traffic_bytes | 3297280 | 3170304 |
| A old 3-candidate | case_080 | 5 | 2 | makespan_cycles | 97446 | 107998 |
| A old 3-candidate | case_080 | 5 | 2 | extra_traffic_bytes | 3444736 | 3219456 |
| A old 3-candidate | case_080 | 2 | 3 | makespan_cycles | 145597 | 146002 |
| A old 3-candidate | case_080 | 2 | 3 | extra_traffic_bytes | 1540096 | 1548288 |
| A old 3-candidate | case_080 | 2 | 3 | cache_hit_rate | 0.38882282996432815 | 0.26334519572953735 |
| A old 3-candidate | case_080 | 3 | 3 | makespan_cycles | 100575 | 100905 |
| A old 3-candidate | case_080 | 3 | 3 | extra_traffic_bytes | 2428928 | 2555904 |
| A old 3-candidate | case_080 | 3 | 3 | cache_hit_rate | 0.43100189035916825 | 0.3434343434343434 |
| A old 3-candidate | case_080 | 4 | 3 | makespan_cycles | 84170 | 122173 |
| A old 3-candidate | case_080 | 4 | 3 | extra_traffic_bytes | 3297280 | 3170304 |
| A old 3-candidate | case_080 | 4 | 3 | cache_hit_rate | 0.40585443037974683 | 0.3193209377526273 |
| A old 3-candidate | case_080 | 5 | 3 | makespan_cycles | 74334 | 95538 |
| A old 3-candidate | case_080 | 5 | 3 | extra_traffic_bytes | 3444736 | 3219456 |
| A old 3-candidate | case_080 | 5 | 3 | cache_hit_rate | 0.35851966075558983 | 0.2463884430176565 |
| A old 3-candidate | case_082 | 2 | 1 | makespan_cycles | 509760 | 632699 |
| A old 3-candidate | case_082 | 2 | 1 | extra_traffic_bytes | 2250404 | 1513462 |
| A old 3-candidate | case_082 | 3 | 1 | makespan_cycles | 457088 | 478568 |
| A old 3-candidate | case_082 | 3 | 1 | extra_traffic_bytes | 2307028 | 2250404 |
| A old 3-candidate | case_082 | 4 | 1 | makespan_cycles | 397471 | 472166 |
| A old 3-candidate | case_082 | 4 | 1 | extra_traffic_bytes | 3187736 | 2088774 |
| A old 3-candidate | case_082 | 5 | 1 | makespan_cycles | 348449 | 429239 |
| A old 3-candidate | case_082 | 5 | 1 | extra_traffic_bytes | 3464450 | 3289340 |
| A old 3-candidate | case_082 | 2 | 2 | makespan_cycles | 493023 | 617434 |
| A old 3-candidate | case_082 | 2 | 2 | extra_traffic_bytes | 867270 | 376070 |
| A old 3-candidate | case_082 | 3 | 2 | makespan_cycles | 427776 | 470491 |
| A old 3-candidate | case_082 | 3 | 2 | extra_traffic_bytes | 1306252 | 1070282 |
| A old 3-candidate | case_082 | 4 | 2 | makespan_cycles | 386109 | 448248 |
| A old 3-candidate | case_082 | 4 | 2 | extra_traffic_bytes | 1739920 | 1517038 |
| A old 3-candidate | case_082 | 5 | 2 | makespan_cycles | 334235 | 408986 |
| A old 3-candidate | case_082 | 5 | 2 | extra_traffic_bytes | 2236054 | 1919956 |
| A old 3-candidate | case_082 | 2 | 3 | makespan_cycles | 493023 | 617434 |
| A old 3-candidate | case_082 | 2 | 3 | extra_traffic_bytes | 867270 | 376070 |
| A old 3-candidate | case_082 | 2 | 3 | cache_hit_rate | 0.14540022476827727 | 0.1412720545123988 |
| A old 3-candidate | case_082 | 3 | 3 | makespan_cycles | 427776 | 470491 |
| A old 3-candidate | case_082 | 3 | 3 | extra_traffic_bytes | 1306252 | 1070282 |
| A old 3-candidate | case_082 | 3 | 3 | cache_hit_rate | 0.1941638373605823 | 0.2366033051488985 |
| A old 3-candidate | case_082 | 4 | 3 | makespan_cycles | 386109 | 448233 |
| A old 3-candidate | case_082 | 4 | 3 | extra_traffic_bytes | 1739920 | 1517038 |
| A old 3-candidate | case_082 | 4 | 3 | cache_hit_rate | 0.2711607353619264 | 0.2229768432488833 |
| A old 3-candidate | case_082 | 5 | 3 | makespan_cycles | 334232 | 408986 |
| A old 3-candidate | case_082 | 5 | 3 | extra_traffic_bytes | 2236054 | 1919956 |
| A old 3-candidate | case_082 | 5 | 3 | cache_hit_rate | 0.29432092312223734 | 0.30169569041735106 |
| A old 3-candidate | case_083 | 2 | 1 | makespan_cycles | 620627 | 644672 |
| A old 3-candidate | case_083 | 2 | 1 | extra_traffic_bytes | 15511648 | 14241216 |
| A old 3-candidate | case_083 | 5 | 1 | makespan_cycles | 429644 | 440575 |
| A old 3-candidate | case_083 | 5 | 1 | extra_traffic_bytes | 20913024 | 18655968 |
| A old 3-candidate | case_083 | 2 | 2 | makespan_cycles | 567248 | 644672 |
| A old 3-candidate | case_083 | 2 | 2 | extra_traffic_bytes | 14676288 | 14241216 |
| A old 3-candidate | case_083 | 3 | 2 | makespan_cycles | 434884 | 488493 |
| A old 3-candidate | case_083 | 3 | 2 | extra_traffic_bytes | 15106720 | 15277824 |
| A old 3-candidate | case_083 | 4 | 2 | makespan_cycles | 385473 | 441899 |
| A old 3-candidate | case_083 | 4 | 2 | extra_traffic_bytes | 15813216 | 14943072 |
| A old 3-candidate | case_083 | 5 | 2 | makespan_cycles | 410129 | 431604 |
| A old 3-candidate | case_083 | 5 | 2 | extra_traffic_bytes | 15908352 | 16594432 |
| A old 3-candidate | case_083 | 2 | 3 | makespan_cycles | 496070 | 535329 |
| A old 3-candidate | case_083 | 2 | 3 | extra_traffic_bytes | 14676288 | 14241216 |
| A old 3-candidate | case_083 | 2 | 3 | cache_hit_rate | 0.7977246216044502 | 0.7076181170611782 |
| A old 3-candidate | case_083 | 3 | 3 | makespan_cycles | 357353 | 373179 |
| A old 3-candidate | case_083 | 3 | 3 | extra_traffic_bytes | 15106720 | 15277824 |
| A old 3-candidate | case_083 | 3 | 3 | cache_hit_rate | 0.775672536947772 | 0.7336948297108357 |
| A old 3-candidate | case_083 | 4 | 3 | makespan_cycles | 302691 | 325832 |
| A old 3-candidate | case_083 | 4 | 3 | extra_traffic_bytes | 15813216 | 14943072 |
| A old 3-candidate | case_083 | 4 | 3 | cache_hit_rate | 0.7091236467322773 | 0.6531995672430106 |
| A old 3-candidate | case_083 | 5 | 3 | makespan_cycles | 276299 | 316906 |
| A old 3-candidate | case_083 | 5 | 3 | extra_traffic_bytes | 15908352 | 16594432 |
| A old 3-candidate | case_083 | 5 | 3 | cache_hit_rate | 0.7873302826724091 | 0.6441435669385273 |
| A old 3-candidate | case_085 | 2 | 1 | makespan_cycles | 3135132 | 3173476 |
| A old 3-candidate | case_085 | 2 | 1 | extra_traffic_bytes | 4849258 | 3356072 |
| A old 3-candidate | case_085 | 3 | 1 | makespan_cycles | 3005164 | 3135201 |
| A old 3-candidate | case_085 | 3 | 1 | extra_traffic_bytes | 3900750 | 4849258 |
| A old 3-candidate | case_085 | 4 | 1 | makespan_cycles | 2606477 | 3050508 |
| A old 3-candidate | case_085 | 4 | 1 | extra_traffic_bytes | 7327754 | 7639992 |
| A old 3-candidate | case_085 | 5 | 1 | makespan_cycles | 2417845 | 2837499 |
| A old 3-candidate | case_085 | 5 | 1 | extra_traffic_bytes | 9702478 | 6916262 |
| A old 3-candidate | case_085 | 2 | 2 | makespan_cycles | 2809891 | 2931580 |
| A old 3-candidate | case_085 | 2 | 2 | extra_traffic_bytes | 644998 | 525702 |
| A old 3-candidate | case_085 | 3 | 2 | makespan_cycles | 2809891 | 2931580 |
| A old 3-candidate | case_085 | 3 | 2 | extra_traffic_bytes | 644998 | 525702 |
| A old 3-candidate | case_085 | 4 | 2 | makespan_cycles | 2597952 | 2931580 |
| A old 3-candidate | case_085 | 4 | 2 | extra_traffic_bytes | 3704630 | 525702 |
| A old 3-candidate | case_085 | 5 | 2 | makespan_cycles | 2419119 | 2838554 |
| A old 3-candidate | case_085 | 5 | 2 | extra_traffic_bytes | 4913788 | 2067312 |
| A old 3-candidate | case_085 | 2 | 3 | makespan_cycles | 2809891 | 2931580 |
| A old 3-candidate | case_085 | 2 | 3 | extra_traffic_bytes | 644998 | 525702 |
| A old 3-candidate | case_085 | 2 | 3 | cache_hit_rate | 0.040631493046683585 | 0.021189683088060886 |
| A old 3-candidate | case_085 | 3 | 3 | makespan_cycles | 2809891 | 2931580 |
| A old 3-candidate | case_085 | 3 | 3 | extra_traffic_bytes | 644998 | 525702 |
| A old 3-candidate | case_085 | 3 | 3 | cache_hit_rate | 0.040631493046683585 | 0.021189683088060886 |
| A old 3-candidate | case_085 | 4 | 3 | makespan_cycles | 2597919 | 2931580 |
| A old 3-candidate | case_085 | 4 | 3 | extra_traffic_bytes | 3704630 | 525702 |
| A old 3-candidate | case_085 | 4 | 3 | cache_hit_rate | 0.1948423315445168 | 0.021189683088060886 |
| A old 3-candidate | case_085 | 5 | 3 | makespan_cycles | 2419109 | 2838535 |
| A old 3-candidate | case_085 | 5 | 3 | extra_traffic_bytes | 4913788 | 2067312 |
| A old 3-candidate | case_085 | 5 | 3 | cache_hit_rate | 0.2154055744441487 | 0.12968503909631707 |
| A old 3-candidate | case_086 | 2 | 1 | makespan_cycles | 103812 | 107830 |
| A old 3-candidate | case_086 | 2 | 1 | extra_traffic_bytes | 1015408 | 650966 |
| A old 3-candidate | case_086 | 3 | 1 | makespan_cycles | 87993 | 106882 |
| A old 3-candidate | case_086 | 3 | 1 | extra_traffic_bytes | 2123194 | 1531864 |
| A old 3-candidate | case_086 | 4 | 1 | makespan_cycles | 81415 | 98552 |
| A old 3-candidate | case_086 | 4 | 1 | extra_traffic_bytes | 1429358 | 1307162 |
| A old 3-candidate | case_086 | 5 | 1 | makespan_cycles | 77826 | 92333 |
| A old 3-candidate | case_086 | 5 | 1 | extra_traffic_bytes | 2261130 | 2251506 |
| A old 3-candidate | case_086 | 2 | 2 | makespan_cycles | 96590 | 106341 |
| A old 3-candidate | case_086 | 2 | 2 | extra_traffic_bytes | 395654 | 238022 |
| A old 3-candidate | case_086 | 3 | 2 | makespan_cycles | 76604 | 98345 |
| A old 3-candidate | case_086 | 3 | 2 | extra_traffic_bytes | 960364 | 492524 |
| A old 3-candidate | case_086 | 4 | 2 | makespan_cycles | 72822 | 90881 |
| A old 3-candidate | case_086 | 4 | 2 | extra_traffic_bytes | 1222414 | 577228 |
| A old 3-candidate | case_086 | 5 | 2 | makespan_cycles | 61798 | 76092 |
| A old 3-candidate | case_086 | 5 | 2 | extra_traffic_bytes | 1554582 | 1327634 |
| A old 3-candidate | case_086 | 2 | 3 | makespan_cycles | 96586 | 106337 |
| A old 3-candidate | case_086 | 2 | 3 | extra_traffic_bytes | 395654 | 238022 |
| A old 3-candidate | case_086 | 2 | 3 | cache_hit_rate | 0.10267331583296163 | 0.14430690355929202 |
| A old 3-candidate | case_086 | 3 | 3 | makespan_cycles | 76533 | 98278 |
| A old 3-candidate | case_086 | 3 | 3 | extra_traffic_bytes | 960364 | 492524 |
| A old 3-candidate | case_086 | 3 | 3 | cache_hit_rate | 0.19706390988434197 | 0.23751914099262936 |
| A old 3-candidate | case_086 | 4 | 3 | makespan_cycles | 72606 | 90838 |
| A old 3-candidate | case_086 | 4 | 3 | extra_traffic_bytes | 1222414 | 577228 |
| A old 3-candidate | case_086 | 4 | 3 | cache_hit_rate | 0.2728429621031949 | 0.18614376433601684 |
| A old 3-candidate | case_086 | 5 | 3 | makespan_cycles | 61238 | 75526 |
| A old 3-candidate | case_086 | 5 | 3 | extra_traffic_bytes | 1554582 | 1327634 |
| A old 3-candidate | case_086 | 5 | 3 | cache_hit_rate | 0.33310163564089756 | 0.25998641161596703 |
| A old 3-candidate | case_087 | 2 | 1 | makespan_cycles | 1987442 | 1999975 |
| A old 3-candidate | case_087 | 2 | 1 | extra_traffic_bytes | 10280448 | 10967040 |
| A old 3-candidate | case_087 | 3 | 1 | makespan_cycles | 1341585 | 1380421 |
| A old 3-candidate | case_087 | 3 | 1 | extra_traffic_bytes | 11355990 | 10206720 |
| A old 3-candidate | case_087 | 4 | 1 | makespan_cycles | 1015829 | 1027276 |
| A old 3-candidate | case_087 | 4 | 1 | extra_traffic_bytes | 13042044 | 11864700 |
| A old 3-candidate | case_087 | 5 | 1 | makespan_cycles | 813996 | 824142 |
| A old 3-candidate | case_087 | 5 | 1 | extra_traffic_bytes | 12695196 | 12257084 |
| A old 3-candidate | case_087 | 3 | 2 | makespan_cycles | 1341494 | 1380421 |
| A old 3-candidate | case_087 | 3 | 2 | extra_traffic_bytes | 11130198 | 10206720 |
| A old 3-candidate | case_087 | 4 | 2 | makespan_cycles | 1029155 | 1039974 |
| A old 3-candidate | case_087 | 4 | 2 | extra_traffic_bytes | 12180636 | 12376188 |
| A old 3-candidate | case_087 | 5 | 2 | makespan_cycles | 835840 | 841555 |
| A old 3-candidate | case_087 | 5 | 2 | extra_traffic_bytes | 12524700 | 10229760 |
| A old 3-candidate | case_087 | 3 | 3 | makespan_cycles | 1337295 | 1380212 |
| A old 3-candidate | case_087 | 3 | 3 | extra_traffic_bytes | 11130198 | 10206720 |
| A old 3-candidate | case_087 | 3 | 3 | cache_hit_rate | 0.21294263545401237 | 0.25432665128886073 |
| A old 3-candidate | case_087 | 4 | 3 | makespan_cycles | 1024107 | 1038608 |
| A old 3-candidate | case_087 | 4 | 3 | extra_traffic_bytes | 12180636 | 12376188 |
| A old 3-candidate | case_087 | 4 | 3 | cache_hit_rate | 0.2353258275293235 | 0.21784360588236068 |
| A old 3-candidate | case_087 | 5 | 3 | makespan_cycles | 833277 | 839542 |
| A old 3-candidate | case_087 | 5 | 3 | extra_traffic_bytes | 12524700 | 10229760 |
| A old 3-candidate | case_087 | 5 | 3 | cache_hit_rate | 0.2509730652743471 | 0.22628458816217836 |
| A old 3-candidate | case_088 | 2 | 1 | makespan_cycles | 174550 | 201199 |
| A old 3-candidate | case_088 | 2 | 1 | extra_traffic_bytes | 775380 | 814118 |
| A old 3-candidate | case_088 | 3 | 1 | makespan_cycles | 164501 | 175400 |
| A old 3-candidate | case_088 | 3 | 1 | extra_traffic_bytes | 910698 | 775380 |
| A old 3-candidate | case_088 | 4 | 1 | makespan_cycles | 162659 | 175001 |
| A old 3-candidate | case_088 | 4 | 1 | extra_traffic_bytes | 1019538 | 861370 |
| A old 3-candidate | case_088 | 5 | 1 | makespan_cycles | 146942 | 175756 |
| A old 3-candidate | case_088 | 5 | 1 | extra_traffic_bytes | 1705240 | 1191196 |
| A old 3-candidate | case_088 | 2 | 2 | makespan_cycles | 168949 | 200162 |
| A old 3-candidate | case_088 | 2 | 2 | extra_traffic_bytes | 262826 | 278216 |
| A old 3-candidate | case_088 | 3 | 2 | makespan_cycles | 157121 | 169758 |
| A old 3-candidate | case_088 | 3 | 2 | extra_traffic_bytes | 617102 | 268014 |
| A old 3-candidate | case_088 | 4 | 2 | makespan_cycles | 157730 | 172452 |
| A old 3-candidate | case_088 | 4 | 2 | extra_traffic_bytes | 524076 | 425106 |
| A old 3-candidate | case_088 | 5 | 2 | makespan_cycles | 137092 | 166162 |
| A old 3-candidate | case_088 | 5 | 2 | extra_traffic_bytes | 953074 | 462100 |
| A old 3-candidate | case_088 | 2 | 3 | makespan_cycles | 168941 | 200155 |
| A old 3-candidate | case_088 | 2 | 3 | extra_traffic_bytes | 262826 | 278216 |
| A old 3-candidate | case_088 | 2 | 3 | cache_hit_rate | 0.07618758000990775 | 0.10785444368842093 |
| A old 3-candidate | case_088 | 3 | 3 | makespan_cycles | 156816 | 169746 |
| A old 3-candidate | case_088 | 3 | 3 | extra_traffic_bytes | 617102 | 268014 |
| A old 3-candidate | case_088 | 3 | 3 | cache_hit_rate | 0.17634288690020203 | 0.07627619272476834 |
| A old 3-candidate | case_088 | 4 | 3 | makespan_cycles | 157729 | 172439 |
| A old 3-candidate | case_088 | 4 | 3 | extra_traffic_bytes | 524076 | 425106 |
| A old 3-candidate | case_088 | 4 | 3 | cache_hit_rate | 0.1642237361564833 | 0.13641088352185876 |
| A old 3-candidate | case_088 | 5 | 3 | makespan_cycles | 136993 | 166145 |
| A old 3-candidate | case_088 | 5 | 3 | extra_traffic_bytes | 953074 | 462100 |
| A old 3-candidate | case_088 | 5 | 3 | cache_hit_rate | 0.24030664495809292 | 0.12867471454957222 |
| A old 3-candidate | case_089 | 3 | 1 | makespan_cycles | 240421 | 243614 |
| A old 3-candidate | case_089 | 3 | 1 | extra_traffic_bytes | 2879744 | 477440 |
| A old 3-candidate | case_090 | 2 | 1 | makespan_cycles | 670752 | 691468 |
| A old 3-candidate | case_090 | 2 | 1 | extra_traffic_bytes | 23057256 | 25941504 |
| A old 3-candidate | case_090 | 3 | 1 | makespan_cycles | 544443 | 591766 |
| A old 3-candidate | case_090 | 3 | 1 | extra_traffic_bytes | 25724160 | 23057256 |
| A old 3-candidate | case_090 | 4 | 1 | makespan_cycles | 490036 | 490413 |
| A old 3-candidate | case_090 | 4 | 1 | extra_traffic_bytes | 25816032 | 23222688 |
| A old 3-candidate | case_090 | 5 | 1 | makespan_cycles | 475008 | 479007 |
| A old 3-candidate | case_090 | 5 | 1 | extra_traffic_bytes | 23713152 | 25262400 |
| A old 3-candidate | case_090 | 2 | 2 | makespan_cycles | 648571 | 697151 |
| A old 3-candidate | case_090 | 2 | 2 | extra_traffic_bytes | 23285880 | 21136944 |
| A old 3-candidate | case_090 | 3 | 2 | makespan_cycles | 548126 | 582283 |
| A old 3-candidate | case_090 | 3 | 2 | extra_traffic_bytes | 23669400 | 22793808 |
| A old 3-candidate | case_090 | 4 | 2 | makespan_cycles | 502324 | 530021 |
| A old 3-candidate | case_090 | 4 | 2 | extra_traffic_bytes | 25403208 | 24445536 |
| A old 3-candidate | case_090 | 2 | 3 | makespan_cycles | 612556 | 695298 |
| A old 3-candidate | case_090 | 2 | 3 | extra_traffic_bytes | 23285880 | 21136944 |
| A old 3-candidate | case_090 | 2 | 3 | cache_hit_rate | 0.21697919980065336 | 0.013617281737076721 |
| A old 3-candidate | case_090 | 3 | 3 | makespan_cycles | 507275 | 515084 |
| A old 3-candidate | case_090 | 3 | 3 | extra_traffic_bytes | 23669400 | 22793808 |
| A old 3-candidate | case_090 | 3 | 3 | cache_hit_rate | 0.20665392609538688 | 0.40103875119023574 |
| A old 3-candidate | case_090 | 4 | 3 | makespan_cycles | 472016 | 492496 |
| A old 3-candidate | case_090 | 4 | 3 | extra_traffic_bytes | 25403208 | 24445536 |
| A old 3-candidate | case_090 | 4 | 3 | cache_hit_rate | 0.13572965531174158 | 0.1348186206722246 |
| A old 3-candidate | case_091 | 2 | 1 | makespan_cycles | 4566464 | 4575472 |
| A old 3-candidate | case_091 | 2 | 1 | extra_traffic_bytes | 62865728 | 62077408 |
| A old 3-candidate | case_091 | 3 | 1 | makespan_cycles | 3061801 | 3062023 |
| A old 3-candidate | case_091 | 3 | 1 | extra_traffic_bytes | 68343456 | 64167904 |
| A old 3-candidate | case_091 | 4 | 1 | makespan_cycles | 2313214 | 2323731 |
| A old 3-candidate | case_091 | 4 | 1 | extra_traffic_bytes | 69584192 | 69276992 |
| A old 3-candidate | case_091 | 5 | 1 | makespan_cycles | 1865363 | 1893654 |
| A old 3-candidate | case_091 | 5 | 1 | extra_traffic_bytes | 70055744 | 67128480 |
| A old 3-candidate | case_091 | 2 | 2 | makespan_cycles | 4598973 | 4600383 |
| A old 3-candidate | case_091 | 2 | 2 | extra_traffic_bytes | 57466336 | 55925376 |
| A old 3-candidate | case_091 | 3 | 2 | makespan_cycles | 3074147 | 3078899 |
| A old 3-candidate | case_091 | 3 | 2 | extra_traffic_bytes | 61059040 | 68493280 |
| A old 3-candidate | case_091 | 4 | 2 | makespan_cycles | 2330786 | 2337346 |
| A old 3-candidate | case_091 | 4 | 2 | extra_traffic_bytes | 62412960 | 62077408 |
| A old 3-candidate | case_091 | 5 | 2 | makespan_cycles | 1881007 | 1893654 |
| A old 3-candidate | case_091 | 5 | 2 | extra_traffic_bytes | 65175872 | 67128480 |
| A old 3-candidate | case_091 | 2 | 3 | makespan_cycles | 4585504 | 4589519 |
| A old 3-candidate | case_091 | 2 | 3 | extra_traffic_bytes | 57466336 | 55925376 |
| A old 3-candidate | case_091 | 2 | 3 | cache_hit_rate | 0.1876090903136551 | 0.11734671921012671 |
| A old 3-candidate | case_091 | 3 | 3 | makespan_cycles | 3060575 | 3071989 |
| A old 3-candidate | case_091 | 3 | 3 | extra_traffic_bytes | 61059040 | 68493280 |
| A old 3-candidate | case_091 | 3 | 3 | cache_hit_rate | 0.15877121763356664 | 0.15928185596601632 |
| A old 3-candidate | case_091 | 4 | 3 | makespan_cycles | 2316579 | 2316270 |
| A old 3-candidate | case_091 | 4 | 3 | extra_traffic_bytes | 62412960 | 62077408 |
| A old 3-candidate | case_091 | 4 | 3 | cache_hit_rate | 0.1699514305140754 | 0.22508265478446327 |
| A old 3-candidate | case_091 | 5 | 3 | makespan_cycles | 1874571 | 1874389 |
| A old 3-candidate | case_091 | 5 | 3 | extra_traffic_bytes | 65175872 | 67128480 |
| A old 3-candidate | case_091 | 5 | 3 | cache_hit_rate | 0.19745995735805577 | 0.17339710382905338 |
| A old 3-candidate | case_092 | 5 | 1 | makespan_cycles | 1603666 | 1707526 |
| A old 3-candidate | case_092 | 5 | 1 | extra_traffic_bytes | 66980256 | 69058400 |
| A old 3-candidate | case_092 | 3 | 2 | makespan_cycles | 2055275 | 2207674 |
| A old 3-candidate | case_092 | 3 | 2 | extra_traffic_bytes | 67654880 | 67219808 |
| A old 3-candidate | case_092 | 4 | 2 | makespan_cycles | 1717010 | 1828855 |
| A old 3-candidate | case_092 | 4 | 2 | extra_traffic_bytes | 68050528 | 68485600 |
| A old 3-candidate | case_092 | 5 | 2 | makespan_cycles | 1565456 | 1638060 |
| A old 3-candidate | case_092 | 5 | 2 | extra_traffic_bytes | 68285472 | 66980256 |
| A old 3-candidate | case_092 | 3 | 3 | makespan_cycles | 1590694 | 1762662 |
| A old 3-candidate | case_092 | 3 | 3 | extra_traffic_bytes | 67654880 | 67219808 |
| A old 3-candidate | case_092 | 3 | 3 | cache_hit_rate | 0.776551379861252 | 0.6720609721792323 |
| A old 3-candidate | case_092 | 4 | 3 | makespan_cycles | 1332755 | 1331093 |
| A old 3-candidate | case_092 | 4 | 3 | extra_traffic_bytes | 68050528 | 68485600 |
| A old 3-candidate | case_092 | 4 | 3 | cache_hit_rate | 0.7005400955689493 | 0.7428272284179785 |
| A old 3-candidate | case_092 | 5 | 3 | makespan_cycles | 1124798 | 1351088 |
| A old 3-candidate | case_092 | 5 | 3 | extra_traffic_bytes | 68285472 | 66980256 |
| A old 3-candidate | case_092 | 5 | 3 | cache_hit_rate | 0.7237180967512493 | 0.5806584784442503 |
| A old 3-candidate | case_094 | 2 | 1 | makespan_cycles | 45502 | 46626 |
| A old 3-candidate | case_094 | 2 | 1 | extra_traffic_bytes | 263232 | 318528 |
| A old 3-candidate | case_094 | 3 | 1 | makespan_cycles | 31472 | 32345 |
| A old 3-candidate | case_094 | 3 | 1 | extra_traffic_bytes | 156672 | 212256 |
| A old 3-candidate | case_094 | 2 | 2 | makespan_cycles | 45262 | 47933 |
| A old 3-candidate | case_094 | 3 | 2 | makespan_cycles | 31472 | 32345 |
| A old 3-candidate | case_094 | 3 | 2 | extra_traffic_bytes | 156672 | 212256 |
| A old 3-candidate | case_094 | 2 | 3 | makespan_cycles | 45262 | 47933 |
| A old 3-candidate | case_094 | 2 | 3 | cache_hit_rate | 0.18398891966759004 | 0.04038781163434903 |
| A old 3-candidate | case_094 | 3 | 3 | makespan_cycles | 31472 | 32345 |
| A old 3-candidate | case_094 | 3 | 3 | extra_traffic_bytes | 156672 | 212256 |
| A old 3-candidate | case_094 | 3 | 3 | cache_hit_rate | 0.24947770700636943 | 0.31050463439752835 |
| A old 3-candidate | case_096 | 3 | 1 | makespan_cycles | 28322 | 30315 |
| A old 3-candidate | case_096 | 3 | 1 | extra_traffic_bytes | 323796 | 256068 |
| A old 3-candidate | case_096 | 4 | 1 | makespan_cycles | 28150 | 30874 |
| A old 3-candidate | case_096 | 4 | 1 | extra_traffic_bytes | 561516 | 379704 |
| A old 3-candidate | case_096 | 3 | 2 | makespan_cycles | 28004 | 30061 |
| A old 3-candidate | case_096 | 3 | 2 | extra_traffic_bytes | 76040 | 120960 |
| A old 3-candidate | case_096 | 4 | 2 | makespan_cycles | 27180 | 30487 |
| A old 3-candidate | case_096 | 4 | 2 | extra_traffic_bytes | 132492 | 188364 |
| A old 3-candidate | case_096 | 5 | 2 | extra_traffic_bytes | 167440 | 224464 |
| A old 3-candidate | case_096 | 3 | 3 | makespan_cycles | 28004 | 30061 |
| A old 3-candidate | case_096 | 3 | 3 | extra_traffic_bytes | 76040 | 120960 |
| A old 3-candidate | case_096 | 3 | 3 | cache_hit_rate | 0.0724285355017185 | 0.36519533844574603 |
| A old 3-candidate | case_096 | 4 | 3 | makespan_cycles | 27180 | 30487 |
| A old 3-candidate | case_096 | 4 | 3 | extra_traffic_bytes | 132492 | 188364 |
| A old 3-candidate | case_096 | 4 | 3 | cache_hit_rate | 0.06386070151073973 | 0.3800330140635897 |
| A old 3-candidate | case_096 | 5 | 3 | extra_traffic_bytes | 167440 | 224464 |
| A old 3-candidate | case_096 | 5 | 3 | cache_hit_rate | 0.2480751511813859 | 0.3652591577029601 |
| A old 3-candidate | case_097 | 2 | 1 | makespan_cycles | 5250292 | 5318103 |
| A old 3-candidate | case_097 | 2 | 1 | extra_traffic_bytes | 17076224 | 15982592 |
| A old 3-candidate | case_097 | 3 | 1 | makespan_cycles | 3561251 | 3572277 |
| A old 3-candidate | case_097 | 3 | 1 | extra_traffic_bytes | 19681280 | 17076224 |
| A old 3-candidate | case_097 | 4 | 1 | makespan_cycles | 2588186 | 2636907 |
| A old 3-candidate | case_097 | 4 | 1 | extra_traffic_bytes | 23957504 | 19877888 |
| A old 3-candidate | case_097 | 5 | 1 | makespan_cycles | 2104977 | 2150749 |
| A old 3-candidate | case_097 | 5 | 1 | extra_traffic_bytes | 26214400 | 21463040 |
| A old 3-candidate | case_097 | 2 | 2 | makespan_cycles | 5303063 | 5369057 |
| A old 3-candidate | case_097 | 2 | 2 | extra_traffic_bytes | 17854464 | 18100224 |
| A old 3-candidate | case_097 | 5 | 2 | makespan_cycles | 2129252 | 2167066 |
| A old 3-candidate | case_097 | 5 | 2 | extra_traffic_bytes | 17321984 | 17305600 |
| A old 3-candidate | case_097 | 2 | 3 | makespan_cycles | 5301638 | 5368306 |
| A old 3-candidate | case_097 | 2 | 3 | extra_traffic_bytes | 17854464 | 18100224 |
| A old 3-candidate | case_097 | 2 | 3 | cache_hit_rate | 0.18540470457492128 | 0.19976186114673017 |
| A old 3-candidate | case_097 | 5 | 3 | makespan_cycles | 2127656 | 2166367 |
| A old 3-candidate | case_097 | 5 | 3 | extra_traffic_bytes | 17321984 | 17305600 |
| A old 3-candidate | case_097 | 5 | 3 | cache_hit_rate | 0.25403302334408806 | 0.21756885090218422 |
| A old 3-candidate | case_098 | 3 | 1 | makespan_cycles | 78721 | 82543 |
| A old 3-candidate | case_098 | 3 | 1 | extra_traffic_bytes | 606272 | 639052 |
| A old 3-candidate | case_098 | 4 | 1 | makespan_cycles | 81829 | 85514 |
| A old 3-candidate | case_098 | 4 | 1 | extra_traffic_bytes | 725140 | 639056 |
| A old 3-candidate | case_098 | 5 | 1 | makespan_cycles | 80154 | 81226 |
| A old 3-candidate | case_098 | 5 | 1 | extra_traffic_bytes | 639104 | 639112 |
| A old 3-candidate | case_098 | 3 | 2 | makespan_cycles | 77651 | 80880 |
| A old 3-candidate | case_098 | 3 | 2 | extra_traffic_bytes | 81956 | 65560 |
| A old 3-candidate | case_098 | 4 | 2 | makespan_cycles | 79035 | 83874 |
| A old 3-candidate | case_098 | 4 | 2 | extra_traffic_bytes | 114756 | 16424 |
| A old 3-candidate | case_098 | 5 | 2 | makespan_cycles | 76713 | 78841 |
| A old 3-candidate | case_098 | 5 | 2 | extra_traffic_bytes | 114732 | 98332 |
| A old 3-candidate | case_098 | 3 | 3 | makespan_cycles | 77651 | 80880 |
| A old 3-candidate | case_098 | 3 | 3 | extra_traffic_bytes | 81956 | 65560 |
| A old 3-candidate | case_098 | 3 | 3 | cache_hit_rate | 0.10504584214913125 | 0.08584077751290178 |
| A old 3-candidate | case_098 | 4 | 3 | makespan_cycles | 79035 | 83874 |
| A old 3-candidate | case_098 | 4 | 3 | extra_traffic_bytes | 114756 | 16424 |
| A old 3-candidate | case_098 | 4 | 3 | cache_hit_rate | 0.141131185749058 | 0.02293662748699455 |
| A old 3-candidate | case_098 | 5 | 3 | makespan_cycles | 76713 | 78841 |
| A old 3-candidate | case_098 | 5 | 3 | extra_traffic_bytes | 114732 | 98332 |
| A old 3-candidate | case_098 | 5 | 3 | cache_hit_rate | 0.14113326983517552 | 0.12346181379752082 |
| A old 3-candidate | case_099 | 2 | 1 | makespan_cycles | 805057 | 806295 |
| A old 3-candidate | case_099 | 2 | 1 | extra_traffic_bytes | 8024064 | 6750208 |
| A old 3-candidate | case_099 | 3 | 1 | makespan_cycles | 539349 | 542684 |
| A old 3-candidate | case_099 | 3 | 1 | extra_traffic_bytes | 7512064 | 9605120 |
| A old 3-candidate | case_099 | 4 | 1 | makespan_cycles | 405089 | 406827 |
| A old 3-candidate | case_099 | 4 | 1 | extra_traffic_bytes | 8024064 | 10227712 |
| A old 3-candidate | case_099 | 5 | 1 | makespan_cycles | 337262 | 341164 |
| A old 3-candidate | case_099 | 5 | 1 | extra_traffic_bytes | 8511488 | 10670080 |
| A old 3-candidate | case_099 | 3 | 2 | makespan_cycles | 539349 | 544296 |
| A old 3-candidate | case_099 | 3 | 2 | extra_traffic_bytes | 7512064 | 7876608 |
| A old 3-candidate | case_099 | 4 | 2 | makespan_cycles | 405089 | 410742 |
| A old 3-candidate | case_099 | 4 | 2 | extra_traffic_bytes | 8024064 | 8425472 |
| A old 3-candidate | case_099 | 5 | 2 | makespan_cycles | 337262 | 345317 |
| A old 3-candidate | case_099 | 5 | 2 | extra_traffic_bytes | 8511488 | 9277440 |
| A old 3-candidate | case_099 | 3 | 3 | makespan_cycles | 538740 | 543219 |
| A old 3-candidate | case_099 | 3 | 3 | extra_traffic_bytes | 7512064 | 7876608 |
| A old 3-candidate | case_099 | 3 | 3 | cache_hit_rate | 0.41956117326265896 | 0.4595598180253289 |
| A old 3-candidate | case_099 | 4 | 3 | makespan_cycles | 403762 | 407249 |
| A old 3-candidate | case_099 | 4 | 3 | extra_traffic_bytes | 8024064 | 8425472 |
| A old 3-candidate | case_099 | 4 | 3 | cache_hit_rate | 0.4519774011299435 | 0.4556051297624331 |
| A old 3-candidate | case_099 | 5 | 3 | makespan_cycles | 327286 | 330538 |
| A old 3-candidate | case_099 | 5 | 3 | extra_traffic_bytes | 8511488 | 9277440 |
| A old 3-candidate | case_099 | 5 | 3 | cache_hit_rate | 0.47690346505968245 | 0.481349025727724 |
| A old 3-candidate | case_100 | 2 | 1 | makespan_cycles | 73856 | 76968 |
| A old 3-candidate | case_100 | 3 | 1 | makespan_cycles | 55721 | 69477 |
| A old 3-candidate | case_100 | 3 | 1 | extra_traffic_bytes | 1206304 | 614944 |
| A old 3-candidate | case_100 | 4 | 1 | makespan_cycles | 57789 | 75526 |
| A old 3-candidate | case_100 | 4 | 1 | extra_traffic_bytes | 1273896 | 749084 |
| A old 3-candidate | case_100 | 5 | 1 | makespan_cycles | 58041 | 62443 |
| A old 3-candidate | case_100 | 5 | 1 | extra_traffic_bytes | 1261620 | 1249376 |
| A old 3-candidate | case_100 | 2 | 2 | makespan_cycles | 73732 | 76730 |
| A old 3-candidate | case_100 | 3 | 2 | makespan_cycles | 54721 | 69712 |
| A old 3-candidate | case_100 | 3 | 2 | extra_traffic_bytes | 215556 | 238084 |
| A old 3-candidate | case_100 | 4 | 2 | makespan_cycles | 57460 | 76763 |
| A old 3-candidate | case_100 | 4 | 2 | extra_traffic_bytes | 160260 | 139776 |
| A old 3-candidate | case_100 | 5 | 2 | makespan_cycles | 57548 | 61112 |
| A old 3-candidate | case_100 | 5 | 2 | extra_traffic_bytes | 275460 | 402948 |
| A old 3-candidate | case_100 | 2 | 3 | makespan_cycles | 73732 | 76730 |
| A old 3-candidate | case_100 | 2 | 3 | cache_hit_rate | 0.13420441231954566 | 0.061002005599793484 |
| A old 3-candidate | case_100 | 3 | 3 | makespan_cycles | 54721 | 69712 |
| A old 3-candidate | case_100 | 3 | 3 | extra_traffic_bytes | 215556 | 238084 |
| A old 3-candidate | case_100 | 3 | 3 | cache_hit_rate | 0.33082448277979004 | 0.3531883077580375 |
| A old 3-candidate | case_100 | 4 | 3 | makespan_cycles | 57460 | 76763 |
| A old 3-candidate | case_100 | 4 | 3 | extra_traffic_bytes | 160260 | 139776 |
| A old 3-candidate | case_100 | 4 | 3 | cache_hit_rate | 0.17602940979163592 | 0.05068584985289572 |
| A old 3-candidate | case_100 | 5 | 3 | makespan_cycles | 57347 | 61112 |
| A old 3-candidate | case_100 | 5 | 3 | extra_traffic_bytes | 275460 | 402948 |
| A old 3-candidate | case_100 | 5 | 3 | cache_hit_rate | 0.3094464372055368 | 0.41438365961342244 |
| D adaptive-budget | case_002 | 4 | 1 | makespan_cycles | 68661 | 69495 |
| D adaptive-budget | case_002 | 4 | 1 | extra_traffic_bytes | 129024 | 101376 |
| D adaptive-budget | case_002 | 2 | 2 | makespan_cycles | 132232 | 132476 |
| D adaptive-budget | case_002 | 2 | 2 | extra_traffic_bytes | 21504 | 24576 |
| D adaptive-budget | case_002 | 4 | 2 | makespan_cycles | 67188 | 67304 |
| D adaptive-budget | case_002 | 4 | 2 | extra_traffic_bytes | 67584 | 55296 |
| D adaptive-budget | case_002 | 5 | 2 | makespan_cycles | 54429 | 54709 |
| D adaptive-budget | case_002 | 5 | 2 | extra_traffic_bytes | 70656 | 104448 |
| D adaptive-budget | case_002 | 2 | 3 | makespan_cycles | 132232 | 132476 |
| D adaptive-budget | case_002 | 2 | 3 | extra_traffic_bytes | 21504 | 24576 |
| D adaptive-budget | case_002 | 4 | 3 | makespan_cycles | 67188 | 67304 |
| D adaptive-budget | case_002 | 4 | 3 | extra_traffic_bytes | 67584 | 55296 |
| D adaptive-budget | case_002 | 5 | 3 | makespan_cycles | 54429 | 54709 |
| D adaptive-budget | case_002 | 5 | 3 | extra_traffic_bytes | 70656 | 104448 |
| D adaptive-budget | case_003 | 2 | 1 | makespan_cycles | 524516 | 525218 |
| D adaptive-budget | case_003 | 2 | 1 | extra_traffic_bytes | 1147368 | 1327080 |
| D adaptive-budget | case_003 | 3 | 1 | makespan_cycles | 454424 | 546524 |
| D adaptive-budget | case_003 | 3 | 1 | extra_traffic_bytes | 2182020 | 1524656 |
| D adaptive-budget | case_003 | 4 | 1 | makespan_cycles | 443418 | 471793 |
| D adaptive-budget | case_003 | 4 | 1 | extra_traffic_bytes | 4023246 | 1751436 |
| D adaptive-budget | case_003 | 5 | 1 | makespan_cycles | 429272 | 448260 |
| D adaptive-budget | case_003 | 5 | 1 | extra_traffic_bytes | 3548770 | 3145660 |
| D adaptive-budget | case_003 | 2 | 2 | makespan_cycles | 523841 | 524843 |
| D adaptive-budget | case_003 | 2 | 2 | extra_traffic_bytes | 87944 | 71304 |
| D adaptive-budget | case_003 | 3 | 2 | makespan_cycles | 447125 | 544159 |
| D adaptive-budget | case_003 | 3 | 2 | extra_traffic_bytes | 855120 | 318986 |
| D adaptive-budget | case_003 | 4 | 2 | makespan_cycles | 415422 | 467935 |
| D adaptive-budget | case_003 | 4 | 2 | extra_traffic_bytes | 1549786 | 677454 |
| D adaptive-budget | case_003 | 5 | 2 | makespan_cycles | 410992 | 428631 |
| D adaptive-budget | case_003 | 5 | 2 | extra_traffic_bytes | 1771294 | 1156116 |
| D adaptive-budget | case_003 | 2 | 3 | makespan_cycles | 523841 | 524843 |
| D adaptive-budget | case_003 | 2 | 3 | extra_traffic_bytes | 87944 | 71304 |
| D adaptive-budget | case_003 | 2 | 3 | cache_hit_rate | 0.024467297114792525 | 0.02461963045111544 |
| D adaptive-budget | case_003 | 3 | 3 | makespan_cycles | 447118 | 544150 |
| D adaptive-budget | case_003 | 3 | 3 | extra_traffic_bytes | 855120 | 318986 |
| D adaptive-budget | case_003 | 3 | 3 | cache_hit_rate | 0.25147061527805303 | 0.1054284717154732 |
| D adaptive-budget | case_003 | 4 | 3 | makespan_cycles | 415413 | 467922 |
| D adaptive-budget | case_003 | 4 | 3 | extra_traffic_bytes | 1549786 | 677454 |
| D adaptive-budget | case_003 | 4 | 3 | cache_hit_rate | 0.2148974679854715 | 0.20634510108194318 |
| D adaptive-budget | case_003 | 5 | 3 | makespan_cycles | 410824 | 428611 |
| D adaptive-budget | case_003 | 5 | 3 | extra_traffic_bytes | 1771294 | 1156116 |
| D adaptive-budget | case_003 | 5 | 3 | cache_hit_rate | 0.3072619207768225 | 0.1882140783717021 |
| D adaptive-budget | case_005 | 2 | 1 | makespan_cycles | 81892 | 93613 |
| D adaptive-budget | case_005 | 2 | 1 | extra_traffic_bytes | 1020258 | 208208 |
| D adaptive-budget | case_005 | 3 | 1 | makespan_cycles | 74538 | 79778 |
| D adaptive-budget | case_005 | 3 | 1 | extra_traffic_bytes | 1121198 | 1020258 |
| D adaptive-budget | case_005 | 4 | 1 | makespan_cycles | 68665 | 71504 |
| D adaptive-budget | case_005 | 4 | 1 | extra_traffic_bytes | 1008126 | 1197244 |
| D adaptive-budget | case_005 | 5 | 1 | makespan_cycles | 68804 | 75668 |
| D adaptive-budget | case_005 | 5 | 1 | extra_traffic_bytes | 1924394 | 1880832 |
| D adaptive-budget | case_005 | 2 | 2 | makespan_cycles | 74702 | 90499 |
| D adaptive-budget | case_005 | 2 | 2 | extra_traffic_bytes | 390950 | 0 |
| D adaptive-budget | case_005 | 3 | 2 | makespan_cycles | 68494 | 73341 |
| D adaptive-budget | case_005 | 3 | 2 | extra_traffic_bytes | 566924 | 500074 |
| D adaptive-budget | case_005 | 4 | 2 | makespan_cycles | 58074 | 65363 |
| D adaptive-budget | case_005 | 4 | 2 | extra_traffic_bytes | 1095184 | 629772 |
| D adaptive-budget | case_005 | 5 | 2 | makespan_cycles | 54151 | 62299 |
| D adaptive-budget | case_005 | 5 | 2 | extra_traffic_bytes | 1263250 | 1023476 |
| D adaptive-budget | case_005 | 2 | 3 | makespan_cycles | 74698 | 90499 |
| D adaptive-budget | case_005 | 2 | 3 | extra_traffic_bytes | 390950 | 0 |
| D adaptive-budget | case_005 | 2 | 3 | cache_hit_rate | 0.2417316804671421 | 0.0 |
| D adaptive-budget | case_005 | 3 | 3 | makespan_cycles | 68459 | 73336 |
| D adaptive-budget | case_005 | 3 | 3 | extra_traffic_bytes | 566924 | 500074 |
| D adaptive-budget | case_005 | 3 | 3 | cache_hit_rate | 0.2601919956498726 | 0.29041662663335893 |
| D adaptive-budget | case_005 | 4 | 3 | makespan_cycles | 57364 | 65307 |
| D adaptive-budget | case_005 | 4 | 3 | extra_traffic_bytes | 1095184 | 629772 |
| D adaptive-budget | case_005 | 4 | 3 | cache_hit_rate | 0.31487307624532984 | 0.2641435015899884 |
| D adaptive-budget | case_005 | 5 | 3 | makespan_cycles | 53679 | 61704 |
| D adaptive-budget | case_005 | 5 | 3 | extra_traffic_bytes | 1263250 | 1023476 |
| D adaptive-budget | case_005 | 5 | 3 | cache_hit_rate | 0.317447654136538 | 0.3415988858733884 |
| D adaptive-budget | case_009 | 2 | 1 | makespan_cycles | 96996 | 107230 |
| D adaptive-budget | case_009 | 2 | 1 | extra_traffic_bytes | 175778 | 139666 |
| D adaptive-budget | case_009 | 3 | 1 | makespan_cycles | 93066 | 94523 |
| D adaptive-budget | case_009 | 3 | 1 | extra_traffic_bytes | 428884 | 175778 |
| D adaptive-budget | case_009 | 4 | 1 | makespan_cycles | 92742 | 94945 |
| D adaptive-budget | case_009 | 4 | 1 | extra_traffic_bytes | 258162 | 211732 |
| D adaptive-budget | case_009 | 5 | 1 | makespan_cycles | 91899 | 92478 |
| D adaptive-budget | case_009 | 5 | 1 | extra_traffic_bytes | 240876 | 313114 |
| D adaptive-budget | case_009 | 2 | 2 | makespan_cycles | 93902 | 107039 |
| D adaptive-budget | case_009 | 2 | 2 | extra_traffic_bytes | 34212 | 34340 |
| D adaptive-budget | case_009 | 3 | 2 | makespan_cycles | 88523 | 93911 |
| D adaptive-budget | case_009 | 3 | 2 | extra_traffic_bytes | 41544 | 58822 |
| D adaptive-budget | case_009 | 4 | 2 | makespan_cycles | 91701 | 93470 |
| D adaptive-budget | case_009 | 4 | 2 | extra_traffic_bytes | 55270 | 67626 |
| D adaptive-budget | case_009 | 2 | 3 | makespan_cycles | 93902 | 107039 |
| D adaptive-budget | case_009 | 2 | 3 | extra_traffic_bytes | 34212 | 34340 |
| D adaptive-budget | case_009 | 2 | 3 | cache_hit_rate | 0.050720088275022356 | 0.046909485962605066 |
| D adaptive-budget | case_009 | 3 | 3 | makespan_cycles | 88523 | 93911 |
| D adaptive-budget | case_009 | 3 | 3 | extra_traffic_bytes | 41544 | 58822 |
| D adaptive-budget | case_009 | 3 | 3 | cache_hit_rate | 0.008041694817102596 | 0.07822768246583309 |
| D adaptive-budget | case_009 | 4 | 3 | makespan_cycles | 91701 | 93470 |
| D adaptive-budget | case_009 | 4 | 3 | extra_traffic_bytes | 55270 | 67626 |
| D adaptive-budget | case_009 | 4 | 3 | cache_hit_rate | 0.07500511456628478 | 0.048191684996213895 |
| D adaptive-budget | case_014 | 2 | 1 | makespan_cycles | 8837096 | 8851950 |
| D adaptive-budget | case_014 | 2 | 1 | extra_traffic_bytes | 83584680 | 82607784 |
| D adaptive-budget | case_014 | 3 | 1 | makespan_cycles | 5951383 | 5983450 |
| D adaptive-budget | case_014 | 3 | 1 | extra_traffic_bytes | 95654184 | 79230120 |
| D adaptive-budget | case_014 | 4 | 1 | makespan_cycles | 4542574 | 4547323 |
| D adaptive-budget | case_014 | 4 | 1 | extra_traffic_bytes | 93006744 | 91491624 |
| D adaptive-budget | case_014 | 5 | 1 | makespan_cycles | 3683767 | 3727105 |
| D adaptive-budget | case_014 | 5 | 1 | extra_traffic_bytes | 94873896 | 87768120 |
| D adaptive-budget | case_014 | 3 | 2 | makespan_cycles | 5980121 | 5983450 |
| D adaptive-budget | case_014 | 3 | 2 | extra_traffic_bytes | 78573072 | 79230120 |
| D adaptive-budget | case_014 | 4 | 2 | makespan_cycles | 4558538 | 4560193 |
| D adaptive-budget | case_014 | 4 | 2 | extra_traffic_bytes | 82049040 | 82607784 |
| D adaptive-budget | case_014 | 3 | 3 | makespan_cycles | 5962635 | 5947146 |
| D adaptive-budget | case_014 | 3 | 3 | extra_traffic_bytes | 78573072 | 79230120 |
| D adaptive-budget | case_014 | 3 | 3 | cache_hit_rate | 0.18093170904646338 | 0.24614322176272938 |
| D adaptive-budget | case_014 | 4 | 3 | makespan_cycles | 4540973 | 4515853 |
| D adaptive-budget | case_014 | 4 | 3 | extra_traffic_bytes | 82049040 | 82607784 |
| D adaptive-budget | case_014 | 4 | 3 | cache_hit_rate | 0.2159020528754742 | 0.24041109464754126 |
| D adaptive-budget | case_016 | 5 | 1 | makespan_cycles | 7718071 | 7718084 |
| D adaptive-budget | case_016 | 5 | 1 | extra_traffic_bytes | 1572896 | 1572904 |
| D adaptive-budget | case_016 | 4 | 2 | makespan_cycles | 7709769 | 7715523 |
| D adaptive-budget | case_016 | 4 | 2 | extra_traffic_bytes | 98312 | 0 |
| D adaptive-budget | case_016 | 4 | 3 | makespan_cycles | 7709769 | 7715523 |
| D adaptive-budget | case_016 | 4 | 3 | extra_traffic_bytes | 98312 | 0 |
| D adaptive-budget | case_016 | 4 | 3 | cache_hit_rate | 0.1999983724090787 | 0.0 |
| D adaptive-budget | case_018 | 2 | 1 | makespan_cycles | 501011 | 503188 |
| D adaptive-budget | case_018 | 2 | 1 | extra_traffic_bytes | 3689472 | 3142656 |
| D adaptive-budget | case_018 | 4 | 1 | makespan_cycles | 252000 | 252288 |
| D adaptive-budget | case_018 | 4 | 1 | extra_traffic_bytes | 6119808 | 5948288 |
| D adaptive-budget | case_018 | 3 | 2 | makespan_cycles | 335064 | 340246 |
| D adaptive-budget | case_018 | 3 | 2 | extra_traffic_bytes | 3729408 | 3903104 |
| D adaptive-budget | case_018 | 4 | 2 | makespan_cycles | 254139 | 254573 |
| D adaptive-budget | case_018 | 4 | 2 | extra_traffic_bytes | 3689472 | 3851648 |
| D adaptive-budget | case_018 | 3 | 3 | makespan_cycles | 333713 | 338565 |
| D adaptive-budget | case_018 | 3 | 3 | extra_traffic_bytes | 3729408 | 3903104 |
| D adaptive-budget | case_018 | 3 | 3 | cache_hit_rate | 0.5937733229813431 | 0.5015237367396328 |
| D adaptive-budget | case_018 | 4 | 3 | makespan_cycles | 251447 | 252432 |
| D adaptive-budget | case_018 | 4 | 3 | extra_traffic_bytes | 3689472 | 3851648 |
| D adaptive-budget | case_018 | 4 | 3 | cache_hit_rate | 0.6046601444737175 | 0.5878472750302889 |
| D adaptive-budget | case_020 | 4 | 1 | makespan_cycles | 133635 | 133649 |
| D adaptive-budget | case_020 | 5 | 1 | makespan_cycles | 107104 | 107166 |
| D adaptive-budget | case_020 | 4 | 2 | makespan_cycles | 133635 | 133649 |
| D adaptive-budget | case_020 | 5 | 2 | makespan_cycles | 107104 | 107166 |
| D adaptive-budget | case_020 | 4 | 3 | makespan_cycles | 133635 | 133649 |
| D adaptive-budget | case_020 | 5 | 3 | makespan_cycles | 107104 | 107166 |
| D adaptive-budget | case_021 | 2 | 1 | makespan_cycles | 3119000 | 3129745 |
| D adaptive-budget | case_021 | 2 | 1 | extra_traffic_bytes | 7143424 | 7032832 |
| D adaptive-budget | case_021 | 3 | 1 | makespan_cycles | 2098853 | 2113906 |
| D adaptive-budget | case_021 | 3 | 1 | extra_traffic_bytes | 9861120 | 8439808 |
| D adaptive-budget | case_021 | 4 | 1 | makespan_cycles | 1555172 | 1561630 |
| D adaptive-budget | case_021 | 4 | 1 | extra_traffic_bytes | 12544000 | 9959424 |
| D adaptive-budget | case_021 | 5 | 1 | makespan_cycles | 1243902 | 1253282 |
| D adaptive-budget | case_021 | 5 | 1 | extra_traffic_bytes | 12032000 | 11520000 |
| D adaptive-budget | case_021 | 2 | 2 | makespan_cycles | 3139935 | 3151705 |
| D adaptive-budget | case_021 | 2 | 2 | extra_traffic_bytes | 7796736 | 6893568 |
| D adaptive-budget | case_021 | 3 | 2 | makespan_cycles | 2117524 | 2123191 |
| D adaptive-budget | case_021 | 3 | 2 | extra_traffic_bytes | 6389760 | 8265728 |
| D adaptive-budget | case_021 | 4 | 2 | makespan_cycles | 1570045 | 1570119 |
| D adaptive-budget | case_021 | 4 | 2 | extra_traffic_bytes | 6989824 | 7032832 |
| D adaptive-budget | case_021 | 2 | 3 | makespan_cycles | 3139732 | 3150850 |
| D adaptive-budget | case_021 | 2 | 3 | extra_traffic_bytes | 7796736 | 6893568 |
| D adaptive-budget | case_021 | 2 | 3 | cache_hit_rate | 0.2677022392576155 | 0.3697962798937112 |
| D adaptive-budget | case_021 | 3 | 3 | makespan_cycles | 2117177 | 2121474 |
| D adaptive-budget | case_021 | 3 | 3 | extra_traffic_bytes | 6389760 | 8265728 |
| D adaptive-budget | case_021 | 3 | 3 | cache_hit_rate | 0.5559718969555035 | 0.3661781720015426 |
| D adaptive-budget | case_021 | 4 | 3 | makespan_cycles | 1569812 | 1569557 |
| D adaptive-budget | case_021 | 4 | 3 | extra_traffic_bytes | 6989824 | 7032832 |
| D adaptive-budget | case_021 | 4 | 3 | cache_hit_rate | 0.5439403900942362 | 0.5342495636998255 |
| D adaptive-budget | case_024 | 4 | 1 | makespan_cycles | 2557904 | 2560428 |
| D adaptive-budget | case_024 | 4 | 1 | extra_traffic_bytes | 1572904 | 3145804 |
| D adaptive-budget | case_024 | 5 | 1 | makespan_cycles | 2557917 | 2559191 |
| D adaptive-budget | case_024 | 5 | 1 | extra_traffic_bytes | 1572900 | 2359356 |
| D adaptive-budget | case_028 | 3 | 1 | makespan_cycles | 15035856 | 15132314 |
| D adaptive-budget | case_028 | 3 | 1 | extra_traffic_bytes | 337692672 | 334089216 |
| D adaptive-budget | case_028 | 4 | 2 | makespan_cycles | 12329804 | 13608312 |
| D adaptive-budget | case_028 | 4 | 2 | extra_traffic_bytes | 281284320 | 277760640 |
| D adaptive-budget | case_028 | 5 | 2 | makespan_cycles | 10667109 | 11491035 |
| D adaptive-budget | case_028 | 5 | 2 | extra_traffic_bytes | 281427072 | 277818912 |
| D adaptive-budget | case_028 | 4 | 3 | makespan_cycles | 12658078 | 13585418 |
| D adaptive-budget | case_028 | 4 | 3 | extra_traffic_bytes | 281284320 | 277760640 |
| D adaptive-budget | case_028 | 4 | 3 | cache_hit_rate | 0.1389214997559146 | 0.0026682384304864775 |
| D adaptive-budget | case_028 | 5 | 3 | makespan_cycles | 10124775 | 11450794 |
| D adaptive-budget | case_028 | 5 | 3 | extra_traffic_bytes | 281427072 | 277818912 |
| D adaptive-budget | case_028 | 5 | 3 | cache_hit_rate | 0.28967314532071275 | 0.010627459809132753 |
| D adaptive-budget | case_030 | 3 | 1 | makespan_cycles | 930502 | 933099 |
| D adaptive-budget | case_030 | 3 | 1 | extra_traffic_bytes | 12285952 | 10675712 |
| D adaptive-budget | case_030 | 5 | 1 | makespan_cycles | 559146 | 560495 |
| D adaptive-budget | case_030 | 5 | 1 | extra_traffic_bytes | 13308928 | 13615104 |
| D adaptive-budget | case_030 | 3 | 2 | makespan_cycles | 931754 | 933762 |
| D adaptive-budget | case_030 | 3 | 2 | extra_traffic_bytes | 8598528 | 8150016 |
| D adaptive-budget | case_030 | 4 | 2 | makespan_cycles | 699433 | 700713 |
| D adaptive-budget | case_030 | 4 | 2 | extra_traffic_bytes | 9180160 | 9427968 |
| D adaptive-budget | case_030 | 5 | 2 | makespan_cycles | 559349 | 560647 |
| D adaptive-budget | case_030 | 5 | 2 | extra_traffic_bytes | 10025984 | 10333184 |
| D adaptive-budget | case_030 | 3 | 3 | makespan_cycles | 931427 | 933439 |
| D adaptive-budget | case_030 | 3 | 3 | extra_traffic_bytes | 8598528 | 8150016 |
| D adaptive-budget | case_030 | 3 | 3 | cache_hit_rate | 0.4719582634618968 | 0.496989121989122 |
| D adaptive-budget | case_030 | 4 | 3 | makespan_cycles | 699230 | 700294 |
| D adaptive-budget | case_030 | 4 | 3 | extra_traffic_bytes | 9180160 | 9427968 |
| D adaptive-budget | case_030 | 4 | 3 | cache_hit_rate | 0.513050787471244 | 0.5323111573111573 |
| D adaptive-budget | case_030 | 5 | 3 | makespan_cycles | 559065 | 560286 |
| D adaptive-budget | case_030 | 5 | 3 | extra_traffic_bytes | 10025984 | 10333184 |
| D adaptive-budget | case_030 | 5 | 3 | cache_hit_rate | 0.4458278364116095 | 0.5495654972642421 |
| D adaptive-budget | case_031 | 2 | 1 | makespan_cycles | 703386 | 709228 |
| D adaptive-budget | case_031 | 2 | 1 | extra_traffic_bytes | 4999680 | 5908992 |
| D adaptive-budget | case_031 | 3 | 1 | makespan_cycles | 467394 | 472205 |
| D adaptive-budget | case_031 | 3 | 1 | extra_traffic_bytes | 7464960 | 7683072 |
| D adaptive-budget | case_031 | 4 | 1 | makespan_cycles | 353203 | 362688 |
| D adaptive-budget | case_031 | 4 | 1 | extra_traffic_bytes | 7581696 | 5908992 |
| D adaptive-budget | case_031 | 2 | 2 | makespan_cycles | 704028 | 714931 |
| D adaptive-budget | case_031 | 2 | 2 | extra_traffic_bytes | 5031936 | 5250048 |
| D adaptive-budget | case_031 | 4 | 2 | makespan_cycles | 353891 | 362688 |
| D adaptive-budget | case_031 | 4 | 2 | extra_traffic_bytes | 4999680 | 5908992 |
| D adaptive-budget | case_031 | 2 | 3 | makespan_cycles | 703252 | 713874 |
| D adaptive-budget | case_031 | 2 | 3 | extra_traffic_bytes | 5031936 | 5250048 |
| D adaptive-budget | case_031 | 2 | 3 | cache_hit_rate | 0.37800030928023615 | 0.4404586604631044 |
| D adaptive-budget | case_031 | 4 | 3 | makespan_cycles | 353142 | 362398 |
| D adaptive-budget | case_031 | 4 | 3 | extra_traffic_bytes | 4999680 | 5908992 |
| D adaptive-budget | case_031 | 4 | 3 | cache_hit_rate | 0.4233112951492797 | 0.3283100719413794 |
| D adaptive-budget | case_033 | 2 | 1 | makespan_cycles | 877639 | 882636 |
| D adaptive-budget | case_033 | 2 | 1 | extra_traffic_bytes | 7389216 | 6781440 |
| D adaptive-budget | case_033 | 4 | 1 | makespan_cycles | 441747 | 442110 |
| D adaptive-budget | case_033 | 4 | 1 | extra_traffic_bytes | 7534656 | 7750176 |
| D adaptive-budget | case_033 | 5 | 1 | makespan_cycles | 352398 | 358823 |
| D adaptive-budget | case_033 | 5 | 1 | extra_traffic_bytes | 9319488 | 7673376 |
| D adaptive-budget | case_033 | 2 | 2 | makespan_cycles | 883867 | 885097 |
| D adaptive-budget | case_033 | 2 | 2 | extra_traffic_bytes | 6005280 | 6315552 |
| D adaptive-budget | case_033 | 3 | 2 | makespan_cycles | 589067 | 589153 |
| D adaptive-budget | case_033 | 3 | 2 | extra_traffic_bytes | 6530592 | 6754368 |
| D adaptive-budget | case_033 | 4 | 2 | makespan_cycles | 442923 | 451059 |
| D adaptive-budget | case_033 | 4 | 2 | extra_traffic_bytes | 6673408 | 6781440 |
| D adaptive-budget | case_033 | 2 | 3 | makespan_cycles | 883661 | 883092 |
| D adaptive-budget | case_033 | 2 | 3 | extra_traffic_bytes | 6005280 | 6315552 |
| D adaptive-budget | case_033 | 2 | 3 | cache_hit_rate | 0.30904358556033823 | 0.2992944955356289 |
| D adaptive-budget | case_033 | 3 | 3 | makespan_cycles | 588583 | 589065 |
| D adaptive-budget | case_033 | 3 | 3 | extra_traffic_bytes | 6530592 | 6754368 |
| D adaptive-budget | case_033 | 3 | 3 | cache_hit_rate | 0.257243453758919 | 0.35936750840717435 |
| D adaptive-budget | case_033 | 4 | 3 | makespan_cycles | 442968 | 450966 |
| D adaptive-budget | case_033 | 4 | 3 | extra_traffic_bytes | 6673408 | 6781440 |
| D adaptive-budget | case_033 | 4 | 3 | cache_hit_rate | 0.2855751808184387 | 0.29683795708833305 |
| D adaptive-budget | case_034 | 2 | 1 | makespan_cycles | 412069 | 416709 |
| D adaptive-budget | case_034 | 2 | 1 | extra_traffic_bytes | 3942400 | 2888192 |
| D adaptive-budget | case_034 | 3 | 1 | makespan_cycles | 272162 | 276427 |
| D adaptive-budget | case_034 | 3 | 1 | extra_traffic_bytes | 3618816 | 3942400 |
| D adaptive-budget | case_034 | 4 | 1 | makespan_cycles | 209365 | 212357 |
| D adaptive-budget | case_034 | 4 | 1 | extra_traffic_bytes | 5003776 | 4352512 |
| D adaptive-budget | case_034 | 5 | 1 | makespan_cycles | 168250 | 173469 |
| D adaptive-budget | case_034 | 5 | 1 | extra_traffic_bytes | 4588032 | 4382720 |
| D adaptive-budget | case_034 | 2 | 2 | makespan_cycles | 413943 | 419310 |
| D adaptive-budget | case_034 | 2 | 2 | extra_traffic_bytes | 2327040 | 1697280 |
| D adaptive-budget | case_034 | 3 | 2 | makespan_cycles | 275050 | 277540 |
| D adaptive-budget | case_034 | 3 | 2 | extra_traffic_bytes | 2322432 | 2561024 |
| D adaptive-budget | case_034 | 4 | 2 | makespan_cycles | 209563 | 211155 |
| D adaptive-budget | case_034 | 4 | 2 | extra_traffic_bytes | 2910720 | 3025920 |
| D adaptive-budget | case_034 | 2 | 3 | makespan_cycles | 413585 | 419208 |
| D adaptive-budget | case_034 | 2 | 3 | extra_traffic_bytes | 2327040 | 1697280 |
| D adaptive-budget | case_034 | 2 | 3 | cache_hit_rate | 0.2877276089727338 | 0.41245640219004825 |
| D adaptive-budget | case_034 | 3 | 3 | makespan_cycles | 275019 | 277540 |
| D adaptive-budget | case_034 | 3 | 3 | extra_traffic_bytes | 2322432 | 2561024 |
| D adaptive-budget | case_034 | 3 | 3 | cache_hit_rate | 0.33718638210887497 | 0.36636336895125976 |
| D adaptive-budget | case_034 | 4 | 3 | makespan_cycles | 209022 | 210941 |
| D adaptive-budget | case_034 | 4 | 3 | extra_traffic_bytes | 2910720 | 3025920 |
| D adaptive-budget | case_034 | 4 | 3 | cache_hit_rate | 0.3432597967443337 | 0.43625968355251055 |
| D adaptive-budget | case_035 | 2 | 1 | makespan_cycles | 100605 | 105111 |
| D adaptive-budget | case_035 | 2 | 1 | extra_traffic_bytes | 166654 | 93746 |
| D adaptive-budget | case_035 | 3 | 1 | makespan_cycles | 97060 | 100661 |
| D adaptive-budget | case_035 | 3 | 1 | extra_traffic_bytes | 371352 | 166654 |
| D adaptive-budget | case_035 | 4 | 1 | makespan_cycles | 96115 | 100079 |
| D adaptive-budget | case_035 | 4 | 1 | extra_traffic_bytes | 289268 | 93746 |
| D adaptive-budget | case_035 | 5 | 1 | makespan_cycles | 92193 | 97576 |
| D adaptive-budget | case_035 | 5 | 1 | extra_traffic_bytes | 328450 | 248056 |
| D adaptive-budget | case_035 | 2 | 2 | makespan_cycles | 100470 | 104810 |
| D adaptive-budget | case_035 | 2 | 2 | extra_traffic_bytes | 4002 | 1250 |
| D adaptive-budget | case_035 | 3 | 2 | makespan_cycles | 93264 | 100488 |
| D adaptive-budget | case_035 | 3 | 2 | extra_traffic_bytes | 47564 | 4036 |
| D adaptive-budget | case_035 | 4 | 2 | makespan_cycles | 95132 | 99985 |
| D adaptive-budget | case_035 | 4 | 2 | extra_traffic_bytes | 17000 | 7812 |
| D adaptive-budget | case_035 | 5 | 2 | makespan_cycles | 87801 | 94069 |
| D adaptive-budget | case_035 | 5 | 2 | extra_traffic_bytes | 85326 | 22952 |
| D adaptive-budget | case_035 | 2 | 3 | makespan_cycles | 100470 | 104810 |
| D adaptive-budget | case_035 | 2 | 3 | extra_traffic_bytes | 4002 | 1250 |
| D adaptive-budget | case_035 | 2 | 3 | cache_hit_rate | 8.523524928803498e-05 | 8.553028778426243e-05 |
| D adaptive-budget | case_035 | 3 | 3 | makespan_cycles | 93264 | 100488 |
| D adaptive-budget | case_035 | 3 | 3 | extra_traffic_bytes | 47564 | 4036 |
| D adaptive-budget | case_035 | 3 | 3 | cache_hit_rate | 0.04536921732988867 | 0.00017045596971899832 |
| D adaptive-budget | case_035 | 4 | 3 | makespan_cycles | 95132 | 99985 |
| D adaptive-budget | case_035 | 4 | 3 | extra_traffic_bytes | 17000 | 7812 |
| D adaptive-budget | case_035 | 4 | 3 | cache_hit_rate | 0.011556554027871112 | 0.011599466166569922 |
| D adaptive-budget | case_035 | 5 | 3 | makespan_cycles | 87801 | 94069 |
| D adaptive-budget | case_035 | 5 | 3 | extra_traffic_bytes | 85326 | 22952 |
| D adaptive-budget | case_035 | 5 | 3 | cache_hit_rate | 0.022201423698917377 | 0.006424432370156657 |
| D adaptive-budget | case_038 | 2 | 1 | makespan_cycles | 676042 | 677654 |
| D adaptive-budget | case_038 | 2 | 1 | extra_traffic_bytes | 7515648 | 6531072 |
| D adaptive-budget | case_038 | 3 | 1 | makespan_cycles | 451430 | 453171 |
| D adaptive-budget | case_038 | 3 | 1 | extra_traffic_bytes | 10374144 | 8643072 |
| D adaptive-budget | case_038 | 4 | 1 | makespan_cycles | 337421 | 338543 |
| D adaptive-budget | case_038 | 4 | 1 | extra_traffic_bytes | 9987072 | 9455616 |
| D adaptive-budget | case_038 | 5 | 1 | makespan_cycles | 277065 | 277088 |
| D adaptive-budget | case_038 | 5 | 1 | extra_traffic_bytes | 8343552 | 8197632 |
| D adaptive-budget | case_038 | 3 | 2 | makespan_cycles | 451582 | 455230 |
| D adaptive-budget | case_038 | 3 | 2 | extra_traffic_bytes | 7859712 | 7182336 |
| D adaptive-budget | case_038 | 4 | 2 | makespan_cycles | 340412 | 341063 |
| D adaptive-budget | case_038 | 4 | 2 | extra_traffic_bytes | 8205312 | 7667712 |
| D adaptive-budget | case_038 | 5 | 2 | makespan_cycles | 277065 | 277088 |
| D adaptive-budget | case_038 | 5 | 2 | extra_traffic_bytes | 8343552 | 8197632 |
| D adaptive-budget | case_038 | 3 | 3 | makespan_cycles | 451490 | 453001 |
| D adaptive-budget | case_038 | 3 | 3 | extra_traffic_bytes | 7859712 | 7182336 |
| D adaptive-budget | case_038 | 3 | 3 | cache_hit_rate | 0.3258202525985483 | 0.34070580650670823 |
| D adaptive-budget | case_038 | 4 | 3 | makespan_cycles | 339777 | 340182 |
| D adaptive-budget | case_038 | 4 | 3 | extra_traffic_bytes | 8205312 | 7667712 |
| D adaptive-budget | case_038 | 4 | 3 | cache_hit_rate | 0.3405787259389201 | 0.39859999093882387 |
| D adaptive-budget | case_038 | 5 | 3 | makespan_cycles | 271624 | 274545 |
| D adaptive-budget | case_038 | 5 | 3 | extra_traffic_bytes | 8343552 | 8197632 |
| D adaptive-budget | case_038 | 5 | 3 | cache_hit_rate | 0.3215957395804547 | 0.31049391847154756 |
| D adaptive-budget | case_039 | 2 | 1 | makespan_cycles | 694925 | 696365 |
| D adaptive-budget | case_039 | 2 | 1 | extra_traffic_bytes | 15314944 | 13033472 |
| D adaptive-budget | case_039 | 3 | 2 | makespan_cycles | 485729 | 488730 |
| D adaptive-budget | case_039 | 3 | 2 | extra_traffic_bytes | 11325440 | 11722752 |
| D adaptive-budget | case_039 | 3 | 3 | makespan_cycles | 484128 | 486159 |
| D adaptive-budget | case_039 | 3 | 3 | extra_traffic_bytes | 11325440 | 11722752 |
| D adaptive-budget | case_039 | 3 | 3 | cache_hit_rate | 0.28857821155367974 | 0.22376543209876543 |
| D adaptive-budget | case_040 | 2 | 1 | makespan_cycles | 135082 | 137518 |
| D adaptive-budget | case_040 | 3 | 1 | makespan_cycles | 107139 | 117747 |
| D adaptive-budget | case_040 | 3 | 1 | extra_traffic_bytes | 743930 | 424514 |
| D adaptive-budget | case_040 | 4 | 1 | makespan_cycles | 99382 | 110412 |
| D adaptive-budget | case_040 | 4 | 1 | extra_traffic_bytes | 1215932 | 975698 |
| D adaptive-budget | case_040 | 5 | 1 | makespan_cycles | 105356 | 112320 |
| D adaptive-budget | case_040 | 5 | 1 | extra_traffic_bytes | 1033456 | 949276 |
| D adaptive-budget | case_040 | 2 | 2 | makespan_cycles | 132130 | 137518 |
| D adaptive-budget | case_040 | 2 | 2 | extra_traffic_bytes | 12312 | 12288 |
| D adaptive-budget | case_040 | 3 | 2 | makespan_cycles | 105912 | 116121 |
| D adaptive-budget | case_040 | 3 | 2 | extra_traffic_bytes | 46168 | 89424 |
| D adaptive-budget | case_040 | 4 | 2 | makespan_cycles | 94030 | 109230 |
| D adaptive-budget | case_040 | 4 | 2 | extra_traffic_bytes | 234592 | 115634 |
| D adaptive-budget | case_040 | 5 | 2 | makespan_cycles | 103195 | 112456 |
| D adaptive-budget | case_040 | 5 | 2 | extra_traffic_bytes | 252080 | 96924 |
| D adaptive-budget | case_040 | 2 | 3 | makespan_cycles | 132130 | 137492 |
| D adaptive-budget | case_040 | 2 | 3 | extra_traffic_bytes | 12312 | 12288 |
| D adaptive-budget | case_040 | 2 | 3 | cache_hit_rate | 0.013306276083571383 | 0.013306448993028408 |
| D adaptive-budget | case_040 | 3 | 3 | makespan_cycles | 105912 | 116121 |
| D adaptive-budget | case_040 | 3 | 3 | extra_traffic_bytes | 46168 | 89424 |
| D adaptive-budget | case_040 | 3 | 3 | cache_hit_rate | 0.008802329100542633 | 0.06284350124025227 |
| D adaptive-budget | case_040 | 4 | 3 | makespan_cycles | 94021 | 109223 |
| D adaptive-budget | case_040 | 4 | 3 | extra_traffic_bytes | 234592 | 115634 |
| D adaptive-budget | case_040 | 4 | 3 | cache_hit_rate | 0.11280558853374387 | 0.10803069353327086 |
| D adaptive-budget | case_040 | 5 | 3 | makespan_cycles | 103186 | 112432 |
| D adaptive-budget | case_040 | 5 | 3 | extra_traffic_bytes | 252080 | 96924 |
| D adaptive-budget | case_040 | 5 | 3 | cache_hit_rate | 0.1745523283852141 | 0.08622765454013576 |
| D adaptive-budget | case_041 | 3 | 1 | makespan_cycles | 1982517 | 1993930 |
| D adaptive-budget | case_041 | 3 | 1 | extra_traffic_bytes | 37364736 | 33884160 |
| D adaptive-budget | case_041 | 4 | 1 | makespan_cycles | 1492544 | 1498591 |
| D adaptive-budget | case_041 | 4 | 1 | extra_traffic_bytes | 38648832 | 38565888 |
| D adaptive-budget | case_041 | 2 | 2 | makespan_cycles | 2985027 | 2995740 |
| D adaptive-budget | case_041 | 2 | 2 | extra_traffic_bytes | 32415744 | 32126976 |
| D adaptive-budget | case_041 | 3 | 2 | makespan_cycles | 1989201 | 1993930 |
| D adaptive-budget | case_041 | 3 | 2 | extra_traffic_bytes | 34560000 | 33884160 |
| D adaptive-budget | case_041 | 4 | 2 | makespan_cycles | 1496190 | 1499081 |
| D adaptive-budget | case_041 | 4 | 2 | extra_traffic_bytes | 34633728 | 35297280 |
| D adaptive-budget | case_041 | 2 | 3 | makespan_cycles | 2980350 | 2991531 |
| D adaptive-budget | case_041 | 2 | 3 | extra_traffic_bytes | 32415744 | 32126976 |
| D adaptive-budget | case_041 | 2 | 3 | cache_hit_rate | 0.18605607169283894 | 0.1927251636423896 |
| D adaptive-budget | case_041 | 3 | 3 | makespan_cycles | 1987041 | 1992542 |
| D adaptive-budget | case_041 | 3 | 3 | extra_traffic_bytes | 34560000 | 33884160 |
| D adaptive-budget | case_041 | 3 | 3 | cache_hit_rate | 0.20379441723038644 | 0.22142235582627956 |
| D adaptive-budget | case_041 | 4 | 3 | makespan_cycles | 1493262 | 1493518 |
| D adaptive-budget | case_041 | 4 | 3 | extra_traffic_bytes | 34633728 | 35297280 |
| D adaptive-budget | case_041 | 4 | 3 | cache_hit_rate | 0.2564221963523477 | 0.24822532631096864 |
| D adaptive-budget | case_042 | 2 | 1 | makespan_cycles | 832002 | 833786 |
| D adaptive-budget | case_042 | 2 | 1 | extra_traffic_bytes | 8786208 | 8282688 |
| D adaptive-budget | case_042 | 3 | 1 | makespan_cycles | 551079 | 563120 |
| D adaptive-budget | case_042 | 3 | 1 | extra_traffic_bytes | 10752576 | 9219648 |
| D adaptive-budget | case_042 | 4 | 1 | makespan_cycles | 414919 | 423952 |
| D adaptive-budget | case_042 | 4 | 1 | extra_traffic_bytes | 10150176 | 8282688 |
| D adaptive-budget | case_042 | 5 | 1 | makespan_cycles | 333530 | 343111 |
| D adaptive-budget | case_042 | 5 | 1 | extra_traffic_bytes | 11256096 | 8820000 |
| D adaptive-budget | case_042 | 2 | 2 | makespan_cycles | 841646 | 847193 |
| D adaptive-budget | case_042 | 2 | 2 | extra_traffic_bytes | 7357728 | 8267328 |
| D adaptive-budget | case_042 | 3 | 2 | makespan_cycles | 561887 | 568113 |
| D adaptive-budget | case_042 | 3 | 2 | extra_traffic_bytes | 8202528 | 7287072 |
| D adaptive-budget | case_042 | 4 | 2 | makespan_cycles | 421944 | 423952 |
| D adaptive-budget | case_042 | 4 | 2 | extra_traffic_bytes | 8045568 | 8282688 |
| D adaptive-budget | case_042 | 5 | 2 | makespan_cycles | 335527 | 343111 |
| D adaptive-budget | case_042 | 5 | 2 | extra_traffic_bytes | 9068832 | 8820000 |
| D adaptive-budget | case_042 | 2 | 3 | makespan_cycles | 839810 | 843261 |
| D adaptive-budget | case_042 | 2 | 3 | extra_traffic_bytes | 7357728 | 8267328 |
| D adaptive-budget | case_042 | 2 | 3 | cache_hit_rate | 0.3709983213192456 | 0.38577813896789925 |
| D adaptive-budget | case_042 | 3 | 3 | makespan_cycles | 558868 | 566395 |
| D adaptive-budget | case_042 | 3 | 3 | extra_traffic_bytes | 8202528 | 7287072 |
| D adaptive-budget | case_042 | 3 | 3 | cache_hit_rate | 0.41750704097392566 | 0.31419221357948557 |
| D adaptive-budget | case_042 | 4 | 3 | makespan_cycles | 418555 | 420156 |
| D adaptive-budget | case_042 | 4 | 3 | extra_traffic_bytes | 8045568 | 8282688 |
| D adaptive-budget | case_042 | 4 | 3 | cache_hit_rate | 0.3919029833540831 | 0.41612190613588207 |
| D adaptive-budget | case_042 | 5 | 3 | makespan_cycles | 335319 | 340901 |
| D adaptive-budget | case_042 | 5 | 3 | extra_traffic_bytes | 9068832 | 8820000 |
| D adaptive-budget | case_042 | 5 | 3 | cache_hit_rate | 0.46836112650511363 | 0.5043261059895967 |
| D adaptive-budget | case_043 | 2 | 1 | makespan_cycles | 350079 | 352592 |
| D adaptive-budget | case_043 | 3 | 1 | makespan_cycles | 260182 | 299608 |
| D adaptive-budget | case_043 | 3 | 1 | extra_traffic_bytes | 2830078 | 2012196 |
| D adaptive-budget | case_043 | 4 | 1 | makespan_cycles | 247497 | 267976 |
| D adaptive-budget | case_043 | 4 | 1 | extra_traffic_bytes | 2655436 | 2767554 |
| D adaptive-budget | case_043 | 5 | 1 | makespan_cycles | 239046 | 242132 |
| D adaptive-budget | case_043 | 5 | 1 | extra_traffic_bytes | 2377390 | 2269582 |
| D adaptive-budget | case_043 | 2 | 2 | makespan_cycles | 349268 | 352592 |
| D adaptive-budget | case_043 | 2 | 2 | extra_traffic_bytes | 513154 | 460800 |
| D adaptive-budget | case_043 | 3 | 2 | makespan_cycles | 257642 | 300442 |
| D adaptive-budget | case_043 | 3 | 2 | extra_traffic_bytes | 488188 | 1022428 |
| D adaptive-budget | case_043 | 4 | 2 | makespan_cycles | 242308 | 267478 |
| D adaptive-budget | case_043 | 4 | 2 | extra_traffic_bytes | 969256 | 826930 |
| D adaptive-budget | case_043 | 5 | 2 | makespan_cycles | 236549 | 240396 |
| D adaptive-budget | case_043 | 5 | 2 | extra_traffic_bytes | 1235348 | 1123192 |
| D adaptive-budget | case_043 | 2 | 3 | makespan_cycles | 349268 | 352592 |
| D adaptive-budget | case_043 | 2 | 3 | extra_traffic_bytes | 513154 | 460800 |
| D adaptive-budget | case_043 | 2 | 3 | cache_hit_rate | 0.2612002196717494 | 0.24357806021368056 |
| D adaptive-budget | case_043 | 3 | 3 | makespan_cycles | 257642 | 300442 |
| D adaptive-budget | case_043 | 3 | 3 | extra_traffic_bytes | 488188 | 1022428 |
| D adaptive-budget | case_043 | 3 | 3 | cache_hit_rate | 0.19971453844111764 | 0.37714666436271316 |
| D adaptive-budget | case_043 | 4 | 3 | makespan_cycles | 242294 | 267464 |
| D adaptive-budget | case_043 | 4 | 3 | extra_traffic_bytes | 969256 | 826930 |
| D adaptive-budget | case_043 | 4 | 3 | cache_hit_rate | 0.27319806481098374 | 0.3180639905869575 |
| D adaptive-budget | case_043 | 5 | 3 | makespan_cycles | 236533 | 240381 |
| D adaptive-budget | case_043 | 5 | 3 | extra_traffic_bytes | 1235348 | 1123192 |
| D adaptive-budget | case_043 | 5 | 3 | cache_hit_rate | 0.3740947858562481 | 0.3777678522759908 |
| D adaptive-budget | case_047 | 2 | 1 | makespan_cycles | 318546 | 323712 |
| D adaptive-budget | case_047 | 2 | 1 | extra_traffic_bytes | 562252 | 577364 |
| D adaptive-budget | case_047 | 3 | 1 | makespan_cycles | 311977 | 317686 |
| D adaptive-budget | case_047 | 3 | 1 | extra_traffic_bytes | 1065004 | 562252 |
| D adaptive-budget | case_047 | 4 | 1 | makespan_cycles | 286641 | 314008 |
| D adaptive-budget | case_047 | 4 | 1 | extra_traffic_bytes | 1329886 | 1115170 |
| D adaptive-budget | case_047 | 5 | 1 | makespan_cycles | 276399 | 317135 |
| D adaptive-budget | case_047 | 5 | 1 | extra_traffic_bytes | 1742728 | 804692 |
| D adaptive-budget | case_047 | 2 | 2 | makespan_cycles | 302273 | 309439 |
| D adaptive-budget | case_047 | 2 | 2 | extra_traffic_bytes | 35142 | 0 |
| D adaptive-budget | case_047 | 3 | 2 | makespan_cycles | 302273 | 309439 |
| D adaptive-budget | case_047 | 3 | 2 | extra_traffic_bytes | 35142 | 0 |
| D adaptive-budget | case_047 | 4 | 2 | makespan_cycles | 275206 | 307442 |
| D adaptive-budget | case_047 | 4 | 2 | extra_traffic_bytes | 493742 | 266670 |
| D adaptive-budget | case_047 | 5 | 2 | makespan_cycles | 259712 | 309439 |
| D adaptive-budget | case_047 | 5 | 2 | extra_traffic_bytes | 781942 | 0 |
| D adaptive-budget | case_047 | 2 | 3 | makespan_cycles | 302273 | 309439 |
| D adaptive-budget | case_047 | 2 | 3 | extra_traffic_bytes | 35142 | 0 |
| D adaptive-budget | case_047 | 2 | 3 | cache_hit_rate | 0.021478629700924144 | 0.0 |
| D adaptive-budget | case_047 | 3 | 3 | makespan_cycles | 302273 | 309439 |
| D adaptive-budget | case_047 | 3 | 3 | extra_traffic_bytes | 35142 | 0 |
| D adaptive-budget | case_047 | 3 | 3 | cache_hit_rate | 0.021478629700924144 | 0.0 |
| D adaptive-budget | case_047 | 4 | 3 | makespan_cycles | 275198 | 307429 |
| D adaptive-budget | case_047 | 4 | 3 | extra_traffic_bytes | 493742 | 266670 |
| D adaptive-budget | case_047 | 4 | 3 | cache_hit_rate | 0.19179331931887686 | 0.10272204736066323 |
| D adaptive-budget | case_047 | 5 | 3 | makespan_cycles | 259699 | 309439 |
| D adaptive-budget | case_047 | 5 | 3 | extra_traffic_bytes | 781942 | 0 |
| D adaptive-budget | case_047 | 5 | 3 | cache_hit_rate | 0.2562298960686104 | 0.0 |
| D adaptive-budget | case_049 | 2 | 1 | makespan_cycles | 149161 | 174908 |
| D adaptive-budget | case_049 | 2 | 1 | extra_traffic_bytes | 1194200 | 268762 |
| D adaptive-budget | case_049 | 3 | 1 | makespan_cycles | 140130 | 148460 |
| D adaptive-budget | case_049 | 3 | 1 | extra_traffic_bytes | 1479426 | 1194200 |
| D adaptive-budget | case_049 | 4 | 1 | makespan_cycles | 127783 | 147767 |
| D adaptive-budget | case_049 | 4 | 1 | extra_traffic_bytes | 1498282 | 1492882 |
| D adaptive-budget | case_049 | 5 | 1 | makespan_cycles | 108015 | 140362 |
| D adaptive-budget | case_049 | 5 | 1 | extra_traffic_bytes | 1587654 | 1381642 |
| D adaptive-budget | case_049 | 2 | 2 | makespan_cycles | 140268 | 173274 |
| D adaptive-budget | case_049 | 2 | 2 | extra_traffic_bytes | 482470 | 20260 |
| D adaptive-budget | case_049 | 3 | 2 | makespan_cycles | 127586 | 139540 |
| D adaptive-budget | case_049 | 3 | 2 | extra_traffic_bytes | 642188 | 536396 |
| D adaptive-budget | case_049 | 4 | 2 | makespan_cycles | 112552 | 136129 |
| D adaptive-budget | case_049 | 4 | 2 | extra_traffic_bytes | 596496 | 415372 |
| D adaptive-budget | case_049 | 5 | 2 | makespan_cycles | 96867 | 130715 |
| D adaptive-budget | case_049 | 5 | 2 | extra_traffic_bytes | 970226 | 450164 |
| D adaptive-budget | case_049 | 2 | 3 | makespan_cycles | 140268 | 173274 |
| D adaptive-budget | case_049 | 2 | 3 | extra_traffic_bytes | 482470 | 20260 |
| D adaptive-budget | case_049 | 2 | 3 | cache_hit_rate | 0.04955144622060623 | 0.025088038858530663 |
| D adaptive-budget | case_049 | 3 | 3 | makespan_cycles | 127586 | 139540 |
| D adaptive-budget | case_049 | 3 | 3 | extra_traffic_bytes | 642188 | 536396 |
| D adaptive-budget | case_049 | 3 | 3 | cache_hit_rate | 0.07135878519916872 | 0.07592969967450137 |
| D adaptive-budget | case_049 | 4 | 3 | makespan_cycles | 112549 | 136129 |
| D adaptive-budget | case_049 | 4 | 3 | extra_traffic_bytes | 596496 | 415372 |
| D adaptive-budget | case_049 | 4 | 3 | cache_hit_rate | 0.1467155150379143 | 0.07236110961254194 |
| D adaptive-budget | case_049 | 5 | 3 | makespan_cycles | 96842 | 130703 |
| D adaptive-budget | case_049 | 5 | 3 | extra_traffic_bytes | 970226 | 450164 |
| D adaptive-budget | case_049 | 5 | 3 | cache_hit_rate | 0.15645314017604595 | 0.12201522578804154 |
| D adaptive-budget | case_050 | 2 | 1 | makespan_cycles | 99705 | 117041 |
| D adaptive-budget | case_050 | 2 | 1 | extra_traffic_bytes | 361216 | 269798 |
| D adaptive-budget | case_050 | 3 | 1 | makespan_cycles | 96718 | 96874 |
| D adaptive-budget | case_050 | 3 | 1 | extra_traffic_bytes | 376672 | 361216 |
| D adaptive-budget | case_050 | 4 | 1 | makespan_cycles | 90629 | 101613 |
| D adaptive-budget | case_050 | 4 | 1 | extra_traffic_bytes | 743926 | 710852 |
| D adaptive-budget | case_050 | 5 | 1 | makespan_cycles | 85570 | 96409 |
| D adaptive-budget | case_050 | 5 | 1 | extra_traffic_bytes | 905880 | 702100 |
| D adaptive-budget | case_050 | 2 | 2 | makespan_cycles | 95729 | 116045 |
| D adaptive-budget | case_050 | 2 | 2 | extra_traffic_bytes | 64650 | 25260 |
| D adaptive-budget | case_050 | 3 | 2 | makespan_cycles | 92171 | 92680 |
| D adaptive-budget | case_050 | 3 | 2 | extra_traffic_bytes | 358512 | 118480 |
| D adaptive-budget | case_050 | 4 | 2 | makespan_cycles | 82315 | 95894 |
| D adaptive-budget | case_050 | 4 | 2 | extra_traffic_bytes | 299706 | 305946 |
| D adaptive-budget | case_050 | 5 | 2 | makespan_cycles | 74031 | 89985 |
| D adaptive-budget | case_050 | 5 | 2 | extra_traffic_bytes | 482042 | 206012 |
| D adaptive-budget | case_050 | 2 | 3 | makespan_cycles | 95729 | 116045 |
| D adaptive-budget | case_050 | 2 | 3 | extra_traffic_bytes | 64650 | 25260 |
| D adaptive-budget | case_050 | 2 | 3 | cache_hit_rate | 0.03128114397052731 | 0.027115057713110565 |
| D adaptive-budget | case_050 | 3 | 3 | makespan_cycles | 92151 | 92680 |
| D adaptive-budget | case_050 | 3 | 3 | extra_traffic_bytes | 358512 | 118480 |
| D adaptive-budget | case_050 | 3 | 3 | cache_hit_rate | 0.09968452319196437 | 0.04092659296981741 |
| D adaptive-budget | case_050 | 4 | 3 | makespan_cycles | 82299 | 95867 |
| D adaptive-budget | case_050 | 4 | 3 | extra_traffic_bytes | 299706 | 305946 |
| D adaptive-budget | case_050 | 4 | 3 | cache_hit_rate | 0.11219436517365407 | 0.07616471001097685 |
| D adaptive-budget | case_050 | 5 | 3 | makespan_cycles | 74005 | 89985 |
| D adaptive-budget | case_050 | 5 | 3 | extra_traffic_bytes | 482042 | 206012 |
| D adaptive-budget | case_050 | 5 | 3 | cache_hit_rate | 0.12656429981549502 | 0.08098639735063087 |
| D adaptive-budget | case_053 | 2 | 1 | makespan_cycles | 744372 | 779550 |
| D adaptive-budget | case_053 | 2 | 1 | extra_traffic_bytes | 6464054 | 6408758 |
| D adaptive-budget | case_053 | 3 | 1 | makespan_cycles | 637639 | 659540 |
| D adaptive-budget | case_053 | 3 | 1 | extra_traffic_bytes | 10064604 | 7100460 |
| D adaptive-budget | case_053 | 4 | 1 | makespan_cycles | 488697 | 523623 |
| D adaptive-budget | case_053 | 4 | 1 | extra_traffic_bytes | 9187422 | 9756686 |
| D adaptive-budget | case_053 | 5 | 1 | makespan_cycles | 430485 | 489443 |
| D adaptive-budget | case_053 | 5 | 1 | extra_traffic_bytes | 12490542 | 7041746 |
| D adaptive-budget | case_053 | 2 | 2 | makespan_cycles | 774983 | 785005 |
| D adaptive-budget | case_053 | 2 | 2 | extra_traffic_bytes | 6534774 | 5879680 |
| D adaptive-budget | case_053 | 3 | 2 | makespan_cycles | 648337 | 657129 |
| D adaptive-budget | case_053 | 3 | 2 | extra_traffic_bytes | 6641286 | 6489120 |
| D adaptive-budget | case_053 | 4 | 2 | makespan_cycles | 480077 | 525514 |
| D adaptive-budget | case_053 | 4 | 2 | extra_traffic_bytes | 7286886 | 7196152 |
| D adaptive-budget | case_053 | 5 | 2 | makespan_cycles | 411964 | 488410 |
| D adaptive-budget | case_053 | 5 | 2 | extra_traffic_bytes | 8681478 | 6237202 |
| D adaptive-budget | case_053 | 2 | 3 | makespan_cycles | 747747 | 760542 |
| D adaptive-budget | case_053 | 2 | 3 | extra_traffic_bytes | 6534774 | 5879680 |
| D adaptive-budget | case_053 | 2 | 3 | cache_hit_rate | 0.47542833002076973 | 0.45723602779612965 |
| D adaptive-budget | case_053 | 3 | 3 | makespan_cycles | 642956 | 656427 |
| D adaptive-budget | case_053 | 3 | 3 | extra_traffic_bytes | 6641286 | 6489120 |
| D adaptive-budget | case_053 | 3 | 3 | cache_hit_rate | 0.5068387823165222 | 0.40030084011201494 |
| D adaptive-budget | case_053 | 4 | 3 | makespan_cycles | 480056 | 502727 |
| D adaptive-budget | case_053 | 4 | 3 | extra_traffic_bytes | 7286886 | 7196152 |
| D adaptive-budget | case_053 | 4 | 3 | cache_hit_rate | 0.4146977343711269 | 0.47651566988636396 |
| D adaptive-budget | case_053 | 5 | 3 | makespan_cycles | 411758 | 488395 |
| D adaptive-budget | case_053 | 5 | 3 | extra_traffic_bytes | 8681478 | 6237202 |
| D adaptive-budget | case_053 | 5 | 3 | cache_hit_rate | 0.4806475572231561 | 0.28489772256220736 |
| D adaptive-budget | case_054 | 2 | 1 | makespan_cycles | 554699 | 564367 |
| D adaptive-budget | case_054 | 2 | 1 | extra_traffic_bytes | 927776 | 570774 |
| D adaptive-budget | case_054 | 3 | 1 | makespan_cycles | 498800 | 503612 |
| D adaptive-budget | case_054 | 3 | 1 | extra_traffic_bytes | 1910194 | 187888 |
| D adaptive-budget | case_054 | 4 | 1 | makespan_cycles | 451203 | 538077 |
| D adaptive-budget | case_054 | 4 | 1 | extra_traffic_bytes | 2453204 | 1251384 |
| D adaptive-budget | case_054 | 5 | 1 | makespan_cycles | 435724 | 488784 |
| D adaptive-budget | case_054 | 5 | 1 | extra_traffic_bytes | 3863922 | 1732140 |
| D adaptive-budget | case_054 | 2 | 2 | makespan_cycles | 550959 | 566015 |
| D adaptive-budget | case_054 | 2 | 2 | extra_traffic_bytes | 135464 | 62022 |
| D adaptive-budget | case_054 | 3 | 2 | makespan_cycles | 491873 | 502595 |
| D adaptive-budget | case_054 | 3 | 2 | extra_traffic_bytes | 261296 | 56902 |
| D adaptive-budget | case_054 | 4 | 2 | makespan_cycles | 439333 | 535857 |
| D adaptive-budget | case_054 | 4 | 2 | extra_traffic_bytes | 801584 | 214476 |
| D adaptive-budget | case_054 | 5 | 2 | makespan_cycles | 411989 | 484280 |
| D adaptive-budget | case_054 | 5 | 2 | extra_traffic_bytes | 1378678 | 299634 |
| D adaptive-budget | case_054 | 2 | 3 | makespan_cycles | 550959 | 566015 |
| D adaptive-budget | case_054 | 2 | 3 | extra_traffic_bytes | 135464 | 62022 |
| D adaptive-budget | case_054 | 2 | 3 | cache_hit_rate | 0.006650666885734572 | 0.029616676515223542 |
| D adaptive-budget | case_054 | 3 | 3 | makespan_cycles | 491873 | 502595 |
| D adaptive-budget | case_054 | 3 | 3 | extra_traffic_bytes | 261296 | 56902 |
| D adaptive-budget | case_054 | 3 | 3 | cache_hit_rate | 0.053721304972422744 | 3.977643234330195e-05 |
| D adaptive-budget | case_054 | 4 | 3 | makespan_cycles | 439238 | 535850 |
| D adaptive-budget | case_054 | 4 | 3 | extra_traffic_bytes | 801584 | 214476 |
| D adaptive-budget | case_054 | 4 | 3 | cache_hit_rate | 0.0892157665523473 | 0.08302244619946043 |
| D adaptive-budget | case_054 | 5 | 3 | makespan_cycles | 411958 | 484266 |
| D adaptive-budget | case_054 | 5 | 3 | extra_traffic_bytes | 1378678 | 299634 |
| D adaptive-budget | case_054 | 5 | 3 | cache_hit_rate | 0.13674694774559762 | 0.07997712153857653 |
| D adaptive-budget | case_056 | 2 | 1 | makespan_cycles | 256252 | 257325 |
| D adaptive-budget | case_056 | 2 | 1 | extra_traffic_bytes | 525904 | 1341502 |
| D adaptive-budget | case_056 | 3 | 1 | makespan_cycles | 224353 | 256414 |
| D adaptive-budget | case_056 | 3 | 1 | extra_traffic_bytes | 1748850 | 525904 |
| D adaptive-budget | case_056 | 4 | 1 | makespan_cycles | 202173 | 242968 |
| D adaptive-budget | case_056 | 4 | 1 | extra_traffic_bytes | 2230978 | 1611992 |
| D adaptive-budget | case_056 | 5 | 1 | makespan_cycles | 180198 | 243910 |
| D adaptive-budget | case_056 | 5 | 1 | extra_traffic_bytes | 2437046 | 1117654 |
| D adaptive-budget | case_056 | 2 | 2 | makespan_cycles | 255269 | 255465 |
| D adaptive-budget | case_056 | 2 | 2 | extra_traffic_bytes | 54312 | 60010 |
| D adaptive-budget | case_056 | 3 | 2 | makespan_cycles | 212572 | 255287 |
| D adaptive-budget | case_056 | 3 | 2 | extra_traffic_bytes | 675536 | 89496 |
| D adaptive-budget | case_056 | 4 | 2 | makespan_cycles | 181667 | 233569 |
| D adaptive-budget | case_056 | 4 | 2 | extra_traffic_bytes | 998452 | 292212 |
| D adaptive-budget | case_056 | 5 | 2 | makespan_cycles | 161580 | 230172 |
| D adaptive-budget | case_056 | 5 | 2 | extra_traffic_bytes | 1098712 | 474644 |
| D adaptive-budget | case_056 | 2 | 3 | makespan_cycles | 255269 | 255465 |
| D adaptive-budget | case_056 | 2 | 3 | extra_traffic_bytes | 54312 | 60010 |
| D adaptive-budget | case_056 | 2 | 3 | cache_hit_rate | 0.038507043586629014 | 0.012288313063543617 |
| D adaptive-budget | case_056 | 3 | 3 | makespan_cycles | 212572 | 255287 |
| D adaptive-budget | case_056 | 3 | 3 | extra_traffic_bytes | 675536 | 89496 |
| D adaptive-budget | case_056 | 3 | 3 | cache_hit_rate | 0.09081438939642116 | 0.1280344199714573 |
| D adaptive-budget | case_056 | 4 | 3 | makespan_cycles | 181644 | 233569 |
| D adaptive-budget | case_056 | 4 | 3 | extra_traffic_bytes | 998452 | 292212 |
| D adaptive-budget | case_056 | 4 | 3 | cache_hit_rate | 0.13234450218382376 | 0.06781852683147344 |
| D adaptive-budget | case_056 | 5 | 3 | makespan_cycles | 161555 | 230172 |
| D adaptive-budget | case_056 | 5 | 3 | extra_traffic_bytes | 1098712 | 474644 |
| D adaptive-budget | case_056 | 5 | 3 | cache_hit_rate | 0.13540142183151346 | 0.07435910418037905 |
| D adaptive-budget | case_058 | 2 | 1 | makespan_cycles | 2212238 | 2213546 |
| D adaptive-budget | case_058 | 2 | 1 | extra_traffic_bytes | 43200512 | 36646912 |
| D adaptive-budget | case_058 | 3 | 1 | makespan_cycles | 1479908 | 1481725 |
| D adaptive-budget | case_058 | 3 | 1 | extra_traffic_bytes | 48578560 | 43200512 |
| D adaptive-budget | case_058 | 3 | 2 | makespan_cycles | 1485936 | 1499125 |
| D adaptive-budget | case_058 | 3 | 2 | extra_traffic_bytes | 33419264 | 33636352 |
| D adaptive-budget | case_058 | 3 | 3 | makespan_cycles | 1481361 | 1492873 |
| D adaptive-budget | case_058 | 3 | 3 | extra_traffic_bytes | 33419264 | 33636352 |
| D adaptive-budget | case_058 | 3 | 3 | cache_hit_rate | 0.21859656301145663 | 0.24804150981788584 |
| D adaptive-budget | case_059 | 3 | 1 | extra_traffic_bytes | 2084864 | 2355200 |
| D adaptive-budget | case_059 | 4 | 1 | makespan_cycles | 185216 | 185237 |
| D adaptive-budget | case_059 | 4 | 1 | extra_traffic_bytes | 2703360 | 2777088 |
| D adaptive-budget | case_059 | 5 | 1 | makespan_cycles | 151039 | 151296 |
| D adaptive-budget | case_059 | 5 | 1 | extra_traffic_bytes | 3063808 | 3379200 |
| D adaptive-budget | case_059 | 2 | 2 | makespan_cycles | 375562 | 380899 |
| D adaptive-budget | case_059 | 2 | 2 | extra_traffic_bytes | 1736704 | 1646592 |
| D adaptive-budget | case_059 | 3 | 2 | extra_traffic_bytes | 2084864 | 2355200 |
| D adaptive-budget | case_059 | 4 | 2 | makespan_cycles | 185216 | 185237 |
| D adaptive-budget | case_059 | 4 | 2 | extra_traffic_bytes | 2703360 | 2777088 |
| D adaptive-budget | case_059 | 5 | 2 | makespan_cycles | 151039 | 151296 |
| D adaptive-budget | case_059 | 5 | 2 | extra_traffic_bytes | 3063808 | 3379200 |
| D adaptive-budget | case_059 | 2 | 3 | makespan_cycles | 374627 | 379815 |
| D adaptive-budget | case_059 | 2 | 3 | extra_traffic_bytes | 1736704 | 1646592 |
| D adaptive-budget | case_059 | 2 | 3 | cache_hit_rate | 0.5973837209302325 | 0.5780780780780781 |
| D adaptive-budget | case_059 | 3 | 3 | extra_traffic_bytes | 2084864 | 2355200 |
| D adaptive-budget | case_059 | 3 | 3 | cache_hit_rate | 0.6131953428201811 | 0.6460071513706794 |
| D adaptive-budget | case_059 | 4 | 3 | makespan_cycles | 185216 | 185237 |
| D adaptive-budget | case_059 | 4 | 3 | extra_traffic_bytes | 2703360 | 2777088 |
| D adaptive-budget | case_059 | 4 | 3 | cache_hit_rate | 0.6406926406926406 | 0.6295116772823779 |
| D adaptive-budget | case_059 | 5 | 3 | extra_traffic_bytes | 3063808 | 3379200 |
| D adaptive-budget | case_059 | 5 | 3 | cache_hit_rate | 0.6847826086956522 | 0.6850321395775941 |
| D adaptive-budget | case_060 | 2 | 1 | makespan_cycles | 432927 | 438334 |
| D adaptive-budget | case_060 | 2 | 1 | extra_traffic_bytes | 4040832 | 3268744 |
| D adaptive-budget | case_060 | 3 | 1 | makespan_cycles | 291304 | 294411 |
| D adaptive-budget | case_060 | 3 | 1 | extra_traffic_bytes | 4782464 | 4040832 |
| D adaptive-budget | case_060 | 4 | 1 | makespan_cycles | 218187 | 219887 |
| D adaptive-budget | case_060 | 4 | 1 | extra_traffic_bytes | 4901248 | 3268744 |
| D adaptive-budget | case_060 | 3 | 2 | makespan_cycles | 292305 | 294815 |
| D adaptive-budget | case_060 | 3 | 2 | extra_traffic_bytes | 2609408 | 3210504 |
| D adaptive-budget | case_060 | 4 | 2 | makespan_cycles | 215594 | 219887 |
| D adaptive-budget | case_060 | 4 | 2 | extra_traffic_bytes | 3512576 | 3268744 |
| D adaptive-budget | case_060 | 5 | 2 | makespan_cycles | 177512 | 178764 |
| D adaptive-budget | case_060 | 5 | 2 | extra_traffic_bytes | 3613068 | 3406080 |
| D adaptive-budget | case_060 | 3 | 3 | makespan_cycles | 292324 | 293944 |
| D adaptive-budget | case_060 | 3 | 3 | extra_traffic_bytes | 2609408 | 3210504 |
| D adaptive-budget | case_060 | 3 | 3 | cache_hit_rate | 0.38455983429535595 | 0.43957878621901336 |
| D adaptive-budget | case_060 | 4 | 3 | makespan_cycles | 214504 | 219827 |
| D adaptive-budget | case_060 | 4 | 3 | extra_traffic_bytes | 3512576 | 3268744 |
| D adaptive-budget | case_060 | 4 | 3 | cache_hit_rate | 0.4920125518061399 | 0.41093789473919545 |
| D adaptive-budget | case_060 | 5 | 3 | makespan_cycles | 176232 | 178614 |
| D adaptive-budget | case_060 | 5 | 3 | extra_traffic_bytes | 3613068 | 3406080 |
| D adaptive-budget | case_060 | 5 | 3 | cache_hit_rate | 0.45935582365598177 | 0.4446091489476109 |
| D adaptive-budget | case_062 | 2 | 1 | makespan_cycles | 1430845 | 1645302 |
| D adaptive-budget | case_062 | 2 | 1 | extra_traffic_bytes | 113664 | 13208064 |
| D adaptive-budget | case_062 | 3 | 1 | makespan_cycles | 957850 | 958955 |
| D adaptive-budget | case_062 | 3 | 1 | extra_traffic_bytes | 202752 | 64512 |
| D adaptive-budget | case_062 | 4 | 1 | makespan_cycles | 719150 | 924638 |
| D adaptive-budget | case_062 | 4 | 1 | extra_traffic_bytes | 187392 | 13208064 |
| D adaptive-budget | case_062 | 5 | 1 | makespan_cycles | 577726 | 588623 |
| D adaptive-budget | case_062 | 5 | 1 | extra_traffic_bytes | 205824 | 89088 |
| D adaptive-budget | case_062 | 2 | 2 | makespan_cycles | 1429336 | 1575256 |
| D adaptive-budget | case_062 | 2 | 2 | extra_traffic_bytes | 64512 | 10773504 |
| D adaptive-budget | case_062 | 3 | 2 | makespan_cycles | 956987 | 958607 |
| D adaptive-budget | case_062 | 3 | 2 | extra_traffic_bytes | 135168 | 30720 |
| D adaptive-budget | case_062 | 4 | 2 | makespan_cycles | 717906 | 852344 |
| D adaptive-budget | case_062 | 4 | 2 | extra_traffic_bytes | 113664 | 10844160 |
| D adaptive-budget | case_062 | 5 | 2 | makespan_cycles | 576709 | 587653 |
| D adaptive-budget | case_062 | 5 | 2 | extra_traffic_bytes | 116736 | 46080 |
| D adaptive-budget | case_062 | 2 | 3 | makespan_cycles | 1429336 | 1575256 |
| D adaptive-budget | case_062 | 2 | 3 | extra_traffic_bytes | 64512 | 10773504 |
| D adaptive-budget | case_062 | 3 | 3 | makespan_cycles | 956987 | 958607 |
| D adaptive-budget | case_062 | 3 | 3 | extra_traffic_bytes | 135168 | 30720 |
| D adaptive-budget | case_062 | 4 | 3 | makespan_cycles | 717906 | 852344 |
| D adaptive-budget | case_062 | 4 | 3 | extra_traffic_bytes | 113664 | 10844160 |
| D adaptive-budget | case_062 | 5 | 3 | makespan_cycles | 576709 | 587653 |
| D adaptive-budget | case_062 | 5 | 3 | extra_traffic_bytes | 116736 | 46080 |
| D adaptive-budget | case_063 | 2 | 1 | makespan_cycles | 538198 | 538211 |
| D adaptive-budget | case_063 | 2 | 1 | extra_traffic_bytes | 86016 | 104448 |
| D adaptive-budget | case_063 | 3 | 1 | makespan_cycles | 360818 | 435044 |
| D adaptive-budget | case_063 | 3 | 1 | extra_traffic_bytes | 110592 | 4819968 |
| D adaptive-budget | case_063 | 4 | 1 | makespan_cycles | 271516 | 272713 |
| D adaptive-budget | case_063 | 4 | 1 | extra_traffic_bytes | 125952 | 141312 |
| D adaptive-budget | case_063 | 5 | 1 | makespan_cycles | 218963 | 220063 |
| D adaptive-budget | case_063 | 5 | 1 | extra_traffic_bytes | 172032 | 181248 |
| D adaptive-budget | case_063 | 3 | 2 | makespan_cycles | 359053 | 396427 |
| D adaptive-budget | case_063 | 3 | 2 | extra_traffic_bytes | 70656 | 3047424 |
| D adaptive-budget | case_063 | 4 | 2 | makespan_cycles | 269634 | 271090 |
| D adaptive-budget | case_063 | 4 | 2 | extra_traffic_bytes | 36864 | 101376 |
| D adaptive-budget | case_063 | 5 | 2 | makespan_cycles | 216433 | 218209 |
| D adaptive-budget | case_063 | 5 | 2 | extra_traffic_bytes | 153600 | 113664 |
| D adaptive-budget | case_063 | 3 | 3 | makespan_cycles | 359053 | 396427 |
| D adaptive-budget | case_063 | 3 | 3 | extra_traffic_bytes | 70656 | 3047424 |
| D adaptive-budget | case_063 | 4 | 3 | makespan_cycles | 269634 | 271090 |
| D adaptive-budget | case_063 | 4 | 3 | extra_traffic_bytes | 36864 | 101376 |
| D adaptive-budget | case_063 | 5 | 3 | makespan_cycles | 216433 | 218209 |
| D adaptive-budget | case_063 | 5 | 3 | extra_traffic_bytes | 153600 | 113664 |
| D adaptive-budget | case_066 | 2 | 1 | makespan_cycles | 228501 | 229176 |
| D adaptive-budget | case_066 | 2 | 1 | extra_traffic_bytes | 709152 | 657118 |
| D adaptive-budget | case_066 | 3 | 1 | makespan_cycles | 203544 | 239781 |
| D adaptive-budget | case_066 | 3 | 1 | extra_traffic_bytes | 1911426 | 1556016 |
| D adaptive-budget | case_066 | 4 | 1 | makespan_cycles | 169291 | 198536 |
| D adaptive-budget | case_066 | 4 | 1 | extra_traffic_bytes | 2063764 | 2040402 |
| D adaptive-budget | case_066 | 5 | 1 | makespan_cycles | 135420 | 173010 |
| D adaptive-budget | case_066 | 5 | 1 | extra_traffic_bytes | 1804704 | 2132480 |
| D adaptive-budget | case_066 | 2 | 2 | makespan_cycles | 227406 | 227804 |
| D adaptive-budget | case_066 | 2 | 2 | extra_traffic_bytes | 99900 | 98844 |
| D adaptive-budget | case_066 | 3 | 2 | makespan_cycles | 195668 | 228406 |
| D adaptive-budget | case_066 | 3 | 2 | extra_traffic_bytes | 789938 | 432958 |
| D adaptive-budget | case_066 | 4 | 2 | makespan_cycles | 162301 | 192482 |
| D adaptive-budget | case_066 | 4 | 2 | extra_traffic_bytes | 940440 | 688136 |
| D adaptive-budget | case_066 | 5 | 2 | makespan_cycles | 130826 | 165129 |
| D adaptive-budget | case_066 | 5 | 2 | extra_traffic_bytes | 1000852 | 1112998 |
| D adaptive-budget | case_066 | 2 | 3 | makespan_cycles | 227398 | 227796 |
| D adaptive-budget | case_066 | 2 | 3 | extra_traffic_bytes | 99900 | 98844 |
| D adaptive-budget | case_066 | 2 | 3 | cache_hit_rate | 0.01719430857340626 | 0.017202669176463653 |
| D adaptive-budget | case_066 | 3 | 3 | makespan_cycles | 195663 | 228212 |
| D adaptive-budget | case_066 | 3 | 3 | extra_traffic_bytes | 789938 | 432958 |
| D adaptive-budget | case_066 | 3 | 3 | cache_hit_rate | 0.20357464555853066 | 0.10597837743490525 |
| D adaptive-budget | case_066 | 4 | 3 | makespan_cycles | 162298 | 192480 |
| D adaptive-budget | case_066 | 4 | 3 | extra_traffic_bytes | 940440 | 688136 |
| D adaptive-budget | case_066 | 4 | 3 | cache_hit_rate | 0.21758326776659595 | 0.18847695742575415 |
| D adaptive-budget | case_066 | 5 | 3 | makespan_cycles | 130799 | 164547 |
| D adaptive-budget | case_066 | 5 | 3 | extra_traffic_bytes | 1000852 | 1112998 |
| D adaptive-budget | case_066 | 5 | 3 | cache_hit_rate | 0.2314749002769793 | 0.19151444312354726 |
| D adaptive-budget | case_067 | 5 | 1 | makespan_cycles | 14150223 | 15233731 |
| D adaptive-budget | case_067 | 5 | 1 | extra_traffic_bytes | 258600064 | 260625920 |
| D adaptive-budget | case_067 | 2 | 2 | makespan_cycles | 32375490 | 33768704 |
| D adaptive-budget | case_067 | 2 | 2 | extra_traffic_bytes | 267725696 | 264024576 |
| D adaptive-budget | case_067 | 4 | 2 | makespan_cycles | 18187034 | 18193726 |
| D adaptive-budget | case_067 | 5 | 2 | makespan_cycles | 14169096 | 15905690 |
| D adaptive-budget | case_067 | 5 | 2 | extra_traffic_bytes | 272336000 | 266451200 |
| D adaptive-budget | case_067 | 2 | 3 | makespan_cycles | 32733490 | 33768704 |
| D adaptive-budget | case_067 | 2 | 3 | extra_traffic_bytes | 267725696 | 264024576 |
| D adaptive-budget | case_067 | 2 | 3 | cache_hit_rate | 0.2083113664995452 | 0.0 |
| D adaptive-budget | case_067 | 4 | 3 | makespan_cycles | 18231052 | 18231326 |
| D adaptive-budget | case_067 | 5 | 3 | makespan_cycles | 14318334 | 13665555 |
| D adaptive-budget | case_067 | 5 | 3 | extra_traffic_bytes | 272336000 | 266451200 |
| D adaptive-budget | case_067 | 5 | 3 | cache_hit_rate | 0.04934579647952718 | 0.7136533347276058 |
| D adaptive-budget | case_068 | 3 | 1 | makespan_cycles | 261689 | 304576 |
| D adaptive-budget | case_068 | 3 | 1 | extra_traffic_bytes | 1337104 | 1000182 |
| D adaptive-budget | case_068 | 4 | 1 | makespan_cycles | 254155 | 279302 |
| D adaptive-budget | case_068 | 4 | 1 | extra_traffic_bytes | 992036 | 1204280 |
| D adaptive-budget | case_068 | 3 | 2 | makespan_cycles | 257289 | 300499 |
| D adaptive-budget | case_068 | 3 | 2 | extra_traffic_bytes | 589010 | 226566 |
| D adaptive-budget | case_068 | 4 | 2 | makespan_cycles | 247604 | 276457 |
| D adaptive-budget | case_068 | 4 | 2 | extra_traffic_bytes | 562034 | 399050 |
| D adaptive-budget | case_068 | 3 | 3 | makespan_cycles | 257195 | 300488 |
| D adaptive-budget | case_068 | 3 | 3 | extra_traffic_bytes | 589010 | 226566 |
| D adaptive-budget | case_068 | 3 | 3 | cache_hit_rate | 0.11660654569648882 | 0.05048082504414904 |
| D adaptive-budget | case_068 | 4 | 3 | makespan_cycles | 247586 | 276439 |
| D adaptive-budget | case_068 | 4 | 3 | extra_traffic_bytes | 562034 | 399050 |
| D adaptive-budget | case_068 | 4 | 3 | cache_hit_rate | 0.12122160059106095 | 0.0722650038320968 |
| D adaptive-budget | case_072 | 2 | 1 | makespan_cycles | 11790610 | 11835407 |
| D adaptive-budget | case_072 | 2 | 1 | extra_traffic_bytes | 122399520 | 120122144 |
| D adaptive-budget | case_072 | 3 | 1 | makespan_cycles | 7897845 | 7929842 |
| D adaptive-budget | case_072 | 3 | 1 | extra_traffic_bytes | 124431136 | 122399520 |
| D adaptive-budget | case_072 | 4 | 1 | makespan_cycles | 5954067 | 6011369 |
| D adaptive-budget | case_072 | 4 | 1 | extra_traffic_bytes | 116346928 | 120122144 |
| D adaptive-budget | case_072 | 2 | 2 | makespan_cycles | 11835743 | 11901851 |
| D adaptive-budget | case_072 | 2 | 2 | extra_traffic_bytes | 99029326 | 111889184 |
| D adaptive-budget | case_072 | 3 | 2 | makespan_cycles | 7909857 | 7935778 |
| D adaptive-budget | case_072 | 3 | 2 | extra_traffic_bytes | 116460320 | 115583776 |
| D adaptive-budget | case_072 | 4 | 2 | makespan_cycles | 5954067 | 6011369 |
| D adaptive-budget | case_072 | 4 | 2 | extra_traffic_bytes | 116346928 | 120122144 |
| D adaptive-budget | case_072 | 2 | 3 | makespan_cycles | 11831244 | 11882519 |
| D adaptive-budget | case_072 | 2 | 3 | extra_traffic_bytes | 99029326 | 111889184 |
| D adaptive-budget | case_072 | 2 | 3 | cache_hit_rate | 0.35432793373198007 | 0.1241634093521997 |
| D adaptive-budget | case_072 | 3 | 3 | makespan_cycles | 7896298 | 7924025 |
| D adaptive-budget | case_072 | 3 | 3 | extra_traffic_bytes | 116460320 | 115583776 |
| D adaptive-budget | case_072 | 3 | 3 | cache_hit_rate | 0.11977798211235982 | 0.10411631706905848 |
| D adaptive-budget | case_072 | 4 | 3 | makespan_cycles | 5947105 | 5987720 |
| D adaptive-budget | case_072 | 4 | 3 | extra_traffic_bytes | 116346928 | 120122144 |
| D adaptive-budget | case_072 | 4 | 3 | cache_hit_rate | 0.13293365327700185 | 0.12193689524418484 |
| D adaptive-budget | case_073 | 2 | 1 | makespan_cycles | 5883623 | 5980423 |
| D adaptive-budget | case_073 | 2 | 1 | extra_traffic_bytes | 139323392 | 141121024 |
| D adaptive-budget | case_073 | 3 | 1 | makespan_cycles | 4021177 | 4515227 |
| D adaptive-budget | case_073 | 3 | 1 | extra_traffic_bytes | 137451136 | 140671616 |
| D adaptive-budget | case_073 | 4 | 1 | makespan_cycles | 3714664 | 3875416 |
| D adaptive-budget | case_073 | 4 | 1 | extra_traffic_bytes | 135693440 | 138425600 |
| D adaptive-budget | case_073 | 5 | 1 | makespan_cycles | 3171316 | 3481185 |
| D adaptive-budget | case_073 | 5 | 1 | extra_traffic_bytes | 134198656 | 137526784 |
| D adaptive-budget | case_073 | 2 | 2 | makespan_cycles | 5276540 | 5980423 |
| D adaptive-budget | case_073 | 2 | 2 | extra_traffic_bytes | 144855936 | 141121024 |
| D adaptive-budget | case_073 | 3 | 2 | makespan_cycles | 3869811 | 4515227 |
| D adaptive-budget | case_073 | 3 | 2 | extra_traffic_bytes | 146096384 | 140671616 |
| D adaptive-budget | case_073 | 5 | 2 | makespan_cycles | 2973848 | 3149519 |
| D adaptive-budget | case_073 | 5 | 2 | extra_traffic_bytes | 142841088 | 147097344 |
| D adaptive-budget | case_073 | 2 | 3 | makespan_cycles | 5276348 | 5980423 |
| D adaptive-budget | case_073 | 2 | 3 | extra_traffic_bytes | 144855936 | 141121024 |
| D adaptive-budget | case_073 | 2 | 3 | cache_hit_rate | 0.0069920482588428845 | 0.0 |
| D adaptive-budget | case_073 | 3 | 3 | makespan_cycles | 3903741 | 4515227 |
| D adaptive-budget | case_073 | 3 | 3 | extra_traffic_bytes | 146096384 | 140671616 |
| D adaptive-budget | case_073 | 3 | 3 | cache_hit_rate | 0.0361232026252765 | 0.0 |
| D adaptive-budget | case_073 | 5 | 3 | makespan_cycles | 2843913 | 3065829 |
| D adaptive-budget | case_073 | 5 | 3 | extra_traffic_bytes | 142841088 | 147097344 |
| D adaptive-budget | case_073 | 5 | 3 | cache_hit_rate | 0.08891429430484576 | 0.05145860388162661 |
| D adaptive-budget | case_074 | 2 | 1 | makespan_cycles | 815336 | 833808 |
| D adaptive-budget | case_074 | 2 | 1 | extra_traffic_bytes | 7553024 | 7598080 |
| D adaptive-budget | case_074 | 3 | 1 | makespan_cycles | 545623 | 552198 |
| D adaptive-budget | case_074 | 3 | 1 | extra_traffic_bytes | 9977856 | 6914048 |
| D adaptive-budget | case_074 | 2 | 2 | makespan_cycles | 832338 | 841800 |
| D adaptive-budget | case_074 | 2 | 2 | extra_traffic_bytes | 6946816 | 6668288 |
| D adaptive-budget | case_074 | 4 | 2 | makespan_cycles | 427535 | 433507 |
| D adaptive-budget | case_074 | 4 | 2 | extra_traffic_bytes | 7553024 | 7598080 |
| D adaptive-budget | case_074 | 2 | 3 | makespan_cycles | 831982 | 833771 |
| D adaptive-budget | case_074 | 2 | 3 | extra_traffic_bytes | 6946816 | 6668288 |
| D adaptive-budget | case_074 | 2 | 3 | cache_hit_rate | 0.18792929673482694 | 0.25843077872829645 |
| D adaptive-budget | case_074 | 4 | 3 | makespan_cycles | 421697 | 428817 |
| D adaptive-budget | case_074 | 4 | 3 | extra_traffic_bytes | 7553024 | 7598080 |
| D adaptive-budget | case_074 | 4 | 3 | cache_hit_rate | 0.2465649151423356 | 0.2524301479715887 |
| D adaptive-budget | case_075 | 2 | 1 | makespan_cycles | 1350898 | 1441790 |
| D adaptive-budget | case_075 | 2 | 1 | extra_traffic_bytes | 2057546 | 404044 |
| D adaptive-budget | case_075 | 3 | 1 | makespan_cycles | 1348638 | 1350729 |
| D adaptive-budget | case_075 | 3 | 1 | extra_traffic_bytes | 2546918 | 2057546 |
| D adaptive-budget | case_075 | 4 | 1 | makespan_cycles | 1250437 | 1333066 |
| D adaptive-budget | case_075 | 4 | 1 | extra_traffic_bytes | 2311838 | 3014292 |
| D adaptive-budget | case_075 | 5 | 1 | makespan_cycles | 1220624 | 1383549 |
| D adaptive-budget | case_075 | 5 | 1 | extra_traffic_bytes | 2675546 | 1723922 |
| D adaptive-budget | case_075 | 2 | 2 | makespan_cycles | 1335431 | 1387144 |
| D adaptive-budget | case_075 | 2 | 2 | extra_traffic_bytes | 227462 | 0 |
| D adaptive-budget | case_075 | 3 | 2 | makespan_cycles | 1335431 | 1348833 |
| D adaptive-budget | case_075 | 3 | 2 | extra_traffic_bytes | 227462 | 489928 |
| D adaptive-budget | case_075 | 4 | 2 | makespan_cycles | 1244661 | 1322456 |
| D adaptive-budget | case_075 | 4 | 2 | extra_traffic_bytes | 801132 | 617582 |
| D adaptive-budget | case_075 | 5 | 2 | makespan_cycles | 1204696 | 1387144 |
| D adaptive-budget | case_075 | 5 | 2 | extra_traffic_bytes | 963504 | 0 |
| D adaptive-budget | case_075 | 2 | 3 | makespan_cycles | 1335431 | 1387144 |
| D adaptive-budget | case_075 | 2 | 3 | extra_traffic_bytes | 227462 | 0 |
| D adaptive-budget | case_075 | 2 | 3 | cache_hit_rate | 6.930150291169747e-05 | 0.0 |
| D adaptive-budget | case_075 | 3 | 3 | makespan_cycles | 1335431 | 1348833 |
| D adaptive-budget | case_075 | 3 | 3 | extra_traffic_bytes | 227462 | 489928 |
| D adaptive-budget | case_075 | 3 | 3 | cache_hit_rate | 6.930150291169747e-05 | 0.07649997810692949 |
| D adaptive-budget | case_075 | 4 | 3 | makespan_cycles | 1244646 | 1322456 |
| D adaptive-budget | case_075 | 4 | 3 | extra_traffic_bytes | 801132 | 617582 |
| D adaptive-budget | case_075 | 4 | 3 | cache_hit_rate | 0.12010036166441844 | 0.12331814838917901 |
| D adaptive-budget | case_075 | 5 | 3 | makespan_cycles | 1204683 | 1387144 |
| D adaptive-budget | case_075 | 5 | 3 | extra_traffic_bytes | 963504 | 0 |
| D adaptive-budget | case_075 | 5 | 3 | cache_hit_rate | 0.17816263569145713 | 0.0 |
| D adaptive-budget | case_076 | 2 | 1 | makespan_cycles | 3057851 | 3061666 |
| D adaptive-budget | case_076 | 2 | 1 | extra_traffic_bytes | 37695488 | 34103296 |
| D adaptive-budget | case_076 | 4 | 1 | makespan_cycles | 1530846 | 1533087 |
| D adaptive-budget | case_076 | 4 | 1 | extra_traffic_bytes | 41675776 | 34103296 |
| D adaptive-budget | case_076 | 2 | 2 | makespan_cycles | 3070358 | 3076717 |
| D adaptive-budget | case_076 | 2 | 2 | extra_traffic_bytes | 29739008 | 30089216 |
| D adaptive-budget | case_076 | 3 | 2 | makespan_cycles | 2051831 | 2052408 |
| D adaptive-budget | case_076 | 3 | 2 | extra_traffic_bytes | 32468992 | 32430080 |
| D adaptive-budget | case_076 | 2 | 3 | makespan_cycles | 3068853 | 3073325 |
| D adaptive-budget | case_076 | 2 | 3 | extra_traffic_bytes | 29739008 | 30089216 |
| D adaptive-budget | case_076 | 2 | 3 | cache_hit_rate | 0.27704676161512753 | 0.26242064793014036 |
| D adaptive-budget | case_076 | 3 | 3 | makespan_cycles | 2048788 | 2049250 |
| D adaptive-budget | case_076 | 3 | 3 | extra_traffic_bytes | 32468992 | 32430080 |
| D adaptive-budget | case_076 | 3 | 3 | cache_hit_rate | 0.32182177997045464 | 0.2876475348084489 |
| D adaptive-budget | case_077 | 2 | 1 | makespan_cycles | 248876 | 250183 |
| D adaptive-budget | case_077 | 2 | 1 | extra_traffic_bytes | 264086 | 114688 |
| D adaptive-budget | case_077 | 4 | 1 | makespan_cycles | 131315 | 131727 |
| D adaptive-budget | case_077 | 5 | 1 | makespan_cycles | 130164 | 145919 |
| D adaptive-budget | case_077 | 5 | 1 | extra_traffic_bytes | 737626 | 634508 |
| D adaptive-budget | case_077 | 2 | 2 | makespan_cycles | 249053 | 250935 |
| D adaptive-budget | case_077 | 4 | 2 | makespan_cycles | 131315 | 131727 |
| D adaptive-budget | case_077 | 5 | 2 | makespan_cycles | 129054 | 144410 |
| D adaptive-budget | case_077 | 5 | 2 | extra_traffic_bytes | 375818 | 229376 |
| D adaptive-budget | case_077 | 2 | 3 | makespan_cycles | 249053 | 250935 |
| D adaptive-budget | case_077 | 2 | 3 | cache_hit_rate | 0.026082004763022353 | 0.0 |
| D adaptive-budget | case_077 | 4 | 3 | makespan_cycles | 131315 | 131727 |
| D adaptive-budget | case_077 | 4 | 3 | cache_hit_rate | 0.050838051231677325 | 0.0 |
| D adaptive-budget | case_077 | 5 | 3 | makespan_cycles | 129043 | 144410 |
| D adaptive-budget | case_077 | 5 | 3 | extra_traffic_bytes | 375818 | 229376 |
| D adaptive-budget | case_077 | 5 | 3 | cache_hit_rate | 0.07434794386777685 | 0.062201029597120774 |
| D adaptive-budget | case_079 | 2 | 1 | makespan_cycles | 14962693 | 15076686 |
| D adaptive-budget | case_079 | 2 | 1 | extra_traffic_bytes | 40947712 | 36161536 |
| D adaptive-budget | case_079 | 3 | 1 | makespan_cycles | 9925689 | 9981099 |
| D adaptive-budget | case_079 | 3 | 1 | extra_traffic_bytes | 46718976 | 40947712 |
| D adaptive-budget | case_079 | 4 | 1 | makespan_cycles | 7422580 | 7435555 |
| D adaptive-budget | case_079 | 4 | 1 | extra_traffic_bytes | 50405376 | 47175680 |
| D adaptive-budget | case_079 | 5 | 1 | makespan_cycles | 5982880 | 6004818 |
| D adaptive-budget | case_079 | 5 | 1 | extra_traffic_bytes | 53643264 | 48928768 |
| D adaptive-budget | case_079 | 2 | 2 | makespan_cycles | 14999920 | 15045698 |
| D adaptive-budget | case_079 | 2 | 2 | extra_traffic_bytes | 40857600 | 37812224 |
| D adaptive-budget | case_079 | 3 | 2 | makespan_cycles | 10002297 | 10032767 |
| D adaptive-budget | case_079 | 3 | 2 | extra_traffic_bytes | 40857600 | 43892736 |
| D adaptive-budget | case_079 | 4 | 2 | makespan_cycles | 7460652 | 7491327 |
| D adaptive-budget | case_079 | 4 | 2 | extra_traffic_bytes | 52236288 | 49080320 |
| D adaptive-budget | case_079 | 5 | 2 | makespan_cycles | 6012577 | 6047610 |
| D adaptive-budget | case_079 | 5 | 2 | extra_traffic_bytes | 54767616 | 51308544 |
| D adaptive-budget | case_079 | 2 | 3 | makespan_cycles | 14999920 | 15044196 |
| D adaptive-budget | case_079 | 2 | 3 | extra_traffic_bytes | 40857600 | 37812224 |
| D adaptive-budget | case_079 | 2 | 3 | cache_hit_rate | 0.05766192733017378 | 0.17632974977700577 |
| D adaptive-budget | case_079 | 3 | 3 | makespan_cycles | 10002297 | 10029997 |
| D adaptive-budget | case_079 | 3 | 3 | extra_traffic_bytes | 40857600 | 43892736 |
| D adaptive-budget | case_079 | 3 | 3 | cache_hit_rate | 0.05608214849921011 | 0.180675731355583 |
| D adaptive-budget | case_079 | 4 | 3 | makespan_cycles | 7455149 | 7485840 |
| D adaptive-budget | case_079 | 4 | 3 | extra_traffic_bytes | 52236288 | 49080320 |
| D adaptive-budget | case_079 | 4 | 3 | cache_hit_rate | 0.21637736381597517 | 0.2309442972801552 |
| D adaptive-budget | case_079 | 5 | 3 | makespan_cycles | 6012125 | 6042177 |
| D adaptive-budget | case_079 | 5 | 3 | extra_traffic_bytes | 54767616 | 51308544 |
| D adaptive-budget | case_079 | 5 | 3 | cache_hit_rate | 0.21085192697768762 | 0.26413538417410637 |
| D adaptive-budget | case_082 | 2 | 1 | makespan_cycles | 509760 | 632699 |
| D adaptive-budget | case_082 | 2 | 1 | extra_traffic_bytes | 2250404 | 1513462 |
| D adaptive-budget | case_082 | 3 | 1 | makespan_cycles | 457088 | 478568 |
| D adaptive-budget | case_082 | 3 | 1 | extra_traffic_bytes | 2307028 | 2250404 |
| D adaptive-budget | case_082 | 4 | 1 | makespan_cycles | 397471 | 472166 |
| D adaptive-budget | case_082 | 4 | 1 | extra_traffic_bytes | 3187736 | 2088774 |
| D adaptive-budget | case_082 | 5 | 1 | makespan_cycles | 348449 | 429239 |
| D adaptive-budget | case_082 | 5 | 1 | extra_traffic_bytes | 3464450 | 3289340 |
| D adaptive-budget | case_082 | 2 | 2 | makespan_cycles | 493023 | 617434 |
| D adaptive-budget | case_082 | 2 | 2 | extra_traffic_bytes | 867270 | 376070 |
| D adaptive-budget | case_082 | 3 | 2 | makespan_cycles | 427776 | 470491 |
| D adaptive-budget | case_082 | 3 | 2 | extra_traffic_bytes | 1306252 | 1070282 |
| D adaptive-budget | case_082 | 4 | 2 | makespan_cycles | 386109 | 448248 |
| D adaptive-budget | case_082 | 4 | 2 | extra_traffic_bytes | 1739920 | 1517038 |
| D adaptive-budget | case_082 | 5 | 2 | makespan_cycles | 334235 | 408986 |
| D adaptive-budget | case_082 | 5 | 2 | extra_traffic_bytes | 2236054 | 1919956 |
| D adaptive-budget | case_082 | 2 | 3 | makespan_cycles | 493023 | 617434 |
| D adaptive-budget | case_082 | 2 | 3 | extra_traffic_bytes | 867270 | 376070 |
| D adaptive-budget | case_082 | 2 | 3 | cache_hit_rate | 0.14540022476827727 | 0.1412720545123988 |
| D adaptive-budget | case_082 | 3 | 3 | makespan_cycles | 427776 | 470491 |
| D adaptive-budget | case_082 | 3 | 3 | extra_traffic_bytes | 1306252 | 1070282 |
| D adaptive-budget | case_082 | 3 | 3 | cache_hit_rate | 0.1941638373605823 | 0.2366033051488985 |
| D adaptive-budget | case_082 | 4 | 3 | makespan_cycles | 386109 | 448233 |
| D adaptive-budget | case_082 | 4 | 3 | extra_traffic_bytes | 1739920 | 1517038 |
| D adaptive-budget | case_082 | 4 | 3 | cache_hit_rate | 0.2711607353619264 | 0.2229768432488833 |
| D adaptive-budget | case_082 | 5 | 3 | makespan_cycles | 334232 | 408986 |
| D adaptive-budget | case_082 | 5 | 3 | extra_traffic_bytes | 2236054 | 1919956 |
| D adaptive-budget | case_082 | 5 | 3 | cache_hit_rate | 0.29432092312223734 | 0.30169569041735106 |
| D adaptive-budget | case_083 | 2 | 1 | makespan_cycles | 620627 | 644672 |
| D adaptive-budget | case_083 | 2 | 1 | extra_traffic_bytes | 15511648 | 14241216 |
| D adaptive-budget | case_083 | 5 | 1 | makespan_cycles | 429644 | 440575 |
| D adaptive-budget | case_083 | 5 | 1 | extra_traffic_bytes | 20913024 | 18655968 |
| D adaptive-budget | case_083 | 2 | 2 | makespan_cycles | 567248 | 644672 |
| D adaptive-budget | case_083 | 2 | 2 | extra_traffic_bytes | 14676288 | 14241216 |
| D adaptive-budget | case_083 | 3 | 2 | makespan_cycles | 434884 | 488493 |
| D adaptive-budget | case_083 | 3 | 2 | extra_traffic_bytes | 15106720 | 15277824 |
| D adaptive-budget | case_083 | 4 | 2 | makespan_cycles | 385473 | 441899 |
| D adaptive-budget | case_083 | 4 | 2 | extra_traffic_bytes | 15813216 | 14943072 |
| D adaptive-budget | case_083 | 5 | 2 | makespan_cycles | 410129 | 431604 |
| D adaptive-budget | case_083 | 5 | 2 | extra_traffic_bytes | 15908352 | 16594432 |
| D adaptive-budget | case_083 | 2 | 3 | makespan_cycles | 496070 | 535329 |
| D adaptive-budget | case_083 | 2 | 3 | extra_traffic_bytes | 14676288 | 14241216 |
| D adaptive-budget | case_083 | 2 | 3 | cache_hit_rate | 0.7977246216044502 | 0.7076181170611782 |
| D adaptive-budget | case_083 | 3 | 3 | makespan_cycles | 357353 | 373179 |
| D adaptive-budget | case_083 | 3 | 3 | extra_traffic_bytes | 15106720 | 15277824 |
| D adaptive-budget | case_083 | 3 | 3 | cache_hit_rate | 0.775672536947772 | 0.7336948297108357 |
| D adaptive-budget | case_083 | 4 | 3 | makespan_cycles | 302691 | 325832 |
| D adaptive-budget | case_083 | 4 | 3 | extra_traffic_bytes | 15813216 | 14943072 |
| D adaptive-budget | case_083 | 4 | 3 | cache_hit_rate | 0.7091236467322773 | 0.6531995672430106 |
| D adaptive-budget | case_083 | 5 | 3 | makespan_cycles | 276299 | 316906 |
| D adaptive-budget | case_083 | 5 | 3 | extra_traffic_bytes | 15908352 | 16594432 |
| D adaptive-budget | case_083 | 5 | 3 | cache_hit_rate | 0.7873302826724091 | 0.6441435669385273 |
| D adaptive-budget | case_085 | 2 | 1 | makespan_cycles | 3135132 | 3173476 |
| D adaptive-budget | case_085 | 2 | 1 | extra_traffic_bytes | 4849258 | 3356072 |
| D adaptive-budget | case_085 | 3 | 1 | makespan_cycles | 3005164 | 3135201 |
| D adaptive-budget | case_085 | 3 | 1 | extra_traffic_bytes | 3900750 | 4849258 |
| D adaptive-budget | case_085 | 4 | 1 | makespan_cycles | 2606477 | 3050508 |
| D adaptive-budget | case_085 | 4 | 1 | extra_traffic_bytes | 7327754 | 7639992 |
| D adaptive-budget | case_085 | 5 | 1 | makespan_cycles | 2417845 | 2837499 |
| D adaptive-budget | case_085 | 5 | 1 | extra_traffic_bytes | 9702478 | 6916262 |
| D adaptive-budget | case_085 | 2 | 2 | makespan_cycles | 2809891 | 2931580 |
| D adaptive-budget | case_085 | 2 | 2 | extra_traffic_bytes | 644998 | 525702 |
| D adaptive-budget | case_085 | 3 | 2 | makespan_cycles | 2809891 | 2931580 |
| D adaptive-budget | case_085 | 3 | 2 | extra_traffic_bytes | 644998 | 525702 |
| D adaptive-budget | case_085 | 4 | 2 | makespan_cycles | 2597952 | 2931580 |
| D adaptive-budget | case_085 | 4 | 2 | extra_traffic_bytes | 3704630 | 525702 |
| D adaptive-budget | case_085 | 5 | 2 | makespan_cycles | 2419119 | 2838554 |
| D adaptive-budget | case_085 | 5 | 2 | extra_traffic_bytes | 4913788 | 2067312 |
| D adaptive-budget | case_085 | 2 | 3 | makespan_cycles | 2809891 | 2931580 |
| D adaptive-budget | case_085 | 2 | 3 | extra_traffic_bytes | 644998 | 525702 |
| D adaptive-budget | case_085 | 2 | 3 | cache_hit_rate | 0.040631493046683585 | 0.021189683088060886 |
| D adaptive-budget | case_085 | 3 | 3 | makespan_cycles | 2809891 | 2931580 |
| D adaptive-budget | case_085 | 3 | 3 | extra_traffic_bytes | 644998 | 525702 |
| D adaptive-budget | case_085 | 3 | 3 | cache_hit_rate | 0.040631493046683585 | 0.021189683088060886 |
| D adaptive-budget | case_085 | 4 | 3 | makespan_cycles | 2597919 | 2931580 |
| D adaptive-budget | case_085 | 4 | 3 | extra_traffic_bytes | 3704630 | 525702 |
| D adaptive-budget | case_085 | 4 | 3 | cache_hit_rate | 0.1948423315445168 | 0.021189683088060886 |
| D adaptive-budget | case_085 | 5 | 3 | makespan_cycles | 2419109 | 2838535 |
| D adaptive-budget | case_085 | 5 | 3 | extra_traffic_bytes | 4913788 | 2067312 |
| D adaptive-budget | case_085 | 5 | 3 | cache_hit_rate | 0.2154055744441487 | 0.12968503909631707 |
| D adaptive-budget | case_086 | 2 | 1 | makespan_cycles | 103812 | 107830 |
| D adaptive-budget | case_086 | 2 | 1 | extra_traffic_bytes | 1015408 | 650966 |
| D adaptive-budget | case_086 | 3 | 1 | makespan_cycles | 87993 | 106882 |
| D adaptive-budget | case_086 | 3 | 1 | extra_traffic_bytes | 2123194 | 1531864 |
| D adaptive-budget | case_086 | 4 | 1 | makespan_cycles | 81415 | 98552 |
| D adaptive-budget | case_086 | 4 | 1 | extra_traffic_bytes | 1429358 | 1307162 |
| D adaptive-budget | case_086 | 5 | 1 | makespan_cycles | 77826 | 92333 |
| D adaptive-budget | case_086 | 5 | 1 | extra_traffic_bytes | 2261130 | 2251506 |
| D adaptive-budget | case_086 | 2 | 2 | makespan_cycles | 96590 | 106341 |
| D adaptive-budget | case_086 | 2 | 2 | extra_traffic_bytes | 395654 | 238022 |
| D adaptive-budget | case_086 | 3 | 2 | makespan_cycles | 76604 | 98345 |
| D adaptive-budget | case_086 | 3 | 2 | extra_traffic_bytes | 960364 | 492524 |
| D adaptive-budget | case_086 | 4 | 2 | makespan_cycles | 72822 | 90881 |
| D adaptive-budget | case_086 | 4 | 2 | extra_traffic_bytes | 1222414 | 577228 |
| D adaptive-budget | case_086 | 5 | 2 | makespan_cycles | 61798 | 76092 |
| D adaptive-budget | case_086 | 5 | 2 | extra_traffic_bytes | 1554582 | 1327634 |
| D adaptive-budget | case_086 | 2 | 3 | makespan_cycles | 96586 | 106337 |
| D adaptive-budget | case_086 | 2 | 3 | extra_traffic_bytes | 395654 | 238022 |
| D adaptive-budget | case_086 | 2 | 3 | cache_hit_rate | 0.10267331583296163 | 0.14430690355929202 |
| D adaptive-budget | case_086 | 3 | 3 | makespan_cycles | 76533 | 98278 |
| D adaptive-budget | case_086 | 3 | 3 | extra_traffic_bytes | 960364 | 492524 |
| D adaptive-budget | case_086 | 3 | 3 | cache_hit_rate | 0.19706390988434197 | 0.23751914099262936 |
| D adaptive-budget | case_086 | 4 | 3 | makespan_cycles | 72606 | 90838 |
| D adaptive-budget | case_086 | 4 | 3 | extra_traffic_bytes | 1222414 | 577228 |
| D adaptive-budget | case_086 | 4 | 3 | cache_hit_rate | 0.2728429621031949 | 0.18614376433601684 |
| D adaptive-budget | case_086 | 5 | 3 | makespan_cycles | 61238 | 75526 |
| D adaptive-budget | case_086 | 5 | 3 | extra_traffic_bytes | 1554582 | 1327634 |
| D adaptive-budget | case_086 | 5 | 3 | cache_hit_rate | 0.33310163564089756 | 0.25998641161596703 |
| D adaptive-budget | case_087 | 2 | 1 | makespan_cycles | 1987442 | 1999975 |
| D adaptive-budget | case_087 | 2 | 1 | extra_traffic_bytes | 10280448 | 10967040 |
| D adaptive-budget | case_087 | 3 | 1 | makespan_cycles | 1341585 | 1380421 |
| D adaptive-budget | case_087 | 3 | 1 | extra_traffic_bytes | 11355990 | 10206720 |
| D adaptive-budget | case_087 | 4 | 1 | makespan_cycles | 1015829 | 1027276 |
| D adaptive-budget | case_087 | 4 | 1 | extra_traffic_bytes | 13042044 | 11864700 |
| D adaptive-budget | case_087 | 5 | 1 | makespan_cycles | 813996 | 824142 |
| D adaptive-budget | case_087 | 5 | 1 | extra_traffic_bytes | 12695196 | 12257084 |
| D adaptive-budget | case_087 | 3 | 2 | makespan_cycles | 1341494 | 1380421 |
| D adaptive-budget | case_087 | 3 | 2 | extra_traffic_bytes | 11130198 | 10206720 |
| D adaptive-budget | case_087 | 4 | 2 | makespan_cycles | 1029155 | 1039974 |
| D adaptive-budget | case_087 | 4 | 2 | extra_traffic_bytes | 12180636 | 12376188 |
| D adaptive-budget | case_087 | 5 | 2 | makespan_cycles | 835840 | 841555 |
| D adaptive-budget | case_087 | 5 | 2 | extra_traffic_bytes | 12524700 | 10229760 |
| D adaptive-budget | case_087 | 3 | 3 | makespan_cycles | 1337295 | 1380212 |
| D adaptive-budget | case_087 | 3 | 3 | extra_traffic_bytes | 11130198 | 10206720 |
| D adaptive-budget | case_087 | 3 | 3 | cache_hit_rate | 0.21294263545401237 | 0.25432665128886073 |
| D adaptive-budget | case_087 | 4 | 3 | makespan_cycles | 1024107 | 1038608 |
| D adaptive-budget | case_087 | 4 | 3 | extra_traffic_bytes | 12180636 | 12376188 |
| D adaptive-budget | case_087 | 4 | 3 | cache_hit_rate | 0.2353258275293235 | 0.21784360588236068 |
| D adaptive-budget | case_087 | 5 | 3 | makespan_cycles | 833277 | 839542 |
| D adaptive-budget | case_087 | 5 | 3 | extra_traffic_bytes | 12524700 | 10229760 |
| D adaptive-budget | case_087 | 5 | 3 | cache_hit_rate | 0.2509730652743471 | 0.22628458816217836 |
| D adaptive-budget | case_088 | 2 | 1 | makespan_cycles | 174550 | 201199 |
| D adaptive-budget | case_088 | 2 | 1 | extra_traffic_bytes | 775380 | 814118 |
| D adaptive-budget | case_088 | 3 | 1 | makespan_cycles | 164501 | 175400 |
| D adaptive-budget | case_088 | 3 | 1 | extra_traffic_bytes | 910698 | 775380 |
| D adaptive-budget | case_088 | 4 | 1 | makespan_cycles | 162659 | 175001 |
| D adaptive-budget | case_088 | 4 | 1 | extra_traffic_bytes | 1019538 | 861370 |
| D adaptive-budget | case_088 | 5 | 1 | makespan_cycles | 146942 | 175756 |
| D adaptive-budget | case_088 | 5 | 1 | extra_traffic_bytes | 1705240 | 1191196 |
| D adaptive-budget | case_088 | 2 | 2 | makespan_cycles | 168949 | 200162 |
| D adaptive-budget | case_088 | 2 | 2 | extra_traffic_bytes | 262826 | 278216 |
| D adaptive-budget | case_088 | 3 | 2 | makespan_cycles | 157121 | 169758 |
| D adaptive-budget | case_088 | 3 | 2 | extra_traffic_bytes | 617102 | 268014 |
| D adaptive-budget | case_088 | 4 | 2 | makespan_cycles | 157730 | 172452 |
| D adaptive-budget | case_088 | 4 | 2 | extra_traffic_bytes | 524076 | 425106 |
| D adaptive-budget | case_088 | 5 | 2 | makespan_cycles | 137092 | 166162 |
| D adaptive-budget | case_088 | 5 | 2 | extra_traffic_bytes | 953074 | 462100 |
| D adaptive-budget | case_088 | 2 | 3 | makespan_cycles | 168941 | 200155 |
| D adaptive-budget | case_088 | 2 | 3 | extra_traffic_bytes | 262826 | 278216 |
| D adaptive-budget | case_088 | 2 | 3 | cache_hit_rate | 0.07618758000990775 | 0.10785444368842093 |
| D adaptive-budget | case_088 | 3 | 3 | makespan_cycles | 156816 | 169746 |
| D adaptive-budget | case_088 | 3 | 3 | extra_traffic_bytes | 617102 | 268014 |
| D adaptive-budget | case_088 | 3 | 3 | cache_hit_rate | 0.17634288690020203 | 0.07627619272476834 |
| D adaptive-budget | case_088 | 4 | 3 | makespan_cycles | 157729 | 172439 |
| D adaptive-budget | case_088 | 4 | 3 | extra_traffic_bytes | 524076 | 425106 |
| D adaptive-budget | case_088 | 4 | 3 | cache_hit_rate | 0.1642237361564833 | 0.13641088352185876 |
| D adaptive-budget | case_088 | 5 | 3 | makespan_cycles | 136993 | 166145 |
| D adaptive-budget | case_088 | 5 | 3 | extra_traffic_bytes | 953074 | 462100 |
| D adaptive-budget | case_088 | 5 | 3 | cache_hit_rate | 0.24030664495809292 | 0.12867471454957222 |
| D adaptive-budget | case_089 | 3 | 1 | makespan_cycles | 240421 | 243614 |
| D adaptive-budget | case_089 | 3 | 1 | extra_traffic_bytes | 2879744 | 477440 |
| D adaptive-budget | case_091 | 2 | 1 | makespan_cycles | 4566464 | 4575472 |
| D adaptive-budget | case_091 | 2 | 1 | extra_traffic_bytes | 62865728 | 62077408 |
| D adaptive-budget | case_091 | 3 | 1 | makespan_cycles | 3061801 | 3062023 |
| D adaptive-budget | case_091 | 3 | 1 | extra_traffic_bytes | 68343456 | 64167904 |
| D adaptive-budget | case_091 | 4 | 1 | makespan_cycles | 2313214 | 2323731 |
| D adaptive-budget | case_091 | 4 | 1 | extra_traffic_bytes | 69584192 | 69276992 |
| D adaptive-budget | case_091 | 5 | 1 | makespan_cycles | 1865363 | 1893654 |
| D adaptive-budget | case_091 | 5 | 1 | extra_traffic_bytes | 70055744 | 67128480 |
| D adaptive-budget | case_091 | 2 | 2 | makespan_cycles | 4598973 | 4600383 |
| D adaptive-budget | case_091 | 2 | 2 | extra_traffic_bytes | 57466336 | 55925376 |
| D adaptive-budget | case_091 | 3 | 2 | makespan_cycles | 3074147 | 3078899 |
| D adaptive-budget | case_091 | 3 | 2 | extra_traffic_bytes | 61059040 | 68493280 |
| D adaptive-budget | case_091 | 4 | 2 | makespan_cycles | 2330786 | 2337346 |
| D adaptive-budget | case_091 | 4 | 2 | extra_traffic_bytes | 62412960 | 62077408 |
| D adaptive-budget | case_091 | 5 | 2 | makespan_cycles | 1881007 | 1893654 |
| D adaptive-budget | case_091 | 5 | 2 | extra_traffic_bytes | 65175872 | 67128480 |
| D adaptive-budget | case_091 | 2 | 3 | makespan_cycles | 4585504 | 4589519 |
| D adaptive-budget | case_091 | 2 | 3 | extra_traffic_bytes | 57466336 | 55925376 |
| D adaptive-budget | case_091 | 2 | 3 | cache_hit_rate | 0.1876090903136551 | 0.11734671921012671 |
| D adaptive-budget | case_091 | 3 | 3 | makespan_cycles | 3060575 | 3071989 |
| D adaptive-budget | case_091 | 3 | 3 | extra_traffic_bytes | 61059040 | 68493280 |
| D adaptive-budget | case_091 | 3 | 3 | cache_hit_rate | 0.15877121763356664 | 0.15928185596601632 |
| D adaptive-budget | case_091 | 4 | 3 | makespan_cycles | 2316579 | 2316270 |
| D adaptive-budget | case_091 | 4 | 3 | extra_traffic_bytes | 62412960 | 62077408 |
| D adaptive-budget | case_091 | 4 | 3 | cache_hit_rate | 0.1699514305140754 | 0.22508265478446327 |
| D adaptive-budget | case_091 | 5 | 3 | makespan_cycles | 1874571 | 1874389 |
| D adaptive-budget | case_091 | 5 | 3 | extra_traffic_bytes | 65175872 | 67128480 |
| D adaptive-budget | case_091 | 5 | 3 | cache_hit_rate | 0.19745995735805577 | 0.17339710382905338 |
| D adaptive-budget | case_092 | 5 | 1 | makespan_cycles | 1603666 | 1707526 |
| D adaptive-budget | case_092 | 5 | 1 | extra_traffic_bytes | 66980256 | 69058400 |
| D adaptive-budget | case_092 | 3 | 2 | makespan_cycles | 2055275 | 2207674 |
| D adaptive-budget | case_092 | 3 | 2 | extra_traffic_bytes | 67654880 | 67219808 |
| D adaptive-budget | case_092 | 4 | 2 | makespan_cycles | 1717010 | 1828855 |
| D adaptive-budget | case_092 | 4 | 2 | extra_traffic_bytes | 68050528 | 68485600 |
| D adaptive-budget | case_092 | 5 | 2 | makespan_cycles | 1565456 | 1638060 |
| D adaptive-budget | case_092 | 5 | 2 | extra_traffic_bytes | 68285472 | 66980256 |
| D adaptive-budget | case_092 | 3 | 3 | makespan_cycles | 1590694 | 1762662 |
| D adaptive-budget | case_092 | 3 | 3 | extra_traffic_bytes | 67654880 | 67219808 |
| D adaptive-budget | case_092 | 3 | 3 | cache_hit_rate | 0.776551379861252 | 0.6720609721792323 |
| D adaptive-budget | case_092 | 4 | 3 | makespan_cycles | 1332755 | 1331093 |
| D adaptive-budget | case_092 | 4 | 3 | extra_traffic_bytes | 68050528 | 68485600 |
| D adaptive-budget | case_092 | 4 | 3 | cache_hit_rate | 0.7005400955689493 | 0.7428272284179785 |
| D adaptive-budget | case_092 | 5 | 3 | makespan_cycles | 1124798 | 1351088 |
| D adaptive-budget | case_092 | 5 | 3 | extra_traffic_bytes | 68285472 | 66980256 |
| D adaptive-budget | case_092 | 5 | 3 | cache_hit_rate | 0.7237180967512493 | 0.5806584784442503 |
| D adaptive-budget | case_097 | 2 | 1 | makespan_cycles | 5250292 | 5318103 |
| D adaptive-budget | case_097 | 2 | 1 | extra_traffic_bytes | 17076224 | 15982592 |
| D adaptive-budget | case_097 | 3 | 1 | makespan_cycles | 3561251 | 3572277 |
| D adaptive-budget | case_097 | 3 | 1 | extra_traffic_bytes | 19681280 | 17076224 |
| D adaptive-budget | case_097 | 4 | 1 | makespan_cycles | 2588186 | 2636907 |
| D adaptive-budget | case_097 | 4 | 1 | extra_traffic_bytes | 23957504 | 19877888 |
| D adaptive-budget | case_097 | 5 | 1 | makespan_cycles | 2104977 | 2150749 |
| D adaptive-budget | case_097 | 5 | 1 | extra_traffic_bytes | 26214400 | 21463040 |
| D adaptive-budget | case_097 | 2 | 2 | makespan_cycles | 5303063 | 5369057 |
| D adaptive-budget | case_097 | 2 | 2 | extra_traffic_bytes | 17854464 | 18100224 |
| D adaptive-budget | case_097 | 5 | 2 | makespan_cycles | 2129252 | 2167066 |
| D adaptive-budget | case_097 | 5 | 2 | extra_traffic_bytes | 17321984 | 17305600 |
| D adaptive-budget | case_097 | 2 | 3 | makespan_cycles | 5301638 | 5368306 |
| D adaptive-budget | case_097 | 2 | 3 | extra_traffic_bytes | 17854464 | 18100224 |
| D adaptive-budget | case_097 | 2 | 3 | cache_hit_rate | 0.18540470457492128 | 0.19976186114673017 |
| D adaptive-budget | case_097 | 5 | 3 | makespan_cycles | 2127656 | 2166367 |
| D adaptive-budget | case_097 | 5 | 3 | extra_traffic_bytes | 17321984 | 17305600 |
| D adaptive-budget | case_097 | 5 | 3 | cache_hit_rate | 0.25403302334408806 | 0.21756885090218422 |
| D adaptive-budget | case_099 | 2 | 1 | makespan_cycles | 805057 | 806295 |
| D adaptive-budget | case_099 | 2 | 1 | extra_traffic_bytes | 8024064 | 6750208 |
| D adaptive-budget | case_099 | 3 | 1 | makespan_cycles | 539349 | 542684 |
| D adaptive-budget | case_099 | 3 | 1 | extra_traffic_bytes | 7512064 | 9605120 |
| D adaptive-budget | case_099 | 4 | 1 | makespan_cycles | 405089 | 406827 |
| D adaptive-budget | case_099 | 4 | 1 | extra_traffic_bytes | 8024064 | 10227712 |
| D adaptive-budget | case_099 | 5 | 1 | makespan_cycles | 337262 | 341164 |
| D adaptive-budget | case_099 | 5 | 1 | extra_traffic_bytes | 8511488 | 10670080 |
| D adaptive-budget | case_099 | 3 | 2 | makespan_cycles | 539349 | 544296 |
| D adaptive-budget | case_099 | 3 | 2 | extra_traffic_bytes | 7512064 | 7876608 |
| D adaptive-budget | case_099 | 4 | 2 | makespan_cycles | 405089 | 410742 |
| D adaptive-budget | case_099 | 4 | 2 | extra_traffic_bytes | 8024064 | 8425472 |
| D adaptive-budget | case_099 | 5 | 2 | makespan_cycles | 337262 | 345317 |
| D adaptive-budget | case_099 | 5 | 2 | extra_traffic_bytes | 8511488 | 9277440 |
| D adaptive-budget | case_099 | 3 | 3 | makespan_cycles | 538740 | 543219 |
| D adaptive-budget | case_099 | 3 | 3 | extra_traffic_bytes | 7512064 | 7876608 |
| D adaptive-budget | case_099 | 3 | 3 | cache_hit_rate | 0.41956117326265896 | 0.4595598180253289 |
| D adaptive-budget | case_099 | 4 | 3 | makespan_cycles | 403762 | 407249 |
| D adaptive-budget | case_099 | 4 | 3 | extra_traffic_bytes | 8024064 | 8425472 |
| D adaptive-budget | case_099 | 4 | 3 | cache_hit_rate | 0.4519774011299435 | 0.4556051297624331 |
| D adaptive-budget | case_099 | 5 | 3 | makespan_cycles | 327286 | 330538 |
| D adaptive-budget | case_099 | 5 | 3 | extra_traffic_bytes | 8511488 | 9277440 |
| D adaptive-budget | case_099 | 5 | 3 | cache_hit_rate | 0.47690346505968245 | 0.481349025727724 |
| C CABP++ search | case_002 | 2 | 3 | makespan_cycles | 132232 | 135208 |
| C CABP++ search | case_002 | 3 | 3 | makespan_cycles | 88883 | 89531 |
| C CABP++ search | case_002 | 4 | 3 | makespan_cycles | 67188 | 68058 |
| C CABP++ search | case_002 | 4 | 2 | makespan_cycles | 67188 | 68058 |
| C CABP++ search | case_002 | 3 | 2 | makespan_cycles | 88883 | 89531 |
| C CABP++ search | case_002 | 4 | 1 | makespan_cycles | 68661 | 69244 |
| C CABP++ search | case_002 | 5 | 3 | makespan_cycles | 54429 | 54431 |
| C CABP++ search | case_002 | 3 | 1 | makespan_cycles | 90135 | 90632 |
| C CABP++ search | case_002 | 2 | 2 | makespan_cycles | 132232 | 135208 |
| C CABP++ search | case_002 | 2 | 1 | makespan_cycles | 134046 | 136095 |
| C CABP++ search | case_002 | 5 | 2 | makespan_cycles | 54429 | 54431 |
| C CABP++ search | case_002 | 5 | 1 | makespan_cycles | 56304 | 56501 |
| C CABP++ search | case_005 | 1 | 2 | makespan_cycles | 95618 | 90499 |
| C CABP++ search | case_005 | 1 | 3 | makespan_cycles | 95618 | 90499 |
| C CABP++ search | case_005 | 2 | 1 | makespan_cycles | 81892 | 84130 |
| C CABP++ search | case_005 | 2 | 2 | makespan_cycles | 74702 | 76697 |
| C CABP++ search | case_005 | 2 | 3 | makespan_cycles | 74698 | 76693 |
| C CABP++ search | case_005 | 3 | 1 | makespan_cycles | 74538 | 80132 |
| C CABP++ search | case_005 | 3 | 2 | makespan_cycles | 68494 | 72383 |
| C CABP++ search | case_005 | 3 | 3 | makespan_cycles | 68459 | 72380 |
| C CABP++ search | case_005 | 4 | 2 | makespan_cycles | 58074 | 57562 |
| C CABP++ search | case_005 | 4 | 1 | makespan_cycles | 68665 | 73511 |
| C CABP++ search | case_005 | 4 | 3 | makespan_cycles | 57364 | 57129 |
| C CABP++ search | case_003 | 4 | 1 | makespan_cycles | 443418 | 469261 |
| C CABP++ search | case_006 | 1 | 1 | makespan_cycles | 82837 | 82602 |
| C CABP++ search | case_006 | 1 | 2 | makespan_cycles | 82837 | 77846 |
| C CABP++ search | case_006 | 1 | 3 | makespan_cycles | 82837 | 77846 |
| C CABP++ search | case_006 | 2 | 1 | makespan_cycles | 40313 | 41677 |
| C CABP++ search | case_006 | 2 | 2 | makespan_cycles | 41108 | 41677 |
| C CABP++ search | case_005 | 5 | 1 | makespan_cycles | 68804 | 71409 |
| C CABP++ search | case_006 | 2 | 3 | makespan_cycles | 41108 | 41677 |
| C CABP++ search | case_006 | 3 | 1 | makespan_cycles | 30402 | 31152 |
| C CABP++ search | case_006 | 3 | 2 | makespan_cycles | 29276 | 31152 |
| C CABP++ search | case_003 | 4 | 2 | makespan_cycles | 415422 | 454970 |
| C CABP++ search | case_006 | 3 | 3 | makespan_cycles | 29276 | 31152 |
| C CABP++ search | case_006 | 4 | 1 | makespan_cycles | 26504 | 31428 |
| C CABP++ search | case_006 | 4 | 2 | makespan_cycles | 23694 | 27220 |
| C CABP++ search | case_006 | 4 | 3 | makespan_cycles | 23694 | 27220 |
| C CABP++ search | case_006 | 5 | 1 | makespan_cycles | 22041 | 26277 |
| C CABP++ search | case_006 | 5 | 2 | makespan_cycles | 20598 | 24804 |
| C CABP++ search | case_006 | 5 | 3 | makespan_cycles | 20676 | 24804 |
| C CABP++ search | case_005 | 5 | 2 | makespan_cycles | 54151 | 57734 |
| C CABP++ search | case_003 | 4 | 3 | makespan_cycles | 415413 | 454967 |
| C CABP++ search | case_005 | 5 | 3 | makespan_cycles | 53679 | 56982 |
| C CABP++ search | case_003 | 2 | 2 | makespan_cycles | 523841 | 528659 |
| C CABP++ search | case_003 | 2 | 3 | makespan_cycles | 523841 | 528659 |
| C CABP++ search | case_003 | 3 | 2 | makespan_cycles | 447125 | 497002 |
| C CABP++ search | case_003 | 3 | 3 | makespan_cycles | 447118 | 496839 |
| C CABP++ search | case_003 | 1 | 3 | makespan_cycles | 602212 | 572152 |
| C CABP++ search | case_003 | 5 | 3 | makespan_cycles | 410824 | 417144 |
| C CABP++ search | case_003 | 5 | 2 | makespan_cycles | 410992 | 418120 |
| C CABP++ search | case_003 | 1 | 2 | makespan_cycles | 602212 | 572152 |
| C CABP++ search | case_003 | 5 | 1 | makespan_cycles | 429272 | 438113 |
| C CABP++ search | case_009 | 1 | 3 | makespan_cycles | 153261 | 149461 |
| C CABP++ search | case_009 | 1 | 2 | makespan_cycles | 153261 | 149461 |
| C CABP++ search | case_010 | 3 | 2 | makespan_cycles | 32060 | 32982 |
| C CABP++ search | case_010 | 3 | 3 | makespan_cycles | 32060 | 32982 |
| C CABP++ search | case_010 | 4 | 2 | makespan_cycles | 24235 | 33767 |
| C CABP++ search | case_010 | 3 | 1 | makespan_cycles | 32060 | 32982 |
| C CABP++ search | case_010 | 4 | 1 | makespan_cycles | 25036 | 33372 |
| C CABP++ search | case_010 | 4 | 3 | makespan_cycles | 24235 | 33730 |
| C CABP++ search | case_009 | 2 | 3 | makespan_cycles | 93902 | 93916 |
| C CABP++ search | case_010 | 5 | 2 | makespan_cycles | 26149 | 23794 |
| C CABP++ search | case_010 | 5 | 1 | makespan_cycles | 26238 | 24345 |
| C CABP++ search | case_010 | 5 | 3 | makespan_cycles | 25771 | 23640 |
| C CABP++ search | case_009 | 2 | 2 | makespan_cycles | 93902 | 93916 |
| C CABP++ search | case_009 | 4 | 3 | makespan_cycles | 91701 | 93934 |
| C CABP++ search | case_011 | 5 | 1 | makespan_cycles | 49589 | 75907 |
| C CABP++ search | case_011 | 5 | 2 | makespan_cycles | 49447 | 76929 |
| C CABP++ search | case_011 | 5 | 3 | makespan_cycles | 42733 | 76793 |
| C CABP++ search | case_009 | 4 | 1 | makespan_cycles | 92742 | 94615 |
| C CABP++ search | case_012 | 2 | 2 | makespan_cycles | 29958 | 30284 |
| C CABP++ search | case_009 | 4 | 2 | makespan_cycles | 91701 | 93934 |
| C CABP++ search | case_012 | 2 | 3 | makespan_cycles | 29958 | 30284 |
| C CABP++ search | case_012 | 2 | 1 | makespan_cycles | 29958 | 30600 |
| C CABP++ search | case_012 | 3 | 3 | makespan_cycles | 19844 | 20901 |
| C CABP++ search | case_012 | 3 | 2 | makespan_cycles | 19844 | 20901 |
| C CABP++ search | case_012 | 3 | 1 | makespan_cycles | 20295 | 21150 |
| C CABP++ search | case_012 | 4 | 2 | makespan_cycles | 15881 | 16048 |
| C CABP++ search | case_012 | 4 | 3 | makespan_cycles | 15881 | 16040 |
| C CABP++ search | case_012 | 4 | 1 | makespan_cycles | 15881 | 16176 |
| C CABP++ search | case_012 | 5 | 3 | makespan_cycles | 13512 | 13596 |
| C CABP++ search | case_012 | 5 | 2 | makespan_cycles | 13512 | 13696 |
| C CABP++ search | case_009 | 5 | 1 | makespan_cycles | 91899 | 91826 |
| C CABP++ search | case_012 | 5 | 1 | makespan_cycles | 13672 | 13600 |
| C CABP++ search | case_009 | 2 | 1 | makespan_cycles | 96996 | 94597 |
| C CABP++ search | case_003 | 2 | 1 | makespan_cycles | 524516 | 528811 |
| C CABP++ search | case_003 | 3 | 1 | makespan_cycles | 454424 | 502339 |
| C CABP++ search | case_015 | 1 | 2 | makespan_cycles | 177362 | 177170 |
| C CABP++ search | case_015 | 1 | 3 | makespan_cycles | 177362 | 177170 |
| C CABP++ search | case_015 | 3 | 1 | makespan_cycles | 58916 | 59447 |
| C CABP++ search | case_015 | 3 | 2 | makespan_cycles | 58152 | 61975 |
| C CABP++ search | case_015 | 3 | 3 | makespan_cycles | 58152 | 61975 |
| C CABP++ search | case_015 | 4 | 1 | makespan_cycles | 49548 | 48027 |
| C CABP++ search | case_015 | 4 | 2 | makespan_cycles | 47283 | 45896 |
| C CABP++ search | case_015 | 5 | 1 | makespan_cycles | 43392 | 43764 |
| C CABP++ search | case_015 | 4 | 3 | makespan_cycles | 47239 | 45766 |
| C CABP++ search | case_015 | 5 | 2 | makespan_cycles | 41221 | 43764 |
| C CABP++ search | case_015 | 5 | 3 | makespan_cycles | 40894 | 43700 |
| C CABP++ search | case_014 | 3 | 2 | makespan_cycles | 5980121 | 5981774 |
| C CABP++ search | case_014 | 3 | 3 | makespan_cycles | 5962635 | 5947146 |
| C CABP++ search | case_014 | 4 | 3 | makespan_cycles | 4540973 | 4515853 |
| C CABP++ search | case_014 | 4 | 2 | makespan_cycles | 4558538 | 4560193 |
| C CABP++ search | case_014 | 1 | 2 | makespan_cycles | 17698626 | 17579452 |
| C CABP++ search | case_014 | 1 | 3 | makespan_cycles | 17689602 | 17578716 |
| C CABP++ search | case_017 | 1 | 1 | makespan_cycles | 162810 | 162608 |
| C CABP++ search | case_017 | 1 | 3 | makespan_cycles | 162810 | 151200 |
| C CABP++ search | case_017 | 1 | 2 | makespan_cycles | 162810 | 151200 |
| C CABP++ search | case_017 | 3 | 2 | makespan_cycles | 53607 | 54164 |
| C CABP++ search | case_017 | 3 | 1 | makespan_cycles | 53931 | 54569 |
| C CABP++ search | case_017 | 3 | 3 | makespan_cycles | 53607 | 53748 |
| C CABP++ search | case_018 | 1 | 1 | makespan_cycles | 1004367 | 1000948 |
| C CABP++ search | case_018 | 2 | 1 | makespan_cycles | 501011 | 501629 |
| C CABP++ search | case_018 | 3 | 2 | makespan_cycles | 335064 | 340246 |
| C CABP++ search | case_018 | 3 | 3 | makespan_cycles | 333713 | 336050 |
| C CABP++ search | case_016 | 5 | 1 | makespan_cycles | 7718071 | 7718084 |
| C CABP++ search | case_018 | 4 | 3 | makespan_cycles | 251447 | 252432 |
| C CABP++ search | case_019 | 1 | 1 | makespan_cycles | 81144 | 79802 |
| C CABP++ search | case_019 | 1 | 2 | makespan_cycles | 81144 | 78602 |
| C CABP++ search | case_019 | 1 | 3 | makespan_cycles | 81144 | 78602 |
| C CABP++ search | case_019 | 2 | 1 | makespan_cycles | 40352 | 40666 |
| C CABP++ search | case_019 | 2 | 2 | makespan_cycles | 40191 | 40533 |
| C CABP++ search | case_018 | 4 | 2 | makespan_cycles | 254139 | 254573 |
| C CABP++ search | case_019 | 3 | 1 | makespan_cycles | 27231 | 28102 |
| C CABP++ search | case_019 | 3 | 2 | makespan_cycles | 27151 | 27705 |
| C CABP++ search | case_019 | 2 | 3 | makespan_cycles | 40191 | 40533 |
| C CABP++ search | case_019 | 3 | 3 | makespan_cycles | 27151 | 27705 |
| C CABP++ search | case_019 | 4 | 2 | makespan_cycles | 20970 | 28991 |
| C CABP++ search | case_019 | 4 | 1 | makespan_cycles | 21674 | 28948 |
| C CABP++ search | case_019 | 4 | 3 | makespan_cycles | 20970 | 28991 |
| C CABP++ search | case_018 | 4 | 1 | makespan_cycles | 252000 | 252288 |
| C CABP++ search | case_020 | 4 | 3 | makespan_cycles | 133635 | 133642 |
| C CABP++ search | case_020 | 4 | 2 | makespan_cycles | 133635 | 133642 |
| C CABP++ search | case_020 | 5 | 3 | makespan_cycles | 107104 | 107166 |
| C CABP++ search | case_020 | 5 | 2 | makespan_cycles | 107104 | 107166 |
| C CABP++ search | case_021 | 1 | 3 | makespan_cycles | 6558837 | 6276637 |
| C CABP++ search | case_020 | 5 | 1 | makespan_cycles | 107104 | 107166 |
| C CABP++ search | case_020 | 4 | 1 | makespan_cycles | 133635 | 133649 |
| C CABP++ search | case_021 | 1 | 2 | makespan_cycles | 6567937 | 6276741 |
| C CABP++ search | case_021 | 1 | 1 | makespan_cycles | 6567937 | 6305159 |
| C CABP++ search | case_021 | 3 | 2 | makespan_cycles | 2117524 | 2123191 |
| C CABP++ search | case_021 | 3 | 3 | makespan_cycles | 2117177 | 2121474 |
| C CABP++ search | case_021 | 4 | 2 | makespan_cycles | 1570045 | 1570119 |
| C CABP++ search | case_022 | 1 | 2 | makespan_cycles | 56780 | 56509 |
| C CABP++ search | case_022 | 1 | 3 | makespan_cycles | 56780 | 56509 |
| C CABP++ search | case_022 | 2 | 2 | makespan_cycles | 28261 | 28347 |
| C CABP++ search | case_022 | 2 | 3 | makespan_cycles | 28261 | 28347 |
| C CABP++ search | case_021 | 4 | 3 | makespan_cycles | 1569812 | 1569557 |
| C CABP++ search | case_022 | 3 | 2 | makespan_cycles | 18951 | 19065 |
| C CABP++ search | case_022 | 2 | 1 | makespan_cycles | 28399 | 28494 |
| C CABP++ search | case_022 | 3 | 3 | makespan_cycles | 18951 | 19065 |
| C CABP++ search | case_022 | 3 | 1 | makespan_cycles | 19087 | 19202 |
| C CABP++ search | case_022 | 4 | 1 | makespan_cycles | 14335 | 14707 |
| C CABP++ search | case_022 | 4 | 3 | makespan_cycles | 14335 | 14535 |
| C CABP++ search | case_022 | 4 | 2 | makespan_cycles | 14335 | 14535 |
| C CABP++ search | case_022 | 5 | 2 | makespan_cycles | 11635 | 12044 |
| C CABP++ search | case_022 | 5 | 1 | makespan_cycles | 11927 | 12044 |
| C CABP++ search | case_023 | 1 | 2 | makespan_cycles | 122614 | 116738 |
| C CABP++ search | case_021 | 2 | 1 | makespan_cycles | 3119000 | 3129745 |
| C CABP++ search | case_021 | 3 | 1 | makespan_cycles | 2098853 | 2104694 |
| C CABP++ search | case_023 | 1 | 1 | makespan_cycles | 122614 | 120503 |
| C CABP++ search | case_022 | 5 | 3 | makespan_cycles | 11635 | 12044 |
| C CABP++ search | case_023 | 1 | 3 | makespan_cycles | 122614 | 116738 |
| C CABP++ search | case_023 | 2 | 1 | makespan_cycles | 60200 | 60422 |
| C CABP++ search | case_023 | 2 | 3 | makespan_cycles | 60050 | 60212 |
| C CABP++ search | case_023 | 2 | 2 | makespan_cycles | 60050 | 60212 |
| C CABP++ search | case_023 | 5 | 2 | makespan_cycles | 24970 | 25566 |
| C CABP++ search | case_023 | 5 | 3 | makespan_cycles | 24970 | 25566 |
| C CABP++ search | case_023 | 5 | 1 | makespan_cycles | 24970 | 26512 |
| C CABP++ search | case_021 | 5 | 1 | makespan_cycles | 1243902 | 1246496 |
| C CABP++ search | case_024 | 4 | 1 | makespan_cycles | 2557904 | 2556630 |
| C CABP++ search | case_024 | 5 | 1 | makespan_cycles | 2557917 | 2558541 |
| C CABP++ search | case_026 | 1 | 1 | makespan_cycles | 99203 | 97769 |
| C CABP++ search | case_026 | 1 | 2 | makespan_cycles | 99203 | 97245 |
| C CABP++ search | case_026 | 1 | 3 | makespan_cycles | 99203 | 97245 |
| C CABP++ search | case_026 | 2 | 1 | makespan_cycles | 48519 | 49256 |
| C CABP++ search | case_026 | 2 | 2 | makespan_cycles | 47643 | 49256 |
| C CABP++ search | case_026 | 2 | 3 | makespan_cycles | 47643 | 49256 |
| C CABP++ search | case_026 | 3 | 2 | makespan_cycles | 38433 | 41510 |
| C CABP++ search | case_026 | 3 | 1 | makespan_cycles | 40086 | 41510 |
| C CABP++ search | case_026 | 4 | 1 | makespan_cycles | 41065 | 48357 |
| C CABP++ search | case_026 | 3 | 3 | makespan_cycles | 38433 | 41510 |
| C CABP++ search | case_026 | 4 | 2 | makespan_cycles | 39668 | 47925 |
| C CABP++ search | case_026 | 4 | 3 | makespan_cycles | 39668 | 47925 |
| C CABP++ search | case_026 | 5 | 1 | makespan_cycles | 42687 | 43987 |
| C CABP++ search | case_026 | 5 | 2 | makespan_cycles | 41702 | 42466 |
| C CABP++ search | case_026 | 5 | 3 | makespan_cycles | 41648 | 42354 |
| C CABP++ search | case_027 | 1 | 3 | makespan_cycles | 2359515 | 2280361 |
| C CABP++ search | case_027 | 1 | 2 | makespan_cycles | 2363952 | 2280517 |
| C CABP++ search | case_027 | 1 | 1 | makespan_cycles | 2363952 | 2241845 |
| C CABP++ search | case_027 | 2 | 2 | makespan_cycles | 1122899 | 1124837 |
| C CABP++ search | case_027 | 3 | 3 | makespan_cycles | 765118 | 855664 |
| C CABP++ search | case_027 | 2 | 3 | makespan_cycles | 1122778 | 1124638 |
| C CABP++ search | case_027 | 3 | 2 | makespan_cycles | 765445 | 857941 |
| C CABP++ search | case_027 | 3 | 1 | makespan_cycles | 755227 | 857941 |
| C CABP++ search | case_027 | 5 | 2 | makespan_cycles | 494011 | 472065 |
| C CABP++ search | case_027 | 5 | 1 | makespan_cycles | 472886 | 490889 |
| C CABP++ search | case_027 | 5 | 3 | makespan_cycles | 492257 | 472065 |
| C CABP++ search | case_029 | 2 | 2 | makespan_cycles | 19216 | 19077 |
| C CABP++ search | case_029 | 2 | 3 | makespan_cycles | 19216 | 19077 |
| C CABP++ search | case_029 | 4 | 1 | makespan_cycles | 11337 | 11511 |
| C CABP++ search | case_029 | 4 | 2 | makespan_cycles | 10322 | 10438 |
| C CABP++ search | case_029 | 4 | 3 | makespan_cycles | 10322 | 10227 |
| C CABP++ search | case_029 | 5 | 1 | makespan_cycles | 10561 | 11167 |
| C CABP++ search | case_029 | 5 | 2 | makespan_cycles | 8887 | 11056 |
| C CABP++ search | case_029 | 5 | 3 | makespan_cycles | 8887 | 9623 |
| C CABP++ search | case_028 | 5 | 3 | makespan_cycles | 10124775 | 10152223 |
| C CABP++ search | case_028 | 5 | 2 | makespan_cycles | 10667109 | 10681994 |
| C CABP++ search | case_030 | 1 | 2 | makespan_cycles | 2808034 | 2800743 |
| C CABP++ search | case_030 | 1 | 3 | makespan_cycles | 2807891 | 2800223 |
| C CABP++ search | case_030 | 3 | 2 | makespan_cycles | 931754 | 933762 |
| C CABP++ search | case_030 | 3 | 3 | makespan_cycles | 931427 | 933439 |
| C CABP++ search | case_030 | 4 | 2 | makespan_cycles | 699433 | 700713 |
| C CABP++ search | case_030 | 1 | 1 | makespan_cycles | 2808034 | 2793887 |
| C CABP++ search | case_030 | 4 | 3 | makespan_cycles | 699230 | 700294 |
| C CABP++ search | case_030 | 5 | 2 | makespan_cycles | 559349 | 560647 |
| C CABP++ search | case_030 | 5 | 3 | makespan_cycles | 559065 | 560286 |
| C CABP++ search | case_031 | 1 | 2 | makespan_cycles | 1414369 | 1410296 |
| C CABP++ search | case_031 | 1 | 3 | makespan_cycles | 1414159 | 1409945 |
| C CABP++ search | case_031 | 1 | 1 | makespan_cycles | 1414369 | 1410021 |
| C CABP++ search | case_031 | 2 | 2 | makespan_cycles | 704028 | 714931 |
| C CABP++ search | case_031 | 2 | 3 | makespan_cycles | 703252 | 713874 |
| C CABP++ search | case_031 | 2 | 1 | makespan_cycles | 703386 | 709228 |
| C CABP++ search | case_031 | 4 | 2 | makespan_cycles | 353891 | 362688 |
| C CABP++ search | case_032 | 1 | 1 | makespan_cycles | 41443 | 36698 |
| C CABP++ search | case_032 | 1 | 2 | makespan_cycles | 41443 | 34681 |
| C CABP++ search | case_032 | 1 | 3 | makespan_cycles | 41443 | 34681 |
| C CABP++ search | case_032 | 2 | 2 | makespan_cycles | 19998 | 20613 |
| C CABP++ search | case_031 | 4 | 3 | makespan_cycles | 353142 | 362398 |
| C CABP++ search | case_032 | 2 | 1 | makespan_cycles | 19231 | 20821 |
| C CABP++ search | case_032 | 2 | 3 | makespan_cycles | 19998 | 20613 |
| C CABP++ search | case_032 | 3 | 1 | makespan_cycles | 13616 | 13188 |
| C CABP++ search | case_032 | 3 | 2 | makespan_cycles | 13480 | 12975 |
| C CABP++ search | case_032 | 3 | 3 | makespan_cycles | 13480 | 12975 |
| C CABP++ search | case_032 | 4 | 2 | makespan_cycles | 10658 | 11043 |
| C CABP++ search | case_032 | 4 | 1 | makespan_cycles | 10959 | 11043 |
| C CABP++ search | case_031 | 4 | 1 | makespan_cycles | 353203 | 355706 |
| C CABP++ search | case_032 | 4 | 3 | makespan_cycles | 10649 | 11043 |
| C CABP++ search | case_032 | 5 | 2 | makespan_cycles | 10182 | 10495 |
| C CABP++ search | case_032 | 5 | 3 | makespan_cycles | 10182 | 10478 |
| C CABP++ search | case_032 | 5 | 1 | makespan_cycles | 10451 | 10495 |
| C CABP++ search | case_033 | 1 | 2 | makespan_cycles | 1774196 | 1772852 |
| C CABP++ search | case_033 | 1 | 3 | makespan_cycles | 1774080 | 1772504 |
| C CABP++ search | case_033 | 2 | 2 | makespan_cycles | 883867 | 885097 |
| C CABP++ search | case_033 | 2 | 3 | makespan_cycles | 883661 | 883092 |
| C CABP++ search | case_033 | 3 | 2 | makespan_cycles | 589067 | 589153 |
| C CABP++ search | case_033 | 3 | 3 | makespan_cycles | 588583 | 589065 |
| C CABP++ search | case_033 | 1 | 1 | makespan_cycles | 1774196 | 1762024 |
| C CABP++ search | case_033 | 4 | 2 | makespan_cycles | 442923 | 451059 |
| C CABP++ search | case_033 | 4 | 3 | makespan_cycles | 442968 | 450966 |
| C CABP++ search | case_030 | 5 | 1 | makespan_cycles | 559146 | 560388 |
| C CABP++ search | case_034 | 1 | 2 | makespan_cycles | 842996 | 839563 |
| C CABP++ search | case_034 | 1 | 3 | makespan_cycles | 842733 | 839266 |
| C CABP++ search | case_033 | 4 | 1 | makespan_cycles | 441747 | 442110 |
| C CABP++ search | case_033 | 5 | 1 | makespan_cycles | 352398 | 354575 |
| C CABP++ search | case_034 | 1 | 1 | makespan_cycles | 842996 | 832876 |
| C CABP++ search | case_034 | 3 | 2 | makespan_cycles | 275050 | 277540 |
| C CABP++ search | case_034 | 3 | 3 | makespan_cycles | 275019 | 277540 |
| C CABP++ search | case_034 | 3 | 1 | makespan_cycles | 272162 | 276427 |
| C CABP++ search | case_035 | 2 | 3 | makespan_cycles | 100470 | 99978 |
| C CABP++ search | case_035 | 2 | 2 | makespan_cycles | 100470 | 99978 |
| C CABP++ search | case_035 | 2 | 1 | makespan_cycles | 100605 | 99960 |
| C CABP++ search | case_035 | 3 | 2 | makespan_cycles | 93264 | 95108 |
| C CABP++ search | case_035 | 3 | 3 | makespan_cycles | 93264 | 95108 |
| C CABP++ search | case_034 | 5 | 1 | makespan_cycles | 168250 | 169895 |
| C CABP++ search | case_035 | 3 | 1 | makespan_cycles | 97060 | 96168 |
| C CABP++ search | case_035 | 4 | 2 | makespan_cycles | 95132 | 100337 |
| C CABP++ search | case_035 | 4 | 1 | makespan_cycles | 96115 | 100639 |
| C CABP++ search | case_035 | 4 | 3 | makespan_cycles | 95132 | 100337 |
| C CABP++ search | case_035 | 5 | 1 | makespan_cycles | 92193 | 96789 |
| C CABP++ search | case_035 | 5 | 3 | makespan_cycles | 87801 | 93063 |
| C CABP++ search | case_035 | 5 | 2 | makespan_cycles | 87801 | 93063 |
| C CABP++ search | case_037 | 5 | 1 | makespan_cycles | 43013 | 43328 |
| C CABP++ search | case_037 | 5 | 2 | makespan_cycles | 43013 | 43328 |
| C CABP++ search | case_028 | 3 | 1 | makespan_cycles | 15035856 | 15132314 |
| C CABP++ search | case_038 | 1 | 2 | makespan_cycles | 1364555 | 1359784 |
| C CABP++ search | case_038 | 1 | 3 | makespan_cycles | 1363312 | 1359706 |
| C CABP++ search | case_038 | 3 | 3 | makespan_cycles | 451490 | 453001 |
| C CABP++ search | case_038 | 3 | 2 | makespan_cycles | 451582 | 455230 |
| C CABP++ search | case_038 | 4 | 2 | makespan_cycles | 340412 | 341063 |
| C CABP++ search | case_038 | 4 | 3 | makespan_cycles | 339777 | 340182 |
| C CABP++ search | case_038 | 5 | 3 | makespan_cycles | 271624 | 274545 |
| C CABP++ search | case_038 | 5 | 2 | makespan_cycles | 277065 | 277088 |
| C CABP++ search | case_039 | 1 | 2 | makespan_cycles | 1435262 | 1392098 |
| C CABP++ search | case_039 | 1 | 3 | makespan_cycles | 1435262 | 1392098 |
| C CABP++ search | case_038 | 1 | 1 | makespan_cycles | 1364555 | 1351516 |
| C CABP++ search | case_038 | 2 | 1 | makespan_cycles | 676042 | 676192 |
| C CABP++ search | case_038 | 4 | 1 | makespan_cycles | 337421 | 338543 |
| C CABP++ search | case_039 | 3 | 2 | makespan_cycles | 485729 | 488730 |
| C CABP++ search | case_039 | 1 | 1 | makespan_cycles | 1435262 | 1399117 |
| C CABP++ search | case_039 | 3 | 3 | makespan_cycles | 484128 | 486159 |
| C CABP++ search | case_038 | 5 | 1 | makespan_cycles | 277065 | 277088 |
| C CABP++ search | case_040 | 2 | 2 | makespan_cycles | 132130 | 137518 |
| C CABP++ search | case_039 | 5 | 3 | makespan_cycles | 315184 | 314221 |
| C CABP++ search | case_040 | 2 | 3 | makespan_cycles | 132130 | 137492 |
| C CABP++ search | case_040 | 3 | 2 | makespan_cycles | 105912 | 116679 |
| C CABP++ search | case_040 | 2 | 1 | makespan_cycles | 135082 | 137518 |
| C CABP++ search | case_040 | 4 | 2 | makespan_cycles | 94030 | 103533 |
| C CABP++ search | case_040 | 3 | 3 | makespan_cycles | 105912 | 116679 |
| C CABP++ search | case_040 | 3 | 1 | makespan_cycles | 107139 | 116660 |
| C CABP++ search | case_040 | 4 | 3 | makespan_cycles | 94021 | 103523 |
| C CABP++ search | case_040 | 5 | 2 | makespan_cycles | 103195 | 105901 |
| C CABP++ search | case_040 | 4 | 1 | makespan_cycles | 99382 | 107864 |
| C CABP++ search | case_040 | 5 | 3 | makespan_cycles | 103186 | 105892 |
| C CABP++ search | case_040 | 5 | 1 | makespan_cycles | 105356 | 107242 |
| C CABP++ search | case_041 | 2 | 2 | makespan_cycles | 2985027 | 2995740 |
| C CABP++ search | case_041 | 3 | 2 | makespan_cycles | 1989201 | 1993930 |
| C CABP++ search | case_041 | 3 | 3 | makespan_cycles | 1987041 | 1992542 |
| C CABP++ search | case_041 | 1 | 2 | makespan_cycles | 6003957 | 5977245 |
| C CABP++ search | case_041 | 2 | 3 | makespan_cycles | 2980350 | 2991531 |
| C CABP++ search | case_041 | 1 | 3 | makespan_cycles | 6001575 | 5977101 |
| C CABP++ search | case_041 | 4 | 2 | makespan_cycles | 1496190 | 1499081 |
| C CABP++ search | case_041 | 4 | 3 | makespan_cycles | 1493262 | 1493518 |
| C CABP++ search | case_042 | 1 | 1 | makespan_cycles | 1686740 | 1668755 |
| C CABP++ search | case_042 | 1 | 2 | makespan_cycles | 1686740 | 1683075 |
| C CABP++ search | case_042 | 2 | 2 | makespan_cycles | 841646 | 847193 |
| C CABP++ search | case_042 | 3 | 2 | makespan_cycles | 561887 | 568113 |
| C CABP++ search | case_042 | 2 | 3 | makespan_cycles | 839810 | 843261 |
| C CABP++ search | case_042 | 3 | 3 | makespan_cycles | 558868 | 566395 |
| C CABP++ search | case_042 | 2 | 1 | makespan_cycles | 832002 | 833786 |
| C CABP++ search | case_042 | 4 | 2 | makespan_cycles | 421944 | 423952 |
| C CABP++ search | case_042 | 4 | 3 | makespan_cycles | 418555 | 420156 |
| C CABP++ search | case_042 | 5 | 2 | makespan_cycles | 335527 | 343111 |
| C CABP++ search | case_042 | 5 | 3 | makespan_cycles | 335319 | 340901 |
| C CABP++ search | case_042 | 4 | 1 | makespan_cycles | 414919 | 419563 |
| C CABP++ search | case_042 | 5 | 1 | makespan_cycles | 333530 | 339743 |
| C CABP++ search | case_043 | 1 | 2 | makespan_cycles | 677656 | 651731 |
| C CABP++ search | case_043 | 1 | 3 | makespan_cycles | 677656 | 651731 |
| C CABP++ search | case_043 | 2 | 2 | makespan_cycles | 349268 | 339870 |
| C CABP++ search | case_043 | 2 | 3 | makespan_cycles | 349268 | 339870 |
| C CABP++ search | case_043 | 3 | 2 | makespan_cycles | 257642 | 266072 |
| C CABP++ search | case_043 | 1 | 1 | makespan_cycles | 677656 | 676180 |
| C CABP++ search | case_043 | 2 | 1 | makespan_cycles | 350079 | 341608 |
| C CABP++ search | case_043 | 3 | 1 | makespan_cycles | 260182 | 266511 |
| C CABP++ search | case_043 | 3 | 3 | makespan_cycles | 257642 | 266061 |
| C CABP++ search | case_043 | 4 | 3 | makespan_cycles | 242294 | 259240 |
| C CABP++ search | case_043 | 4 | 2 | makespan_cycles | 242308 | 259247 |
| C CABP++ search | case_043 | 5 | 2 | makespan_cycles | 236549 | 253158 |
| C CABP++ search | case_043 | 4 | 1 | makespan_cycles | 247497 | 262486 |
| C CABP++ search | case_044 | 2 | 1 | makespan_cycles | 131105 | 128579 |
| C CABP++ search | case_044 | 2 | 2 | makespan_cycles | 117465 | 131105 |
| C CABP++ search | case_044 | 2 | 3 | makespan_cycles | 80438 | 85335 |
| C CABP++ search | case_044 | 3 | 1 | makespan_cycles | 129006 | 131559 |
| C CABP++ search | case_044 | 3 | 2 | makespan_cycles | 116156 | 125423 |
| C CABP++ search | case_044 | 4 | 1 | makespan_cycles | 127064 | 131559 |
| C CABP++ search | case_044 | 3 | 3 | makespan_cycles | 79295 | 82950 |
| C CABP++ search | case_044 | 5 | 1 | makespan_cycles | 140061 | 140084 |
| C CABP++ search | case_044 | 5 | 2 | makespan_cycles | 114256 | 119206 |
| C CABP++ search | case_044 | 5 | 3 | makespan_cycles | 91121 | 87251 |
| C CABP++ search | case_043 | 5 | 1 | makespan_cycles | 239046 | 257770 |
| C CABP++ search | case_045 | 3 | 1 | makespan_cycles | 42228 | 42466 |
| C CABP++ search | case_045 | 3 | 2 | makespan_cycles | 42214 | 42228 |
| C CABP++ search | case_045 | 4 | 1 | makespan_cycles | 31864 | 31878 |
| C CABP++ search | case_045 | 3 | 3 | makespan_cycles | 42214 | 42228 |
| C CABP++ search | case_045 | 4 | 2 | makespan_cycles | 31864 | 31871 |
| C CABP++ search | case_045 | 4 | 3 | makespan_cycles | 31864 | 31871 |
| C CABP++ search | case_046 | 2 | 1 | makespan_cycles | 160984 | 159769 |
| C CABP++ search | case_046 | 1 | 1 | makespan_cycles | 276455 | 247084 |
| C CABP++ search | case_046 | 4 | 3 | makespan_cycles | 90975 | 87340 |
| C CABP++ search | case_046 | 5 | 1 | makespan_cycles | 109899 | 109903 |
| C CABP++ search | case_046 | 5 | 3 | makespan_cycles | 96864 | 100492 |
| C CABP++ search | case_046 | 5 | 2 | makespan_cycles | 109988 | 111470 |
| C CABP++ search | case_043 | 5 | 3 | makespan_cycles | 236533 | 253158 |
| C CABP++ search | case_047 | 1 | 3 | makespan_cycles | 326508 | 309439 |
| C CABP++ search | case_047 | 1 | 2 | makespan_cycles | 326508 | 309439 |
| C CABP++ search | case_047 | 2 | 2 | makespan_cycles | 302273 | 309439 |
| C CABP++ search | case_047 | 2 | 3 | makespan_cycles | 302273 | 309439 |
| C CABP++ search | case_047 | 3 | 2 | makespan_cycles | 302273 | 309439 |
| C CABP++ search | case_047 | 3 | 1 | makespan_cycles | 311977 | 318220 |
| C CABP++ search | case_047 | 3 | 3 | makespan_cycles | 302273 | 309439 |
| C CABP++ search | case_047 | 4 | 1 | makespan_cycles | 286641 | 314662 |
| C CABP++ search | case_047 | 2 | 1 | makespan_cycles | 318546 | 324593 |
| C CABP++ search | case_047 | 4 | 2 | makespan_cycles | 275206 | 306657 |
| C CABP++ search | case_048 | 1 | 2 | makespan_cycles | 222220 | 216170 |
| C CABP++ search | case_048 | 1 | 3 | makespan_cycles | 222220 | 216170 |
| C CABP++ search | case_048 | 2 | 1 | makespan_cycles | 218468 | 219101 |
| C CABP++ search | case_048 | 2 | 2 | makespan_cycles | 212039 | 216170 |
| C CABP++ search | case_048 | 2 | 3 | makespan_cycles | 212039 | 216170 |
| C CABP++ search | case_047 | 4 | 3 | makespan_cycles | 275198 | 306656 |
| C CABP++ search | case_048 | 3 | 1 | makespan_cycles | 214506 | 218503 |
| C CABP++ search | case_048 | 3 | 2 | makespan_cycles | 212039 | 216170 |
| C CABP++ search | case_048 | 3 | 3 | makespan_cycles | 212039 | 216170 |
| C CABP++ search | case_048 | 4 | 1 | makespan_cycles | 206736 | 210814 |
| C CABP++ search | case_048 | 4 | 2 | makespan_cycles | 202752 | 206676 |
| C CABP++ search | case_048 | 4 | 3 | makespan_cycles | 202752 | 206676 |
| C CABP++ search | case_048 | 5 | 1 | makespan_cycles | 205554 | 205383 |
| C CABP++ search | case_047 | 5 | 2 | makespan_cycles | 259712 | 273031 |
| C CABP++ search | case_048 | 5 | 2 | makespan_cycles | 196381 | 196873 |
| C CABP++ search | case_047 | 5 | 1 | makespan_cycles | 276399 | 291608 |
| C CABP++ search | case_048 | 5 | 3 | makespan_cycles | 196381 | 196870 |
| C CABP++ search | case_049 | 1 | 2 | makespan_cycles | 196276 | 188941 |
| C CABP++ search | case_049 | 1 | 3 | makespan_cycles | 196276 | 188941 |
| C CABP++ search | case_049 | 2 | 1 | makespan_cycles | 149161 | 157048 |
| C CABP++ search | case_047 | 5 | 3 | makespan_cycles | 259699 | 273028 |
| C CABP++ search | case_049 | 2 | 2 | makespan_cycles | 140268 | 149865 |
| C CABP++ search | case_049 | 2 | 3 | makespan_cycles | 140268 | 149865 |
| C CABP++ search | case_049 | 3 | 3 | makespan_cycles | 127586 | 136077 |
| C CABP++ search | case_049 | 3 | 1 | makespan_cycles | 140130 | 146379 |
| C CABP++ search | case_049 | 3 | 2 | makespan_cycles | 127586 | 136077 |
| C CABP++ search | case_049 | 4 | 1 | makespan_cycles | 127783 | 129327 |
| C CABP++ search | case_049 | 4 | 2 | makespan_cycles | 112552 | 113313 |
| C CABP++ search | case_049 | 5 | 1 | makespan_cycles | 108015 | 119571 |
| C CABP++ search | case_049 | 5 | 2 | makespan_cycles | 96867 | 106760 |
| C CABP++ search | case_049 | 4 | 3 | makespan_cycles | 112549 | 113313 |
| C CABP++ search | case_049 | 5 | 3 | makespan_cycles | 96842 | 106787 |
| C CABP++ search | case_050 | 1 | 2 | makespan_cycles | 149690 | 146032 |
| C CABP++ search | case_050 | 1 | 3 | makespan_cycles | 149690 | 146032 |
| C CABP++ search | case_050 | 2 | 2 | makespan_cycles | 95729 | 101027 |
| C CABP++ search | case_050 | 2 | 3 | makespan_cycles | 95729 | 101026 |
| C CABP++ search | case_050 | 2 | 1 | makespan_cycles | 99705 | 103681 |
| C CABP++ search | case_050 | 3 | 2 | makespan_cycles | 92171 | 92989 |
| C CABP++ search | case_050 | 3 | 1 | makespan_cycles | 96718 | 101938 |
| C CABP++ search | case_050 | 3 | 3 | makespan_cycles | 92151 | 92987 |
| C CABP++ search | case_050 | 4 | 1 | makespan_cycles | 90629 | 92433 |
| C CABP++ search | case_050 | 4 | 3 | makespan_cycles | 82299 | 83702 |
| C CABP++ search | case_050 | 4 | 2 | makespan_cycles | 82315 | 83710 |
| C CABP++ search | case_051 | 2 | 1 | makespan_cycles | 602313 | 608265 |
| C CABP++ search | case_051 | 2 | 2 | makespan_cycles | 599752 | 607628 |
| C CABP++ search | case_051 | 2 | 3 | makespan_cycles | 599752 | 607628 |
| C CABP++ search | case_051 | 3 | 1 | makespan_cycles | 608915 | 608265 |
| C CABP++ search | case_050 | 5 | 2 | makespan_cycles | 74031 | 75288 |
| C CABP++ search | case_051 | 4 | 1 | makespan_cycles | 609539 | 608902 |
| C CABP++ search | case_050 | 5 | 1 | makespan_cycles | 85570 | 86948 |
| C CABP++ search | case_052 | 1 | 2 | makespan_cycles | 180301 | 178368 |
| C CABP++ search | case_051 | 5 | 2 | makespan_cycles | 597669 | 599752 |
| C CABP++ search | case_051 | 5 | 3 | makespan_cycles | 597669 | 599752 |
| C CABP++ search | case_052 | 1 | 3 | makespan_cycles | 180301 | 178368 |
| C CABP++ search | case_050 | 5 | 3 | makespan_cycles | 74005 | 75271 |
| C CABP++ search | case_052 | 3 | 1 | makespan_cycles | 60276 | 61442 |
| C CABP++ search | case_052 | 3 | 2 | makespan_cycles | 60104 | 61623 |
| C CABP++ search | case_052 | 3 | 3 | makespan_cycles | 60064 | 61623 |
| C CABP++ search | case_052 | 5 | 1 | makespan_cycles | 37820 | 38297 |
| C CABP++ search | case_053 | 1 | 2 | makespan_cycles | 1472686 | 1447142 |
| C CABP++ search | case_053 | 1 | 3 | makespan_cycles | 1428109 | 1402565 |
| C CABP++ search | case_053 | 2 | 2 | makespan_cycles | 774983 | 785005 |
| C CABP++ search | case_053 | 2 | 3 | makespan_cycles | 747747 | 760542 |
| C CABP++ search | case_053 | 3 | 2 | makespan_cycles | 648337 | 635085 |
| C CABP++ search | case_053 | 3 | 3 | makespan_cycles | 642956 | 635076 |
| C CABP++ search | case_053 | 4 | 2 | makespan_cycles | 480077 | 509370 |
| C CABP++ search | case_053 | 3 | 1 | makespan_cycles | 637639 | 643473 |
| C CABP++ search | case_053 | 4 | 3 | makespan_cycles | 480056 | 503051 |
| C CABP++ search | case_053 | 2 | 1 | makespan_cycles | 744372 | 779550 |
| C CABP++ search | case_041 | 4 | 1 | makespan_cycles | 1492544 | 1494411 |
| C CABP++ search | case_053 | 4 | 1 | makespan_cycles | 488697 | 511565 |
| C CABP++ search | case_053 | 5 | 2 | makespan_cycles | 411964 | 444878 |
| C CABP++ search | case_053 | 5 | 3 | makespan_cycles | 411758 | 444840 |
| C CABP++ search | case_053 | 1 | 1 | makespan_cycles | 1472686 | 1468734 |
| C CABP++ search | case_053 | 5 | 1 | makespan_cycles | 430485 | 458212 |
| C CABP++ search | case_054 | 1 | 3 | makespan_cycles | 815051 | 795682 |
| C CABP++ search | case_054 | 1 | 2 | makespan_cycles | 815051 | 795682 |
| C CABP++ search | case_054 | 3 | 2 | makespan_cycles | 491873 | 517960 |
| C CABP++ search | case_054 | 2 | 2 | makespan_cycles | 550959 | 517960 |
| C CABP++ search | case_054 | 3 | 3 | makespan_cycles | 491873 | 517960 |
| C CABP++ search | case_054 | 2 | 3 | makespan_cycles | 550959 | 517960 |
| C CABP++ search | case_041 | 3 | 1 | makespan_cycles | 1982517 | 1988660 |
| C CABP++ search | case_055 | 1 | 1 | makespan_cycles | 118835 | 110388 |
| C CABP++ search | case_054 | 4 | 2 | makespan_cycles | 439333 | 477429 |
| C CABP++ search | case_055 | 1 | 2 | makespan_cycles | 118835 | 109877 |
| C CABP++ search | case_055 | 1 | 3 | makespan_cycles | 118835 | 109877 |
| C CABP++ search | case_055 | 2 | 1 | makespan_cycles | 57272 | 58706 |
| C CABP++ search | case_055 | 2 | 2 | makespan_cycles | 57102 | 57623 |
| C CABP++ search | case_055 | 2 | 3 | makespan_cycles | 57102 | 57519 |
| C CABP++ search | case_055 | 4 | 2 | makespan_cycles | 29487 | 29879 |
| C CABP++ search | case_055 | 4 | 1 | makespan_cycles | 29487 | 30135 |
| C CABP++ search | case_055 | 4 | 3 | makespan_cycles | 29487 | 29879 |
| C CABP++ search | case_055 | 5 | 1 | makespan_cycles | 24400 | 25845 |
| C CABP++ search | case_055 | 5 | 2 | makespan_cycles | 24400 | 24714 |
| C CABP++ search | case_055 | 5 | 3 | makespan_cycles | 24400 | 24714 |
| C CABP++ search | case_054 | 4 | 3 | makespan_cycles | 439238 | 477413 |
| C CABP++ search | case_056 | 1 | 2 | makespan_cycles | 277285 | 268238 |
| C CABP++ search | case_056 | 1 | 3 | makespan_cycles | 277285 | 268238 |
| C CABP++ search | case_056 | 2 | 2 | makespan_cycles | 255269 | 258630 |
| C CABP++ search | case_054 | 5 | 3 | makespan_cycles | 411958 | 457964 |
| C CABP++ search | case_056 | 2 | 1 | makespan_cycles | 256252 | 258384 |
| C CABP++ search | case_054 | 4 | 1 | makespan_cycles | 451203 | 483857 |
| C CABP++ search | case_054 | 5 | 2 | makespan_cycles | 411989 | 457983 |
| C CABP++ search | case_054 | 5 | 1 | makespan_cycles | 435724 | 474842 |
| C CABP++ search | case_056 | 2 | 3 | makespan_cycles | 255269 | 258630 |
| C CABP++ search | case_056 | 3 | 3 | makespan_cycles | 212572 | 218978 |
| C CABP++ search | case_054 | 2 | 1 | makespan_cycles | 554699 | 517960 |
| C CABP++ search | case_056 | 3 | 1 | makespan_cycles | 224353 | 228610 |
| C CABP++ search | case_056 | 3 | 2 | makespan_cycles | 212572 | 218978 |
| C CABP++ search | case_057 | 1 | 2 | makespan_cycles | 59726 | 58996 |
| C CABP++ search | case_057 | 1 | 3 | makespan_cycles | 59726 | 58996 |
| C CABP++ search | case_057 | 2 | 1 | makespan_cycles | 30347 | 30558 |
| C CABP++ search | case_057 | 2 | 2 | makespan_cycles | 29856 | 30314 |
| C CABP++ search | case_057 | 2 | 3 | makespan_cycles | 29856 | 30314 |
| C CABP++ search | case_057 | 3 | 1 | makespan_cycles | 20744 | 21858 |
| C CABP++ search | case_057 | 3 | 2 | makespan_cycles | 20190 | 21421 |
| C CABP++ search | case_057 | 3 | 3 | makespan_cycles | 20190 | 21421 |
| C CABP++ search | case_057 | 4 | 1 | makespan_cycles | 16511 | 17477 |
| C CABP++ search | case_057 | 5 | 2 | makespan_cycles | 13838 | 14028 |
| C CABP++ search | case_057 | 5 | 3 | makespan_cycles | 13838 | 14028 |
| C CABP++ search | case_056 | 4 | 3 | makespan_cycles | 181644 | 195178 |
| C CABP++ search | case_056 | 4 | 2 | makespan_cycles | 181667 | 195178 |
| C CABP++ search | case_056 | 4 | 1 | makespan_cycles | 202173 | 214843 |
| C CABP++ search | case_054 | 3 | 1 | makespan_cycles | 498800 | 517960 |
| C CABP++ search | case_056 | 5 | 1 | makespan_cycles | 180198 | 196397 |
| C CABP++ search | case_056 | 5 | 2 | makespan_cycles | 161580 | 179615 |
| C CABP++ search | case_056 | 5 | 3 | makespan_cycles | 161555 | 179543 |
| C CABP++ search | case_058 | 1 | 3 | makespan_cycles | 4539717 | 4464649 |
| C CABP++ search | case_058 | 1 | 2 | makespan_cycles | 4539717 | 4464649 |
| C CABP++ search | case_058 | 3 | 2 | makespan_cycles | 1485936 | 1499125 |
| C CABP++ search | case_058 | 3 | 3 | makespan_cycles | 1481361 | 1492873 |
| C CABP++ search | case_059 | 1 | 1 | makespan_cycles | 829473 | 749240 |
| C CABP++ search | case_059 | 1 | 3 | makespan_cycles | 815938 | 765615 |
| C CABP++ search | case_059 | 1 | 2 | makespan_cycles | 829473 | 765719 |
| C CABP++ search | case_059 | 2 | 2 | makespan_cycles | 375562 | 380899 |
| C CABP++ search | case_059 | 2 | 3 | makespan_cycles | 374627 | 379815 |
| C CABP++ search | case_059 | 4 | 2 | makespan_cycles | 185216 | 185237 |
| C CABP++ search | case_059 | 4 | 1 | makespan_cycles | 185216 | 185237 |
| C CABP++ search | case_059 | 4 | 3 | makespan_cycles | 185216 | 185237 |
| C CABP++ search | case_059 | 5 | 2 | makespan_cycles | 151039 | 151296 |
| C CABP++ search | case_059 | 5 | 1 | makespan_cycles | 151039 | 151296 |
| C CABP++ search | case_060 | 1 | 3 | makespan_cycles | 887801 | 886047 |
| C CABP++ search | case_060 | 1 | 2 | makespan_cycles | 888789 | 886359 |
| C CABP++ search | case_060 | 1 | 1 | makespan_cycles | 888789 | 878060 |
| C CABP++ search | case_060 | 4 | 2 | makespan_cycles | 215594 | 219887 |
| C CABP++ search | case_060 | 4 | 3 | makespan_cycles | 214504 | 219827 |
| C CABP++ search | case_060 | 5 | 2 | makespan_cycles | 177512 | 178764 |
| C CABP++ search | case_060 | 5 | 3 | makespan_cycles | 176232 | 175387 |
| C CABP++ search | case_061 | 1 | 2 | makespan_cycles | 77191 | 75755 |
| C CABP++ search | case_061 | 1 | 1 | makespan_cycles | 77191 | 76168 |
| C CABP++ search | case_061 | 1 | 3 | makespan_cycles | 77191 | 75755 |
| C CABP++ search | case_061 | 2 | 2 | makespan_cycles | 40692 | 40846 |
| C CABP++ search | case_061 | 2 | 1 | makespan_cycles | 40811 | 40961 |
| C CABP++ search | case_061 | 2 | 3 | makespan_cycles | 40692 | 40846 |
| C CABP++ search | case_061 | 4 | 2 | makespan_cycles | 21824 | 23700 |
| C CABP++ search | case_061 | 4 | 1 | makespan_cycles | 22660 | 23700 |
| C CABP++ search | case_061 | 4 | 3 | makespan_cycles | 21824 | 23674 |
| C CABP++ search | case_060 | 4 | 1 | makespan_cycles | 218187 | 218654 |
| C CABP++ search | case_041 | 1 | 1 | makespan_cycles | 6003957 | 5943004 |
| C CABP++ search | case_028 | 1 | 1 | makespan_cycles | 43836040 | 41527772 |
| C CABP++ search | case_062 | 3 | 2 | makespan_cycles | 956987 | 958607 |
| C CABP++ search | case_062 | 4 | 2 | makespan_cycles | 717906 | 717764 |
| C CABP++ search | case_062 | 3 | 3 | makespan_cycles | 956987 | 958607 |
| C CABP++ search | case_062 | 4 | 3 | makespan_cycles | 717906 | 717764 |
| C CABP++ search | case_062 | 5 | 2 | makespan_cycles | 576709 | 577189 |
| C CABP++ search | case_062 | 5 | 3 | makespan_cycles | 576709 | 577189 |
| C CABP++ search | case_062 | 4 | 1 | makespan_cycles | 719150 | 720845 |
| C CABP++ search | case_063 | 2 | 1 | makespan_cycles | 538198 | 610753 |
| C CABP++ search | case_063 | 2 | 3 | makespan_cycles | 537340 | 576561 |
| C CABP++ search | case_063 | 2 | 2 | makespan_cycles | 537340 | 576561 |
| C CABP++ search | case_063 | 3 | 3 | makespan_cycles | 359053 | 396427 |
| C CABP++ search | case_063 | 3 | 1 | makespan_cycles | 360818 | 435044 |
| C CABP++ search | case_063 | 3 | 2 | makespan_cycles | 359053 | 396427 |
| C CABP++ search | case_063 | 4 | 1 | makespan_cycles | 271516 | 341505 |
| C CABP++ search | case_063 | 4 | 3 | makespan_cycles | 269634 | 300028 |
| C CABP++ search | case_064 | 1 | 2 | makespan_cycles | 19116 | 18646 |
| C CABP++ search | case_064 | 1 | 3 | makespan_cycles | 19116 | 18646 |
| C CABP++ search | case_064 | 2 | 1 | makespan_cycles | 19216 | 19116 |
| C CABP++ search | case_063 | 4 | 2 | makespan_cycles | 269634 | 300028 |
| C CABP++ search | case_063 | 5 | 2 | makespan_cycles | 216433 | 223729 |
| C CABP++ search | case_064 | 3 | 2 | makespan_cycles | 15604 | 15769 |
| C CABP++ search | case_064 | 3 | 3 | makespan_cycles | 15603 | 15766 |
| C CABP++ search | case_064 | 3 | 1 | makespan_cycles | 18067 | 18159 |
| C CABP++ search | case_062 | 5 | 1 | makespan_cycles | 577726 | 580085 |
| C CABP++ search | case_064 | 4 | 2 | makespan_cycles | 13845 | 15600 |
| C CABP++ search | case_064 | 4 | 1 | makespan_cycles | 17008 | 18039 |
| C CABP++ search | case_064 | 4 | 3 | makespan_cycles | 13842 | 15596 |
| C CABP++ search | case_064 | 5 | 1 | makespan_cycles | 18691 | 19417 |
| C CABP++ search | case_064 | 5 | 3 | makespan_cycles | 14358 | 15268 |
| C CABP++ search | case_064 | 5 | 2 | makespan_cycles | 14362 | 15272 |
| C CABP++ search | case_063 | 5 | 1 | makespan_cycles | 218963 | 225469 |
| C CABP++ search | case_065 | 1 | 3 | makespan_cycles | 53068 | 52909 |
| C CABP++ search | case_065 | 1 | 2 | makespan_cycles | 53068 | 52909 |
| C CABP++ search | case_065 | 3 | 1 | makespan_cycles | 17973 | 18148 |
| C CABP++ search | case_065 | 3 | 2 | makespan_cycles | 17848 | 18015 |
| C CABP++ search | case_065 | 3 | 3 | makespan_cycles | 17848 | 18015 |
| C CABP++ search | case_065 | 4 | 2 | makespan_cycles | 13256 | 13981 |
| C CABP++ search | case_065 | 4 | 3 | makespan_cycles | 13256 | 13981 |
| C CABP++ search | case_065 | 4 | 1 | makespan_cycles | 13724 | 13981 |
| C CABP++ search | case_063 | 5 | 3 | makespan_cycles | 216433 | 223729 |
| C CABP++ search | case_066 | 1 | 2 | makespan_cycles | 359070 | 344679 |
| C CABP++ search | case_066 | 1 | 3 | makespan_cycles | 359070 | 344679 |
| C CABP++ search | case_066 | 2 | 2 | makespan_cycles | 227406 | 248146 |
| C CABP++ search | case_066 | 2 | 3 | makespan_cycles | 227398 | 248146 |
| C CABP++ search | case_066 | 3 | 2 | makespan_cycles | 195668 | 198792 |
| C CABP++ search | case_066 | 2 | 1 | makespan_cycles | 228501 | 248146 |
| C CABP++ search | case_066 | 3 | 1 | makespan_cycles | 203544 | 205325 |
| C CABP++ search | case_066 | 3 | 3 | makespan_cycles | 195663 | 198792 |
| C CABP++ search | case_066 | 4 | 2 | makespan_cycles | 162301 | 209329 |
| C CABP++ search | case_066 | 4 | 3 | makespan_cycles | 162298 | 209329 |
| C CABP++ search | case_066 | 4 | 1 | makespan_cycles | 169291 | 211773 |
| C CABP++ search | case_066 | 5 | 3 | makespan_cycles | 130799 | 157262 |
| C CABP++ search | case_066 | 5 | 2 | makespan_cycles | 130826 | 157266 |
| C CABP++ search | case_066 | 5 | 1 | makespan_cycles | 135420 | 160709 |
| C CABP++ search | case_067 | 5 | 3 | makespan_cycles | 14318334 | 13665555 |
| C CABP++ search | case_062 | 3 | 1 | makespan_cycles | 957850 | 958955 |
| C CABP++ search | case_068 | 2 | 1 | makespan_cycles | 299113 | 316946 |
| C CABP++ search | case_068 | 1 | 3 | makespan_cycles | 362095 | 345328 |
| C CABP++ search | case_068 | 1 | 2 | makespan_cycles | 362095 | 345328 |
| C CABP++ search | case_068 | 2 | 2 | makespan_cycles | 297541 | 315519 |
| C CABP++ search | case_068 | 3 | 2 | makespan_cycles | 257289 | 292457 |
| C CABP++ search | case_068 | 3 | 1 | makespan_cycles | 261689 | 295507 |
| C CABP++ search | case_069 | 1 | 2 | makespan_cycles | 25144 | 23377 |
| C CABP++ search | case_069 | 1 | 3 | makespan_cycles | 25144 | 23377 |
| C CABP++ search | case_068 | 4 | 1 | makespan_cycles | 254155 | 285425 |
| C CABP++ search | case_068 | 4 | 2 | makespan_cycles | 247604 | 279758 |
| C CABP++ search | case_068 | 3 | 3 | makespan_cycles | 257195 | 292547 |
| C CABP++ search | case_068 | 2 | 3 | makespan_cycles | 297541 | 315518 |
| C CABP++ search | case_069 | 3 | 1 | makespan_cycles | 19451 | 20133 |
| C CABP++ search | case_068 | 4 | 3 | makespan_cycles | 247586 | 279759 |
| C CABP++ search | case_070 | 1 | 1 | makespan_cycles | 117300 | 115212 |
| C CABP++ search | case_070 | 1 | 2 | makespan_cycles | 117300 | 105843 |
| C CABP++ search | case_070 | 1 | 3 | makespan_cycles | 117300 | 105843 |
| C CABP++ search | case_069 | 5 | 3 | makespan_cycles | 11590 | 13541 |
| C CABP++ search | case_069 | 5 | 1 | makespan_cycles | 16521 | 18209 |
| C CABP++ search | case_069 | 5 | 2 | makespan_cycles | 12226 | 13936 |
| C CABP++ search | case_068 | 5 | 2 | makespan_cycles | 242246 | 260084 |
| C CABP++ search | case_070 | 4 | 1 | makespan_cycles | 30256 | 30857 |
| C CABP++ search | case_070 | 4 | 3 | makespan_cycles | 30256 | 30857 |
| C CABP++ search | case_070 | 4 | 2 | makespan_cycles | 30256 | 30857 |
| C CABP++ search | case_071 | 1 | 3 | makespan_cycles | 18919 | 17499 |
| C CABP++ search | case_071 | 1 | 2 | makespan_cycles | 18919 | 17499 |
| C CABP++ search | case_070 | 5 | 2 | makespan_cycles | 25463 | 27001 |
| C CABP++ search | case_071 | 2 | 3 | makespan_cycles | 13068 | 12812 |
| C CABP++ search | case_071 | 2 | 2 | makespan_cycles | 13088 | 12812 |
| C CABP++ search | case_070 | 5 | 3 | makespan_cycles | 25463 | 26722 |
| C CABP++ search | case_070 | 5 | 1 | makespan_cycles | 25463 | 27001 |
| C CABP++ search | case_071 | 3 | 1 | makespan_cycles | 15886 | 15687 |
| C CABP++ search | case_071 | 3 | 2 | makespan_cycles | 11414 | 11926 |
| C CABP++ search | case_071 | 2 | 1 | makespan_cycles | 16664 | 17259 |
| C CABP++ search | case_071 | 3 | 3 | makespan_cycles | 11240 | 11755 |
| C CABP++ search | case_068 | 5 | 3 | makespan_cycles | 242222 | 260075 |
| C CABP++ search | case_071 | 4 | 2 | makespan_cycles | 9954 | 9991 |
| C CABP++ search | case_071 | 5 | 1 | makespan_cycles | 15766 | 17158 |
| C CABP++ search | case_071 | 4 | 3 | makespan_cycles | 9893 | 9984 |
| C CABP++ search | case_071 | 5 | 2 | makespan_cycles | 11153 | 12492 |
| C CABP++ search | case_071 | 5 | 3 | makespan_cycles | 10626 | 12213 |
| C CABP++ search | case_068 | 5 | 1 | makespan_cycles | 249240 | 271196 |
| C CABP++ search | case_072 | 2 | 2 | makespan_cycles | 11835743 | 11872806 |
| C CABP++ search | case_072 | 2 | 3 | makespan_cycles | 11831244 | 11842006 |
| C CABP++ search | case_072 | 3 | 2 | makespan_cycles | 7909857 | 7935778 |
| C CABP++ search | case_072 | 3 | 3 | makespan_cycles | 7896298 | 7912055 |
| C CABP++ search | case_072 | 1 | 3 | makespan_cycles | 23890756 | 23497776 |
| C CABP++ search | case_072 | 1 | 2 | makespan_cycles | 23897828 | 23497776 |
| C CABP++ search | case_072 | 4 | 2 | makespan_cycles | 5954067 | 6011369 |
| C CABP++ search | case_073 | 2 | 2 | makespan_cycles | 5276540 | 5980423 |
| C CABP++ search | case_072 | 4 | 3 | makespan_cycles | 5947105 | 5987720 |
| C CABP++ search | case_073 | 2 | 3 | makespan_cycles | 5276348 | 5980423 |
| C CABP++ search | case_073 | 4 | 3 | makespan_cycles | 3245653 | 3852955 |
| C CABP++ search | case_073 | 4 | 2 | makespan_cycles | 3249709 | 3886569 |
| C CABP++ search | case_074 | 1 | 2 | makespan_cycles | 1682239 | 1667002 |
| C CABP++ search | case_074 | 1 | 3 | makespan_cycles | 1678120 | 1666568 |
| C CABP++ search | case_074 | 2 | 2 | makespan_cycles | 832338 | 841800 |
| C CABP++ search | case_074 | 1 | 1 | makespan_cycles | 1682239 | 1628008 |
| C CABP++ search | case_074 | 2 | 3 | makespan_cycles | 831982 | 833771 |
| C CABP++ search | case_074 | 2 | 1 | makespan_cycles | 815336 | 823377 |
| C CABP++ search | case_074 | 4 | 2 | makespan_cycles | 427535 | 433507 |
| C CABP++ search | case_074 | 4 | 3 | makespan_cycles | 421697 | 428817 |
| C CABP++ search | case_075 | 1 | 3 | makespan_cycles | 1441809 | 1387144 |
| C CABP++ search | case_075 | 1 | 2 | makespan_cycles | 1441809 | 1387144 |
| C CABP++ search | case_075 | 2 | 3 | makespan_cycles | 1335431 | 1387144 |
| C CABP++ search | case_075 | 2 | 2 | makespan_cycles | 1335431 | 1387144 |
| C CABP++ search | case_075 | 2 | 1 | makespan_cycles | 1350898 | 1433528 |
| C CABP++ search | case_075 | 3 | 1 | makespan_cycles | 1348638 | 1408199 |
| C CABP++ search | case_075 | 3 | 2 | makespan_cycles | 1335431 | 1387144 |
| C CABP++ search | case_075 | 3 | 3 | makespan_cycles | 1335431 | 1387144 |
| C CABP++ search | case_075 | 4 | 1 | makespan_cycles | 1250437 | 1391869 |
| C CABP++ search | case_075 | 4 | 2 | makespan_cycles | 1244661 | 1378818 |
| C CABP++ search | case_075 | 4 | 3 | makespan_cycles | 1244646 | 1378818 |
| C CABP++ search | case_075 | 5 | 1 | makespan_cycles | 1220624 | 1293805 |
| C CABP++ search | case_075 | 5 | 3 | makespan_cycles | 1204683 | 1284745 |
| C CABP++ search | case_075 | 5 | 2 | makespan_cycles | 1204696 | 1284747 |
| C CABP++ search | case_076 | 1 | 2 | makespan_cycles | 6185113 | 6145858 |
| C CABP++ search | case_076 | 2 | 3 | makespan_cycles | 3068853 | 3073325 |
| C CABP++ search | case_076 | 2 | 2 | makespan_cycles | 3070358 | 3076717 |
| C CABP++ search | case_076 | 1 | 3 | makespan_cycles | 6183098 | 6145832 |
| C CABP++ search | case_058 | 1 | 1 | makespan_cycles | 4539717 | 4447100 |
| C CABP++ search | case_076 | 3 | 2 | makespan_cycles | 2051831 | 2052408 |
| C CABP++ search | case_076 | 3 | 3 | makespan_cycles | 2048788 | 2049250 |
| C CABP++ search | case_077 | 1 | 1 | makespan_cycles | 495320 | 493517 |
| C CABP++ search | case_077 | 1 | 2 | makespan_cycles | 495320 | 489382 |
| C CABP++ search | case_077 | 1 | 3 | makespan_cycles | 495320 | 489382 |
| C CABP++ search | case_077 | 2 | 2 | makespan_cycles | 249053 | 250900 |
| C CABP++ search | case_077 | 2 | 1 | makespan_cycles | 248876 | 249622 |
| C CABP++ search | case_077 | 2 | 3 | makespan_cycles | 249053 | 250900 |
| C CABP++ search | case_077 | 3 | 2 | makespan_cycles | 167329 | 166596 |
| C CABP++ search | case_077 | 3 | 1 | makespan_cycles | 166064 | 167110 |
| C CABP++ search | case_077 | 3 | 3 | makespan_cycles | 167329 | 166563 |
| C CABP++ search | case_077 | 4 | 2 | makespan_cycles | 131315 | 131727 |
| C CABP++ search | case_077 | 4 | 3 | makespan_cycles | 131315 | 131727 |
| C CABP++ search | case_077 | 4 | 1 | makespan_cycles | 131315 | 131727 |
| C CABP++ search | case_077 | 5 | 2 | makespan_cycles | 129054 | 121763 |
| C CABP++ search | case_078 | 1 | 1 | makespan_cycles | 2296143 | 2171292 |
| C CABP++ search | case_077 | 5 | 1 | makespan_cycles | 130164 | 122466 |
| C CABP++ search | case_078 | 3 | 1 | makespan_cycles | 782459 | 795081 |
| C CABP++ search | case_077 | 5 | 3 | makespan_cycles | 129043 | 121634 |
| C CABP++ search | case_078 | 4 | 1 | makespan_cycles | 619540 | 603350 |
| C CABP++ search | case_078 | 5 | 1 | makespan_cycles | 515234 | 512965 |
| C CABP++ search | case_079 | 1 | 2 | makespan_cycles | 31052251 | 30150916 |
| C CABP++ search | case_079 | 1 | 3 | makespan_cycles | 31052251 | 30148472 |
| C CABP++ search | case_079 | 2 | 2 | makespan_cycles | 14999920 | 15018233 |
| C CABP++ search | case_079 | 2 | 3 | makespan_cycles | 14999920 | 15017290 |
| C CABP++ search | case_079 | 3 | 2 | makespan_cycles | 10002297 | 10015987 |
| C CABP++ search | case_079 | 3 | 3 | makespan_cycles | 10002297 | 10012330 |
| C CABP++ search | case_079 | 1 | 1 | makespan_cycles | 31052251 | 30106109 |
| C CABP++ search | case_080 | 1 | 1 | makespan_cycles | 292138 | 291010 |
| C CABP++ search | case_080 | 1 | 2 | makespan_cycles | 292138 | 292125 |
| C CABP++ search | case_080 | 2 | 1 | makespan_cycles | 145746 | 146100 |
| C CABP++ search | case_080 | 2 | 2 | makespan_cycles | 145746 | 146106 |
| C CABP++ search | case_080 | 2 | 3 | makespan_cycles | 145597 | 146002 |
| C CABP++ search | case_080 | 3 | 1 | makespan_cycles | 101133 | 104160 |
| C CABP++ search | case_080 | 3 | 2 | makespan_cycles | 101133 | 104160 |
| C CABP++ search | case_080 | 3 | 3 | makespan_cycles | 100575 | 100905 |
| C CABP++ search | case_080 | 4 | 1 | makespan_cycles | 112958 | 111757 |
| C CABP++ search | case_080 | 4 | 2 | makespan_cycles | 100291 | 109757 |
| C CABP++ search | case_080 | 4 | 3 | makespan_cycles | 84170 | 90038 |
| C CABP++ search | case_080 | 5 | 1 | makespan_cycles | 112296 | 119431 |
| C CABP++ search | case_080 | 5 | 2 | makespan_cycles | 97446 | 111962 |
| C CABP++ search | case_080 | 5 | 3 | makespan_cycles | 74334 | 95538 |
| C CABP++ search | case_082 | 1 | 1 | makespan_cycles | 721041 | 720145 |
| C CABP++ search | case_082 | 1 | 2 | makespan_cycles | 721041 | 683400 |
| C CABP++ search | case_082 | 1 | 3 | makespan_cycles | 721041 | 683400 |
| C CABP++ search | case_082 | 2 | 1 | makespan_cycles | 509760 | 596669 |
| C CABP++ search | case_082 | 2 | 2 | makespan_cycles | 493023 | 582348 |
| C CABP++ search | case_082 | 2 | 3 | makespan_cycles | 493023 | 582348 |
| C CABP++ search | case_082 | 3 | 1 | makespan_cycles | 457088 | 555865 |
| C CABP++ search | case_082 | 3 | 2 | makespan_cycles | 427776 | 543612 |
| C CABP++ search | case_082 | 3 | 3 | makespan_cycles | 427776 | 543612 |
| C CABP++ search | case_082 | 4 | 1 | makespan_cycles | 397471 | 485540 |
| C CABP++ search | case_082 | 4 | 2 | makespan_cycles | 386109 | 478470 |
| C CABP++ search | case_082 | 4 | 3 | makespan_cycles | 386109 | 478470 |
| C CABP++ search | case_082 | 5 | 1 | makespan_cycles | 348449 | 364300 |
| C CABP++ search | case_082 | 5 | 2 | makespan_cycles | 334235 | 353347 |
| C CABP++ search | case_082 | 5 | 3 | makespan_cycles | 334232 | 353344 |
| C CABP++ search | case_083 | 1 | 1 | makespan_cycles | 1057993 | 1013020 |
| C CABP++ search | case_083 | 2 | 2 | makespan_cycles | 567248 | 591280 |
| C CABP++ search | case_083 | 2 | 3 | makespan_cycles | 496070 | 505842 |
| C CABP++ search | case_083 | 4 | 1 | makespan_cycles | 438007 | 449803 |
| C CABP++ search | case_083 | 4 | 2 | makespan_cycles | 385473 | 434650 |
| C CABP++ search | case_083 | 4 | 3 | makespan_cycles | 302691 | 301644 |
| C CABP++ search | case_014 | 5 | 1 | makespan_cycles | 3683767 | 3696047 |
| C CABP++ search | case_014 | 4 | 1 | makespan_cycles | 4542574 | 4547323 |
| C CABP++ search | case_085 | 1 | 2 | makespan_cycles | 3187899 | 3038162 |
| C CABP++ search | case_085 | 1 | 3 | makespan_cycles | 3187899 | 3038162 |
| C CABP++ search | case_085 | 2 | 2 | makespan_cycles | 2809891 | 2931580 |
| C CABP++ search | case_085 | 2 | 3 | makespan_cycles | 2809891 | 2931580 |
| C CABP++ search | case_072 | 4 | 1 | makespan_cycles | 5954067 | 5961693 |
| C CABP++ search | case_085 | 3 | 2 | makespan_cycles | 2809891 | 2931580 |
| C CABP++ search | case_085 | 3 | 1 | makespan_cycles | 3005164 | 3160041 |
| C CABP++ search | case_085 | 4 | 1 | makespan_cycles | 2606477 | 2767155 |
| C CABP++ search | case_085 | 3 | 3 | makespan_cycles | 2809891 | 2931580 |
| C CABP++ search | case_085 | 4 | 2 | makespan_cycles | 2597952 | 2748561 |
| C CABP++ search | case_072 | 3 | 1 | makespan_cycles | 7897845 | 7929842 |
| C CABP++ search | case_085 | 4 | 3 | makespan_cycles | 2597919 | 2748546 |
| C CABP++ search | case_086 | 1 | 2 | makespan_cycles | 118403 | 111564 |
| C CABP++ search | case_085 | 2 | 1 | makespan_cycles | 3135132 | 3159972 |
| C CABP++ search | case_086 | 1 | 3 | makespan_cycles | 118403 | 111564 |
| C CABP++ search | case_086 | 2 | 2 | makespan_cycles | 96590 | 99335 |
| C CABP++ search | case_086 | 2 | 3 | makespan_cycles | 96586 | 99331 |
| C CABP++ search | case_086 | 2 | 1 | makespan_cycles | 103812 | 107117 |
| C CABP++ search | case_086 | 3 | 2 | makespan_cycles | 76604 | 83664 |
| C CABP++ search | case_086 | 3 | 1 | makespan_cycles | 87993 | 95797 |
| C CABP++ search | case_086 | 3 | 3 | makespan_cycles | 76533 | 83302 |
| C CABP++ search | case_085 | 5 | 1 | makespan_cycles | 2417845 | 2773744 |
| C CABP++ search | case_086 | 4 | 1 | makespan_cycles | 81415 | 92016 |
| C CABP++ search | case_086 | 4 | 2 | makespan_cycles | 72822 | 79520 |
| C CABP++ search | case_086 | 4 | 3 | makespan_cycles | 72606 | 79179 |
| C CABP++ search | case_086 | 5 | 1 | makespan_cycles | 77826 | 77571 |
| C CABP++ search | case_085 | 5 | 2 | makespan_cycles | 2419119 | 2715747 |
| C CABP++ search | case_085 | 5 | 3 | makespan_cycles | 2419109 | 2715746 |
| C CABP++ search | case_086 | 5 | 2 | makespan_cycles | 61798 | 61886 |
| C CABP++ search | case_086 | 5 | 3 | makespan_cycles | 61238 | 61500 |
| C CABP++ search | case_087 | 1 | 2 | makespan_cycles | 3974071 | 3961052 |
| C CABP++ search | case_087 | 1 | 3 | makespan_cycles | 3969779 | 3958268 |
| C CABP++ search | case_087 | 3 | 3 | makespan_cycles | 1337295 | 1361356 |
| C CABP++ search | case_087 | 3 | 2 | makespan_cycles | 1341494 | 1361432 |
| C CABP++ search | case_087 | 4 | 2 | makespan_cycles | 1029155 | 1039974 |
| C CABP++ search | case_087 | 4 | 3 | makespan_cycles | 1024107 | 1038608 |
| C CABP++ search | case_087 | 5 | 2 | makespan_cycles | 835840 | 841555 |
| C CABP++ search | case_088 | 1 | 2 | makespan_cycles | 243623 | 236775 |
| C CABP++ search | case_088 | 1 | 3 | makespan_cycles | 243623 | 236775 |
| C CABP++ search | case_088 | 2 | 1 | makespan_cycles | 174550 | 182971 |
| C CABP++ search | case_088 | 2 | 2 | makespan_cycles | 168949 | 177409 |
| C CABP++ search | case_088 | 2 | 3 | makespan_cycles | 168941 | 177401 |
| C CABP++ search | case_088 | 3 | 1 | makespan_cycles | 164501 | 182838 |
| C CABP++ search | case_088 | 3 | 2 | makespan_cycles | 157121 | 178206 |
| C CABP++ search | case_087 | 5 | 3 | makespan_cycles | 833277 | 839542 |
| C CABP++ search | case_088 | 3 | 3 | makespan_cycles | 156816 | 178194 |
| C CABP++ search | case_088 | 4 | 1 | makespan_cycles | 162659 | 171178 |
| C CABP++ search | case_088 | 4 | 2 | makespan_cycles | 157730 | 166021 |
| C CABP++ search | case_088 | 4 | 3 | makespan_cycles | 157729 | 166015 |
| C CABP++ search | case_090 | 1 | 1 | makespan_cycles | 1178363 | 1032100 |
| C CABP++ search | case_090 | 2 | 2 | makespan_cycles | 648571 | 732710 |
| C CABP++ search | case_090 | 2 | 3 | makespan_cycles | 612556 | 674051 |
| C CABP++ search | case_090 | 3 | 2 | makespan_cycles | 548126 | 618955 |
| C CABP++ search | case_090 | 3 | 3 | makespan_cycles | 507275 | 590235 |
| C CABP++ search | case_090 | 4 | 3 | makespan_cycles | 472016 | 469250 |
| C CABP++ search | case_091 | 1 | 2 | makespan_cycles | 9186769 | 9164312 |
| C CABP++ search | case_091 | 1 | 3 | makespan_cycles | 9168820 | 9147593 |
| C CABP++ search | case_091 | 2 | 2 | makespan_cycles | 4598973 | 4600383 |
| C CABP++ search | case_091 | 2 | 3 | makespan_cycles | 4585504 | 4589519 |
| C CABP++ search | case_014 | 1 | 1 | makespan_cycles | 17698626 | 17548084 |
| C CABP++ search | case_091 | 3 | 2 | makespan_cycles | 3074147 | 3078899 |
| C CABP++ search | case_091 | 3 | 3 | makespan_cycles | 3060575 | 3071989 |
| C CABP++ search | case_014 | 2 | 1 | makespan_cycles | 8837096 | 8851950 |
| C CABP++ search | case_091 | 4 | 2 | makespan_cycles | 2330786 | 2337346 |
| C CABP++ search | case_091 | 4 | 3 | makespan_cycles | 2316579 | 2316270 |
| C CABP++ search | case_091 | 5 | 2 | makespan_cycles | 1881007 | 1893654 |
| C CABP++ search | case_091 | 5 | 3 | makespan_cycles | 1874571 | 1874389 |
| C CABP++ search | case_072 | 1 | 1 | makespan_cycles | 23897828 | 23550908 |
| C CABP++ search | case_092 | 3 | 2 | makespan_cycles | 2055275 | 2207674 |
| C CABP++ search | case_092 | 3 | 3 | makespan_cycles | 1590694 | 1762662 |
| C CABP++ search | case_092 | 4 | 2 | makespan_cycles | 1717010 | 1828855 |
| C CABP++ search | case_092 | 4 | 3 | makespan_cycles | 1332755 | 1331093 |
| C CABP++ search | case_087 | 5 | 1 | makespan_cycles | 813996 | 837600 |
| C CABP++ search | case_093 | 5 | 3 | makespan_cycles | 15876 | 15770 |
| C CABP++ search | case_094 | 1 | 1 | makespan_cycles | 94892 | 94242 |
| C CABP++ search | case_094 | 1 | 2 | makespan_cycles | 94892 | 94058 |
| C CABP++ search | case_094 | 1 | 3 | makespan_cycles | 94892 | 94058 |
| C CABP++ search | case_094 | 2 | 1 | makespan_cycles | 45502 | 46626 |
| C CABP++ search | case_094 | 2 | 2 | makespan_cycles | 45262 | 47933 |
| C CABP++ search | case_094 | 2 | 3 | makespan_cycles | 45262 | 47933 |
| C CABP++ search | case_094 | 3 | 1 | makespan_cycles | 31472 | 32060 |
| C CABP++ search | case_092 | 5 | 3 | makespan_cycles | 1124798 | 1124746 |
| C CABP++ search | case_094 | 3 | 3 | makespan_cycles | 31472 | 32345 |
| C CABP++ search | case_094 | 3 | 2 | makespan_cycles | 31472 | 32345 |
| C CABP++ search | case_087 | 4 | 1 | makespan_cycles | 1015829 | 1027276 |
| C CABP++ search | case_096 | 1 | 1 | makespan_cycles | 84194 | 83477 |
| C CABP++ search | case_096 | 1 | 3 | makespan_cycles | 84194 | 83324 |
| C CABP++ search | case_096 | 1 | 2 | makespan_cycles | 84194 | 83324 |
| C CABP++ search | case_096 | 3 | 1 | makespan_cycles | 28322 | 30412 |
| C CABP++ search | case_096 | 3 | 3 | makespan_cycles | 28004 | 30172 |
| C CABP++ search | case_096 | 3 | 2 | makespan_cycles | 28004 | 30172 |
| C CABP++ search | case_096 | 4 | 1 | makespan_cycles | 28150 | 30234 |
| C CABP++ search | case_096 | 4 | 3 | makespan_cycles | 27180 | 30130 |
| C CABP++ search | case_096 | 4 | 2 | makespan_cycles | 27180 | 30130 |
| C CABP++ search | case_096 | 5 | 2 | makespan_cycles | 23961 | 26597 |
| C CABP++ search | case_096 | 5 | 1 | makespan_cycles | 24708 | 27223 |
| C CABP++ search | case_096 | 5 | 3 | makespan_cycles | 23961 | 26597 |
| C CABP++ search | case_097 | 1 | 2 | makespan_cycles | 11491509 | 10771658 |
| C CABP++ search | case_097 | 1 | 3 | makespan_cycles | 11491509 | 10769786 |
| C CABP++ search | case_097 | 1 | 1 | makespan_cycles | 11491509 | 10388085 |
| C CABP++ search | case_097 | 5 | 2 | makespan_cycles | 2129252 | 2148742 |
| C CABP++ search | case_092 | 5 | 1 | makespan_cycles | 1603666 | 1609746 |
| C CABP++ search | case_098 | 1 | 2 | makespan_cycles | 177430 | 177378 |
| C CABP++ search | case_098 | 1 | 3 | makespan_cycles | 177430 | 177378 |
| C CABP++ search | case_098 | 2 | 2 | makespan_cycles | 89756 | 89012 |
| C CABP++ search | case_098 | 2 | 3 | makespan_cycles | 89756 | 89012 |
| C CABP++ search | case_098 | 2 | 1 | makespan_cycles | 90131 | 89756 |
| C CABP++ search | case_098 | 3 | 2 | makespan_cycles | 77651 | 89286 |
| C CABP++ search | case_098 | 3 | 3 | makespan_cycles | 77651 | 89286 |
| C CABP++ search | case_098 | 3 | 1 | makespan_cycles | 78721 | 90200 |
| C CABP++ search | case_098 | 4 | 1 | makespan_cycles | 81829 | 89663 |
| C CABP++ search | case_098 | 4 | 2 | makespan_cycles | 79035 | 87625 |
| C CABP++ search | case_098 | 4 | 3 | makespan_cycles | 79035 | 87625 |
| C CABP++ search | case_098 | 5 | 2 | makespan_cycles | 76713 | 89077 |
| C CABP++ search | case_098 | 5 | 1 | makespan_cycles | 80154 | 91876 |
| C CABP++ search | case_098 | 5 | 3 | makespan_cycles | 76713 | 89077 |
| C CABP++ search | case_097 | 5 | 3 | makespan_cycles | 2127656 | 2147221 |
| C CABP++ search | case_099 | 1 | 3 | makespan_cycles | 1618902 | 1609743 |
| C CABP++ search | case_099 | 1 | 2 | makespan_cycles | 1622999 | 1611214 |
| C CABP++ search | case_097 | 5 | 1 | makespan_cycles | 2104977 | 2107722 |
| C CABP++ search | case_099 | 3 | 2 | makespan_cycles | 539349 | 544296 |
| C CABP++ search | case_099 | 3 | 3 | makespan_cycles | 538740 | 543219 |
| C CABP++ search | case_099 | 4 | 2 | makespan_cycles | 405089 | 410742 |
| C CABP++ search | case_099 | 3 | 1 | makespan_cycles | 539349 | 541024 |
| C CABP++ search | case_099 | 1 | 1 | makespan_cycles | 1622999 | 1608755 |
| C CABP++ search | case_099 | 2 | 1 | makespan_cycles | 805057 | 806295 |
| C CABP++ search | case_100 | 1 | 1 | makespan_cycles | 151223 | 149123 |
| C CABP++ search | case_099 | 4 | 3 | makespan_cycles | 403762 | 407249 |
| C CABP++ search | case_100 | 1 | 3 | makespan_cycles | 151223 | 148851 |
| C CABP++ search | case_100 | 1 | 2 | makespan_cycles | 151223 | 148851 |
| C CABP++ search | case_100 | 2 | 1 | makespan_cycles | 73856 | 77823 |
| C CABP++ search | case_100 | 2 | 2 | makespan_cycles | 73732 | 77823 |
| C CABP++ search | case_100 | 2 | 3 | makespan_cycles | 73732 | 77823 |
| C CABP++ search | case_099 | 5 | 2 | makespan_cycles | 337262 | 345317 |
| C CABP++ search | case_099 | 5 | 3 | makespan_cycles | 327286 | 330538 |
| C CABP++ search | case_099 | 4 | 1 | makespan_cycles | 405089 | 406827 |
| C CABP++ search | case_100 | 3 | 2 | makespan_cycles | 54721 | 72437 |
| C CABP++ search | case_100 | 3 | 1 | makespan_cycles | 55721 | 72691 |
| C CABP++ search | case_100 | 3 | 3 | makespan_cycles | 54721 | 72400 |
| C CABP++ search | case_100 | 4 | 2 | makespan_cycles | 57460 | 67921 |
| C CABP++ search | case_100 | 4 | 1 | makespan_cycles | 57789 | 62971 |
| C CABP++ search | case_100 | 5 | 2 | makespan_cycles | 57548 | 61112 |
| C CABP++ search | case_100 | 4 | 3 | makespan_cycles | 57460 | 67614 |
| C CABP++ search | case_100 | 5 | 3 | makespan_cycles | 57347 | 61112 |
| C CABP++ search | case_100 | 5 | 1 | makespan_cycles | 58041 | 62443 |
| C CABP++ search | case_099 | 5 | 1 | makespan_cycles | 337262 | 341164 |
| C CABP++ search | case_087 | 2 | 1 | makespan_cycles | 1987442 | 1999975 |
| C CABP++ search | case_092 | 1 | 1 | makespan_cycles | 4815554 | 4638968 |
| C CABP++ search | case_087 | 3 | 1 | makespan_cycles | 1341585 | 1350166 |
| C CABP++ search | case_076 | 1 | 1 | makespan_cycles | 6185113 | 6124018 |
| C CABP++ search | case_087 | 1 | 1 | makespan_cycles | 3974071 | 3954109 |
| C CABP++ search | case_091 | 4 | 1 | makespan_cycles | 2313214 | 2323731 |
| C CABP++ search | case_091 | 5 | 1 | makespan_cycles | 1865363 | 1884430 |
| C CABP++ search | case_091 | 3 | 1 | makespan_cycles | 3061801 | 3062023 |
| C CABP++ search | case_091 | 2 | 1 | makespan_cycles | 4566464 | 4575472 |
| C CABP++ search | case_091 | 1 | 1 | makespan_cycles | 9186769 | 9130636 |

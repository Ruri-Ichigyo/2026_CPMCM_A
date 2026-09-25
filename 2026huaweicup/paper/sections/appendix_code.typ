#import "../helpers.typ": *


#heading(numbering: none)[附录 B 核心程序与伪代码]
下列程序说明与伪代码在人工智能工具辅助下整理。工具：OpenAI Codex；型号/版本：待参赛队确认；开发机构：OpenAI；发布日期：待参赛队确认。原始算法程序来源为指定分支的 CABP 目录，未因论文制作修改；论文辅助脚本的前言标明其辅助来源。

*算法 B1：CABP 候选生成*
#raw("输入：官方图 G、核心数 N、初始粒度 q∈{N,2N}\n1. 收缩 COPY 依赖，构建操作权重和张量字节边权。\n2. 调用 PyMetis(seed=0, ufactor=50)，初始分区数不超过操作数。\n3. 若商图有环，按 (level, 原分区) 拆分。\n4. 固定通信热点列表，逐项检查任务数、容量、负载与无环保护。\n5. 估计子图代价，逆拓扑计算 upward rank。\n6. 从就绪集合选择最高 rank 子图，按 EFT 追加到一个核心。\n输出：node_to_subgraph 与 core_schedules。", block:true)

*算法 B2：固定预算评价与配对*
#raw("输入：算例 G、核心数 N\n若 N=1：使用整图方案。\n否则：生成 CABP-N、CABP-2N 和 Topological64。\n分别以 A、B 官方 evaluator 评价候选。\n在各场景可行候选中按 (Makespan, extra, name) 选择。\n取 B 选中计划，在 B+L2 中评价；不重新优化该计划。\n保存候选、所选结果和配对指标。", block:true)

代码入口 `cabp.py` 对应划分与调度，`full_suite.py` 对应批量候选与三问评价，`solve.py` 对应独立求解入口。`official.py` 复用历史目录中的官方附件；Topological64 复用拓扑基准辅助函数。这些依赖不代表使用历史 DNS 主算法。

电子工程中的 `scripts/verify_evidence.py` 从固定证据生成核验表，`scripts/make_figures.py` 生成全部机制图与数据图，`scripts/build_paper.py` 生成正文工作文件与表格。论文数据复算不要求重跑全部昂贵模拟。重新生成历史方案属于另一项检查，不得用新方案结果覆盖正式性能图的数据。

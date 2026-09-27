# 程序来源与辅助声明

本论文伪代码、统计与绘图脚本是在人工智能工具辅助下完成的。工具名称：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；版本发布日期：[待参赛队确认]。

原始 CABP 实现在 `03_implementation/cabp/code/`，固定提交与哈希见论文参考文献与 `04_delivery/paper/data/provenance.json`、`data/source_hashes.json`。早期从 `evidence/` 目录读取的证据源已随工程整理移出（保存在项目同级归档 `../03-2026-CPMCM_superseded_archive_20260927.7z`），当前仓库内的复现路径以 `03_implementation/cabp/` 与 `04_delivery/paper/data/` 为准。

主要入口：cabp.py（候选构造）、full_suite.py（三问批量评价）、solve.py（独立求解）、official.py（官方评估适配）。实际代码片段可从固定源阅读；论文附录 B 给出与之相符的伪代码。旧目录中的官方依赖和 Topological64 辅助函数仅为工具复用。

新增辅助程序全部位于 ../scripts/，开头包含本次 AI 辅助说明。对历史算法程序最初是否及如何使用 AI，应由参赛队核对原始开发记录，不能由本轮代为补造工具版本。

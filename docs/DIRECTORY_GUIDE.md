# 项目目录导航

| 目录 | 用途 | 存放规则 |
| --- | --- | --- |
| `00_problem/` | 官方题面、代码、配置和输入 | 保留原始资料 |
| `01_references/` | 参考论文和竞赛规范 | 文献笔记放入 `docs/references/` |
| `03_implementation/cabp/` | 正式算法与验证结果 | 论文实验以此处结果及对应报告为依据 |
| `03_implementation/cabp_plusplus/` | CABP++ 探索实现 | 本机大体积结果放在 `outputs/`，不入 Git |
| `03_implementation/dns/` | DNS 早期实现 | 保留历史复现依赖 |
| `04_delivery/submission/` | 最终提交快照 | 仅放上传 PDF 和校验文件 |
| `04_delivery/paper/` | 论文编辑工程 | 源码、数据、图表和脚本保持相对路径 |
| `docs/delivery/paper/` | 当前论文说明 | 构建、绘图与证据说明 |
| `02_modeling/` | CABP 建模设计及方案对比 | DNS 早期方案已归档 |
| `docs/archive/paper-history/` | 历次论文审阅和完成报告 | 页数、日期、校验值只代表当时版本 |
| `docs/archive/dns/` | DNS 历史说明及建模材料 | 历史依据，不作为当前任务清单 |
| `99_archive/packages/` | 历史压缩交付包 | 保留原文件，包括已标明的副本 |
| `99_archive/previews/` | 协作者与旧版 PDF 预览 | 不作为提交文件 |

根目录只保留 README、配置及功能目录；`.venv/` 和 `venv_cabp_plus/` 为本地解释器环境，为避免破坏绝对路径保留原位置。根目录 `00–04` 依次对应赛题、参考资料、建模、实现和交付。

新增计划放在 `docs/planned/`，实施中计划放在 `docs/active/`，已完成计划和审阅放入 `docs/archive/`。迁移明细见 [本次整理记录](archive/reorganization/2026-09-27-directory-organization.md)。

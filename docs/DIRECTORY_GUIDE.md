# 论文目录与依赖

论文入口为 `04_delivery/paper/main.typ`。依赖按用途保留：

| 用途 | 必要文件或目录 |
| --- | --- |
| 排版编译 | `sections/`、`helpers.typ`、`generated_tables.typ`、`bibliography.typ`、`assets/`、`figures/`、`data/`、`fonts/` |
| 图表生成 | `scripts/make_scienceplots.py`（统计图）、`scripts/make_ablation_figure.py`（消融图）、`scripts/index_figures.py`（引用与哈希索引）；来源为 `03_implementation/cabp/reports/latest_20260926/` 与论文 `data/` 下核验表 |
| 表格与参考文献维护 | `scripts/build_paper.py`、`scripts/build_references.py` 及对应核验数据 |
| 算法与实验复现 | `03_implementation/cabp/`、`00_problem/official_attachment/` |
| 拓扑基准 | `03_implementation/dns/code/official_dns.py`、`evaluator_wrapper.py` 和 `results/phase0_official/` 中的拓扑、单核结果 |
| 来源与格式依据 | `00_problem/statement.docx`、`01_references/`、`docs/problem/` |
| 建模过程 | `02_modeling/`：DNS、CABP 设计、阶段结果、方案比较及 CABP++ 探索文档 |
| 固定提交 | `04_delivery/submission/` |

`.venv/` 为本地 Python 依赖环境，不入库。字体二进制和实验原始大文件按 `.gitignore` 本地保留。

已移出项目：CABP++ 实现及其环境、DNS 非基准算法与结果、历史归档、旧封皮和依赖旧工程路径的验收/打包脚本。移出文件保存在项目同级的带时间戳恢复目录，未删除；该目录不是论文依赖。

保留原有功能目录名称，避免算法动态导入与来源记录失效。辅助脚本并不意味着全部已重新运行；本次检查范围见根目录 README 的可执行命令。

论文工程保留两份核心论文 PDF：`paper/main.pdf`（当前编译，不入 Git）与 `submission/A26105370025.pdf`（固定提交）。`paper/` 下另有 `paper_preview.pdf`（与 main.pdf 同内容）、`supplementary_results.pdf`（逐例附件）与 `cover_preview.pdf`（封面预览）三份交付 PDF；`paper_preview_final_new.pdf` 为旧版预览，任何脚本都不再生成它。Typst 保留 `main.typ` 及其递归引用的 17 个文件（合计 18 个 `.typ`）；正文插图使用 `figures/svg/` 下的 9 个 SVG，`figures/pdf/`、`figures/png/` 中 12 组副本与未被正文引用的 15 个 SVG 属遗留文件，不参与编译。

# CABP 论文工作工程

本目录是技术草稿，保留待参赛队确认的 AI 字段及原始计划缺失的复现边界。父目录原始 main.typ 未覆盖；original_template.typ 为字节相同副本。论文入口为本目录 main.typ。

## 直接编辑与编译

优先修改 sections/*.typ。数据表在 generated_tables.typ，由核验数据生成；不要手工改实验数值。bibliography.bib 与 bibliography.typ 同源维护。figures/svg 是正文插图（共 9 张）；正文引用关系与 SHA256 见 figures/source/figure_index.json，由 scripts/index_figures.py 重新生成。

要求 Typst CLI 0.15.1；宋体 Songti SC/STSong、黑体 Heiti SC/PingFang SC。其他系统请安装合法可用的对应字体并修改入口字体名，再重新渲染检查；图 SVG 已含路径，不依赖字体文件。

在 paper 目录中使用 Typst CLI：

```bash
typst compile main.typ paper_preview.pdf
typst compile supplementary_results.typ supplementary_results.pdf
typst compile cover.typ cover_preview.pdf
```

`scripts/compile_paper.py` 调用同一个 Typst CLI，并固定 `SOURCE_DATE_EPOCH=1767225600`，使同一源码每次编译得到逐字节相同的 PDF（`FINAL_AUDIT.md` 记录的 SHA256 依赖这一点）：

```bash
python3 scripts/compile_paper.py
```

工作目录选项：`typst compile --input toc=true main.typ working_with_toc.pdf`。正式匿名预览默认不含独立目录，因为官方要求摘要下一页开始正文。

## 重建数据与图表

完整证据复核需保留父目录 evidence/cabp-results-delivery 与 official。paper_editable.zip 仅包含可独立编译的论文工程，不包含数百 MB 的原始图数据/历史目录。完整本地基础工程仍在父目录。另提供 2026huaweicup_paper_project.zip，包含保存表格复算所需的官方数据、固定 CABP 源码和必要旧目录依赖，保留原目录结构；不包含缺失的历史原始计划。

```bash
python3 scripts/verify_evidence.py
python3 scripts/rebuild_data.py              # 从 latest_20260926 重算 data/ 全部数据表（唯一数据来源）
python3 scripts/build_paper.py
python3 scripts/build_references.py
python3 scripts/build_supplement.py
python3 scripts/make_ablation_figure.py --inputs ../../03_implementation/cabp/code/outputs/ablation_paired_20260927
python3 scripts/build_appendix_results.py   # 生成附录 C 逐用例表与候选选择图
python3 scripts/index_figures.py
python3 scripts/compile_paper.py
python3 scripts/check_paper.py
.venv/bin/python scripts/check_pdf.py   # pdfplumber 装在项目 .venv 内
```

`build_paper.py` 只从 `data/` 核验数据重建 `generated_tables.typ`；正文、入口、`helpers.typ`、`cover.typ` 均手工维护，脚本不改写文字。`check_pdf.py` 需要 pdfplumber。`make_scienceplots.py` 与 `make_ablation_figure.py` 需要 matplotlib/numpy，分别由 `reports/latest_20260926/` 与消融运行目录重绘统计图；图内观测值来自核验 CSV/JSON，不来自截图或提示词。

统计复算不执行完整官方模拟。正式图中的结果固定于 GitHub 分支 codex/cabp-results-delivery 的提交 9d457c6e7cf0ec68e82918bfe41f96c1cd673309。本机重新生成的样本结果仅用于复现审计，不得替换正式表。必要旧目录依赖只是官方附件与 Topological64 工具，不是 DNS 主算法。

没有生成依赖缺失历史轨迹的甘特图或缓存时间线。插图现状（2026-09-27 实测）：正文只引用 `figures/svg/` 下的 9 个 SVG，索引见 `figures/source/figure_index.json`（`scripts/index_figures.py` 生成，含引用分章与 SHA256）；`figures/source/scienceplots_manifest.json` 记录统计图来源与包版本。旧版机制图（drawio 源、12 张导出图 pdf/png、12 张 `fig01_*`–`figS2_*` SVG、`fig_p3_*` 3 张）与未纳入 `main.typ` 的分章片段（`appendix_d`、`appendix_statistics`）已移出工程，保存在项目同级归档 `../03-2026-CPMCM_superseded_archive_20260927.7z`，未删除。

## 本轮交付

- paper_preview.pdf：匿名技术草稿，摘要、9 章、24 条参考文献及 3 个附录。
- supplementary_results.pdf：15 页逐例结果，500 行汇列 1500 条三问记录。
- cover_preview.pdf：1 页单独填写预览，身份信息为空；官方原 Word 封面仍为最终核对依据。
- 正文插图 9 张（图 1–10 编号，其中图 4 为文字框无文件），全部为矢量 SVG；另有 15 张未被正文引用的遗留 SVG 与 12 组 PDF/PNG 历史副本（见 `figure_plan.md`）。
- draft_review.md：PARTIAL 段落、全部图表数字来源和内容风险检查。
- AI_REVISION_CHECKLIST.md：仍需参赛者理解、改写和确认的具体事项。
- FINAL_AUDIT.md：分项检查及未完成事项，不作全局提交就绪认证。
- 正式提交快照：`../submission/A26105370025.pdf`（54 页，含身份封面），MD5 `57163d37da89770a78cc6fc0ef44b869`；由 `scripts/build_submission.py` 按固定 `SOURCE_DATE_EPOCH` 重出并重算同名校验文件。

## 正式提交前

依据已读取的官方上传手册，最终论文文件名及附件名需要结合真实队号确定（A+队号.pdf / A+队号.rar），PDF 的 MD5 应在最后一次修改后计算，上传后避免改动与已交哈希不一致；附件要求 50 MB 以内。这里的可编辑 ZIP 是工作交付，不冒充竞赛要求的 RAR，不含队号，也未进行系统上传。最终格式、封面和 AI 使用说明请按提供的官方文件人工核对。

需补证而非文字修改可解决的问题：历史原始计划和 result.gz 缺失、部分本机计划与历史记录差异未定位。全量组件配对消融已补齐：见 `03_implementation/cabp/code/outputs/ablation_paired_20260927/ABLATION_REPORT.md`（该运行目录被 .gitignore 排除；随仓库提交的是 `03_implementation/cabp/reports/ablation_20260927/` 报告副本，以及由此生成的 `generated_ablation_table.typ` 与 `figures/svg/fig_stat_ablation.svg`），命令为 `03_implementation/cabp/code/run_ablation_v2.py`。其余限制不阻止技术草稿交付，但不应升级为“全部独立复现”。

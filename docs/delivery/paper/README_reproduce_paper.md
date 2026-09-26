# 论文构建与提交文件

## 编译

使用 Typst 0.15.1，在仓库根目录执行：

```bash
cd 04_delivery/paper
sh fonts/fetch.sh
python3 scripts/compile_paper.py
```

仅生成 `main.pdf`，不再生成封皮、目录版和其他预览副本。脚本不修改固定提交文件。正文位于 `sections/`，正式封皮由 `main.typ` 生成。

## 图表和数据维护

```bash
python3 -m pip install matplotlib numpy SciencePlots
python3 scripts/make_figures.py
```

在论文目录执行。图表使用 `data/` 内已保存的统计以及 `03_implementation/cabp/` 的校准、合并审计数据，不会重跑全量实验。重绘会覆盖生成的图表，请在编译后检查版式。

`build_references.py` 按正文初引顺序生成参考文献；`build_paper.py` 默认更新自动表格，不应使用 `--regenerate-text` 覆盖人工修改的正文。逐例结果保留在 `data/per_case_verified.csv`，不再维护独立补充 PDF。

## 固定提交快照

- [A26105370025.pdf](../../../04_delivery/submission/A26105370025.pdf)
- [MD5 校验文件](../../../04_delivery/submission/A26105370025.md5)

```bash
cd 04_delivery/submission  # 从仓库根目录执行
md5sum -c A26105370025.md5
```

提交快照为 50 页，MD5 为 `baf77f444f685c1b56fa37a8438ccf66`，即当前 `main.pdf` 的逐字节副本（固定 `SOURCE_DATE_EPOCH` 编译）。重出快照与重算 MD5 用 `python3 scripts/build_submission.py`；此后修改源码不会自动更新快照。

## 证据边界

实验依据见 [结果报告](../../implementation/cabp/reports/RESULTS_REPORT.md) 和 [证据矩阵](claims_evidence_matrix.md)。依赖旧 evidence 路径和三 PDF 规则的验收、抽查及打包脚本已移出工程；本次编译与文件校验不代表重跑 1,500 组实验或重新审核论文结论。

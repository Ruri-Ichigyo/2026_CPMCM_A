# 论文构建与提交文件

## 文件入口

- [提交版 PDF](../../../04_delivery/submission/A26105370025.pdf) 与 [MD5](../../../04_delivery/submission/A26105370025.md5)：固定提交快照。
- [main.typ](../../../04_delivery/paper/main.typ)：当前论文入口，含封皮；正文在同目录 `sections/`。
- `figures/` 存放插图，`data/` 存放核验数据，`scripts/` 存放生成和检查脚本，`fonts/` 存放字体下载脚本与本地字体。

## 直接编译

在仓库根目录执行（Typst 0.15.1）：

```bash
cd 04_delivery/paper
sh fonts/fetch.sh
typst compile --font-path fonts --ignore-system-fonts main.typ main.pdf
```

`main.pdf` 为本地输出；编译不会替换 `submission/` 中的固定 PDF。核对新版本后如需替换提交文件，应重新计算 MD5。

## 提交文件校验

```bash
cd 04_delivery/submission
md5sum -c A26105370025.md5
```

现有提交版为 63 页，MD5 为 `02af007688c8ee53c215259150d6f426`。仅首页包含学校、队号和队员信息。

## 数据与历史说明

实验统计入口见 [CABP 结果报告](../../implementation/cabp/reports/RESULTS_REPORT.md)。图表生成需要 matplotlib、numpy 和 SciencePlots；机制图与数据图的设计见 [学术图表设计](ACADEMIC_FIGURE_DESIGN.md)。

部分辅助脚本仍采用旧工程的 evidence 路径和三 PDF 检查规则，不能作为当前工程的一键验收命令。其原始说明保存在 [历史构建记录](../../archive/paper-history/README_reproduce_paper_legacy.md)。`cover.typ` 是旧简化封皮辅助文件，正式封皮由 `main.typ` 生成；`supplementary_results.typ` 保留独立补充结果入口。

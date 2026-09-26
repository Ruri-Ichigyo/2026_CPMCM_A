# 文档索引

除项目根目录的 [`README.md`](../README.md) 外，项目 Markdown 文档均集中在本目录。代码、实验结果、官方输入、图表和论文源文件保留在原有功能目录，文档通过相对路径引用它们。

[完整目录导航与存放规则](DIRECTORY_GUIDE.md)

## 从这里开始

| 目的 | 文档 |
| --- | --- |
| 了解最终方案和复现实验 | [`implementation/cabp/overview.md`](implementation/cabp/overview.md) |
| 查看运行、恢复与结果重建命令 | [`implementation/cabp/run-and-delivery.md`](implementation/cabp/run-and-delivery.md) |
| 查看全量实验结果与限制 | [`implementation/cabp/reports/RESULTS_REPORT.md`](implementation/cabp/reports/RESULTS_REPORT.md) |
| 编译和核验论文 | [`delivery/paper/README_reproduce_paper.md`](delivery/paper/README_reproduce_paper.md) |
| 查看历史论文审阅 | [`archive/paper-history/FINAL_AUDIT.md`](archive/paper-history/FINAL_AUDIT.md) |
| 查看历史论文优化记录 | [`archive/paper-history/optimization_summary.md`](archive/paper-history/optimization_summary.md) |

## 目录说明

```text
docs/
├── problem/                 # 题面附件中的算法说明
├── references/              # 文献笔记、参考文献与验证记录
├── modeling/                # CABP 建模设计和方案比较
├── implementation/          # 当前 CABP 实现、实验报告和运行说明
├── delivery/                # 当前论文构建、图表与证据说明
├── archive/                 # DNS、CABP++、重构和历史工程记录
├── active/                  # 正在进行的计划或审阅
├── planned/                 # 尚未开始的计划
├── codereview/              # 正在进行的代码审阅
└── templates/               # 计划与代码审阅模板
```

`archive/cabp-plusplus/` 记录了未纳入最终方案的 CABP++ 探索；`archive/dns/` 保存早期 DNS 实验。它们是历史依据，不应替代 `implementation/cabp/` 中的最终结果。

## 计划与审阅生命周期

主题文档按上述目录存放；实施计划和代码审阅使用生命周期目录管理：

| 状态 | 位置 |
| --- | --- |
| 未开始的计划 | `planned/` |
| 正在实施的计划 | `active/` |
| 正在进行的代码审阅 | `codereview/` |
| 已完成的计划或审阅 | `archive/plans/` 或 `archive/codereview/` |

计划和审阅文件使用 `YYYY-MM-DD-<kebab-case-description>.md` 命名，并在头部声明 `Status`、创建日期、完成日期和 PR。当前没有待归类的计划或审阅文档。

## 文档维护规则

- 新建 Markdown 文档放入与主题对应的 `docs/` 子目录；根目录只保留项目入口 `README.md`。
- 实验数据、代码和论文源文件发生变化时，同步更新对应的实现或交付文档。
- 已完成或已否决的工作移入 `archive/`，并保留其当时结论与日期。
- 新的实施计划和代码审阅分别使用 [`templates/plan.md`](templates/plan.md) 与 [`templates/codereview.md`](templates/codereview.md)，完成后归档到 `archive/plans/` 或 `archive/codereview/`。

## 论文绘图说明

- [学术图表设计](delivery/paper/ACADEMIC_FIGURE_DESIGN.md)
- [AI 绘图提示词](delivery/paper/AI_DRAWING_PROMPTS.md)

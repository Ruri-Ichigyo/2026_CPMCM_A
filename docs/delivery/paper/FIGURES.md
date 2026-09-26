# 论文图表清单

正文与附录的 16 张插图统一放在 `04_delivery/paper/figures/svg/`，正文直接引用 SVG。`source/` 保留两张机制图的 draw.io 文件、生成溯源表及当前插图索引。

## 本次版本选择

- 粒度示意图采用 `fig_ga.svg`，去除错误标签并整理文字位置；曲线仅为定性示意。
- 单候选算法流程采用 `fig_flowchart.svg`，按实现将无环修复改为“按（层号、原分区）归组”，说明调度条带并非实测轨迹。
- 保留 `fig01_hardware.svg`：新硬件图把题目场景改写成批处理、流水线与模型切分，不能直接用于本文。
- 保留现有固定实验统计图：独立的 `fig_p1_speedup_final.svg`、`fig_p1_p2_speedup.svg` 数据口径与正文核验汇总不同，未用于替换。
- 附录 D 四张图保持原数据，仅调整目录引用。

## 生成与维护

`make_figures.py` 更新原有十张机制/统计图，仅输出 SVG；新版粒度图和流程图属于直接维护的 SVG，不会被旧生成逻辑覆盖。附录 D 的四张 SVG 保留现有版本。

`figures/source/figure_manifest.json` 记录脚本生成图的来源；`paper_figure_index.json` 列出全部当前引用及整理时的 SHA-256。图表修改后需重新核对正文口径并更新索引。

未采用旧图、PNG 副本和被替换的 draw.io 已备份到项目同级恢复目录，不属于当前论文编译依赖。正文更新后重新编译 `main.pdf`；固定提交 PDF 保持原样。

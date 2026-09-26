# CABP 编程阶段交付

**状态：已完成全量官方验证。** 对 case_001～case_100，覆盖 1～5 核和三道问题，共 1500 份最终成绩。固定候选阶段产生 3100 条候选评分记录，全部成功；12 项结构与官方接口测试通过。

## 主要结果

相对同核拓扑 64 操作分块基准，固定预算三候选（N 分区、2N 分区、拓扑基准）按官方 makespan 选优后的平均耗时降低：

| 核数 | 问题一 | 问题二 |
|---:|---:|---:|
| 2 | 26.895% | 23.478% |
| 3 | 36.919% | 33.820% |
| 4 | 42.567% | 39.146% |
| 5 | 45.740% | 42.401% |

这是含拓扑兜底候选的选优成绩，不构成单次 CABP 启发式的性能保证。单候选的胜负、流量和耗时记录见 [`candidate_scores.csv`](../../../03_implementation/cabp/reports/candidate_scores.csv) 与 [`candidate_aggregate.json`](../../../03_implementation/cabp/reports/candidate_aggregate.json)。

问题三将问题二获选方案原样用于 FIFO L2 对照。100 图平均 L2 加速比随核数为 1.0086～1.0220 倍；2、3、4、5 核分别有 1、2、2、0 个算例变慢。完整指标见结果报告。

## 文件索引

- [`reports/RESULTS_REPORT.md`](reports/RESULTS_REPORT.md)：分校准集、验证集和全 100 图的结果、限制与复现说明。
- [`all_cases.csv`](../../../03_implementation/cabp/reports/all_cases.csv)：全部 1500 条最终结果。
- [`candidate_scores.csv`](../../../03_implementation/cabp/reports/candidate_scores.csv)：全部 3100 条候选评分。
- [`candidate_aggregate.json`](../../../03_implementation/cabp/reports/candidate_aggregate.json)：单候选汇总。
- [`final_audit.json`](../../../03_implementation/cabp/reports/final_audit.json)：原始仓库文件、结果数量和绘图数据核查。
- [`merge_audit.json`](../../../03_implementation/cabp/reports/merge_audit.json)：热点合并接受及拒绝原因。
- [`figures/`](../../../03_implementation/cabp/figures/)：六张论文可用的矢量数据图；PNG 为预览。
- [`run-and-delivery.md`](run-and-delivery.md)：环境、运行和复现说明。
- `code/`：算法、评估、全量验证、报告生成及测试代码。

计划、候选配置、完整官方逐任务 gzip 时间线都保存在执行机完整交付包中。为控制 Git 仓库体积，这些逐任务明细没有作为 Git 对象提交；此分支保留全部逐例最终指标与候选成绩。完整交付包 SHA-256：`f28fde1901cb4ab48b63db26960a0774b070a3e6e9750b138ef87f37df5edd15`（文件名：`CABP_完整编程交付.zip`）。

## 快速复现

在 `03_implementation/cabp/` 目录安装好 `requirements.txt` 依赖后：

```bash
python -m unittest discover -s code -p "test_*.py" -v
python code/build_results.py
python code/audit_delivery.py
```

程序依据官方附件 `00_problem/official_attachment/`（相对代码目录为 `../../00_problem/official_attachment/`）读取图数据和参数。完整 100 图重跑使用 [`run-and-delivery.md`](run-and-delivery.md) 中的命令，耗时取决于运行设备。

实现、结果分析及图表明确记录了工具辅助情况；论文引用性能数字时请依据结果报告，不使用建模阶段尚未验证的预期值。

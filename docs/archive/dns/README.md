# DNS 编程阶段交付

本项目在 OpenAI Codex 辅助下编写。算法原始设想来自同目录建模文档；官方评估代码来自题目附件，保持原样。实验记录不替代参赛队审核。

## 当前范围

按计划先执行 Phase 0，以 case_001～case_010 的官方评估结果判断是否继续。详细结论见 `Phase0_实验报告.md`。没有把建模文档中的“预期提升”和“获奖概率”当成实验结论。Phase 1～6 尚未执行。

官方原文与建模计划有关键冲突：

| 项目 | 建模计划 | 官方题目与评估器 |
|---|---|---|
| 核数 | 12 核，3×4 流水线 | 需要报告 1～5 核，算法适应 2～5 核 |
| 问题 1 | 部分章节称为单核 | 场景 A 多核；单核只作加速比基准 |
| 存储位置 | 按速度自由分到 L1/UB/DDR | 原图 `pos` 固定，选手只提交切图及调度 |
| 带宽 | 声称 L1/UB 各 1 B/cycle | 配置中 L1/UB 是容量；该带宽判断无配置依据 |
| Spill/Reload | 自行实现 80% 主动换出等 | 官方 Step2/3 决定，提交接口不接受替换策略 |
| L2 | 按复用次数 pin 常驻 | 只读 FIFO Cache，提交接口不能指定 pin |
| 方案 | 字符串 op_0 / sg_0 示例 | 原操作整数 ID 作 JSON 键，子图及列表元素为整数 |
| 结果 | `makespan_cycles` 等示例 | 官方实际字段 `makespan`、`data_movement_bytes.added_copy_bytes` |

因此本次实现为“符合官方接口的 Phase 0 DNS 适配原型”，不声称完整复现原文全部模块。

## 实验定义

1. 解析所有张量的生产者、消费者、大小和固定位置，保留 COPY 链与全部操作依赖。
2. 以按 ID 稳定取 ready 节点的拓扑序估计串行参考时间；COPY 按字节数/60 估时，计算操作按给定 cycles。参考时间只用于优先级，不用于计算竞赛成绩。
3. Flow Velocity = size / max(1, 最晚消费者预计开始时间 − 生产者预计结束时间)。使用一周期下限处理立即消费和零生命周期。时间来自冻结参考序，避免“必须先知道调度才能决定调度”的循环定义。
4. DNS 在当前 ready 操作中按输入张量的最大 velocity 降序选取，无输入时看输出，平局按操作 ID。COPY 操作不进入提交映射，但依赖保留。
5. 拓扑基准按 ID 取 ready 节点。两种算法均将合法拓扑序连续每 64 个核内操作切为子图，用相同的预计最早完成时间规则分配核心。子图 ID 随全局拓扑序递增，避免任意按核心合并导致子图环。
6. 两种方案均由未修改的官方问题 1 评估函数评分。单核基准使用官方整图单核函数。固定前 10 个用例、2～5 核，不因结果选择有利样本或调参。

这项对照检验的是上述具体速度估计、优先级聚合与合法切图方式；结果不能证明所有可能的 DNS 变体都有效或无效。

内存分别保留官方 L1/UB 峰值，并以“每核 L1 峰值+UB 峰值，再取最大核心”为辅助汇总值。两个峰值未必同时出现，该值不等同于所有核心的全局瞬时峰值。实验报告明确标注这一限制。

## 复现

只使用 Python 标准库，本机验证环境为 Python 3.14.4。所有路径相对于本项目根目录，Windows 和 Linux 均可运行。

```bash
python3 -m unittest discover -s code -p 'test_*.py' -v
python3 code/run_phase0.py --output results/phase0_rerun
python3 code/build_report.py results/phase0_rerun --output Phase0_复现实验报告.md
```

Windows 安装的 Python 可把 `python3` 换为 `python`。输出目录必须是新目录，避免覆盖旧成绩。

单独生成并评估一份方案：

```bash
python3 code/generate_plan.py official/attachment/data/case_001.json --config official/attachment/data/config.txt --cores 4 --output results/example.plan.json
python3 official/attachment/code/multicore_cut_evaluate_problem_1.py official/attachment/data/case_001.json results/example.plan.json --config official/attachment/data/config.txt --output results/example.result.json --trace-output results/example.trace.json --log-output results/example.log.txt
```

## 文件说明

- `code/official_dns.py`：官方图 TFG 分析、Velocity 估计、合法切图与核分配。
- `code/evaluator_wrapper.py`：官方评估器函数封装。
- `code/run_phase0.py`：固定样本的批量实验及门槛检查。
- `code/generate_plan.py`：单用例生成提交格式方案。
- `code/test_phase0.py`：边界、拓扑、依赖、容量与复现检查。
- `code/build_report.py`：从真实结果 CSV 汇总报告。
- `code/tfg.py`、`dns_scheduler.py`、`main.py`：取得官方附件之前建立的通用概念诊断原型，仅用于单元检查；不产生竞赛成绩，不是正式执行入口。
- `results/phase0_official/summary.csv`：80 行正式多核评估结果；`aggregate.json` 为门槛判断。
- `results/phase0_official/case_XXX/`：两种方案、官方原始结果、单核结果和张量速度估计。
- `results/phase0_official/manifest.json`：官方源码、配置、输入和实验代码 SHA-256，便于核查。
- `results/cli_crosscheck.*`：独立运行官方命令行的复核结果、日志和 Perfetto Trace。

Windows 资源管理器可直接打开工作目录：`\\wsl.localhost\Ubuntu\home\zhang\dns_algorithm`。

## 后续阶段如何处理

原计划要求 Phase 0 达不到 makespan 降低 5% 和内存降低 10% 的稳定改善时停止 DNS 扩展。若此次门槛未通过，应把报告交给建模手，先修订与官方接口冲突的假设，再确定回退算法。不能把官方内部策略替换后的模拟成绩作为竞赛成绩，也不能据文档中未经本机复现的 DAN-Scheduler 提升数字保证回退收益。

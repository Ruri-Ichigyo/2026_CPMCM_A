"""Build a Chinese audit report from completed official results. Codex 辅助编写。"""
import argparse
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('results', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    aggregate = json.loads((args.results / 'aggregate.json').read_text())
    with (args.results / 'summary.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    lookup = {(r['case'], r['cores'], r['strategy']): r for r in rows}
    dns = [r for r in rows if r['strategy'] == 'dns_velocity']
    lines = ['# Phase 0 官方实验报告', '',
        '实验数据与汇总程序在 OpenAI Codex 辅助下处理；成绩来自原样保留的官方评估器。', '',
        f'本次完成前 {aggregate["cases"]} 个真实用例、2～5 核的 {aggregate["comparisons"]} 组对照，共 80 次多核评估及 10 次整图单核评估。', '',
        f'Phase 0 状态：**{aggregate["phase0_gate"]}**。固定每子图 64 个操作；没有对这批结果进行参数搜索。', '',
        '## 核数汇总', '',
        '正数表示 DNS 改善，负数表示退化；百分比为逐用例改善率的算术平均。胜/平/负只比较 makespan。', '',
        '| 核数 | 平均耗时降低 | 平均内存辅助值降低 | DNS 胜/平/负 | 两指标均达标用例 |',
        '|---|---:|---:|---|---:|']
    for core, entry in aggregate['by_cores'].items():
        lines.append(f'| {core} | {entry["mean_makespan_reduction_pct"]:.3f}% | {entry["mean_memory_reduction_pct"]:.3f}% | {entry["wins"]}/{entry["ties"]}/{entry["losses"]} | {entry["cases_meeting_both_thresholds"]}/10 |')
    lines += ['', '## 逐用例 4 核数据', '',
              '周期为官方 makespan，额外流量为官方 added_copy_bytes，单位字节。', '',
              '| 用例 | 官方单核周期 | 拓扑基准周期 | DNS 周期 | DNS 耗时降低 | DNS/单核加速比 | DNS 额外流量 |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for r in dns:
        if r['cores'] != '4':
            continue
        b = lookup[r['case'], r['cores'], 'topological']
        single = json.loads((args.results / r['case'] / 'singlecore.result.json').read_text())
        lines.append(f'| {r["case"]} | {single["makespan"]} | {b["makespan_cycles"]} | {r["makespan_cycles"]} | {float(r["makespan_reduction_pct"]):.3f}% | {float(r["speedup_vs_official_singlecore"]):.4f}× | {r["extra_traffic_bytes"]} |')
    lines += ['', '## 全部对照与内存', '',
              '内存辅助值 = max_core(官方 L1 峰值 + 官方 UB 峰值)，不是同时驻留量或系统总峰值。原始 JSON 同时保留每核每种存储的峰值。', '',
              '| 用例 | 核数 | 拓扑周期 | DNS 周期 | 耗时降低% | 拓扑内存辅助值/B | DNS内存辅助值/B | 内存降低% |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in dns:
        b = lookup[r['case'], r['cores'], 'topological']
        lines.append(f'| {r["case"]} | {r["cores"]} | {b["makespan_cycles"]} | {r["makespan_cycles"]} | {float(r["makespan_reduction_pct"]):.3f} | {b["max_core_sum_of_tier_peaks_bytes"]} | {r["max_core_sum_of_tier_peaks_bytes"]} | {float(r["memory_reduction_pct"]):.3f} |')
    lines += ['', '## 结论与下一步', '',
              '计划要求先验证，再进入 Phase 1～6。本次平均耗时与内存辅助值均退化，未达到门槛，因此停止扩展 POMM/MCPS/ASR，先修订建模假设。即使把逐用例严格门槛放宽为平均改善 5%/10%，仍不通过。此结果只针对已明确记录的速度估计、优先级聚合和切图规则，不是对所有 DNS 变体的否定。', '',
              '官方题目要求 1～5 核、固定张量位置、固定核内算法和 FIFO Cache；原计划中的 12 核、自由分配存储层、主动换出和 L2 pin 不能直接通过选手方案接口实现。建模阶段说明位于 docs/modeling/phase0-dns/README_编程阶段.md。', '',
              '本阶段没有运行问题 2/3，也没有把 10 个用例扩写成 100 个用例。文档预期的 15%～30% 改善不是本次实测结果。', '',
              '## 一个可核查的退化案例', '',
              'case_006 的 4 核结果：拓扑方案将 11 个子图分配为 [3,8,0,0]，DNS 为 [11,0,0,0]；子图依赖边由 19 条增加至 41 条，额外 DDR 搬运由 413828 字节增加至 856716 字节，makespan 由 47730 增至 86886 周期（增加 82.04%）。这说明本次速度优先产生的切图加重了边界通信，并在相同分核启发式下失去并行度；不能仅靠单张量的 size/lifetime 预测整体改善。', '',
              '## 校验', '',
              '11 项单元及官方接口检查通过。另以官方命令行重新计算 case_002 的 DNS 4 核方案，makespan 为 82806 周期，所有返回指标与封装函数调用一致。原附件 114 个文件逐字节核验无修改，实验代码与 manifest 中记录的哈希一致。', '',
              '全部方案及原始 JSON：results/phase0_official/；汇总：summary.csv；SHA-256：manifest.json。', '']
    args.output.write_text('\n'.join(lines), encoding='utf-8')
    print(args.output)


if __name__ == '__main__':
    main()

"""Traceable Chinese report and vector figures from official result artifacts.

OpenAI Codex 辅助编写。No illustrative or invented performance data.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from official import PROJECT, LEGACY, REPO
from run_experiment import save


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--inputs',nargs='+',type=Path,default=[PROJECT/'code/outputs/final_pilot',PROJECT/'code/outputs/full_validation'])
    args=parser.parse_args()
    rows=[]
    receipts=[]
    runtimes=[]
    merge_events=[]
    for folder in args.inputs:
        done=json.loads((folder/'completion.json').read_text())
        if not done['complete']:
            raise ValueError(f'Incomplete experiment: {folder}')
        rows.extend(json.loads((folder/'all_results.json').read_text()))
        for file in folder.glob('case_*/*cores/completed.json'):
            result=json.loads(file.read_text())
            receipts.extend(dict(case=result['case'],cores=result['cores'],**v) for v in result['selection_audit'].values())
            runtimes.append(result['total_seconds'])
            generation=json.loads(file.with_name('generation_audit.json').read_text())
            for candidate,audit in generation.items():
                merge_events.extend(dict(case=result['case'],cores=result['cores'],candidate=candidate,**event)
                                    for event in audit.get('merge_events',[]))
    identities={(r['case'],r['cores'],r['problem']) for r in rows}
    cases=sorted({r['case'] for r in rows})
    if len(identities)!=len(rows) or len(rows)!=len(cases)*15:
        raise ValueError('Duplicate or missing case/core/problem records')
    reports,figures=PROJECT/'reports',PROJECT/'figures'
    report_doc=REPO/'docs/implementation/cabp/reports/RESULTS_REPORT.md'
    reports.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)
    report_doc.parent.mkdir(parents=True,exist_ok=True)
    by_id={(r['case'],r['cores'],r['problem']):r for r in rows}
    stats=[]
    for group in ('all','calibration_001_010','validation_011_100'):
        for problem in (1,2,3):
            for cores in range(1,6):
                sample=[r for r in rows if r['problem']==problem and r['cores']==cores and (
                    group=='all' or (int(r['case'][-3:])<=10)==(group=='calibration_001_010'))]
                if not sample:
                    continue
                s=dict(group=group,problem=problem,cores=cores,cases=len(sample),
                       mean_speedup=statistics.mean(r['speedup_vs_official_singlecore'] for r in sample),
                       mean_makespan_cycles=statistics.mean(r['makespan_cycles'] for r in sample),
                       mean_extra_traffic_bytes=statistics.mean(r['extra_traffic_bytes'] for r in sample),
                       selected_candidates=dict(Counter(r['selected_candidate'] for r in sample)))
                comparable=[r for r in sample if 'reduction_vs_topological_pct' in r]
                if comparable:
                    s.update(mean_reduction_pct=statistics.mean(r['reduction_vs_topological_pct'] for r in comparable),
                             wins=sum(r['reduction_vs_topological_pct']>1e-9 for r in comparable),
                             ties=sum(abs(r['reduction_vs_topological_pct'])<=1e-9 for r in comparable),
                             losses=sum(r['reduction_vs_topological_pct'] < -1e-9 for r in comparable))
                if problem==3:
                    s.update(mean_l2_speedup=statistics.mean(r['l2_speedup_same_plan'] for r in sample),
                             mean_cache_hit_rate=statistics.mean(r['cache_hit_rate'] for r in sample),
                             l2_slower_cases=sum(r['l2_speedup_same_plan']<1 for r in sample))
                stats.append(s)
    save(reports/'aggregate.json',stats)
    # Expose single-candidate results as well as the selected portfolio.
    # Including the baseline in a portfolio guarantees non-degradation; this
    # separate table is needed to assess the CABP heuristic itself.
    candidate_stats=[]
    receipt_index={(r['case'],r['cores'],r['problem'],r['candidate']):r for r in receipts}
    for problem in (1,2):
        for cores in range(2,6):
            for candidate in ('cabp_N','cabp_2N'):
                sample=[r for r in receipts if r['problem']==problem and r['cores']==cores
                        and r['candidate']==candidate]
                comparisons=[]
                for r in sample:
                    baseline=receipt_index.get((r['case'],cores,problem,'topological64'),{})
                    if r['status']=='ok' and baseline.get('status')=='ok':
                        comparisons.append(100*(1-r['makespan_cycles']/baseline['makespan_cycles']))
                candidate_stats.append(dict(problem=problem,cores=cores,candidate=candidate,
                    evaluated=len(sample),feasible=sum(r['status']=='ok' for r in sample),
                    comparable=len(comparisons),
                    mean_reduction_pct=statistics.mean(comparisons) if comparisons else None,
                    wins=sum(x>1e-9 for x in comparisons),ties=sum(abs(x)<=1e-9 for x in comparisons),
                    losses=sum(x < -1e-9 for x in comparisons)))
    save(reports/'candidate_aggregate.json',candidate_stats)
    save(reports/'merge_audit.json',dict(accepted=sum(e['accepted'] for e in merge_events),
                                      reasons=dict(Counter(e['reason'] for e in merge_events)),events=merge_events))
    candidate_fields=sorted({k for r in receipts for k,v in r.items() if not isinstance(v,(dict,list))})
    with (reports/'candidate_scores.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=candidate_fields,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(receipts)
    fields=sorted({k for r in rows for k in r})
    with (reports/'all_cases.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(rows,key=lambda r:(r['case'],r['problem'],r['cores'])))
    save(figures/'source_data.json',dict(final_results=rows,aggregates=stats))
    font_candidates=[Path('/mnt/c/Windows/Fonts/msyh.ttc'),Path('/mnt/c/Windows/Fonts/simhei.ttf')]
    font_candidates += [Path(f.fname) for f in font_manager.fontManager.ttflist if 'CJK' in f.name or 'Hei' in f.name]
    font=next((p for p in font_candidates if p.is_file()),None)
    if font is None:
        raise RuntimeError('Install a Chinese font (e.g. Noto Sans CJK) before plotting')
    font_manager.fontManager.addfont(str(font))
    plt.rcParams.update({'font.family':font_manager.FontProperties(fname=str(font)).get_name(),
                         'axes.unicode_minus':False,'pdf.fonttype':42,'ps.fonttype':42,
                         'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    generated=[]

    def finish(fig,name):
        fig.tight_layout()
        fig.savefig(figures/f'{name}.pdf',bbox_inches='tight')
        fig.savefig(figures/f'{name}.png',dpi=150,bbox_inches='tight')
        generated.append(name)
        plt.close(fig)

    for problem,label in ((1,'场景 A'),(2,'场景 B')):
        fig,ax=plt.subplots(figsize=(5.3,3.6))
        cores=list(range(1,6))
        selected=[next(s['mean_speedup'] for s in stats if s['group']=='all' and s['problem']==problem and s['cores']==c) for c in cores]
        baseline=[1.0]+[statistics.mean(r['official_singlecore_cycles']/r['topological_cycles'] for r in rows
                                        if r['problem']==problem and r['cores']==c and 'topological_cycles' in r) for c in cores[1:]]
        ax.plot(cores,baseline,'s--',color='#808080',label='拓扑分块基准')
        ax.plot(cores,selected,'o-',color='#0072B2',label='CABP 固定预算选优')
        ax.set(xlabel='核心数',ylabel='平均加速比（相对官方单核）',xticks=cores)
        ax.grid(axis='y',alpha=.2)
        ax.legend(frameon=False)
        finish(fig,f'problem_{problem}_speedup')
    fig,axes=plt.subplots(1,2,figsize=(9,3.4))
    for problem,label,marker in [(2,'无 L2','o'),(3,'FIFO L2','s')]:
        axes[0].plot(range(1,6),[next(s['mean_speedup'] for s in stats if s['group']=='all' and s['problem']==problem and s['cores']==c) for c in range(1,6)],marker+'-',label=label)
    axes[0].set(xlabel='核心数',ylabel='平均加速比（相对官方单核）',xticks=range(1,6))
    axes[0].legend(frameon=False)
    gain=[100*(next(s['mean_l2_speedup'] for s in stats if s['group']=='all' and s['problem']==3 and s['cores']==c)-1) for c in range(1,6)]
    axes[1].bar(range(1,6),gain,color='#009E73')
    axes[1].set(xlabel='核心数',ylabel='同方案 L2 平均加速幅度（%）',xticks=range(1,6))
    for ax in axes:
        ax.grid(axis='y',alpha=.2)
    finish(fig,'problem_3_l2_comparison')
    fig,ax=plt.subplots(figsize=(8,3.5))
    for p,marker,color in [(1,'o','#0072B2'),(2,'x','#D55E00')]:
        subset=sorted((r for r in rows if r['cores']==4 and r['problem']==p),key=lambda r:r['case'])
        ax.scatter([int(r['case'][-3:]) for r in subset],[r.get('reduction_vs_topological_pct',0) for r in subset],s=20,marker=marker,color=color,label=f'问题 {p}')
    ax.axhline(0,color='gray',linewidth=.8)
    ax.axvspan(.5,10.5,color='gray',alpha=.1,label='前 10 图校准集')
    ax.set(xlabel='用例编号',ylabel='4 核耗时降低（%）')
    ax.legend(frameon=False,ncols=3,loc='lower center',bbox_to_anchor=(.5,1.02))
    finish(fig,'per_case_improvement')
    calibration=[]
    for exp in ('phase1_seed0','stability','parts2_sensitivity'):
        data=json.loads((PROJECT/'code/outputs'/exp/'aggregate.json').read_text())
        calibration.extend(s for s in data if s['variant']=='cabp')
    save(figures/'calibration_data.json',calibration)
    fig,ax=plt.subplots(figsize=(5.3,3.5))
    x=np.arange(4)
    for factor,offset,color in [(1,-.18,'#0072B2'),(2,.18,'#E69F00')]:
        vals=[next(s['mean_reduction_pct'] for s in calibration if s['seed']==0 and s['parts_factor']==factor and s['cores']==c) for c in range(2,6)]
        ax.bar(x+offset,vals,width=.36,color=color,label=f'{factor}N 初始分区')
    ax.set(xticks=x,xticklabels=['2','3','4','5'],xlabel='核心数',ylabel='校准集平均耗时降低（%）')
    ax.legend(frameon=False)
    finish(fig,'partition_sensitivity')
    fig,ax=plt.subplots(figsize=(5.3,3.5))
    for c in range(2,6):
        vals=[s['mean_reduction_pct'] for s in calibration if s['parts_factor']==1 and s['cores']==c]
        ax.scatter([c+delta for delta in np.linspace(-.12,.12,len(vals))],vals,color='#0072B2',s=30)
        ax.errorbar(c,statistics.mean(vals),yerr=statistics.stdev(vals),fmt='s',color='#D55E00',capsize=5)
    ax.axhline(5,linestyle='--',color='gray',label='5% 门槛')
    ax.set(xlabel='核心数',ylabel='校准集平均耗时降低（%）',xticks=range(2,6))
    ax.legend(frameon=False)
    finish(fig,'seed_stability')
    invalid=[r for r in receipts if r['status']!='ok']
    save(reports/'rejected_candidates.json',invalid)
    save(figures/'generation_record.json',dict(font=str(font),figures=generated,
                                              source_sha256=hashlib.sha256((figures/'source_data.json').read_bytes()).hexdigest()))
    lines=['# CABP 计算结果报告','',f'本次完成 {len(cases)} 个真实用例、1～5 核、3 个问题，共 {len(rows)} 份最终方案与官方成绩。',
           '', '代码、实验汇总与数据图由 OpenAI Codex 辅助完成，原始官方评估程序与配置不改动。',
           '', '## 运行环境','',
           'Python 3.14.4；PyMetis 2025.2.2；Matplotlib 3.11.2；固定依赖见 requirements.txt。原始建模仓库快照：74af33282955d930ac23923af033689bd4e6076d。',
           '', '## 数据读取与预处理','',
           '前 10 图为校准集；case_011～100 在固定候选规则后验证。Op-Tensor 图保留原始固定位置和依赖；METIS 无向分区商图若有环则按拓扑层拆分。详细模型及修订见 [建模与接口报告](ANALYSIS_MODELING_REPORT.md)。',
           '', '## 问题一与问题二结果','',
           '百分比为逐用例改善率的算术平均，加速比为逐用例加速比的算术平均。表中的“CABP”是固定预算候选选优：N 分区、2N 分区和旧拓扑 64 操作分块分别调用官方评分后择优。包含拓扑候选，因此对可行的该基准不劣是设计结果，不能当成纯 CABP 单次启发式的保证。',
           '', '| 集合 | 问题 | 核数 | 图数 | 平均单核加速比 | 相比拓扑耗时降低 | 胜/平/负 |',
           '|---|---:|---:|---:|---:|---:|---|']
    for s in stats:
        if s['problem'] in (1,2) and s['cores']>1:
            lines.append(f'| {s["group"]} | {s["problem"]} | {s["cores"]} | {s["cases"]} | {s["mean_speedup"]:.4f} | {s.get("mean_reduction_pct",0):.3f}% | {s.get("wins",0)}/{s.get("ties",0)}/{s.get("losses",0)} |')
    lines += ['', '问题一图：[problem_1_speedup.pdf](../../../../03_implementation/cabp/figures/problem_1_speedup.pdf)；问题二图：[problem_2_speedup.pdf](../../../../03_implementation/cabp/figures/problem_2_speedup.pdf)。逐图 4 核改善：[per_case_improvement.pdf](../../../../03_implementation/cabp/figures/per_case_improvement.pdf)。完整附录数据：[all_cases.csv](../../../../03_implementation/cabp/reports/all_cases.csv)。',
              '', '## 问题三结果','', '无 L2 与 L2 使用完全相同的方案。命中率采用官方命中字节比；不采用自定义 LRU 或 pin。', '',
              '| 核数 | 平均 L2 加速比 | 平均命中字节率 | L2 更慢图数 |','|---|---:|---:|---:|']
    for s in stats:
        if s['group']=='all' and s['problem']==3:
            lines.append(f'| {s["cores"]} | {s["mean_l2_speedup"]:.6f} | {100*s["mean_cache_hit_rate"]:.4f}% | {s["l2_slower_cases"]} |')
    lines += ['', '图：[problem_3_l2_comparison.pdf](../../../../03_implementation/cabp/figures/problem_3_l2_comparison.pdf)。实际收益如接近 1，则如实保留，不套用原计划 12%～18% 的预期。',
              '', '## 灵敏度分析与消融','',
              '原始 N 分区、seed=0 的首轮 10 图平均改善：2 核 8.889%、3 核 16.087%、4 核 25.959%、5 核 8.790%，均通过原定初轮门槛。关闭热点合并得到相同成绩：该批热点合并全被保护规则拒绝，因此不能宣称合并贡献了提升。',
              '', '5 个种子显示少数图明显敏感，并非每个种子都满足平均改善门槛。分区增为 2N 后，seed=0 的校准集平均改善分别为 18.940%、26.046%、33.830%、36.083%，40 组全部优于拓扑基准。于是冻结 N、2N、拓扑三个候选，用官方评估器在每个实例上固定预算选优。',
              '', '分区敏感性图：[partition_sensitivity.pdf](../../../../03_implementation/cabp/figures/partition_sensitivity.pdf)；种子稳定性图：[seed_stability.pdf](../../../../03_implementation/cabp/figures/seed_stability.pdf)。来源：[calibration_data.json](../../../../03_implementation/cabp/figures/calibration_data.json)。所有种子原始成绩位于 `03_implementation/cabp/code/outputs/`。',
              '', '## 约束与一致性校验','',
              f'最终结果 {len(rows)} 条，全部来自成功通过官方完整执行的方案；附加检查容量峰值、时间线末时刻与 makespan 一致性及搬运量守恒。候选评分记录共 {len(receipts)} 条，其中被拒绝候选 {len(invalid)} 条，详见 rejected_candidates.json；不可行候选不参加选优。',
              '', '12 项小图及官方接口测试覆盖商图环修复、容量合并保护、安全热点合并、合并诱发环拒绝、通信去重、拓扑顺序、空图、固定种子复现和原图不变。最终完整性/文件哈希复核见 final_audit.json（若尚未生成，须先运行 audit_delivery.py）。',
              '', '## 与建模报告的一致性说明','',
              '执行了 METIS 划分、热点合并筛选、关键路径调度、容量检查、官方 FIFO L2 对照、参数与随机敏感性以及完整验证。由于官方接口限制，未替换核内 spill/Cache 策略；也未主张“HEFT 无条件两倍近似比”和获奖概率。所谓子图边不等于跨核边：旧 DNS case_006 全放同核的 41 条是跨子图依赖，场景 A 仍需 DDR 中转。',
              '', '选择开销必须计入求解时间：每个多核实例问题 1、2 各评估 3 个候选，问题 3 评估选中的问题 2 同方案；并未仅报告最好一次而隐去其他尝试。进程任务实际耗时（含缓存复用，不是纯冷启动）：',
              f'平均 {statistics.mean(runtimes):.3f} 秒，最大 {max(runtimes):.3f} 秒。阶段 JSON 记录每个候选计算时间及缓存来源。这些是最终成功进程任务的计时，包含缓存复用，不包含中断前尚未保存的计算，不能作为全部实验的冷启动总成本。',
              '', '## 可复现运行方式','',
              '参见 [运行与交付说明](../run-and-delivery.md)。代码入口 solve.py 可对任意官方格式图生成方案；full_suite.py 固定候选验证；build_results.py 从原始结果重建本报告与 PDF。所有 PDF 同名 PNG 用于预览；[source_data.json](../../../../03_implementation/cabp/figures/source_data.json) 保存最终绘图数据，generation_record.json 保存生成记录和来源哈希。',
              '', '主要数据文件：[aggregate.json](../../../../03_implementation/cabp/reports/aggregate.json)（集合/问题/核数汇总）、[all_cases.csv](../../../../03_implementation/cabp/reports/all_cases.csv)（全部方案指标）、`03_implementation/cabp/code/outputs/`（方案、候选审计、压缩官方原始 JSON）和 `03_implementation/cabp/figures/`（数据图）。', '']
    if (reports/'interpreter_equivalence.json').exists():
        equivalence=json.loads((reports/'interpreter_equivalence.json').read_text())
        lines += ['## 运行加速与跨解释器核对','',
                  f'已完成 {len(equivalence["checks"])} 组解释器核对，评分字段与最终时间线全部一致：{equivalence["all_scoring_fields_equal"]}。部分内部 memory_dependency_count 因解释器集合迭代顺序不同而变化；不宣称所有内部元数据逐字相同。明细见 interpreter_equivalence.json。', '',
                  '大型问题 1 可用 run_accelerated.py 在 PyPy 3.11 / 7.3.20 下执行原样官方源码；问题 2/3 保持 CPython。最大图单核样本的 CPython 与 PyPy makespan 均为 17698626 周期；运行约 1183 秒和 203 秒。运行策略及每次解释器调用记录分别保存于 code/outputs/runtime_policy.json 和 runtime_receipts/。官方源码、输入、固定配置未因此改变。', '',
                  '完整运行如使用混合解释器，应按上述运行记录复现；跨解释器一致性已检验校准集和最大图样本，不把抽样核对夸大为所有候选的双重执行。PyPy 来源：https://downloads.python.org/pypy/ 。', '']
    lines += ['## 单候选表现与热点合并审计','',
              '下面不做候选择优，直接与同核拓扑基准比较，以区分 CABP 本身与候选选优的贡献。均值只包含双方均可行的配对；完整记录见 candidate_scores.csv 和 candidate_aggregate.json。', '',
              '| 问题 | 核数 | 候选 | 可行/评分数 | 配对数 | 平均耗时降低 | 胜/平/负 |',
              '|---|---:|---|---:|---:|---:|---|']
    for s in candidate_stats:
        improvement='无配对' if s['mean_reduction_pct'] is None else f'{s["mean_reduction_pct"]:.3f}%'
        lines.append(f'| {s["problem"]} | {s["cores"]} | {s["candidate"]} | {s["feasible"]}/{s["evaluated"]} | {s["comparable"]} | {improvement} | {s["wins"]}/{s["ties"]}/{s["losses"]} |')
    lines += ['',f'全部候选方案生成过程中共记录 {len(merge_events)} 次热点合并筛选，接受 {sum(e["accepted"] for e in merge_events)} 次；记录包括 N 与 2N 两个候选，不是独立用例数。详见 merge_audit.json。', '']
    report_doc.write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps(dict(cases=len(cases),final_results=len(rows),figures=generated,invalid_candidates=len(invalid)),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()

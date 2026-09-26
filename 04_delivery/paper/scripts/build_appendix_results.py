"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

从 `data/per_case_verified.csv`（唯一数据来源）生成附录 C 的逐用例表与候选选择图：

  sections/appendix_results.typ          附录 C：C.1 问题一、C.2 问题二、C.3 问题三 L2 配对、C.4 候选选择
  figures/svg/fig_candidate_selection_counts.svg   C.4 的选中次数柱状图

表格与图共用同一批记录，因此两者数值恒等。数据族切换后重跑本脚本即可。
"""
from pathlib import Path
import collections
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as font_manager

P = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((P / 'data/per_case_verified.csv').open(encoding='utf-8-sig')))
N = lambda v: int(float(v)) if v not in (None, '') else None
idx = {(r['case'], int(r['cores']), int(r['problem'])): r for r in rows}
assert len(rows) == 1500 and len(idx) == 1500, '逐例记录应为 1500 条'

LABEL = {'cabp_N': 'CABP-N', 'cabp_2N': 'CABP-2N', 'cabp_3N': 'CABP-3N', 'cabp_N_s2': 'CABP-N-s2',
         'cabp_N_s3': 'CABP-N-s3', 'cabp_2N_s2': 'CABP-2N-s2', 'cabp_2N_i3': 'CABP-2N-i3',
         'cabp_2N_i10': 'CABP-2N-i10', 'topo_48': 'Topo48', 'topological64': 'Topological64'}
ORDER = ['cabp_N', 'cabp_2N', 'cabp_3N', 'cabp_N_s2', 'cabp_N_s3', 'cabp_2N_s2', 'cabp_2N_i3',
         'cabp_2N_i10', 'topo_48', 'topological64']

def per_case_table(problem, cores):
    out = ['#[', '#set text(size: 7.5pt)',
           '#set par(first-line-indent: 0pt, justify: false, leading: 0.35em)', '',
           '#table(', '  columns: (0.65fr, 0.65fr, 1.65fr, 2.05fr),', '  align: center,',
           '  inset: (x: 2pt, y: 2.5pt),', '  stroke: (bottom: 0.4pt + luma(75%)),',
           '  table.header(repeat: true, [Case], [核心数], [Makespan / cycles], [总额外数据搬运量 / bytes]),']
    for case in range(1, 101):
        for n in range(2, 6):
            r = idx[(f'case_{case:03d}', n, problem)]
            out.append(f'  [{case:03d}], [{n}], [{N(r["makespan_cycles"])}], [{N(r["extra_traffic_bytes"])}],')
    out[-1] = out[-1].rstrip(',')
    out += [')', ']']
    return '\n'.join(out)

def l2_table():
    out = ['#[', '#set text(size: 7.5pt)',
           '#set par(first-line-indent: 0pt, justify: false, leading: 0.35em)', '',
           '#table(', '  columns: (0.65fr, 0.65fr, 1.35fr, 1.5fr, 1.35fr, 1.5fr, 0.9fr),',
           '  align: center,', '  inset: (x: 2pt, y: 2.5pt),', '  stroke: (bottom: 0.4pt + luma(75%)),',
           '  table.header(repeat: true, [Case], [核心数], [无 L2 Makespan \\ / cycles], '
           '[无 L2 额外搬运量 \\ / bytes], [有 L2 Makespan \\ / cycles], '
           '[有 L2 额外搬运量 \\ / bytes], [Cache 命中率]),']
    for case in range(1, 101):
        for n in range(1, 6):
            a = idx[(f'case_{case:03d}', n, 2)]
            b = idx[(f'case_{case:03d}', n, 3)]
            hit = 100 * float(b['cache_hit_rate'])
            out.append(f'  [{case:03d}], [{n}], [{N(a["makespan_cycles"])}], [{N(a["extra_traffic_bytes"])}], '
                       f'[{N(b["makespan_cycles"])}], [{N(b["extra_traffic_bytes"])}], [{hit:.2f}%],')
    out[-1] = out[-1].rstrip(',')
    out += [')', ']']
    return '\n'.join(out)

counts = {p: collections.Counter(r['selected_candidate'] for r in rows
                                 if r['problem'] == str(p) and int(r['cores']) > 1) for p in (1, 2)}
assert sum(counts[1].values()) == sum(counts[2].values()) == 400, '2～5 核应有 400 次选择'
extra = sorted(set(counts[1]) | set(counts[2]) - set(ORDER))
order = ORDER + [k for k in extra if k not in ORDER]
top1 = counts[1].most_common(2)
top2 = counts[2].most_common(2)

sel_rows = '\n'.join(f'  [{LABEL.get(k, k)}], [{counts[1].get(k, 0)}], [{counts[2].get(k, 0)}],' for k in order)
sel_rows = sel_rows.rstrip(',')
head = f'''// 由 scripts/build_appendix_results.py 从 data/per_case_verified.csv 生成；不要手工修改数字。
#[
#set heading(numbering: none)
= 附录 C 补充实验结果

本附录按照赛题要求列出三个问题在全部官方算例上的评估结果。问题一、问题二报告 Makespan 与总额外数据搬运量；问题三对问题二最终调度方案进行无 L2 与共享只读 FIFO L2 的同方案配对评价，并报告 Makespan、总额外数据搬运量和 Cache 命中率。

各表采用本论文主实验族（自适应候选预算，100 个算例 × 1～5 核 × 三个问题）的官方评价记录。Makespan 的单位为 cycles，总额外数据搬运量的单位为 bytes，等于执行过程逻辑 COPY 数据量减去原图 COPY 数据量；该逻辑统计不表示启用 L2 后的物理 DDR 服务字节数。

== C.1 问题一逐用例结果

{per_case_table(1, None)}

== C.2 问题二逐用例结果

{per_case_table(2, None)}

== C.3 问题三共享 L2 配对结果

{l2_table()}

== C.4 候选方案选择情况

本节统计主实验族候选集合在问题一和问题二中的实际选中情况。统计范围仅包含 2 至 5 核配置，共 100 个官方算例，因此每个问题分别对应 400 次候选选择。候选方案的选中次数如下表所示。

#[
#set text(size: 7.5pt)
#set par(first-line-indent: 0pt, justify: false, leading: 0.35em)

#table(
  columns: (2.4fr, 1fr, 1fr),
  align: center,
  inset: (x: 2pt, y: 2.5pt),
  stroke: (bottom: 0.4pt + luma(75%)),
  table.header(
    repeat: true,
    [候选方案],
    [问题一选中次数],
    [问题二选中次数],
  ),
{sel_rows}
)
]

#figure(
  image(
    "../figures/svg/fig_candidate_selection_counts.svg",
    width: 86%,
  ),
  caption: [主实验族候选方案在问题一、问题二 2～5 核配置中的被选中次数],
) <fig-candidate-selection-counts>

@fig-candidate-selection-counts 将上述统计进一步可视化。可以看到，候选集合中不存在一个候选在所有算例和核心数配置下始终占优。{LABEL.get(top1[0][0], top1[0][0])} 与 {LABEL.get(top1[1][0], top1[1][0])} 在两个问题中均具有较高的选中频率：问题一分别被选中 {top1[0][1]} 次和 {top1[1][1]} 次，问题二分别被选中 {top2[0][1]} 次和 {top2[1][1]} 次；不同随机种子和负载阈值形成的 CABP 变体，以及拓扑分块候选，也均在部分配置下成为最终方案。

这一结果说明，不同候选在不同计算图结构、核心数以及执行场景下具有一定互补性。本文按算例规模自适应扩展候选集合，再利用题目给定的完整执行模型进行统一评价，可以在不进行大规模暴力搜索的情况下扩大可选方案范围。需要说明的是，Topological64 和 Topo48 同样属于候选集合，因此此处统计反映的是各候选在统一选优框架中的实际选择情况，而不将二者视为独立于该框架之外的外部性能基准。
]
'''
(P / 'sections/appendix_results.typ').write_text(head, encoding='utf-8')
print(f'附录 C: C.1/C.2 各 400 行、C.3 500 行、C.4 {len(order)} 个候选')

font_manager.fontManager.addfont(str(P / 'fonts/NotoSansCJKsc-Regular.otf'))
plt.rcParams['font.family'] = 'Noto Sans CJK SC'
labels = [LABEL.get(k, k) for k in order]
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
y = range(len(order))
ax.barh([v - 0.2 for v in y], [counts[1].get(k, 0) for k in order], height=0.38,
        color='#0072B2', label='问题一')
ax.barh([v + 0.2 for v in y], [counts[2].get(k, 0) for k in order], height=0.38,
        color='#D55E00', label='问题二')
ax.set_yticks(list(y), labels)
ax.invert_yaxis()
ax.set_xlabel('被选中次数（2～5 核，各问题 400 次）')
ax.legend(frameon=False)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.grid(axis='x', linestyle=':', linewidth=0.6, alpha=0.6)
fig.tight_layout()
svg = P / 'figures/svg/fig_candidate_selection_counts.svg'
fig.savefig(svg, metadata={'Date': None}, facecolor='white')
print('图:', svg.relative_to(P))

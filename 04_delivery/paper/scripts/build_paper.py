"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

只从 `data/` 下的核验 CSV/JSON 重建 `generated_tables.typ`（由 `helpers.typ` 引入的自动表格）。
正文 `sections/*.typ`、`main.typ`、`helpers.typ`、`cover.typ` 均手工维护，本脚本不改写文字。
"""
from pathlib import Path
import json,csv
P=Path(__file__).resolve().parents[1]
agg=json.loads((P/'data/recomputed_aggregate.json').read_text())
def stat(p,n,g='all'):return next(r for r in agg if r['problem']==p and r['cores']==n and r['group']==g)
def csvrows(name):return list(csv.DictReader((P/'data'/name).open(encoding='utf-8-sig')))
def tab(headers,rows,widths=None):
 cols=str(len(headers)) if not widths else '('+', '.join(widths)+')'
 cells=lambda vals:', '.join('['+str(v).replace('_','\\_')+']' for v in vals)
 return '#table(columns: '+cols+', align: center, inset: 5pt, stroke: none, table.hline(stroke: 1.2pt), table.header('+cells(headers)+'), table.hline(stroke: 0.7pt),\n'+',\n'.join(cells(row) for row in rows)+'\n, table.hline(stroke: 1.2pt))'
t=[]
for p in [1,2]:
 rows=[]
 for n in range(2,6):
  a=stat(p,n);rows.append([n,f"{a['mean_speedup']:.6f}",f"{a['mean_reduction_pct']:.6f}",f"{a['wins']}/{a['ties']}/{a['losses']}"])
 t.append(f'#let results{p} = [\n'+tab(['核数','平均加速比','平均降低率（%）','胜/平/负'],rows)+'\n]')
 rows=[]
 for a in csvrows('candidate_tables.csv'):
  if a['group']=='all' and int(a['problem'])==p:
   rows.append([a['cores'],a['candidate'].replace('cabp_','CABP-'),f"{float(a['mean_reduction_pct']):.6f}",f"{a['wins']}/{a['ties']}/{a['losses']}"])
 t.append(f'#let candidates{p} = [\n'+tab(['核数','单候选','平均降低率（%）','胜/平/负'],rows)+'\n]')
rows=[[r['cores'],f"{float(r['mean_l2_speedup']):.6f}",f"{100*float(r['mean_cache_hit_rate']):.4f}",r['slower_count']] for r in csvrows('l2_tables.csv')]
t.append('#let l2results = [\n'+tab(['核数','平均 L2 加速比','平均字节命中率（%）','退化组合数'],rows)+'\n]')
rows=[[r['case'],r['cores'],r['no_l2_cycles'],r['l2_cycles'],f"{float(r['l2_speedup']):.9f}"] for r in csvrows('l2_slower_cases.csv')]
t.append('#let slower = [\n'+tab(['算例','核数','无 L2 周期','有 L2 周期','L2 加速比'],rows)+'\n]')
rows=[]
for g in ['calibration_001_010','validation_011_100']:
 for p in [1,2]:
  for n in range(2,6):
   a=stat(p,n,g);rows.append(['校准' if g=='calibration_001_010' else '验证',p,n,a['cases'],f"{a['mean_speedup']:.6f}",f"{a['mean_reduction_pct']:.6f}"])
t.append('#let splitresults = [\n'+tab(['集合','问题','核数','例数','平均加速比','平均降低率（%）'],rows)+'\n]')

(P/'generated_tables.typ').write_text('// 由 scripts/build_paper.py 读取核验 CSV/JSON 生成；不要手工修改数字。\n'+'\n\n'.join(t)+'\n')
print('Wrote generated_tables.typ with', len(t), 'tables')

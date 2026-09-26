"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。
"""
from pathlib import Path
import csv
P=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((P/'data/per_case_verified.csv').open(encoding='utf-8-sig')))
index={(r['case'],r['cores'],r['problem']):r for r in rows}
source=r'''// 自动读取核验 CSV 汇列；原始计划重放仍为 PARTIAL。
#set page(paper:"a4",flipped:true,margin:1.6cm,header:none,footer:context align(center,counter(page).display("1")))
#set text(font:("Liberation Serif", "Adobe Song Std"),size:12pt,lang:"zh")
#set par(leading:0.8em)
#align(center,text(font:("Liberation Sans", "Microsoft YaHei"),size:16pt)[三问逐算例结果附件])
数据来源：本论文主实验族（自适应候选预算）导出记录，源提交 8677b2ce91aa793cb5f6cb6a3dd4482e2796dc09，共 500 行，每行汇列一个算例及核数的三问结果（1500 条原记录，5284 条候选评分）。时间单位为 cycles，新增搬运单位为 bytes。第 3 问的新增搬运为缓存模拟前的逻辑 COPY 口径；命中率为逐例字节命中率。

AI 辅助整理：OpenAI Codex；型号/版本：GPT-6 Astra；发布日期：2026年9月；开发机构：OpenAI。历史原始计划缺失，以下不是全量独立重放证明。

#table(columns:(auto,auto,1fr,1fr,1fr,1fr,1fr,1fr,1fr),align:right,inset:3pt,stroke:none,
 table.hline(stroke:1.2pt),table.header([算例],[核数],[问题一时间],[问题二时间],[问题三时间],[一新增搬运],[二新增搬运],[三新增搬运],[L2 命中率]),table.hline(stroke:0.7pt),
'''
lines=[]
for case in sorted({r['case'] for r in rows}):
 for n in range(1,6):
  a,b,c=[index[(case,str(n),str(p))] for p in [1,2,3]]
  vals=[case[5:],n,a['makespan_cycles'],b['makespan_cycles'],c['makespan_cycles'],a['extra_traffic_bytes'],b['extra_traffic_bytes'],c['extra_traffic_bytes'],f"{100*float(c['cache_hit_rate']):.4f}%"]
  lines.append('  '+', '.join('['+str(v)+']' for v in vals))
source+=(',\n'.join(lines))+'\n, table.hline(stroke:1.2pt))\n'
(P/'supplementary_results.typ').write_text(source)
print('supplementary_results.typ:',len(lines),'行')

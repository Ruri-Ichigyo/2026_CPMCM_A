"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；发布日期：[待参赛队确认]。
从 data/references_verified.json（核验后的唯一数据源）生成 bibliography.bib 与 bibliography.typ。
条目顺序必须等于正文 refcite 初引顺序（GB/T 7714 顺序编码制），与 helpers.typ 的 refs 编号一致。
"""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[1]
refs=json.loads((P/'data/references_verified.json').read_text())
order=['abstract','problem_statement','analysis','assumptions_symbols','problem1','problem2','problem3','evaluation','conclusion','ai_statement','appendix_code','appendix_results']
text='\n'.join((P/'sections'/f'{s}.typ').read_text() for s in order)
first=list(dict.fromkeys(re.findall(r'#refcite\("([^"]+)"\)',text)))
ids=[r['id'] for r in refs]
assert ids==first, f'references_verified.json 顺序与正文初引顺序不一致：{ids} vs {first}'
def esc(s):return s.replace('\\_','_').replace('_','\\_')
bib=[];typ=[]
for i,r in enumerate(refs,1):
 fields=',\n'.join('  '+k+' = {'+v+'}' for k,v in r.items() if k not in ['id','type'])
 bib.append('@'+r['type']+'{'+r['id']+',\n'+fields+'\n}')
 a=r['author'].replace(' and ','; ').replace('{CABP 工程贡献者}','CABP 工程贡献者')
 t=esc(r['title'])
 if r['type']=='article':
  s=a+'，'+t+'，'+esc(r['journal'])+'，'+r['volume']+(('('+r['number']+')') if 'number' in r else '')+'：'+r['pages']+'，'+r['year']+'。'
  if 'doi' in r:s+=' DOI: '+r['doi']+'。'
 elif r['type']=='inproceedings':
  s=a+'，'+t+'，'+esc(r['booktitle'])+'：'+r['pages']+'，'+r['year']+'。'
 elif r['type']=='book':
  s=a+'，'+t+'，'+r['publisher']+'，'+r['year']+'。'
 else:
  s=a+'，'+t+'，'+esc(r['url'])+'，访问时间：2026 年 9 月 25 日。'
 typ.append(f'[{i}] '+s)
(P/'bibliography.bib').write_text('\n\n'.join(bib)+'\n')
(P/'bibliography.typ').write_text('// 与 bibliography.bib 由 data/references_verified.json 同源生成，按正文初引顺序；格式遵从官方要求。\n#set par(first-line-indent:0em, hanging-indent:1.6em)\n\n'+'\n\n'.join(typ)+'\n')
print('bibliography regenerated:',len(refs),'entries; appearance order verified')

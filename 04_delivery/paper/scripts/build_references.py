"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。
"""
from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]
meta=json.loads((P/'data/reference_metadata.json').read_text())
order=[('kwok','10.1145/344588.344618'),('tso','10.1016/j.jpdc.2022.12.008'),('metis','10.1137/S1064827595287997'),('heft','10.1109/71.993206'),('cabp','repository'),('memory',None),('belady','10.1147/sj.52.0078')]
records=[]
for key,doi in order:
 if doi == "repository":
  d=dict(id=key,type="misc",author="{CABP 工程贡献者}",title=r"2026\_CPMCM\_A：CABP 代码与结果，固定提交 9d457c6e7cf0ec68e82918bfe41f96c1cd673309",year="2026",url="https://github.com/lanshi17/2026_CPMCM_A/tree/9d457c6e7cf0ec68e82918bfe41f96c1cd673309",note="accessed 2026-09-25")
 elif doi:
  m=meta[doi]
  authors=[a['family']+', '+a.get('given','') for a in m['author']]
  if key=='heft':authors=['Topcuoglu, Haluk','Hariri, Salim','Wu, Min-You']
  d=dict(id=key,type='article',author=' and '.join(authors),title=m['title'][0],journal=m['container-title'][0],volume=m['volume'],pages=m['page'],year=str(m['published']['date-parts'][0][0]),doi=doi,url='https://doi.org/'+doi)
  if m.get('issue'):d['number']=m['issue']
 else:
  d=dict(id=key,type='misc',author='Kulagina, Svetlana and Benoit, Anne and Meyerhenke, Henning',title='Memory-aware Adaptive Scheduling of Scientific Workflows on Heterogeneous Architectures',year='2025',url='https://arxiv.org/abs/2503.22365',note='arXiv:2503.22365; accessed 2026-09-25')
 records.append(d)
(P/'data/references_verified.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
bib=[];typ=[]
for i,r in enumerate(records,1):
 bib.append('@'+r['type']+'{'+r['id']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in r.items() if k not in ['id','type'])+'\n}')
 authors=r['author'].replace(' and ','; ')
 if r['type']=='article':
  desc=authors+'，'+r['title']+'，'+r['journal']+'，'+r['volume']+('('+r['number']+')' if 'number' in r else '')+'：'+r['pages']+'，'+r['year']+'。'
  extra=' DOI: '+r['doi']+'。'
 else:desc=authors+'，'+r['title']+'，'+r['url']+'，访问时间：2026 年 9 月 25 日。';extra=''
 typ.append(f'[{i}] '+(desc+extra).replace('\\_', '_').replace('_', '\\_').replace('{CABP 工程贡献者}', 'CABP 工程贡献者'))
(P/'bibliography.bib').write_text('\n\n'.join(bib)+'\n')
(P/'bibliography.typ').write_text('// 与 bibliography.bib 由 data/references_verified.json 同源生成，按正文初引顺序；格式遵从官方要求。\n#set par(first-line-indent:0em, hanging-indent:1.6em)\n\n'+'\n\n'.join(typ)+'\n')

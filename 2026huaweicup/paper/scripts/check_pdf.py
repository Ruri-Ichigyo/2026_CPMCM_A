"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；发布日期：[待参赛队确认]。
"""
import pdfplumber,json,re,collections
from pathlib import Path
P=Path(__file__).resolve().parents[1];result={}
for name in ['paper_preview.pdf','supplementary_results.pdf','cover_preview.pdf']:
 with pdfplumber.open(P/name) as pdf:
  texts=[page.extract_text() or '' for page in pdf.pages]
  bounds=[];footers=[]
  for i,p in enumerate(pdf.pages,1):
   bad=[c for c in p.chars if c['x0'] < 12 or c['x1'] > p.width-12 or c['top']<12 or c['bottom']>p.height-10]
   bounds.append(len(bad));footers.append(p.crop((p.width/2-15,p.height-50,p.width/2+15,p.height)).extract_text())
  result[name]={'pages':len(pdf.pages),'outside_safe_page_chars':bounds,'footer_sequence':footers,'all_pages_have_text':all(texts)}
  if name=='paper_preview.pdf':
   result[name]['body_starts_page_2']=texts[1].startswith('1 问题重述')
   result[name]['old_EEG_text_absent']=not any(x in '\n'.join(texts) for x in ['脑电图','EEG','队员一','填写学校名称'])
   result[name]['figure_numbers']=re.findall(r'图\s*(\d+)\s', '\n'.join(texts))
   result[name]['font_names']=sorted({c['fontname'] for p in pdf.pages for c in p.chars})
   result[name]['first_title_sizes']=sorted({round(c['size'],2) for c in pdf.pages[0].chars if c['top']<80 and round(c['size']) == 16})
   assert result[name]['body_starts_page_2'] and result[name]['old_EEG_text_absent']
  assert not any(bounds),(name,bounds)
  if name!='cover_preview.pdf':assert footers==[str(i) for i in range(1,len(pdf.pages)+1)],footers

import csv
rows=list(csv.DictReader((P/'data/per_case_verified.csv').open(encoding='utf-8-sig')))
idx={(r['case'][5:],r['cores'],r['problem']):r for r in rows}
seen=[]
with pdfplumber.open(P/'supplementary_results.pdf') as doc:
 for pg in doc.pages:
  for line in (pg.extract_text() or '').splitlines():
   cells=line.split()
   if len(cells)==9 and re.fullmatch(r'\d{3}',cells[0]) and cells[1] in ['1','2','3','4','5']:
    a,b,c=[idx[(cells[0],cells[1],str(i))] for i in [1,2,3]]
    expected=[a['makespan_cycles'],b['makespan_cycles'],c['makespan_cycles'],a['extra_traffic_bytes'],b['extra_traffic_bytes'],c['extra_traffic_bytes'],f"{100*float(c['cache_hit_rate']):.4f}%"]
    assert cells[2:]==expected,(cells,expected)
    seen.append((cells[0],cells[1]))
assert len(seen)==len(set(seen))==500,len(seen)
result['supplementary_results.pdf']['all_500_rendered_rows_match_csv']=True
(P/'data/pdf_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:{a:b for a,b in v.items() if a not in ['font_names','figure_numbers']} for k,v in result.items()},ensure_ascii=False,indent=2))

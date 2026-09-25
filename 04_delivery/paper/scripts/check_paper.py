"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；发布日期：[待参赛队确认]。
"""
from pathlib import Path
import json,csv,hashlib,re
P=Path(__file__).resolve().parents[1]
checks={};missing=[]
def check(name,value):
 checks[name]=bool(value)
 if not value:raise AssertionError(name)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
original='f98f7c4df8312d0e5240dfca0d6a5cc50f5c7c1e600d16407cd322fbb6270aad'
check('original_template_copy_unchanged',sha(P/'original_template.typ')==original)
if (P.parent/'main.typ').exists():check('original_main_unchanged',sha(P.parent/'main.typ')==original)
order=['abstract','problem_statement','analysis','assumptions_symbols','problem1','problem2','problem3','evaluation','conclusion','ai_statement','appendix_code','appendix_results']
check('twelve_sections',all((P/'sections'/f'{s}.typ').is_file() for s in order))
text='\n'.join((P/'sections'/f'{s}.typ').read_text() for s in order)
keys=re.findall(r'#refcite\("([^\"]+)"\)',text);first=list(dict.fromkeys(keys))
refs=json.loads((P/'data/references_verified.json').read_text())
check('reference_first_appearance_order',first==[r['id'] for r in refs])
check('bibliography_keys_match',set(re.findall(r'@\w+\{([^,]+)',(P/'bibliography.bib').read_text()))==set(first))
check('no_eeg_or_personal_placeholders',not any(s in text for s in ['脑电图','EEG','队员一','填写学校名称']))
rows=list(csv.DictReader((P/'data/per_case_verified.csv').open(encoding='utf-8-sig')))
check('1500_unique_records',len(rows)==len({(r['case'],r['cores'],r['problem']) for r in rows})==1500)
check('100_cases',len({r['case'] for r in rows})==100)
slow=list(csv.DictReader((P/'data/l2_slower_cases.csv').open(encoding='utf-8-sig')))
check('five_negative_pairs_three_cases',len(slow)==5 and len({r['case'] for r in slow})==3)
figs=json.loads((P/'figures/source/figure_manifest.json').read_text())
check('12_figures',len(figs)==12)
for f in figs:
 for fmt in ['svg','pdf','png']:check(f['figure']+'_'+fmt,(P/'figures'/fmt/(f['figure']+'.'+fmt)).is_file())
 if f['kind']=='schematic':check(f['figure']+'_editable',(P/'figures/source'/(f['figure']+'.drawio')).is_file())
 for source,expected in f['source_hashes'].items():
  if (P/source).exists():check(f['figure']+'_'+source,sha(P/source)==expected)
  else:missing.append(source)
facts=json.loads((P/'data/humanizer_fact_diff.json').read_text());check('humanizer_protected_sequences',all(facts['protected_checks'].values()))
check('reviewed_section_hashes',all(sha(P/'sections'/n)==h for n,h in facts['reviewed_section_sha256'].items()))
check('no_errors_in_evidence_verification',json.loads((P/'data/verification_summary.json').read_text())['errors']==[])
check('three_document_pdfs',all((P/f).exists() for f in ['paper_preview.pdf','supplementary_results.pdf','cover_preview.pdf']))
result={'checks':checks,'passed_count':len(checks),'missing_external_sources_for_standalone_package':sorted(set(missing)),'note':'不是原始计划官方重放或参赛队人工审查证明'}
(P/'data/paper_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Passed',len(checks),'checks; external sources absent:',len(set(missing)))

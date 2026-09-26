"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

论文工程自检：分章数量、引用顺序、逐例数据、插图索引、人工审阅哈希、三份 PDF 与提交快照。
只检查论文自身依赖；不重放官方评估，也不是参赛队人工审查证明。
"""
from pathlib import Path
import json, csv, hashlib, re
P = Path(__file__).resolve().parents[1]
checks = {}
def check(name, value):
    checks[name] = bool(value)
    if not value:
        raise AssertionError(name)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
order = ['abstract', 'problem_statement', 'analysis', 'assumptions_symbols', 'problem1',
         'problem2', 'problem3', 'ablation_study', 'evaluation', 'conclusion',
         'ai_statement', 'appendix_code', 'appendix_results']
check('thirteen_sections', all((P / 'sections' / f'{s}.typ').is_file() for s in order))
check('no_unused_sections', sorted(p.stem for p in (P / 'sections').glob('*.typ')) == sorted(order))
text = '\n'.join((P / 'sections' / f'{s}.typ').read_text(encoding='utf-8') for s in order)
keys = re.findall(r'#refcite\("([^"]+)"\)', text)
first = list(dict.fromkeys(keys))
refs = json.loads((P / 'data/references_verified.json').read_text(encoding='utf-8'))
check('reference_first_appearance_order', first == [r['id'] for r in refs])
check('bibliography_keys_match', set(re.findall(r'@\w+\{([^,]+)', (P / 'bibliography.bib').read_text(encoding='utf-8'))) == set(first))
check('no_eeg_or_personal_placeholders', not any(s in text for s in ['脑电图', 'EEG', '队员一', '填写学校名称']))
rows = list(csv.DictReader((P / 'data/per_case_verified.csv').open(encoding='utf-8-sig')))
check('1500_unique_records', len(rows) == len({(r['case'], r['cores'], r['problem']) for r in rows}) == 1500)
check('100_cases', len({r['case'] for r in rows}) == 100)
slow = list(csv.DictReader((P / 'data/l2_slower_cases.csv').open(encoding='utf-8-sig')))
check('five_negative_pairs_three_cases', len(slow) == 5 and len({r['case'] for r in slow}) == 3)
index = json.loads((P / 'figures/source/figure_index.json').read_text(encoding='utf-8'))
check('figure_index_matches_disk', all((P / rel).is_file() and sha(P / rel) == meta['sha256'] for rel, meta in index.items()))
check('no_orphan_figures', sorted(p.relative_to(P).as_posix() for p in (P / 'figures/svg').glob('*.svg')) == sorted(index))
facts = json.loads((P / 'data/humanizer_fact_diff.json').read_text(encoding='utf-8'))
check('humanizer_protected_sequences', all(facts['protected_checks'].values()))
check('reviewed_section_hashes', all(sha(P / 'sections' / n) == h for n, h in facts['reviewed_section_sha256'].items()))
check('no_errors_in_evidence_verification', json.loads((P / 'data/verification_summary.json').read_text(encoding='utf-8'))['errors'] == [])
check('three_document_pdfs', all((P / f).exists() for f in ['paper_preview.pdf', 'supplementary_results.pdf', 'cover_preview.pdf']))
check('submission_snapshot_present', (P.parent / 'submission/A26105370025.pdf').is_file() and (P.parent / 'submission/A26105370025.md5').is_file())
result = {'checks': checks, 'passed_count': len(checks), 'note': '不是原始计划官方重放或参赛队人工审查证明'}
(P / 'data/paper_checks.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print('Passed', len(checks), 'checks')

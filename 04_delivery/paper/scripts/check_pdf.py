"""本程序及代码是在人工智能工具下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

检查三份交付 PDF：页数、页脚编号、安全区越界、字体、图号、匿名性，
以及逐例附件的 500 行是否与 `data/per_case_verified.csv` 一致。

优先用 pdfplumber 做几何与字体检查（`pip install pdfplumber`，本项目在 `.venv` 内安装，
用 `.venv/bin/python scripts/check_pdf.py` 运行）；未安装时回退到 poppler 的
pdftotext/pdftohtml 文本层，跳过几何项并在结果里标注。
"""
import json, re, subprocess, csv
from pathlib import Path
P = Path(__file__).resolve().parents[1]
try:
    import pdfplumber
except ImportError:
    pdfplumber = None

def poppler_pages(path):
    out = subprocess.run(['pdftotext', '-layout', str(path), '-'], capture_output=True, text=True, check=True).stdout
    pages = out.split('\f')
    if pages and not pages[-1].strip():
        pages.pop()
    return pages

def pdf_pages(path):
    if pdfplumber:
        with pdfplumber.open(path) as pdf:
            return [pg.extract_text() or '' for pg in pdf.pages], pdfplumber.open(path)
    return poppler_pages(path), None

result = {}
for name in ['paper_preview.pdf', 'supplementary_results.pdf', 'cover_preview.pdf']:
    path = P / name
    texts, doc = pdf_pages(path)
    entry = {'pages': len(texts), 'all_pages_have_text': all(t.strip() for t in texts)}
    if doc:
        with doc as pdf:
            entry['outside_safe_page_chars'] = [
                len([c for c in p.chars if c['x0'] < 12 or c['x1'] > p.width - 12 or c['top'] < 12 or c['bottom'] > p.height - 10])
                for p in pdf.pages]
            entry['footer_sequence'] = [
                p.crop((p.width / 2 - 15, p.height - 50, p.width / 2 + 15, p.height)).extract_text() for p in pdf.pages]
        assert not any(entry['outside_safe_page_chars']), (name, entry['outside_safe_page_chars'])
    else:
        entry['pdfplumber_checks_skipped'] = ['outside_safe_page_chars', 'footer_sequence', 'font_names']
    if 'footer_sequence' in entry and name != 'cover_preview.pdf':
        # 正式封皮不编号，页脚自摘要页起为 1..N-1；其余文档自 1..N。
        footers = entry['footer_sequence']
        numbered = footers[1:] if footers[:1] == [''] else footers
        assert numbered == [str(i) for i in range(1, len(numbered) + 1)], (name, footers)
        assert len(numbered) in (len(texts) - 1, len(texts)), (name, len(numbered), len(texts))
    if name == 'paper_preview.pdf':
        joined = '\n'.join(texts)
        entry['old_EEG_text_absent'] = not any(x in joined for x in ['脑电图', 'EEG', '队员一', '填写学校名称'])
        body_page = next((i for i, x in enumerate(texts, 1) if x.lstrip().startswith('一、 问题重述')), None)
        entry['body_first_chapter_page'] = body_page
        entry['figure_numbers'] = re.findall(r'图\s*(\d+)\s', joined)
        entry['table_numbers'] = re.findall(r'表\s*(\d+)\s', joined)
        if doc:
            with doc as pdf:
                entry['font_names'] = sorted({c['fontname'] for p in pdf.pages for c in p.chars})
        assert entry['old_EEG_text_absent'] and entry['body_first_chapter_page'] is not None
    result[name] = entry

rows = list(csv.DictReader((P / 'data/per_case_verified.csv').open(encoding='utf-8-sig')))
idx = {(r['case'][5:], r['cores'], r['problem']): r for r in rows}
seen = []
for text in pdf_pages(P / 'supplementary_results.pdf')[0]:
    for line in text.splitlines():
        cells = line.split()
        if len(cells) == 9 and re.fullmatch(r'\d{3}', cells[0]) and cells[1] in ['1', '2', '3', '4', '5']:
            a, b, c = [idx[(cells[0], cells[1], str(i))] for i in [1, 2, 3]]
            expected = [a['makespan_cycles'], b['makespan_cycles'], c['makespan_cycles'],
                        a['extra_traffic_bytes'], b['extra_traffic_bytes'], c['extra_traffic_bytes'],
                        f"{100 * float(c['cache_hit_rate']):.4f}%"]
            assert cells[2:] == expected, (cells, expected)
            seen.append((cells[0], cells[1]))
assert len(seen) == len(set(seen)) == 500, len(seen)
result['supplementary_results.pdf']['all_500_rendered_rows_match_csv'] = True
result['tool'] = 'pdfplumber ' + (pdfplumber.__version__ if pdfplumber else '未安装（回退 poppler 文本层）')

(P / 'data/pdf_checks.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: ({a: b for a, b in v.items() if a not in ['footer_sequence', 'figure_numbers', 'table_numbers']}
                      if isinstance(v, dict) else v) for k, v in result.items()}, ensure_ascii=False, indent=2))

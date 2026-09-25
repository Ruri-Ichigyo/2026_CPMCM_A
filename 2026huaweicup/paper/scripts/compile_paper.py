"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；发布日期：[待参赛队确认]。
"""
from pathlib import Path
import argparse
import typst
p=argparse.ArgumentParser();p.add_argument('--working-toc',action='store_true');args=p.parse_args()
P=Path(__file__).resolve().parents[1]
for src,out in [('main.typ','paper_preview.pdf'),('supplementary_results.typ','supplementary_results.pdf'),('cover.typ','cover_preview.pdf')]:
 typst.compile(str(P/src),output=str(P/out),root=str(P))
 print(out)
if args.working_toc:
 typst.compile(str(P/'main.typ'),output=str(P/'working_with_toc.pdf'),root=str(P),sys_inputs={'toc':'true'})
 print('working_with_toc.pdf（非正式匿名版）')

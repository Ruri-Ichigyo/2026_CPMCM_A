"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

调用 Typst CLI（0.15.1）编译三份交付 PDF。固定 SOURCE_DATE_EPOCH，使同一源码
每次编译得到逐字节相同的 PDF，FINAL_AUDIT.md 记录的 SHA256 才可复核。
"""
from pathlib import Path
import argparse
import os
import subprocess
p=argparse.ArgumentParser();p.add_argument('--working-toc',action='store_true');args=p.parse_args()
P=Path(__file__).resolve().parents[1]
# 2026-01-01T00:00:00Z：仅用于可复现构建，不是真实交付时间。
env={**os.environ,'SOURCE_DATE_EPOCH':'1767225600'}
def build(src,out,extra=()):
 subprocess.run(['typst','compile','--font-path',str(P/'fonts'),'--root',str(P),*extra,str(P/src),str(P/out)],check=True,env=env)
 print(out)
for src,out in [('main.typ','paper_preview.pdf'),('supplementary_results.typ','supplementary_results.pdf'),('cover.typ','cover_preview.pdf')]:
 build(src,out)
# main.pdf 只是 paper_preview.pdf 的副本，便于直接打开当前编译结果（.gitignore 已排除）。
(P/'main.pdf').write_bytes((P/'paper_preview.pdf').read_bytes())
print('main.pdf')
if args.working_toc:
 build('main.typ','working_with_toc.pdf',extra=('--input','toc=true'))
 print('working_with_toc.pdf（非正式匿名版）')

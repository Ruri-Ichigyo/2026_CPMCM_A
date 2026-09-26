"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；发布日期：[待参赛队确认]。
打包可编辑论文和必要复算依赖，不声称恢复缺失的历史原始计划。
"""
from pathlib import Path
import zipfile,json,hashlib
P=Path(__file__).resolve().parents[1];B=P.parent
selected=['paper','main.typ','refs.bib','tables','assets','official','赛题','evidence/official-rules','evidence/cabp-results-delivery/03_CABP新方案','evidence/cabp-results-delivery/02_Phase0_DNS失败/code','evidence/cabp-results-delivery/02_Phase0_DNS失败/official','evidence/cabp-results-delivery/README_项目总览.md']
project_paths=[B/x for x in selected]+[B.parent/'docs/delivery/PACKAGE_CONTENTS.md']
def usable(p):return p.is_file() and not any(x in p.parts for x in ['__pycache__','.mpl-cache','mpl-cache','.DS_Store'])
for name,paths,base in [('paper_editable.zip',[P],P.parent),('2026huaweicup_paper_project.zip',project_paths,B.parent)]:
 dest=B.parent/name;count=0
 with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for root in paths:
   for f in sorted(root.rglob('*')) if root.is_dir() else [root]:
    if usable(f):z.write(f,f.relative_to(base));count+=1
 with zipfile.ZipFile(dest) as z:assert z.testzip() is None
 print(name,count,'files',round(dest.stat().st_size/1048576,2),'MiB',hashlib.sha256(dest.read_bytes()).hexdigest())

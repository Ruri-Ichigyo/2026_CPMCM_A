"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

用当前 main.typ 重出正式提交快照 `04_delivery/submission/A<队号>.pdf` 并重算 MD5。

流程：先运行 scripts/compile_paper.py（固定 SOURCE_DATE_EPOCH，逐字节可复现）生成
main.pdf，再把 main.pdf 复制为提交文件名，最后写同名 .md5 校验文件。快照是源码的
一次冻结：此后修改 sections/ 不会自动更新它，需要重新运行本脚本。
"""
from pathlib import Path
import hashlib
import subprocess
import sys
P = Path(__file__).resolve().parents[1]
SUB = P.parent / "submission"
TEAM = "26105370025"
subprocess.run([sys.executable, str(P / "scripts" / "compile_paper.py")], check=True)
name = f"A{TEAM}.pdf"
pdf = SUB / name
pdf.write_bytes((P / "main.pdf").read_bytes())
digest = hashlib.md5(pdf.read_bytes()).hexdigest()
(SUB / f"A{TEAM}.md5").write_text(f"{digest}  {name}\n")
print(f"{name}: {pdf.stat().st_size} bytes, md5 {digest}")

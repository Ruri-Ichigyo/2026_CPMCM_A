"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：GPT-6 Astra；开发机构：OpenAI；发布日期：2026年9月。

扫描 `main.typ` 实际包含的分章，列出它们引用的插图，写出
`figures/source/figure_index.json`（相对路径、sha256、引用它的分章）。
论文只使用这份索引列出的图；未被引用的图不应留在 figures/ 内。
"""
from pathlib import Path
import hashlib
import json
import re
P = Path(__file__).resolve().parents[1]
SECTION_ORDER = [
    "abstract", "problem_statement", "analysis", "assumptions_symbols",
    "problem1", "problem2", "problem3", "ablation_study", "evaluation",
    "conclusion", "ai_statement", "appendix_code", "appendix_results",
]
index: dict[str, dict] = {}
for name in SECTION_ORDER:
    path = P / "sections" / f"{name}.typ"
    for ref in re.findall(r'image\(\s*"([^"]+)"', path.read_text(encoding="utf-8")):
        rel = (path.parent / ref).resolve().relative_to(P).as_posix()
        target = P / rel
        if not target.exists():
            raise SystemExit(f"{name}.typ 引用了不存在的插图：{rel}")
        entry = index.setdefault(rel, {"sha256": hashlib.sha256(target.read_bytes()).hexdigest(), "used_by": []})
        entry["used_by"].append(f"sections/{name}.typ")
out = P / "figures" / "source" / "figure_index.json"
out.write_text(json.dumps(dict(sorted(index.items())), ensure_ascii=False, indent=2) + "\n")
present = sorted(p.relative_to(P).as_posix() for p in (P / "figures" / "svg").glob("*.svg"))
orphan = [p for p in present if p not in index]
print(f"{out.relative_to(P)}: {len(index)} 张被引用")
print("未被任何分章引用的 SVG：", orphan or "无")

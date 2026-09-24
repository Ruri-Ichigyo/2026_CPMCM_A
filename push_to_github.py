"""把 upload_staging 下的文件一次性提交到 GitHub 仓库 lanshi17/2026_CPMCM_A。

用法（token 只作为命令行参数传入，不写文件、不落盘）：
    python push_to_github.py <TOKEN>

流程：读默认分支 -> 建 blob -> 建 tree -> 建 commit -> 更新 ref。
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

OWNER = "lanshi17"
REPO = "2026_CPMCM_A"
STAGING = r"C:\Users\11618\WorkBuddy\2026-09-24-11-28-03\upload_staging"
COMMIT_MSG = (
    "feat: CABP 算法实现、实验报告与后 90 图全量验证结果\n\n"
    "- code/: CABP 划分、热点合并、关键路径调度与官方复核脚本\n"
    "- reports/: 结果报告、候选成绩、合并审计、解释器等价性核对\n"
    "- reports/算法效果评估_只读分析.md: 后 90 图效果评估\n"
    "- reports/full_validation_*: 90 图 x 5 核 x 3 题共 1350 条成绩\n"
    "- figures/: 中文矢量数据图(PDF)与预览图(PNG)\n"
    "排除 code/outputs 原始跑批输出(844 MB)、.venv 与 __pycache__"
)


def api(token, method, path, payload=None):
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise SystemExit(f"HTTP {e.code} on {method} {path}\n{body[:800]}")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python push_to_github.py <TOKEN>")
    token = sys.argv[1].strip()

    info = api(token, "GET", f"/repos/{OWNER}/{REPO}")
    branch = info["default_branch"]
    print(f"repo: {info['full_name']}  default_branch: {branch}")

    base_sha = api(token, "GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{branch}")["object"]["sha"]
    base_tree = api(token, "GET", f"/repos/{OWNER}/{REPO}/git/commits/{base_sha}")["tree"]["sha"]
    print(f"base commit: {base_sha[:12]}")

    tree = []
    n = 0
    for root, dirs, files in os.walk(STAGING):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".venv", ".git")]
        for f in sorted(files):
            full = os.path.join(root, f)
            rel = os.path.relpath(full, STAGING).replace("\\", "/")
            with open(full, "rb") as fh:
                raw = fh.read()
            is_text = rel.endswith(
                (".py", ".md", ".csv", ".json", ".txt", ".yml", ".yaml", ".toml")
            )
            if is_text:
                blob = api(
                    token,
                    "POST",
                    f"/repos/{OWNER}/{REPO}/git/blobs",
                    {"content": raw.decode("utf-8"), "encoding": "utf-8"},
                )
            else:
                blob = api(
                    token,
                    "POST",
                    f"/repos/{OWNER}/{REPO}/git/blobs",
                    {"content": base64.b64encode(raw).decode(), "encoding": "base64"},
                )
            tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
            n += 1
            print(f"  blob {n:>2} {rel} ({len(raw)} B)")

    new_tree = api(
        token, "POST", f"/repos/{OWNER}/{REPO}/git/trees", {"base_tree": base_tree, "tree": tree}
    )
    commit = api(
        token,
        "POST",
        f"/repos/{OWNER}/{REPO}/git/commits",
        {"message": COMMIT_MSG, "tree": new_tree["sha"], "parents": [base_sha]},
    )
    api(
        token,
        "PATCH",
        f"/repos/{OWNER}/{REPO}/git/refs/heads/{branch}",
        {"sha": commit["sha"]},
    )
    print()
    print(f"DONE  files={n}  commit={commit['sha']}")
    print(f"https://github.com/{OWNER}/{REPO}/commit/{commit['sha']}")


if __name__ == "__main__":
    main()

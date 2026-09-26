#!/usr/bin/env sh
# 拉取论文构建所需的开源 CJK 字体到本目录（字体二进制不入库）。
# 用法: sh fetch.sh   （需要网络；约 180MB）
set -e
cd "$(dirname "$0")"

NOTO_BASE="https://github.com/notofonts/noto-cjk/raw/main"
LXGW_TAG="v1.520"
LXGW_BASE="https://github.com/lxgw/LxgwWenKai/releases/download/${LXGW_TAG}"

# 思源宋体/Noto Serif CJK SC（正文宋体）与思源黑体/Noto Sans CJK SC（标题黑体），
# 采用简体中文区域完整 OTF（每只 16-33MB）。
FILES="
Serif/OTF/SimplifiedChinese/NotoSerifCJKsc-Regular.otf
Serif/OTF/SimplifiedChinese/NotoSerifCJKsc-Bold.otf
Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf
Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Bold.otf
"
for f in $FILES; do
  out="$(basename "$f")"
  [ -s "$out" ] && { echo "已存在: $out"; continue; }
  echo "下载: $f"
  curl -fL --retry 3 -o "$out" "${NOTO_BASE}/${f}"
done

# 霞鹜文楷（封面楷体；Medium 供加粗使用）
for w in Regular Medium; do
  out="LXGWWenKai-${w}.ttf"
  [ -s "$out" ] && { echo "已存在: $out"; continue; }
  echo "下载: $out"
  curl -fL --retry 3 -o "$out" "${LXGW_BASE}/${out}"
done

echo "完成。构建命令："
echo "  typst compile --font-path fonts --ignore-system-fonts main.typ main.pdf"

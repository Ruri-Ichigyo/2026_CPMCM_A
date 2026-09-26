# fonts/ — 论文构建字体（不入库）

本目录存放 `main.typ` 引用的三个 CJK 字体族的字体文件。二进制文件被
`.gitignore` 排除，克隆仓库后执行一次：

```sh
sh fetch.sh
```

随后用自包含方式构建（不依赖系统字体，任何机器产出一致）：

```sh
typst compile --font-path fonts --ignore-system-fonts main.typ main.pdf
```

| 常量（main.typ） | 字体族 | 文件 | 来源 / 许可 |
|---|---|---|---|
| `songti`（正文宋体） | Noto Serif CJK SC | `NotoSerifCJKsc-{Regular,Bold}.otf` | [notofonts/noto-cjk](https://github.com/notofonts/noto-cjk)（思源宋体同源设计），SIL OFL 1.1 |
| `heiti`（标题黑体） | Noto Sans CJK SC | `NotoSansCJKsc-{Regular,Bold}.otf` | 同上，SIL OFL 1.1 |
| `kaiti`（封面楷体） | LXGW WenKai | `LXGWWenKai-{Regular,Medium}.ttf` | [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai)，SIL OFL 1.1 |

均为 SIL OFL 1.1 开源许可，可自由分发与嵌入 PDF。

**为什么不内置华文/苹果字体**：竞赛模板惯用的宋体-华文系列
（Songti SC、STSong、Heiti SC、PingFang SC、Kaiti SC、STKaiti）为
Apple/华文授权字体，不在 GitHub 合法分发，故以上述开源替代承担同等
版式语义；字体在导出 PDF 时全部嵌入，阅读与打印不受本机字体影响。

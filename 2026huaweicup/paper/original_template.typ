// ============================================================
// 2026 “华为杯”中国研究生数学建模竞赛 Typst 模板（Mac / VS Code）
// 版式参考用户提供的模板图片；论文结构按用户要求调整。
// ============================================================

// ------------------------------------------------------------
// 0. 先修改这里
// ------------------------------------------------------------
#let paper-title = [服务于脑机接口与精神性疾病诊断的脑电图计算模型]
#let school-name = [填写学校名称]
#let team-number = [填写参赛队号]
#let member-one = [队员一]
#let member-two = [队员二]
#let member-three = [队员三]

// ------------------------------------------------------------
// 1. 字体（针对 macOS，尽量避免大量“字体不存在”警告）
// ------------------------------------------------------------
#let songti = ("Songti SC", "STSong")
#let heiti = ("Heiti SC", "PingFang SC")
#let kaiti = ("Kaiti SC", "STKaiti", "Songti SC")

// ------------------------------------------------------------
// 2. 全局页面与正文
// ------------------------------------------------------------
#set page(
  paper: "a4",
  margin: (
    top: 2.35cm,
    bottom: 2.15cm,
    left: 2.55cm,
    right: 2.55cm,
  ),
  header: none,
)

#set text(
  font: songti,
  size: 12pt,
  lang: "zh",
)

// 接近 Word 小四宋体、单倍行距的视觉效果
#set par(
  justify: true,
  first-line-indent: 2em,
  leading: 0.25em,
)

#set heading(numbering: none)

// 一级标题：四号黑体、居中
#show heading.where(level: 1): set align(center)
#show heading.where(level: 1): set text(
  font: heiti,
  size: 14pt,
  weight: "bold",
)
#show heading.where(level: 1): set block(
  above: 1.0em,
  below: 0.8em,
)

// 二级标题：小四号，黑体风格
#show heading.where(level: 2): set text(
  font: heiti,
  size: 12pt,
  weight: "bold",
)
#show heading.where(level: 2): set block(
  above: 0.8em,
  below: 0.4em,
)

// 三级标题：小四号宋体
#show heading.where(level: 3): set text(
  font: songti,
  size: 12pt,
)

// ------------------------------------------------------------
// 3. 一条“填写横线”
// ------------------------------------------------------------
#let fill-line(value) = block(width: 100%)[
  #align(left)[#value]
  #v(1pt)
  #line(length: 100%, stroke: 0.8pt)
]

// ============================================================
// 4. 封面（不显示页码）
// ============================================================
#set page(
  header: none,
  footer: none,
  numbering: none,
)

#align(center)[
  #v(0.3cm)

  #grid(
    columns: (1.45fr, 1fr, 1fr, 1fr),
    gutter: 0.22cm,
    align: center + horizon,
    image("assets/logo1.png", height: 2.0cm),
    image("assets/logo2.png", height: 2.0cm),
    image("assets/logo3.png", height: 2.15cm),
    image("assets/logo4.png", height: 2.0cm),
  )

  #v(1.35cm)

  #text(font: kaiti, size: 18pt, weight: "bold")[
    中国研究生创新实践系列大赛
  ]
  #v(0.25cm)
  #text(font: kaiti, size: 21pt, weight: "bold")[
    “华为杯” 第二十三届中国研究生
  ]
  #v(0.25cm)
  #text(font: kaiti, size: 21pt, weight: "bold")[
    数学建模竞赛
  ]
]

#v(2.2cm)

#grid(
  columns: (3.1cm, 1fr),
  gutter: 0.35cm,
  row-gutter: 0.65cm,
  align: (left + bottom, left + bottom),

  text(font: songti, size: 16pt)[学　　校],
  fill-line(school-name),

  text(font: songti, size: 16pt)[参赛队号],
  fill-line(team-number),
)

#v(0.1cm)

#grid(
  columns: (3.1cm, 0.8cm, 1fr),
  gutter: 0.25cm,
  row-gutter: 0.12cm,
  align: (left + horizon, left + bottom, left + bottom),

  text(font: songti, size: 16pt)[队员姓名],
  [1.],
  fill-line(member-one),

  [],
  [2.],
  fill-line(member-two),

  [],
  [3.],
  fill-line(member-three),
)

// ============================================================
// 5. 摘要页：从这里开始第 1 页
// ============================================================
#pagebreak()

// 注意：封面之前设置过 footer: none，这里必须显式恢复 footer: auto。
#set page(
  header: none,
  footer: auto,
  numbering: "1",
  number-align: center + bottom,
)
#counter(page).update(1)

#align(center)[
  #text(font: kaiti, size: 16pt, weight: "bold")[
    中国研究生创新实践系列大赛
  ]
  #v(0.15cm)
  #text(font: kaiti, size: 17pt, weight: "bold")[
    “华为杯” 第二十三届中国研究生数学建模竞赛
  ]
]

#v(0.95cm)

// 论文题目：三号黑体（16pt）
#grid(
  columns: (2.4cm, 1fr),
  gutter: 0.25cm,
  align: (left + bottom, left + bottom),

  text(font: heiti, size: 16pt, weight: "bold")[题　目：],
  block(width: 100%)[
    #align(center)[
      #text(font: heiti, size: 16pt, weight: "bold")[#paper-title]
    ]
    #v(1pt)
    #line(length: 100%, stroke: 0.75pt)
  ],
)

#v(1.1cm)

#align(center)[
  #text(font: heiti, size: 14pt, weight: "bold")[摘　要]
]

#v(0.6em)

【此处填写论文摘要。建议首先用一段总述交代研究背景、数据和总体技术路线，然后分别概括问题一、问题二、问题三采用的模型、求解方法和主要结果，最后概括模型优势、局限和应用价值。】

【问题一摘要占位：核心思路、模型或算法、关键结果。】

【问题二摘要占位：核心思路、模型或算法、关键结果。】

【问题三摘要占位：核心思路、模型或算法、关键结果。】

【总结性摘要占位：模型评价、创新点或应用价值。】

#v(0.8em)

#text(font: heiti, size: 12pt, weight: "bold")[关键词：]
脑电图；脑机接口；精神性疾病诊断；计算模型；【关键词5】

// ============================================================
// 6. 目录
// ============================================================
#pagebreak()

#align(center)[
  #text(font: heiti, size: 14pt, weight: "bold")[目　录]
]
#v(0.5em)

#outline(
  title: none,
  depth: 3,
  indent: 1.6em,
)

// ============================================================
// 7. 正文
// ============================================================
#pagebreak()

= 一、问题重述

== 1.1 问题背景

【此处结合赛题重新梳理研究背景。建议说明脑机接口与精神/神经系统疾病研究中 EEG 的价值、应用场景，以及当前 EEG 计算建模面临的数据噪声、个体差异、时空特征复杂等困难。】

【正文占位……】

== 1.2 问题提出

【不要简单复制题目原文，应把赛题任务转化为可建模、可计算、可验证的问题。】

问题一：【问题一的核心目标与输入输出。】

问题二：【问题二的核心目标与输入输出。】

问题三：【问题三的核心目标与输入输出。】


= 二、模型假设

为保证模型具有可求解性，并在不违背题目条件的前提下，对研究对象作如下假设：

（1）【模型假设 1。】

（2）【模型假设 2。】

（3）【模型假设 3。】

（4）【模型假设 4。】

（5）【模型假设 5。】

（6）【模型假设 6。】

【继续补充。】


= 三、符号说明

本文涉及的主要符号如表 1 所示。

#align(center)[表 1　符号说明]
#v(0.15em)
#table(
  columns: (2.3cm, 8.3cm, 2.5cm),
  align: (center, center, center),
  stroke: 0.5pt,
  inset: 6pt,

  [符号], [含义], [单位],
  [$x_i$], [第 $i$ 个样本或观测向量], [—],
  [$y_i$], [第 $i$ 个样本对应的目标变量], [—],
  [$N$], [样本数量], [个],
  [$f_s$], [EEG 信号采样频率], [Hz],
)

【根据后续模型继续补充符号。】


= 四、问题一模型建立与求解

== 4.1 问题描述与分析

【说明问题一需要解决什么、已有数据能提供什么、主要难点是什么，以及为什么选择后续模型。】

【正文占位……】

== 4.2 模型建立

【给出问题一的模型定义、变量、目标函数、约束条件、关键公式和推导。】

示例公式：
$ y = f(x; theta) $

其中，$x$ 表示【待补充】，$theta$ 表示【待补充】，$y$ 表示【待补充】。

【正文占位……】

== 4.3 模型求解及结果与分析

【说明求解流程、参数设置、实验结果与指标，并解释结果产生的原因。】

【结果表/图占位……】

== 4.4 【问题一后续小节标题待补充】

【可放参数讨论、敏感性分析、可视化、机制解释或补充实验。】


= 五、问题二模型建立与求解

== 5.1 问题描述与分析

【说明问题二的目标，以及它与问题一之间的承接关系。】

【正文占位……】

== 5.2 模型建立

【给出问题二模型、目标函数、约束、特征或算法结构。】

【正文占位……】

== 5.3 模型求解及结果与分析

【给出求解过程、实验设置、结果和解释。】

【结果表/图占位……】

== 5.4 【问题二后续小节标题待补充】

【预留文字占位……】


= 六、问题三模型建立与求解

== 6.1 问题描述与分析

【说明问题三的研究目标、前两问结果如何被利用，以及主要建模难点。】

【正文占位……】

== 6.2 模型建立

【给出问题三模型、关键变量、公式、约束和算法流程。】

【正文占位……】

== 6.3 模型求解及结果与分析

【给出问题三的求解结果、评价指标、对比实验及结果解释。】

【结果表/图占位……】

== 6.4 【问题三后续小节标题待补充】

【预留文字占位……】


= 七、模型评价与改进

== 7.1 模型优点

（1）【模型优点 1。】

（2）【模型优点 2。】

（3）【模型优点 3。】

== 7.2 模型不足

（1）【模型不足 1。】

（2）【模型不足 2。】

（3）【模型不足 3。】

== 7.3 模型改进

针对上述不足，可从以下方面进一步改进：

（1）【改进方向 1。】

（2）【改进方向 2。】

（3）【改进方向 3。】

// ============================================================
// 8. 参考文献
// ============================================================
#pagebreak()

= 参考文献

【正文引用示例：已有研究提出了相关 EEG 建模方法 @example1。】

#bibliography(
  "refs.bib",
  title: none,
  style: "ieee",
)

// ============================================================
// 9. 附录
// ============================================================
#pagebreak()

= 附录

【当正文中结果较多、代码较长或有额外支撑材料时，可放入附录。】

== 附录 A　主要程序代码

【此处放置关键程序、伪代码或算法流程。】

```python
# 示例占位

def solve_model(data):
    result = None
    return result
```

== 附录 B　补充结果

【放置正文不宜展开的大表格、补充实验、参数结果或其他支撑材料。】

// 版式修复：以 original_template.typ 为基准；正文、公式、数据及引用保持不变。
#let school-name = [湖南农业大学]
#let team-number = [26105370025]
#let member-one = [杨正帅]
#let member-two = [张  #h(0.7em)睿]
#let member-three = [黄庭婷]

// ------------------------------------------------------------
// 1. 字体（针对 macOS，尽量避免大量“字体不存在”警告）
// ------------------------------------------------------------
#let songti = ("Noto Serif CJK SC", "Songti SC", "STSong")
#let heiti = ("Noto Sans CJK SC", "Heiti SC", "PingFang SC")
#let kaiti = ("LXGW WenKai", "Kaiti SC", "STKaiti", "Songti SC")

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
  font: ("Noto Serif CJK SC", "Songti SC", "STSong"),
  size: 12pt,
  lang: "zh",
)

// 接近 Word 小四宋体、单倍行距的视觉效果
#set par(
  justify: true,
  first-line-indent: (
    amount: 2em,
    all: true,
  ),
  leading: 0.45em,
  spacing: 0.65em,
)

#let cn-heading = (
  "一", "二", "三", "四", "五",
  "六", "七", "八", "九", "十",
)

#set heading(
  numbering: (..nums) => {
    let ns = nums.pos()

    if ns.len() == 1 {
      cn-heading.at(ns.at(0) - 1) + "、"
    } else {
      ns.map(n => str(n)).join(".")
    }
  },
)

// ------------------------------------------------------------
// 标题段前 / 段后间距
// 原则：段前略大、段后略小，层级越低越紧凑
// ------------------------------------------------------------

// 一级标题：如“一、问题重述”“四、问题一”——按华为杯规范：四号黑体，居中
#show heading.where(level: 1): it => block(
  above: 1.35em,
  below: 0.85em,
  width: 100%,
)[
  #align(center)[#text(font: ("Noto Sans CJK SC", "Heiti SC", "PingFang SC"), size: 14pt, weight: "bold")[#it]]
]

// 二级标题：如“4.1 模型建立”“4.2 优化目标与约束”——四号/小四号黑体
#show heading.where(level: 2): it => block(
  above: 1.05em,
  below: 0.50em,
)[
  #text(font: ("Noto Sans CJK SC", "Heiti SC", "PingFang SC"), size: 12pt, weight: "bold")[#it]
]

// 三级标题：若后面使用“4.1.1”之类的小标题
#show heading.where(level: 3): it => block(
  above: 0.75em,
  below: 0.35em,
)[
  #text(font: ("Noto Sans CJK SC", "Heiti SC", "PingFang SC"), size: 12pt, weight: "bold")[#it]
]


// 保持现有编号、公式、图表和分章结构。
#set math.equation(numbering: "(1)")
#set figure(numbering: "1")
#show raw: set text(font: ("Noto Serif CJK SC", "Songti SC", "STSong"), size: 12pt)
#show figure.caption: set par(first-line-indent: 0em, justify: false)
#show table.cell: set par(first-line-indent: 0em)

#let fill-line(value) = block(width: 100%)[
  #move(dy: 4pt)[
    #pad(left: 3cm)[
      #text(font: ("Noto Serif CJK SC", "Songti SC", "STSong"), size: 16pt)[#value]
    ]
  ]
  #line(length: 100%, stroke: 0.8pt)
]

#let fill-line-member(value) = block(width: 100%)[
  #move(dy: 7pt)[
    #pad(left: 2.1cm)[
      #text(font: ("Noto Serif CJK SC", "Songti SC", "STSong"), size: 16pt)[#value]
    ]
  ]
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

  #text(font: ("LXGW WenKai", "Kaiti SC", "STKaiti"), size: 18pt, weight: "bold")[
    中国研究生创新实践系列大赛
  ]
  #v(0.25cm)
  #text(font: ("LXGW WenKai", "Kaiti SC", "STKaiti"), size: 21pt, weight: "bold")[
    “华为杯” 第二十三届中国研究生
  ]
  #v(0.25cm)
  #text(font: ("LXGW WenKai", "Kaiti SC", "STKaiti"), size: 21pt, weight: "bold")[
    数学建模竞赛
  ]
]

#v(2.2cm)

#grid(
  columns: (3.1cm, 1fr),
  gutter: 0.25cm,
  row-gutter: 0.65cm,
  align: (left + bottom, left + bottom),

  text(font: ("Noto Serif CJK SC", "Songti SC", "STSong"), size: 16pt)[学　　校],
  fill-line(school-name),

  text(font: ("Noto Serif CJK SC", "Songti SC", "STSong"), size: 16pt)[参赛队号],
  fill-line(team-number),
)

#v(0.1cm)

#text(font: ("Noto Serif CJK SC", "Songti SC", "STSong"), size: 16pt)[
  #grid(
    columns: (3.1cm, 0.8cm, 1fr),
    gutter: 0.25cm,
    row-gutter: 0.12cm,
    align: (left + horizon, left + bottom, left + bottom),

    [队员姓名],
    [1.],
    fill-line-member(member-one),

    [],
    [2.],
    fill-line-member(member-two),

    [],
    [3.],
    fill-line-member(member-three),
  )
]


// 原模板摘要页：封面不编号，自摘要开始重新编号为 1。
#pagebreak()
#set page(header: none, footer: auto, numbering: "1", number-align: center + bottom)
#counter(page).update(1)

#align(center)[
  #text(font: ("LXGW WenKai", "Kaiti SC", "STKaiti"), size: 16pt, weight: "bold")[中国研究生创新实践系列大赛]
  #v(0.15cm)
  #text(font: ("LXGW WenKai", "Kaiti SC", "STKaiti"), size: 17pt, weight: "bold")[“华为杯” 第二十三届中国研究生数学建模竞赛]
]
#v(0.95cm)

// 摘要源文件逐字节保留：仅在 include 的局部作用域替换现有标题元素的外观。
#let abstract-title(body) = grid(
  columns: (2.4cm, 1fr),
  gutter: 0.25cm,
  align: (left + bottom, left + bottom),
  text(font: ("Noto Sans CJK SC", "Heiti SC", "PingFang SC"), size: 16pt, weight: "bold")[题　目：],
  block(width: 100%)[
    #block(width: 100%)[
      #set align(center)
      #body
    ]
    #v(-2pt)
    #line(length: 100%, stroke: 0.75pt)
  ],
)
#{
  // 当前 abstract.typ 仅有题目与“摘要”两处 align；不改其中任何文字和表达式。
  show align: it => {
    if it.body == [摘要] {
      block(width: 100%)[
        #set align(center)
        #text(font: ("Noto Sans CJK SC", "Heiti SC", "PingFang SC"), size: 14pt, weight: "bold")[摘　要]
      ]
      v(0.6em)
    } else {
      abstract-title(it.body)
    }
  }
  show v.where(amount: 1em): v(1.1cm)
  show strong: it => {
    if it.body == [关键词：] {
      text(font: ("Noto Sans CJK SC", "Heiti SC", "PingFang SC"), size: 12pt, weight: "bold", it.body)
    } else { it }
  }
  include "sections/abstract.typ"
}

#pagebreak()
#if sys.inputs.at("toc",default:"false") == "true" {
 outline(title:[工作版目录])
 pagebreak()
}


#align(center)[
  #text(font: ("Noto Sans CJK SC", "Heiti SC", "PingFang SC"), size: 16pt, weight: "bold")[目　录]
]

#v(1em)

#outline(
  title: none,
  depth: 2,
  indent: auto,
)

#pagebreak()

#include("sections/problem_statement.typ")
#include("sections/analysis.typ")
#include("sections/assumptions_symbols.typ")
#include("sections/problem1.typ")
#include("sections/problem2.typ")
#include("sections/problem3.typ")
#include("sections/ablation_study.typ")
#include("sections/evaluation.typ")
#include("sections/conclusion.typ")
#pagebreak()
#heading(numbering: none)[参考文献]
#include("bibliography.typ")
#pagebreak()
#include("sections/ai_statement.typ")
#include("sections/appendix_code.typ")
#include("sections/appendix_results.typ")

#pagebreak()




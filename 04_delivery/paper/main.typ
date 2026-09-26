// 版式修复：以 original_template.typ 为基准；正文、公式、数据及引用保持不变。
#let school-name = [湖南农业大学]
#let team-number = [26105370025]
#let member-one = [杨正帅]
#let member-two = [张睿]
#let member-three = [黄庭婷]

// ------------------------------------------------------------
// 1. 字体：全部使用 fonts/ 目录随附的开源 CJK 字体（sh fonts/fetch.sh 下载），
//    构建：typst compile --font-path fonts --ignore-system-fonts main.typ main.pdf
//    宋体→Noto Serif CJK SC（思源宋体同源），黑体→Noto Sans CJK SC，楷体→霞鹜文楷
// ------------------------------------------------------------
#let songti = ("Noto Serif CJK SC",)
#let heiti = ("Noto Sans CJK SC",)
#let kaiti = ("LXGW WenKai",)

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
  leading: 0.45em,
)

#set heading(numbering: "1.1")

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


// 保持现有编号、公式、图表和分章结构。
#set math.equation(numbering: "(1)")
#set figure(numbering: "1")
#show raw: set text(font: songti, size: 12pt)
#show figure.caption: set par(first-line-indent: 0em, justify: false)
#show table.cell: set par(first-line-indent: 0em)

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


// 原模板摘要页：封面不编号，自摘要开始重新编号为 1。
#pagebreak()
#set page(header: none, footer: auto, numbering: "1", number-align: center + bottom)
#counter(page).update(1)

#align(center)[
  #text(font: kaiti, size: 16pt, weight: "bold")[中国研究生创新实践系列大赛]
  #v(0.15cm)
  #text(font: kaiti, size: 17pt, weight: "bold")[“华为杯” 第二十三届中国研究生数学建模竞赛]
]
#v(0.95cm)

// 摘要源文件逐字节保留：仅在 include 的局部作用域替换现有标题元素的外观。
#let abstract-title(body) = grid(
  columns: (2.4cm, 1fr),
  gutter: 0.25cm,
  align: (left + bottom, left + bottom),
  text(font: heiti, size: 16pt, weight: "bold")[题　目：],
  block(width: 100%)[
    #block(width: 100%)[
      #set align(center)
      #body
    ]
    #v(1pt)
    #line(length: 100%, stroke: 0.75pt)
  ],
)
#{
  // 当前 abstract.typ 仅有题目与“摘要”两处 align；不改其中任何文字和表达式。
  show align: it => {
    if it.body == [摘要] {
      block(width: 100%)[
        #set align(center)
        #text(font: heiti, size: 14pt, weight: "bold")[摘　要]
      ]
      v(0.6em)
    } else {
      abstract-title(it.body)
    }
  }
  show v.where(amount: 1em): v(1.1cm)
  show strong: it => {
    if it.body == [关键词：] {
      text(font: heiti, size: 12pt, weight: "bold", it.body)
    } else { it }
  }
  include "sections/abstract.typ"
}

#pagebreak()
#if sys.inputs.at("toc",default:"false") == "true" {
 outline(title:[工作版目录])
 pagebreak()
}
#include "sections/problem_statement.typ"
#include "sections/analysis.typ"
#include "sections/assumptions_symbols.typ"
#include "sections/problem1.typ"
#include "sections/problem2.typ"
#include "sections/problem3.typ"
#include "sections/ablation_study.typ"
#include "sections/evaluation.typ"
#include "sections/conclusion.typ"
#pagebreak()
#heading(numbering:none)[参考文献]
#include "bibliography.typ"
#pagebreak()
#include "sections/ai_statement.typ"
#include "sections/appendix_code.typ"
#include "sections/appendix_results.typ"
#pagebreak()
#include "sections/appendix_d.typ"

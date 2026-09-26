#import "generated_tables.typ": *
#let stats = json("data/recomputed_aggregate.json")
#let stat(p, n, group: "all") = stats.find(x => x.problem == p and x.cores == n and x.group == group)
#let fmt(x, digits: 4) = {
 let scale = calc.pow(10, digits)
 let v = str(calc.round(x * scale))
 if digits == 0 { v } else {
  let v = "0" * calc.max(0, digits + 1 - v.len()) + v
  v.slice(0, v.len() - digits) + "." + v.slice(v.len() - digits)
 }
}
#let ptext(body) = body
#let fig(file, caption, width: 100%) = figure(image("figures/svg/" + file + ".svg", width: width), caption: caption, gap: 0.65em)
#let result-table(body, caption) = figure(body, kind: table, caption: caption)
#let refs = (kwok: 1, graham1969: 2, ullman1975: 3, tso: 4, heft: 5, kwok1996: 6, yang1994: 7, arabnejad2014: 8, ilavarasan2007: 9, sinnen2007: 10, metis: 11, parhami2002: 12, jia2020dnns: 13, chen2021tvm: 14, herrmann2020: 15, li2023: 16, zhao2024: 17, cabp: 18, memory: 19, belady: 20)
#let refcite(key) = box[
  #move(dy: -0.4em)[
    #text(
      size: 8.5pt,
      "[" + str(refs.at(key)) + "]",
    )
  ]
]
#let ai-note = [本节统计整理与绘图使用人工智能工具辅助：OpenAI Codex；型号/版本与发布日期均为“待参赛队确认”；开发机构为 OpenAI。数据来源为固定分支记录，工具未用于生成实验观测值。]
// ============================================================
// 论文原生矢量示意图组件
// ============================================================

#let diagram-blue = rgb("#ECF3FA")
#let diagram-orange = rgb("#FBF0E2")
#let diagram-green = rgb("#E9F4EE")
#let diagram-gray = rgb("#F2F4F6")
#let diagram-stroke = rgb("#667780")

#let diagram-box(
  title,
  body,
  fill-color: diagram-gray,
  width: 100%,
) = block(
  width: width,
  inset: (x: 8pt, y: 7pt),
  stroke: 0.8pt + diagram-stroke,
  fill: fill-color,
  radius: 2pt,
)[
  #align(center)[
    #text(size: 10.5pt, weight: "semibold")[#title] \
    #v(0.15em)
    #text(size: 9pt)[#body]
  ]
]

#let diagram-harrow = align(center)[
  #text(size: 13pt)[→]
]

#let diagram-varrow = align(center)[
  #text(size: 13pt)[↓]
]
// ============================================================
// 论文原生矢量示意图组件：黑白版
// ============================================================

#let diagram-blue = white
#let diagram-orange = white
#let diagram-green = white
#let diagram-gray = white

#let diagram-stroke = 0.9pt + black

#let diagram-box(
  title,
  body,
  fill-color: white,
  width: 100%,
) = block(
  width: width,
  inset: 0pt,
  stroke: diagram-stroke,
  fill: fill-color,
  radius: 1.5pt,
)[
  #pad(
    x: 0.55em,
    y: 0.45em,
  )[
    #align(center)[
      #text(
        size: 10pt,
        weight: "bold",
      )[
        #title
      ]

      #v(0.18em)

      #text(
        size: 8.8pt,
      )[
        #body
      ]
    ]
  ]
]

#let diagram-harrow = align(center)[
  #text(size: 12pt)[→]
]

#let diagram-varrow = align(center)[
  #text(size: 12pt)[↓]
]
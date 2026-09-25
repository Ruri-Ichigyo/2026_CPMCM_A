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
#let refs = (kwok: 1, tso: 2, metis: 3, heft: 4, cabp: 5, memory: 6, belady: 7)
#let refcite(key) = box[
  #move(dy: -0.4em)[
    #text(
      size: 8.5pt,
      "[" + str(refs.at(key)) + "]",
    )
  ]
]
#let ai-note = [本节统计整理与绘图使用人工智能工具辅助：OpenAI Codex；型号/版本与发布日期均为“待参赛队确认”；开发机构为 OpenAI。数据来源为固定分支记录，工具未用于生成实验观测值。]

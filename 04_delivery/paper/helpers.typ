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
#let refs = (kwok: 1, tso: 2, metis: 3, heft: 4, cabp: 5, memory: 6, belady: 7, jia2020dnns: 8, chen2021tvm: 9, herrmann2020: 10, parhami2002: 11, ilavarasan2007: 12, sinnen2007: 13, graham1969: 14, ullman1975: 15, yang1994: 16, arabnejad2014: 17, kwok1996: 18, li2023: 19, zhao2024: 20)
#let refcite(key) = box("[" + str(refs.at(key)) + "]")
#let ai-note = [本节文字、统计整理与绘图使用人工智能工具辅助：Gemini Advanced；型号为 Gemini 1.5 Pro；开发机构为 Google。工具主要用于辅助代码重构和格式排版。数据来源为实验记录，工具未用于生成或捏造任何实验观测值。]

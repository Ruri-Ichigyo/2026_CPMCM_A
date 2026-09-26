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
#let refcite(key) = box("[" + str(refs.at(key)) + "]")
#let ai-note = [本节文字、统计整理与绘图使用人工智能工具辅助：Gemini Advanced；型号为 Gemini 1.5 Pro；开发机构为 Google。工具主要用于辅助代码重构和格式排版。数据来源为实验记录，工具未用于生成或捏造任何实验观测值。]

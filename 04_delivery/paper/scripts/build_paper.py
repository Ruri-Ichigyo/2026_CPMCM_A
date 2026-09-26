"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；发布日期：[待参赛队确认]。
默认只更新自动表格；--regenerate-text 会重建正文，使用前应备份人工修改。
"""
from pathlib import Path
import json,csv,shutil
import sys
P=Path(__file__).resolve().parents[1]; S=P/'sections';S.mkdir(exist_ok=True)
def put(name,text):
 target=P/name
 if target.exists() and name != 'generated_tables.typ' and '--regenerate-text' not in sys.argv: return
 target.write_text(text.strip()+'\n')
def sec(name,text):put('sections/'+name+'.typ','#import "../helpers.typ": *\n\n'+text)
agg=json.loads((P/'data/recomputed_aggregate.json').read_text())
def stat(p,n,g='all'):return next(r for r in agg if r['problem']==p and r['cores']==n and r['group']==g)
def csvrows(name):return list(csv.DictReader((P/'data'/name).open(encoding='utf-8-sig')))
def tab(headers,rows,widths=None):
 cols=str(len(headers)) if not widths else '('+', '.join(widths)+')'
 cells=lambda vals:', '.join('['+str(v).replace('_','\\_')+']' for v in vals)
 return '#table(columns: '+cols+', align: center, inset: 5pt, stroke: (bottom: 0.4pt + luma(75%)), table.header('+cells(headers)+'),\n'+',\n'.join(cells(row) for row in rows)+'\n)'
t=[]
for p in [1,2]:
 rows=[]
 for n in range(2,6):
  a=stat(p,n);rows.append([n,f"{a['mean_speedup']:.6f}",f"{a['mean_reduction_pct']:.6f}",f"{a['wins']}/{a['ties']}/{a['losses']}"])
 t.append(f'#let results{p} = [\n'+tab(['核数','平均加速比','平均降低率（%）','胜/平/负'],rows)+'\n]')
 rows=[]
 for a in csvrows('candidate_tables.csv'):
  if a['group']=='all' and int(a['problem'])==p:
   rows.append([a['cores'],a['candidate'].replace('cabp_','CABP-'),f"{float(a['mean_reduction_pct']):.6f}",f"{a['wins']}/{a['ties']}/{a['losses']}"])
 t.append(f'#let candidates{p} = [\n'+tab(['核数','单候选','平均降低率（%）','胜/平/负'],rows)+'\n]')
rows=[[r['cores'],f"{float(r['mean_l2_speedup']):.6f}",f"{100*float(r['mean_cache_hit_rate']):.4f}",r['slower_count']] for r in csvrows('l2_tables.csv')]
t.append('#let l2results = [\n'+tab(['核数','平均 L2 加速比','平均字节命中率（%）','退化组合数'],rows)+'\n]')
rows=[[r['case'],r['cores'],r['no_l2_cycles'],r['l2_cycles'],f"{float(r['l2_speedup']):.9f}"] for r in csvrows('l2_slower_cases.csv')]
t.append('#let slower = [\n'+tab(['算例','核数','无 L2 周期','有 L2 周期','L2 加速比'],rows)+'\n]')
rows=[]
for g in ['calibration_001_010','validation_011_100']:
 for p in [1,2]:
  for n in range(2,6):
   a=stat(p,n,g);rows.append(['校准' if g=='calibration_001_010' else '验证',p,n,a['cases'],f"{a['mean_speedup']:.6f}",f"{a['mean_reduction_pct']:.6f}"])
t.append('#let splitresults = [\n'+tab(['集合','问题','核数','例数','平均加速比','平均降低率（%）'],rows)+'\n]')
put('generated_tables.typ','// 由 scripts/build_paper.py 读取核验 CSV/JSON 生成；不要手工修改数字。\n'+'\n\n'.join(t))
put('helpers.typ',r'''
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
#let refs = (
  kwok: 1, graham1969: 2, tso: 3, chen2024npu: 4, heft: 5, metis: 6, herrmann2020: 7,
  herrmann2024: 8, chen2018tvm: 9, zheng2022alpa: 10, kulagina2024: 11, gonthier2023: 12,
  coffman1972: 13, jin2026hyper: 14, liu2026lattice: 15, dagli2024: 16, merkel2026: 17,
  djigal2021: 18, devaraj2023: 19, chen2024motenn: 20, belady1966: 21, zhou2025dco: 22,
  bagchi2024cobrra: 23, sullivan2024: 24,
)  // 顺序必须与 data/references_verified.json 的 id 列表一致（check_paper.py 校验）
#let refcite(key) = box("[" + str(refs.at(key)) + "]")
#let ai-note = [本节统计整理与绘图使用人工智能工具辅助：OpenAI Codex；型号/版本与发布日期均为“待参赛队确认”；开发机构为 OpenAI。数据来源为固定分支记录，工具未用于生成实验观测值。]
''')
sec('problem_statement',r'''
= 问题重述
== 问题背景
通用神经网络处理器通过多个计算核心执行网络计算图。核心内部包含不同运算与搬运流水线，并配置私有 L1 和 UB；多个核心共享 DDR。计算图既描述操作之间的数据依赖，也描述张量的存储位置和大小。因此，一条依赖不仅限制计算的先后次序，还可能触发数据搬运、同步等待或存储空间复用。

有向无环图上的静态任务调度需要在依赖关系与处理器负载之间作出选择#refcite("kwok")。对于多核 NPU，切分粒度还会改变张量跨边界的次数，相关研究亦将张量切片及数据传输纳入优化#refcite("tso")。本题的决策范围是操作分组、子图分核以及核内顺序；操作耗时、缓存策略与最终执行事件由官方模型确定。即使计算负载接近均衡，过多的边界搬运也可能抵消并行收益。

== 问题提出
问题一采用场景 A：每个子图构成独立 Task，跨子图数据通过 DDR 中转，同核的不同 Task 也不例外。在给定核心数下，需要划分计算图并安排各子图的核心和顺序，以缩短最终完成时间，同时统计新增搬运量。

问题二采用场景 B：同一核心上的多个子图可以组成一个 Task，使同核跨子图数据有机会保留在 L1 或 UB 中。跨核依赖仍需要 DDR COPY 和同步；驻留增加还可能引起容量压力及 spill。需在这一执行机制下评价和选择调度方案。

问题三在场景 B 上加入共享只读 L2。它改变部分读取的服务路径，而不改变既定的操作分组和核内顺序。本文将问题二选出的方案在无 L2 与有 L2 两种机制下配对评价，分析性能变化及退化组合。

#fig("fig01_hardware", [多核 NPU 与三个问题的执行机制。箭头表示共享存储访问关系，非实测时间线。])
''')
sec('analysis',r'''
= 问题分析
== 问题一分析
场景 A 的切图存在两个相反作用。细分能够暴露更多并行单元，给调度器留下分配空间；但同一张量跨越更多子图后，需要付出额外搬运和 Task 等待。粗分减少边界，却可能将关键路径上的大量操作固定在一个核心。单独最小化边数或单独平衡运算量，都不能直接对应最终 Makespan。

本文采用通信感知平衡划分与调度方法（Communication-Aware Balanced Partitioning，CABP）。先用张量字节数与操作周期构建加权图，以多层图划分获得初始分组；再修复商图中的环，限制通信热点合并带来的容量与并行度损失。最后结合关键路径优先级和近似最早完成时间安排核心。近似模型负责构造有限候选，官方 evaluator 负责评价可行性和真实执行时间。

== 问题二分析
场景 B 将“跨子图”与“跨核”区分开来。同核子图之间的数据局部性可能改善，但这不意味着所有数据都能无代价保留。跨子图驻留时间变长会与私有存储容量共同作用，且多个流水线和共享 DDR 的竞争仍存在。

当前实现沿用场景 A 的候选生成代价与等待参数，再以真正的场景 B 官方执行模型进行评分。因此问题二的求解重点是场景 B 下的真实性能评价与固定预算选优；候选生成器尚未显式表达完整的同核复用收益和驻留代价。

== 问题三分析
L2 具有固定容量、带宽与 FIFO 替换规则。命中率只能说明部分读取由 L2 服务，不能直接推得同等幅度的 Makespan 降低。只有处于关键路径或资源瓶颈上的服务变化，才可能影响总完成时间；事件时序变化也可能改变后续资源竞争。缺少逐事件轨迹时，不能把某一退化结果归因于具体张量的驱逐。

== 三个问题的递进关系
三个问题共用输入图与操作语义，但逐步改变执行环境。问题一展示 CABP 构造候选的完整过程；问题二使用相同构造框架，改变官方评分机制；问题三固定问题二方案，只改变缓存服务环境。这一比较分别考察方案选择和加入缓存对执行性能的影响。

#fig("fig02_roadmap", [研究技术路线。问题二和问题三的配对关系指问题三沿用问题二选中方案。])
''')
sec('assumptions_symbols',r'''
= 模型假设与符号说明
== 模型假设
本文直接使用官方输入图、操作周期、张量大小与硬件配置，不改变图的计算语义。输入依赖图无环；COPY 节点只在构造操作划分图时收缩，正式评分仍由官方流程生成和执行必要的搬运。

核心数固定为给定的 $N$。候选构造把操作周期视为确定值，采用静态代价估计；这是一种调度启发式，不假设真实执行中各流水线和 DDR 可以彼此独立。可行性以官方执行模型为准，容量不足引起的 spill、内存复用依赖及 Pipe 顺序不能忽略。

L1 容量为 524288 bytes，UB 容量为 131072 bytes，DDR 带宽为 60 bytes/cycle。场景 A 的同核 Task 等待为 100 cycles、跨核依赖等待为 1000 cycles；场景 B 的跨核 COPY 同步为 500 cycles。问题三只增加固定的 L2 机制，不赋予调度器修改缓存策略的能力。

== 符号说明
#table(columns: (1.2fr, 3.8fr), align: left, inset: 5pt,
 stroke: (bottom: 0.4pt + luma(75%)),
 table.header([符号], [含义]),
 [$G=(V,E)$], [原始张量—操作依赖图，$V=T union O$],
 [$T, O$], [张量集合与操作集合],
 [$O_c$], [可划分的非 COPY 操作集合],
 [$s_t, c_o$], [张量 $t$ 的字节数、操作 $o$ 的周期数],
 [$N, K$], [核心数、最终非空子图数],
 [$S_k$], [第 $k$ 个子图的可划分操作集合],
 [$pi(o)$], [操作到子图的映射],
 [$kappa(S_k)$], [子图到核心的映射],
 [$sigma_c$], [核心 $c$ 上的子图有序列表],
 [$B_("DDR")$], [共享 DDR 带宽],
 [$C_("L1"), C_("UB")$], [每核心私有 L1、UB 容量],
 [$T_max$], [官方模型得到的最终 Makespan],
 [$D_("extra")$], [相对原图新增的逻辑 COPY 字节数],
 [$I(dot)$], [条件成立取 1、否则取 0 的指示函数],
)
''')
sec('problem1',r'''
= 问题一：场景 A 下的多核计算图划分与调度
== 模型建立
设原图为 $G=(V,E)$，其中 $V=T union O$。从中得到可划分操作集 $O_c$，通过 COPY 收缩后的有向依赖构造操作图 $G_O$。决策 $x=(pi,kappa,{sigma_c})$ 描述操作所属子图、子图所属核心和核内顺序。操作的开始与完成时刻不是独立可调参数，而由执行模型根据该决策产生。

一个子图在场景 A 中对应一个 Task。Task 的启动受到前驱数据和核心可用性的限制，内部操作还受到各 Pipe 固定顺序、数据依赖及内存复用关系约束。因而不能简单将子图中的操作周期相加作为其真实完成时间，也不能用切边字节除以带宽替代完整的执行模型。

== 优化目标与约束
以官方构造后的执行图全部操作的结束时刻 $f_o$ 定义总完成时间：
$ T_max(x) = max_o f_o(x), quad min_(x in cal(F)) T_max(x). $ <eq-objective>
$cal(F)$ 表示完整可行域。新增搬运作为次级指标：
$ D_("extra")(x) = D_("scheduled")(x) - D_("original"). $ <eq-extra>
其中原始字节数由输入图中的 COPY 输入、输出张量确定；调度后字节数由官方执行图给出。本题不以人为加权的“时间加流量”替换主目标。

覆盖与分核约束为
$ union_(a=1)^K S_a = O_c, quad S_a inter S_b = emptyset quad (a != b), quad S_a != emptyset, $ <eq-cover>
$ kappa(S_a) in {1, dots, N}, quad sum_(c=1)^N I(S_a in sigma_c)=1. $ <eq-core>
子图商图必须无环，各核列表不得与依赖形成不可执行的闭环。最终执行图还要满足数据就绪、Pipe FIFO、内存 WAR/WAW 以及跨核 COPY 依赖，并在官方容量和共享带宽约束下执行。商图无环是必要检查，不能代替全部可行性检查。

== 加权操作图
对可划分操作定义节点权重 $w_o=max(1,c_o)$。对 COPY 收缩后的依赖 $(u,v)$，按相连张量构造边权：
$ w_(u v) = max(1, sum_(t: u arrow t arrow v) s_t). $ <eq-edge>
无显式张量大小的依赖取单位权重。送入 PyMetis 前，将有向依赖转换为对称无向 CSR 邻接。该表示对应加权边割，未构造超图，也未把所有共享输入的消费者补成完全图。

对张量 $t$，记其生产者和消费者所处的子图集合分别为 $P_t$、$Q_t$。子图对之间的通信估计为
$ D_(a b) = sum_(t in T) s_t I(a in P_t, b in Q_t, a != b). $ <eq-communication>
同一张量对同一有向子图对只计一次。它适合比较候选合并对象，但存在扇出时，一次写出可能服务多个消费者，所以 $sum_(a,b)D_(a b)$ 不等于官方实际 DDR 服务字节。

== 通信感知平衡划分
多层图划分通过粗化、划分与细化寻求较小的加权割#refcite("metis")。本文调用 PyMetis，固定 seed 为 0，设置 `ufactor=50`，关闭递归划分选项。请求的初始分区数取 $N$ 或 $2N$，并截断到可划分操作数量以内。

记截断后的请求分区数为 $K_0$，初始子图负载及均衡指标为
$ L_a = sum_(o in S_a) w_o, quad R_("bal") = (max_a L_a)/(sum_a L_a / K_0). $ <eq-balance>
`ufactor=50` 表示初始划分约 5% 的 imbalance tolerance。该参数不保证随后的无环修复与安全合并仍满足 $R_("bal")<=1.05$，也不保证实际运行时间均衡。节点权重在此使用 $max(1,c_o)$，与后文近似 Pipe 代价中的实际周期 $c_o$ 有区别。

#fig("fig03_granularity", [场景 A 的粗细粒度权衡。示意依赖用于解释机制，不对应任何算例的实测收益。])

== 商图无环修复
原始操作图无环不意味着任意分组后的商图无环。例如沿一条路径交错归属两个分区，可能使商图同时出现两个方向的边。实现仅在初始商图有环时启动修复。按操作拓扑顺序计算
$ ell(v) = max_(u in "pred"(v)) (ell(u)+I(pi_0(u)!=pi_0(v))), $ <eq-level>
源点的 $ell$ 取 0，再以 $(ell(v),pi_0(v))$ 作为新的子图键。

沿任意依赖，层号不下降；跨原分区的边使层号严格增加。同层依赖若仍存在，则端点属于相同原分区，因而归入同一新子图。于是新商图中每条跨子图边都使层号增加，不会形成有向环。该性质只说明修复步骤的商图合法性，不是对最终 Makespan 的近似保证。修复后子图数可以超过 $N$ 或 $2N$。

== 通信热点安全合并
划分完成后，按初始非零通信对子流量降序排列，尝试前 $ceil(0.1m)$ 个对象，其中 $m$ 为非零对子数。该列表固定于筛选开始时，不在每次合并后重新排序。

合并必须同时通过四类保护：保留至少 $N$ 个任务；合并涉及的不同 L1、UB 张量总字节分别不超对应容量；合并负载不超过
$ L_("guard") = max(1.05 sum_(o in O_c)w_o/N, max_(o in O_c)w_o); $ <eq-guard>
并且新商图无环。张量总大小是保守容量上界，不是精确峰值驻留分析。该步骤不计算合并前后的官方 Makespan 差值，故通过保护不能解释为“已证明合并收益为正”。

== 关键路径与 EFT 调度
对一个子图，先按 Pipe 聚合操作周期，再叠加边界搬运近似。输入边界和输出边界各自按张量去重，字节数记为 $D_a^"in"$ 和 $D_a^"out"$：
$ hat(c)_a = max(1, max_p sum_(o in S_a, "pipe"(o)=p)c_o + (D_a^"in"+D_a^"out")/B_("DDR")). $ <eq-cost>
同一张量若同时位于输入、输出边界，可分别计入两项。该估计省略动态 DDR 竞争、精确多 Pipe 交叠和 spill 时序，仅供候选构造。

HEFT 使用 upward rank 确定任务优先级，并结合最早完成时间选择处理器#refcite("heft")。本文使用相关思想，但实现为在核心已有序列末尾追加子图，没有执行 HEFT 的空闲区间插入。逆拓扑递推
$ r_a = hat(c)_a + max_(b in "succ"(a))(r_b + 2D_(a b)/B_("DDR") + tau_"cross"). $ <eq-rank>
无后继时最大项取 0。只从当前就绪集合中选择 rank 最大的子图，平局按子图编号。

记 $A_c$ 为核心已排任务的近似结束时刻，$hat(f)_b$ 为前驱子图自身的近似结束时刻。定义
$ d_(b c)=tau_"same" I(kappa(S_b)=c)+tau_"cross" I(kappa(S_b)!=c), $ <eq-wait>
$ "EFT"(a,c)=max(A_c+tau_"same" I(sigma_c!=emptyset), max_(b in "pred"(a))(hat(f)_b+d_(b c)))+hat(c)_a. $ <eq-eft>
空前驱最大值取 0，候选生成中 $tau_"same"=100$、$tau_"cross"=1000$。选择 EFT 最小的核心，平局按核心编号。式 @eq-eft 使用前驱本身的结束时刻，不使用其所在核心后续任务的结束时刻；也不在该式中再次叠加完整边界字节项。

== 固定预算候选择优
多核候选集合固定为 CABP-N、CABP-2N 与 Topological64。前两者分别从 $N$ 和 $2N$ 个初始分区构造，最终子图数可以变化；Topological64 是保留在候选集合中的拓扑基准，不属于纯 CABP 单候选。对通过官方可行性检查的候选采用字典序
$ x^* = arg min_(x in cal(C)_"feasible") (T^"official"(x), D_("extra")(x), "name"(x)). $ <eq-select>
名称采用实际字符串，故在前两项完全相等时 `cabp_2N` 排在 `cabp_N` 之前。单核采用整图方案。批量实验入口在所有候选失败时具有整图兜底，独立求解入口则报错，两者边界行为并不完全相同。

包含 Topological64 的 portfolio，在该基准可行且按相同官方评分比较时，所选时间不大于集合中的基准时间。这来自有限集合取最小值，不是 CABP 单候选的性能保证，更不是原问题的全局最优保证。

== 算法求解流程
#fig("fig04_algorithm", [CABP 候选生成与固定预算 portfolio。官方评分位于候选生成之后；问题三沿用问题二选择结果。])
本章近似公式和算法步骤按固定提交的实际实现整理#refcite("cabp")。输入图经加权表示、初始划分、修复和受保护合并后，形成可供列表调度的商图。核心顺序输出为 `node_to_subgraph` 与 `core_schedules`，再交给官方流程构造真实执行事件。附录 B 给出主流程伪代码，并标明程序依赖与使用边界。

== 实验结果与分析
#ai-note

#ptext[实验按 case_001 至 case_010 为校准集，case_011 至 case_100 为验证集；全量汇总包含两组，不能视为全部未参与校准的数据。核心数为 1 至 5。]
平均单核加速比与相对 Topological64 的平均降低率定义为
$ overline(S)_(n,p)=1/M sum_(i=1)^M T_(i,1,A)^"whole"/T_(i,n,p), $ <eq-speedup>
$ overline(I)_(n,p)=100/M sum_(i=1)^M (1-T_(i,n,p)/T_(i,n,p)^"topo"). $ <eq-reduction>
降低率数值的单位为百分数。以上都是逐算例比值的算术平均，不是总耗时之比。胜、平、负按单例降低率与 $10^(-9)$ 的比较判定。

#ptext[固定分支保存的 100 例记录中，问题一 portfolio 的四核平均加速比为 #fmt(stat(1,4).mean_speedup, digits:6)，相对 Topological64 平均降低 #fmt(stat(1,4).mean_reduction_pct, digits:6)%。五核平均加速比为 #fmt(stat(1,5).mean_speedup, digits:6)。这些统计描述给定记录中的性能，完整原始计划重放仍需补充材料。]

#result-table(results1, [问题一已报 portfolio 的全 100 例统计。胜/平/负比较对象为 Topological64。])
#fig("fig05_p1_speedup", [问题一平均单核加速比。来源为固定分支逐例记录；两条曲线采用相同的整图单核分母。])

#ptext[表中 portfolio 在各多核配置下均未出现相对 Topological64 的负例，但纯 CABP-N 与 CABP-2N 都存在负例。两种初始粒度的互补性以及基准候选的保留共同影响最终结果，不能将 portfolio 的全部改善归于单独一种分区粒度。]
#fig("fig06_p1_candidates", [问题一单候选与 portfolio 的平均降低率。固定分支全 100 例；单候选比较均使用同核 Topological64。])
#fig("fig07_p1_cases", [问题一四核逐例降低率，保留全部 100 例；着色区域为前 10 个校准算例。])

图中的平均值并不表示每个算例均有同等幅度的收益。算例的计算路径、张量大小、边界位置和可用并行度不同，平均值应结合逐例结果及单候选负例阅读。当前材料不足以把某个算例的提升精确分解为图划分、合并和排序各自的贡献。
''')
sec('problem2',r'''
= 问题二：场景 B 下考虑同核复用的多核调度
== 场景 B 执行机制
场景 B 把同核多个子图组装为同一个 Task，允许它们之间的数据在私有 L1 或 UB 中保留。跨核输入仍等待对应 COPY_OUT 完成及 500 cycles 同步，并由 DDR 执行必要搬运。释放时刻不是“源核心全部任务完成后”，而与具体跨核数据的写出事件相关。

同核合并扩大了局部数据复用范围，也延长了一部分张量的生存期。数据局部性与存储压力需要共同考虑，存储感知调度研究同样关注执行次序与内存约束的相互作用#refcite("memory")。本题的真实驻留与 spill 由官方执行过程决定，不能仅凭两个子图在同核就认定其通信成本为零。

== 模型目标与约束
决策仍为 $x=(pi,kappa,{sigma_c})$，目标改用场景 B 的官方 Makespan：
$ min_(x in cal(F)_B) T_max^B(x). $ <eq-b-objective>
完整覆盖、唯一分核、核内顺序与依赖相容的约束保持不变；Task 构造与跨核 COPY 同步按 B 的规则执行。L1、UB 容量、各 Pipe 顺序及内存复用依赖仍需满足。新增搬运仅用于同分比较与通信开销分析。

== CABP 候选生成及场景 B 评分
本文在 CABP 候选生成框架基础上，利用场景 B 官方执行模型进行真实性能评价与固定预算选优。生成阶段仍读取场景 A 的近似代价与 1000/100 等待参数，因此同一个输入和核心数在问题一、二中生成相同候选计划集合。随后分别调用 A、B 评分器，最终选中候选可以不同。

该方法由官方评价处理场景差异，候选预算保持固定；生成器不会主动为 B 的同核复用收益调整分组，也未显式惩罚更长的驻留时间。场景 B 的官方选优只能在已有候选内作比较，不能补回候选集合之外的更好方案。

== 实验结果与分析
#ai-note

#ptext[固定分支的全 100 例记录中，问题二 portfolio 在四核下的平均加速比为 #fmt(stat(2,4).mean_speedup,digits:6)，平均耗时降低 #fmt(stat(2,4).mean_reduction_pct,digits:6)%；五核平均加速比为 #fmt(stat(2,5).mean_speedup,digits:6)，平均耗时降低 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。降低率以场景 B 的 Topological64 为对照，不能直接与问题一降低率相减后解释为复用收益。]
#result-table(results2, [问题二已报 portfolio 的全 100 例统计。])
#fig("fig08_p2", [问题二平均加速比与候选选择比例。选择比例包含同分时的名称决胜，不等于严格获胜比例。])

#ptext[问题二各多核配置中仍存在 Topological64 被选中的记录，说明在当前有限候选集合内，两种 CABP 粒度没有覆盖全部最优选择。纯 CABP 的胜/平/负在附录列出；portfolio 的无损结果不能替代单候选评价。]

== 本方法在场景 B 下的范围
本方法已经实现 B 的官方评价与选择，尚未实现完整独立的 Scene-B-aware 候选生成算法。尤其是同核张量复用收益、驻留峰值和动态 DDR 竞争未共同进入生成阶段的代价函数。后续改进应针对这些缺项构造新候选，再保持相同评价口径进行对照，不能把潜在改进描述为当前已经取得的结果。
''')
sec('problem3',r'''
= 问题三：共享 L2 Cache 下的性能分析
== L2 模型与机制
L2 容量为 1 MiB，带宽为 250 bytes/cycle，作为与 DDR 独立的服务资源。它只读，按 FIFO 替换，命中不会更新 FIFO 顺序。缓存资格依照官方 COPY_IN、逻辑张量标识及大小条件判断，并非仅对原始网络输入生效。调度器不主动 pin 张量，不采用 LRU，也不修改驻留内容。

替换算法和访问顺序会共同影响有限容量缓存的行为；经典替换研究表明，FIFO 的性质不能等同于最优替换#refcite("belady")。本文仅说明本题固定策略，不把历史文献中的特定反常现象直接用作当前退化算例的原因证明。

== 同方案配对方法
程序对每个算例及核心数，取问题二已选计划，分别在无 L2 与有 L2 的官方机制下执行，保持操作分组、核心分配和核内顺序不变。问题三不重新搜索缓存感知方案。

#ptext[现有分支保留了这一配对流程和 500 对统计记录；候选标签及缓存模拟前逻辑 COPY 字节对应一致。由于历史原始 plan 未完整提供，目前不能仅凭标签相同独立证明每一对计划逐字节相等。下文按分支所记录的同方案配对关系报告结果。]

== 评价指标
记无 L2 时间为 $T_(i,n,2)$，有 L2 时间为 $T_(i,n,3)$。定义
$ S_(i,n)^"L2"=T_(i,n,2)/T_(i,n,3), quad overline(S)_n^"L2"=1/M sum_(i=1)^M S_(i,n)^"L2". $ <eq-l2>
每例命中字节率为
$ h_(i,n)=H_(i,n)/(H_(i,n)+M_(i,n)), quad overline(h)_n=1/M sum_(i=1)^M h_(i,n). $ <eq-hit>
$H_(i,n)$、$M_(i,n)$ 分别表示该例的命中与未命中字节，分母为零时率取 0。本文报告逐例字节率的算术平均；当前记录不足以重建全部算例合并后的总字节命中率。平均 $T_2/T_3$ 与平均 $T_3/T_2$ 也不能相互取倒数。

== 实验结果与分析
#ai-note

#ptext[固定分支记录中，1 至 5 核的平均 L2 加速比见下表。其中 1 核为 #fmt(stat(3,1).mean_l2_speedup,digits:6)，5 核为 #fmt(stat(3,5).mean_l2_speedup,digits:6)；对应“平均加速比减 1”的幅度约为 #fmt(100*(stat(3,1).mean_l2_speedup - 1),digits:3)% 至 #fmt(100*(stat(3,5).mean_l2_speedup - 1),digits:3)%。这一幅度不是平均耗时降低率，也不是命中字节率。]
#result-table(l2results, [固定分支的 L2 配对统计，每个核数 100 例。])
#fig("fig09_l2", [问题三的单核基准加速比、同方案 L2 加速比与平均命中字节率。最左图的统一分母为无 L2 整图单核时间。])

较高的命中字节率并不自动转换为同样高的执行加速。被命中的读取可能处于非关键路径；计算、同步或其他资源也可能成为约束。只有完整轨迹才能确定每一例的实际瓶颈迁移。

== L2 收益与退化分析
#ptext[500 对已报组合中有 5 个有 L2 时更慢的组合，涉及 case_028、case_067、case_069，共 3 个不同算例。所有退化组合在下图及附录中保留，不按结果好坏筛除。]
#fig("fig10_l2_slower", [全部已报 L2 退化组合。纵轴为有 L2 与无 L2 的 Makespan 比值，大于 1 表示变慢。])

缓存可能改变 COPY 完成顺序与后续资源竞争，但现有材料不足以定位这些组合的逐事件原因。本文不将其归因于特定张量的 FIFO 驱逐，也不声称 L2 总能提升性能。问题二和问题三的 `scheduled_copy_bytes` 在缓存服务前计数，仍包含被 L2 服务的逻辑 COPY；该字段相等不能用于推断实际 DDR 服务流量不变。
''')
# Note: count unique negative cases is derived below; fix existing audit if inconsistent before proceeding.
sec('evaluation',r'''
= 模型评价与改进
== 模型优点
CABP 以张量字节数表达边界代价，以操作周期近似计算负载，在划分阶段同时考虑两类信息。商图修复使无向划分能够接入有向任务调度，热点合并则在容量、任务数、负载和无环保护下尝试减少边界。

固定预算 portfolio 明确区分候选生成和官方评价，保留拓扑基准并报告纯单候选结果，使最终改善的来源可以被检查。实验同时报告校准集、验证集和全量结果，并保留逐例记录及负例。

== 模型局限
近似代价以各 Pipe 周期和的最大值概括内部并行，未细化数据依赖与流水线重叠；DDR 动态竞争也没有直接进入候选生成模型。热点合并使用保守张量容量上界，可能拒绝实际驻留峰值可行的组合。其接受事件数不代表真实性能收益；全量配对消融（正文第 7 章）显示关闭该合并后平均 Makespan 略降，故不列为性能来源。

场景 B 生成器仍沿用 A 的近似代价，未显式优化同核复用和跨子图驻留；问题三采用固定 FIFO 服务规则，没有主动缓存控制能力。有限候选选择不能保证全局最优，也不能证明某个组件对全部算例都有正贡献。

== 算法复杂度与可复现性
记操作数、依赖数和子图数为 $n,m,K$。已构造邻接下的一次拓扑遍历与层号修复为 $O(n+m)$；通信对子排序为 $O(m_q log m_q)$，其中 $m_q$ 是非零通信对子数。合并过程中还会重复容量检查、商图构造与环检测，不能把整个算法归为一次线性遍历。列表调度需要对就绪子图比较优先级，并为所选子图枚举 $N$ 个核心及其前驱。PyMetis 多层过程与官方事件模拟的成本应分别计入，而不能由上述局部复杂度替代。

每个多核配置在问题一、二各比较三个候选，问题三只评价问题二选中计划；单核为整图。固定候选预算限制的是候选数量，并不意味着所有算例耗时相同。现有归档不足以独立重建全部冷启动运行时间，本文不报告未经核验的总体秒数或实际加速比。

#ptext[固定分支中的统计结果已完成一致性复算；由于部分原始逐实例执行计划未随仓库保存，跨环境完全重生成一致性仍需进一步核验。]

当前核验可以确认保存表格、汇总公式与数据图之间的一致性；原始轨迹层面的可行性与性能重放仍有证据缺口。本文将二者分开记录，未将统计复算表述为全部独立复现。

== 改进方向
后续可将同核复用收益和驻留压力纳入 B 的候选生成，细化多 Pipe 与 DDR 竞争代价；也可用官方评价引导局部搜索，并根据图结构调整候选预算。检验这些方向需要预先明确评价预算、保留基准、保存原始计划和逐事件结果，并开展组件开关对照。本文尚未实现或证明这些改进的性能收益。
''')
sec('conclusion',r'''
= 结论
本文围绕多核 NPU 的操作分组、子图分核和核内排序，建立以官方 Makespan 为主目标、以新增搬运为辅助指标的求解框架。CABP 使用加权图划分、商图无环修复、受保护通信热点合并与 rank/EFT 列表调度，构造两种粒度候选，再与 Topological64 组成固定预算 portfolio。

#ptext[依据固定分支保存的 100 例统计，五核时问题一、二 portfolio 的平均单核加速比分别为 #fmt(stat(1,5).mean_speedup,digits:6) 与 #fmt(stat(2,5).mean_speedup,digits:6)，相对各自场景 Topological64 的平均降低率分别为 #fmt(stat(1,5).mean_reduction_pct,digits:6)% 与 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。这些结果属于给定候选集合的已报表现，不构成纯 CABP 单候选的无损保证。]

#ptext[问题二通过 B 的官方执行机制选择候选，尚未构造完整的 B 专用代价；问题三沿用问题二计划，分析只读 FIFO L2 的影响。已报 L2 平均加速幅度较小且存在退化组合，说明命中率不能代替最终执行时间评价。模型后续改进应同时完善代价函数与原始实验归档，以支持更细的因果分析和跨环境重放。]

''')
sec('ai_statement',r'''
#heading(numbering: none)[附录 A 人工智能工具使用说明]
本技术草稿在材料整理、代码事实核对、公式表达、统计复算脚本、绘图、文字整理与 Typst 排版中使用了人工智能工具辅助。工具名称为 OpenAI Codex，开发机构为 OpenAI；具体型号/版本及发布日期为“待参赛队确认”。相关图表附近已标示辅助范围，附带程序前亦保留相应说明。

人工智能输出未作为新的实验观测值。实验数值来自指定分支保存的记录；正文未将缺失原始执行计划的记录写成已完成全部独立重放。参考文献按实际来源核验，机制示意与真实数据图分开制作。

本文件仍是供参赛者理解、检查与改写的技术草稿。参赛者需依据官方人工智能工具及输出使用规定，以自己的理解和语言完成最终表达，核对所有代码与计算结果，并补全工具信息和实际使用记录。本文不自行声明这一人工审查已经完成。重点位置和待确认字段列于电子附件 `AI_REVISION_CHECKLIST.md`。
''')
sec('appendix_code',r'''
#heading(numbering: none)[附录 B 核心程序与伪代码]
下列程序说明与伪代码在人工智能工具辅助下整理。工具：OpenAI Codex；型号/版本：待参赛队确认；开发机构：OpenAI；发布日期：待参赛队确认。原始算法程序来源为指定分支的 CABP 目录，未因论文制作修改；论文辅助脚本的前言标明其辅助来源。

*算法 B1：CABP 候选生成*
#raw("输入：官方图 G、核心数 N、初始粒度 q∈{N,2N}\n1. 收缩 COPY 依赖，构建操作权重和张量字节边权。\n2. 调用 PyMetis(seed=0, ufactor=50)，初始分区数不超过操作数。\n3. 若商图有环，按 (level, 原分区) 拆分。\n4. 固定通信热点列表，逐项检查任务数、容量、负载与无环保护。\n5. 估计子图代价，逆拓扑计算 upward rank。\n6. 从就绪集合选择最高 rank 子图，按 EFT 追加到一个核心。\n输出：node_to_subgraph 与 core_schedules。", block:true)

*算法 B2：固定预算评价与配对*
#raw("输入：算例 G、核心数 N\n若 N=1：使用整图方案。\n否则：生成 CABP-N、CABP-2N 和 Topological64。\n分别以 A、B 官方 evaluator 评价候选。\n在各场景可行候选中按 (Makespan, extra, name) 选择。\n取 B 选中计划，在 B+L2 中评价；不重新优化该计划。\n保存候选、所选结果和配对指标。", block:true)

代码入口 `cabp.py` 对应划分与调度，`full_suite.py` 对应批量候选与三问评价，`solve.py` 对应独立求解入口。`official.py` 复用历史目录中的官方附件；Topological64 复用拓扑基准辅助函数。这些依赖不代表使用历史 DNS 主算法。

电子工程中的 `scripts/verify_evidence.py` 从固定证据生成核验表，`scripts/make_figures.py` 生成全部机制图与数据图，`scripts/build_paper.py` 生成正文工作文件与表格。论文数据复算不要求重跑全部昂贵模拟。重新生成历史方案属于另一项检查，不得用新方案结果覆盖正式性能图的数据。
''')
sec('appendix_results',r'''
#heading(numbering: none)[附录 C 补充实验结果]
#ai-note

本附录沿用正文的固定分支统计口径。表格完整列出校准/验证分组及两种 CABP 单候选的全量比较。电子数据 `per_case_verified.csv` 含 1500 条最终记录，另附逐例结果 PDF，按 100 个算例、5 个核数汇列三问 Makespan 与新增搬运，便于逐项核对。

#result-table(splitresults, [校准集 10 例与验证集 90 例分开汇总。])
#result-table(candidates1, [问题一纯 CABP 单候选的全 100 例比较。])
#result-table(candidates2, [问题二纯 CABP 单候选的全 100 例比较。])
#result-table(slower, [全部 L2 退化组合及已报原始周期值。])

#ptext[初始分区数与 seed 敏感性仅来自前 10 图的校准记录，不能替代全量组件消融，也不能证明泛化稳定性。全量组件消融另见正文第 7 章实测：METIS 分区为主导组件，层次化修复与 rank/EFT 调度为次要或小幅贡献，保守热点合并平均略负。]
#fig("figS1_sensitivity", [校准集的初始粒度与随机种子敏感性。左图固定 seed=0，右图固定初始分区数为 N。])

#ptext[最终两个 CABP 候选的合并审计共记录 1421 个筛选事件，其中 156 个接受。事件可能来自同一算例的不同候选或多个对子，不能解释为 156 个获益算例。全量配对消融显示关闭保守热点合并后平均 Makespan 略降（问题一 −0.58%，42 个算例变快、7 个变慢），因此当前合并规则不作为性能来源。]
#fig("figS2_merge", [热点合并筛选事件统计。接受表示通过保护条件，不表示经过性能增益验证。])
''')
# Abstract written last; dynamically bound to verified statistics.
sec('abstract',r'''
#align(center, text(font: ("Heiti SC", "PingFang SC"), size:16pt, weight:"bold")[基于通信感知平衡划分的多核 NPU 计算图调度与缓存性能分析])
#v(1em)
#align(center)[摘要]
多核神经网络处理器的执行时间同时受到操作依赖、计算负载、张量搬运与存储容量约束。针对三个逐步改变执行机制的场景，本文以操作分组、子图分核和核内顺序为决策，以官方执行模型的最终 Makespan 为主目标，以新增搬运为辅助指标，建立通信感知平衡划分与调度方法 CABP。

对于每子图独立 Task 的场景 A，以操作周期和张量字节数构造加权图，通过 METIS 初始划分、商图无环修复及受保护通信热点合并形成子图，再依据 upward rank 与近似最早完成时间分配核心。分别从 N 和 2N 个初始分区构造 CABP 候选，与 Topological64 组成固定预算 portfolio，使用官方 Makespan、额外搬运和候选名称的字典序选择方案。其特点是将便于构造的近似模型与真实执行评分分开，并保留单候选评价。

对于允许同核复用的场景 B，沿用上述候选生成框架，以 B 的官方执行模型重新评价和选优；当前生成器尚未显式建立完整的驻留收益与容量压力代价。对于加入共享只读 FIFO L2 的场景，固定问题二所选计划，开展无 L2 与有 L2 的配对性能分析。

#ptext[固定分支保存的 100 个算例记录中，五核时问题一、二 portfolio 的平均单核加速比分别为 #fmt(stat(1,5).mean_speedup,digits:6) 和 #fmt(stat(2,5).mean_speedup,digits:6)，相对各自场景 Topological64 的平均耗时降低率分别为 #fmt(stat(1,5).mean_reduction_pct,digits:6)% 和 #fmt(stat(2,5).mean_reduction_pct,digits:6)%。1 至 5 核的 L2 平均加速比减 1 约为 #fmt(100*(stat(3,1).mean_l2_speedup - 1),digits:3)% 至 #fmt(100*(stat(3,5).mean_l2_speedup - 1),digits:3)%，且存在退化组合。统计结果已完成一致性复算；部分原始逐实例执行计划缺失，跨环境完全重生成一致性仍需进一步核验。]

结果支持在给定候选预算内联合考虑通信与负载，并通过真实执行模型选择方案；不构成全局最优或纯 CABP 无损保证。进一步改进需细化场景 B 代价、共享带宽竞争模型，并补齐原始执行计划与跨环境重生成核对。

#v(0.8em)
*关键词：* 多核 NPU；计算图划分；通信感知；列表调度；FIFO 缓存
''')
put('main.typ',r'''
// 原模板的字体与页边距工作副本；原 ../main.typ 保持不变。
#set page(paper:"a4", margin:(top:2.35cm,bottom:2.15cm,left:2.55cm,right:2.55cm), header:none, footer:context align(center,counter(page).display("1")))
#set text(font:("Songti SC","STSong"),size:12pt,lang:"zh")
#set par(justify:true,first-line-indent:2em,leading:0.25em)
#set heading(numbering:"1.1")
#set math.equation(numbering:"(1)")
#set figure(numbering:"1")
#show heading.where(level:1): set align(center)
#show heading.where(level:1): set text(font:("Heiti SC","PingFang SC"),size:14pt,weight:"bold")
#show heading.where(level:1): set block(above:1em,below:0.8em)
#show heading.where(level:2): set text(size:12pt,weight:"regular")
#show heading.where(level:2): set block(above:0.8em,below:0.5em)
#show raw: set text(font:("Songti SC","STSong"),size:12pt)
#show figure.caption: set par(first-line-indent:0em,justify:false)
#show table.cell: set par(first-line-indent:0em)
#include "sections/abstract.typ"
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
#heading(numbering:none)[参考文献]
#include "bibliography.typ"
#pagebreak()
#include "sections/ai_statement.typ"
#include "sections/appendix_code.typ"
#include "sections/appendix_results.typ"
''')
# Preserve the original template verbatim as provenance of layout.
if (P.parent/'main.typ').is_file():
 shutil.copy2(P.parent/'main.typ',P/'original_template.typ')
put('cover.typ',r'''
#set page(paper:"a4",margin:2.5cm)
#set text(font:("Songti SC","STSong"),size:12pt,lang:"zh")
#set par(leading:0.25em)
#align(center)[
#v(2cm)
#text(font:("Heiti SC","PingFang SC"),size:16pt)[“华为杯”第二十三届中国研究生数学建模竞赛]
#v(1cm)
参赛论文封面信息页（单独填写）
#v(1.5cm)
题目：通用神经网络处理器下的多核调度问题
#v(0.8cm)
选择题号：A
#v(1cm)
学校名称：#line(length:7cm)
#v(0.8cm)
参赛队号：#line(length:7cm)
#v(0.8cm)
队员姓名：#line(length:7cm)
#v(0.8cm)
队员姓名：#line(length:7cm)
#v(0.8cm)
队员姓名：#line(length:7cm)
#v(1.5cm)
本页为填写预览，请对照官方封面核对。\
身份信息不得出现在匿名正文中。
]
''')
print('Wrote technical draft and generated tables')

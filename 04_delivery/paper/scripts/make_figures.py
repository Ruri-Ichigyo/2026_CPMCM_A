"""本程序及代码是在人工智能工具辅助下完成的。
工具：OpenAI Codex；型号/版本：[待参赛队确认]；开发机构：OpenAI；发布日期：[待参赛队确认]。
从已核验记录绘图；draw.io XML 是机制图的唯一几何源，受限渲染器支持本文件使用的矩形、文本和折线。
"""
from pathlib import Path
import os,json,csv,hashlib,math,xml.etree.ElementTree as ET
P=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(P/'data/.mpl-cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyArrowPatch
from matplotlib import font_manager
import numpy as np
import scienceplots  # noqa: F401 注册 'science'/'no-latex' 样式；仅数据统计图使用，机制示意图不受影响
FONT='/System/Library/Fonts/Supplemental/Songti.ttc'
if Path(FONT).exists():font_manager.fontManager.addfont(FONT)
for _n in ['NotoSerifCJKsc-Regular.otf','NotoSerifCJKsc-Bold.otf']:
 _p=P/'fonts'/_n
 if _p.exists():font_manager.fontManager.addfont(_p)
plt.rcParams.update({'font.family':['Songti SC','Noto Serif CJK SC','Noto Serif CJK JP'],'axes.unicode_minus':False,'font.size':11,
 'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False})
D=P/'data';F=P/'figures'
for d in ['source','pdf','svg','png']:(F/d).mkdir(exist_ok=True)
colors={'cabp_N':'#2275AA','cabp_2N':'#D58B29','topological64':'#777777','portfolio':'#23735D'}
agg=json.loads((D/'recomputed_aggregate.json').read_text())
rows=list(csv.DictReader((D/'per_case_verified.csv').open(encoding='utf-8-sig')))
cs=list(csv.DictReader((D/'candidate_tables.csv').open(encoding='utf-8-sig')))
ledger=[]
def stat(p,n,group='all'):return next(x for x in agg if x['group']==group and x['problem']==p and x['cores']==n)
def save(fig,name,sources,formula,kind='data'):
 fig.savefig(F/'pdf'/f'{name}.pdf',bbox_inches='tight',pad_inches=.04)
 fig.savefig(F/'svg'/f'{name}.svg',bbox_inches='tight',pad_inches=.04)
 fig.savefig(F/'png'/f'{name}.png',dpi=180,bbox_inches='tight',pad_inches=.04)
 plt.close(fig)
 ledger.append(dict(figure=name,kind=kind,sources=sources,formula=formula,commit='9d457c6e7cf0ec68e82918bfe41f96c1cd673309',source_hashes={s:hashlib.sha256((P/s).read_bytes()).hexdigest() for s in sources if (P/s).is_file()}))
def clean(ax):ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)

# Geometry-first editable diagrams. Coordinates are the same for draw.io and renderer.
def diagram(name,width,height,boxes,edges,sources):
 mx=ET.Element('mxfile',host='app.diagrams.net',agent='OpenAI Codex',version='24.7.17')
 d=ET.SubElement(mx,'diagram',id=name,name=name)
 model=ET.SubElement(d,'mxGraphModel',grid='0',page='1',pageWidth=str(width),pageHeight=str(height))
 root=ET.SubElement(model,'root');ET.SubElement(root,'mxCell',id='0');ET.SubElement(root,'mxCell',id='1',parent='0')
 for ident,x,y,w,h,label,fill in boxes:
  cell=ET.SubElement(root,'mxCell',id=ident,value=label.replace('\n','<br>'),style=f'rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor=#567080;strokeWidth=1;fontSize=20;fontFamily=Songti SC;align=center;verticalAlign=middle;',vertex='1',parent='1')
  ET.SubElement(cell,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),attrib={'as':'geometry'})
 for j,points in enumerate(edges):
  cell=ET.SubElement(root,'mxCell',id=f'e{j}',style='edgeStyle=orthogonalEdgeStyle;html=1;strokeColor=#567080;strokeWidth=1.5;endArrow=block;endFill=1;endSize=7;',edge='1',parent='1')
  geo=ET.SubElement(cell,'mxGeometry',relative='1',attrib={'as':'geometry'})
  ET.SubElement(geo,'mxPoint',x=str(points[0][0]),y=str(points[0][1]),attrib={'as':'sourcePoint'})
  ET.SubElement(geo,'mxPoint',x=str(points[-1][0]),y=str(points[-1][1]),attrib={'as':'targetPoint'})
  if len(points)>2:
   arr=ET.SubElement(geo,'Array',attrib={'as':'points'})
   for x,y in points[1:-1]:ET.SubElement(arr,'mxPoint',x=str(x),y=str(y))
 path=F/'source'/f'{name}.drawio';ET.ElementTree(mx).write(path,encoding='utf-8',xml_declaration=True)
 # Read back the XML. No unrepresented styles or shapes are used.
 root=ET.parse(path).getroot();fig,ax=plt.subplots(figsize=(6.15,6.15*height/width))
 ax.set(xlim=(0,width),ylim=(height,0));ax.set_aspect('equal');ax.axis('off');fig.subplots_adjust(0,0,1,1)
 for cell in root.findall('.//mxCell[@vertex="1"]'):
  g=cell.find('mxGeometry');x,y,w,h=[float(g.get(k)) for k in ['x','y','width','height']]
  style=dict(t.split('=',1) for t in cell.get('style').split(';') if '=' in t)
  ax.add_patch(Rectangle((x,y),w,h,facecolor=style['fillColor'],edgecolor=style['strokeColor'],lw=.8))
  ax.text(x+w/2,y+h/2,cell.get('value').replace('<br>','\n'),ha='center',va='center',fontsize=11.1,linespacing=1.45)
 for cell in root.findall('.//mxCell[@edge="1"]'):
  g=cell.find('mxGeometry');s=g.find("mxPoint[@as='sourcePoint']");t=g.find("mxPoint[@as='targetPoint']")
  pts=[(float(s.get('x')),float(s.get('y')))]+[(float(x.get('x')),float(x.get('y'))) for x in g.findall('Array/mxPoint')]+[(float(t.get('x')),float(t.get('y')))]
  if len(pts)>2:ax.plot(*zip(*pts[:-1]),color='#567080',lw=1)
  ax.add_patch(FancyArrowPatch(pts[-2],pts[-1],arrowstyle='-|>',mutation_scale=10,color='#567080',lw=1,shrinkA=0,shrinkB=0))
 save(fig,name,sources+[str(path.relative_to(P))],'机制示意；不代表测量数据','schematic')
blue='#ECF3FA';orange='#FBF0E2';green='#E9F4EE';gray='#F2F4F6'
diagram('fig01_hardware',800,475,[
 ('ddr',210,10,380,55,'共享 DDR：60 bytes/cycle',blue),
 ('core1',25,115,345,115,'核心 1：L1 / UB\nCube、Vector\nMTE2、MTE3',gray),
 ('coren',430,115,345,115,'核心 N：L1 / UB\nCube、Vector\nMTE2、MTE3',gray),
 ('a',25,285,230,110,'问题一：场景 A\n每子图一个 Task\n跨子图均经 DDR',blue),
 ('b',285,285,230,110,'问题二：场景 B\n每核一个 Task\n同核可保留数据',orange),
 ('l2',545,285,230,110,'问题三：B + L2\n只读 FIFO，1 MiB\n独立带宽 250',green),
 ('note',170,425,460,40,'L2 带宽单位：bytes/cycle',gray)
 ],[[(300,66),(300,90),(195,90),(195,114)],[(500,66),(500,90),(605,90),(605,114)]],['../official/data/config.txt'])
diagram('fig02_roadmap',800,325,[
 ('input',15,15,230,75,'输入 DAG 与固定配置\n明确三题执行机制',blue),
 ('model',285,15,230,75,'决策与约束\n分组、分核、排序',blue),
 ('gen',555,15,230,75,'CABP 候选构造\nN / 2N 与拓扑基准',orange),
 ('out',15,205,230,75,'统计与适用范围\n保留负例和证据边界',green),
 ('compare',285,205,230,75,'三题结果比较\nB / L2 使用同方案',green),
 ('eval',555,205,230,75,'官方评估与选优\n可行性、时间、流量',orange),
 ],[[(246,52),(284,52)],[(516,52),(554,52)],[(670,91),(670,204)],[(554,242),(516,242)],[(284,242),(246,242)]],['../../03_implementation/cabp/code/full_suite.py'])
diagram('fig03_granularity',800,375,[
 ('clabel',20,15,350,45,'粗粒度：子图内保留依赖',blue),
 ('flabel',430,15,350,45,'细粒度：增加可调度单元',orange),
 ('coarse',20,95,350,110,'子图 S\n操作 a → b → c\n边界较少',blue),
 ('fine1',430,95,155,110,'子图 S1\n操作 a、b',orange),
 ('fine2',625,95,155,110,'子图 S2\n操作 c',orange),
 ('cresult',20,255,350,90,'可能减少搬运\n也可能限制并行或增大容量压力',gray),
 ('fresult',430,255,350,90,'可提供更多分配选择\n依赖仍保留，边界通信增加',gray),
 ],[[(586,150),(624,150)],[(195,206),(195,254)],[(605,206),(605,254)]],['../official/docs/多核并行模拟执行算法.md'])
diagram('fig04_algorithm',800,610,[
 ('graph',235,10,330,60,'加权操作图（排除边界 COPY）',blue),
 ('n',70,115,270,70,'METIS：N 分区\n固定 seed = 0',blue),
 ('n2',460,115,270,70,'METIS：2N 分区\n固定 seed = 0',blue),
 ('fix',70,230,270,80,'商图环检测与修复\n热点合并保护筛选',orange),
 ('schedule',460,230,270,80,'近似任务代价\n就绪 rank 与 EFT',orange),
 ('base',15,385,230,65,'Topological64\n固定 64 操作分块',gray),
 ('score',285,385,230,65,'A / B 官方评分\n过滤不可行候选',green),
 ('select',555,385,230,65,'按时间、流量、名称\n字典序择优',green),
 ('l2',390,515,350,65,'问题二获选计划\n原样评估 FIFO L2',green),
 ],[[(400,71),(400,92),(205,92),(205,114)],[(400,92),(595,92),(595,114)],[(205,186),(205,229)],[(595,186),(765,186),(765,330),(205,330),(205,311)],[(341,270),(459,270)],[(595,311),(595,345),(400,345),(400,384)],[(246,418),(284,418)],[(516,418),(554,418)],[(670,451),(670,490),(565,490),(565,514)]],['../../03_implementation/cabp/code/cabp.py','../../03_implementation/cabp/code/full_suite.py'])

# 数据统计图统一换用 SciencePlots 学术期刊风格（无 LaTeX 依赖，SVG 仍以路径嵌字）。
plt.style.use(['science','no-latex'])
plt.rcParams.update({'font.family':['DejaVu Serif','Songti SC','Noto Serif CJK SC','Noto Serif CJK JP'],
 'axes.unicode_minus':False,'font.size':10,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'path'})
cores=np.arange(1,6)
fig,ax=plt.subplots(figsize=(6.1,3.45))
for problem,label,style,color in [(1,'固定预算 portfolio','o-',colors['portfolio'])]:
 ax.plot(cores,[stat(problem,n)['mean_speedup'] for n in cores],style,color=color,lw=1.6,label=label)
 baseline=[1]+[np.mean([float(r['official_singlecore_cycles'])/float(r['topological_cycles']) for r in rows if int(r['problem'])==1 and int(r['cores'])==n]) for n in range(2,6)]
 ax.plot(cores,baseline,'s--',color=colors['topological64'],label='Topological64')
ax.set(xlabel='核心数',ylabel='平均单核加速比',xticks=cores,ylim=(0.8,4));clean(ax);ax.legend(frameon=False);fig.tight_layout()
save(fig,'fig05_p1_speedup',['data/per_case_verified.csv'],'mean(T_single / T_problem1)，n=100')
fig,ax=plt.subplots(figsize=(6.1,3.45));xs=np.arange(4)
for i,(name,label) in enumerate([('cabp_N','CABP-N'),('cabp_2N','CABP-2N'),('portfolio','portfolio')]):
 vals=[stat(1,n)['mean_reduction_pct'] if name=='portfolio' else float(next(r['mean_reduction_pct'] for r in cs if r['group']=='all' and int(r['problem'])==1 and int(r['cores'])==n and r['candidate']==name)) for n in range(2,6)]
 ax.bar(xs+(i-1)*.25,vals,.24,color=colors[name],label=label)
ax.set(xticks=xs,xticklabels=range(2,6),xlabel='核心数',ylabel='平均耗时降低率（%）',ylim=(0,55));clean(ax);ax.legend(frameon=False,ncol=3);fig.tight_layout()
save(fig,'fig06_p1_candidates',['data/candidate_tables.csv','data/paper_tables.csv'],'mean[100(1-T_candidate/T_topological64)]，problem=1，n=100')
fig,ax=plt.subplots(figsize=(6.1,3.3));s=sorted([r for r in rows if r['problem']=='1' and r['cores']=='4'],key=lambda r:r['case'])
ax.scatter(range(1,101),[float(r['reduction_vs_topological_pct']) for r in s],s=17,color=colors['portfolio'],zorder=3)
ax.axhline(0,color='gray',lw=.8);ax.axvspan(.5,10.5,color='#D2DCE3',alpha=.5,label='校准集 001-010')
ax.set(xlabel='算例编号',ylabel='四核耗时降低率（%）',xlim=(0,101));clean(ax);ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.01));fig.tight_layout()
save(fig,'fig07_p1_cases',['data/per_case_verified.csv'],'每 case 100(1-T_portfolio/T_topological64)，problem=1, cores=4')
fig,axs=plt.subplots(1,2,figsize=(6.3,3.25))
axs[0].plot(cores,[stat(2,n)['mean_speedup'] for n in cores],'o-',color=colors['portfolio'],label='portfolio')
base=[1]+[np.mean([float(r['official_singlecore_cycles'])/float(r['topological_cycles']) for r in rows if r['problem']=='2' and int(r['cores'])==n]) for n in range(2,6)]
axs[0].plot(cores,base,'s--',color=colors['topological64'],label='Topological64');axs[0].set(xlabel='核心数',ylabel='平均单核加速比',xticks=cores);axs[0].legend(frameon=False,fontsize=9)
bottom=np.zeros(4)
for name,label in [('cabp_N','CABP-N'),('cabp_2N','CABP-2N'),('topological64','Topo64')]:
 vals=np.array([stat(2,n)['selected_candidates'].get(name,0) for n in range(2,6)])
 axs[1].bar(range(2,6),vals,.65,bottom=bottom,color=colors[name],label=label);bottom+=vals
axs[1].set(xlabel='核心数',ylabel='候选选择比例（%）',xticks=range(2,6),ylim=(0,122));axs[1].legend(frameon=False,fontsize=8,ncol=3,loc='upper center',columnspacing=.6)
for ax in axs:clean(ax)
fig.tight_layout(w_pad=1.2)
save(fig,'fig08_p2',['data/per_case_verified.csv','data/selection_shares.csv'],'problem=2：mean(T_single/T2)；每核100例选择份额（含同分规则）')
fig,axs=plt.subplots(1,3,figsize=(6.4,3.0))
for pnum,label,marker,col in [(2,'无 L2','o',colors['topological64']),(3,'FIFO L2','s',colors['portfolio'])]:
 axs[0].plot(cores,[stat(pnum,n)['mean_speedup'] for n in cores],marker+'-',color=col,label=label)
axs[0].set(ylabel='平均单核加速比',xlabel='核心数',xticks=cores);axs[0].legend(frameon=False,fontsize=8)
axs[1].plot(cores,[stat(3,n)['mean_l2_speedup'] for n in cores],'o-',color=colors['portfolio']);axs[1].axhline(1,color='gray',ls='--',lw=.7);axs[1].set(ylabel='平均同方案 L2 加速比',xlabel='核心数',xticks=cores);axs[1].ticklabel_format(useOffset=False)
axs[2].plot(cores,[100*stat(3,n)['mean_cache_hit_rate'] for n in cores],'o-',color=colors['cabp_N']);axs[2].set(ylabel='平均命中字节率（%）',xlabel='核心数',xticks=cores,ylim=(0,25))
for ax in axs:clean(ax)
fig.tight_layout(w_pad=.8)
save(fig,'fig09_l2',['data/per_case_verified.csv','data/l2_tables.csv'],'mean(T_single/T2), mean(T_single/T3), mean(T2/T3), mean(case byte-hit-rate)，100例')
slow=list(csv.DictReader((D/'l2_slower_cases.csv').open(encoding='utf-8-sig')))
fig,ax=plt.subplots(figsize=(6.1,3.15));ratios=[float(r['l2_cycles'])/float(r['no_l2_cycles']) for r in slow]
ax.bar(range(len(slow)),[r-1 for r in ratios],bottom=1,color='#B85E50',width=.55);ax.axhline(1,color='#333333',lw=.7)
ax.set(xticks=range(len(slow)),xticklabels=[f'{r["case"][5:]} / {r["cores"]} 核' for r in slow],ylabel='有 L2 / 无 L2 Makespan',xlabel='退化算例 / 核数',ylim=(1,1.025));ax.ticklabel_format(axis='y',useOffset=False)
for i,v in enumerate(ratios):ax.text(i,v+.0005,f'{v:.5f}',ha='center',fontsize=9)
clean(ax);fig.tight_layout()
save(fig,'fig10_l2_slower',['data/l2_slower_cases.csv'],'T3/T2，列出全部5个已报退化组合（3个case）')

R=P.parent.parent/'03_implementation/cabp'
cal=json.loads((R/'figures/calibration_data.json').read_text())
fig,axs=plt.subplots(1,2,figsize=(6.3,3.15))
for factor,offset,color in [(1,-.17,colors['cabp_N']),(2,.17,colors['cabp_2N'])]:
 vals=[next(x['mean_reduction_pct'] for x in cal if x['seed']==0 and x['parts_factor']==factor and x['cores']==n) for n in range(2,6)]
 axs[0].bar(np.arange(4)+offset,vals,.32,label=f'{factor}N',color=color)
axs[0].set(xticks=np.arange(4),xticklabels=range(2,6),xlabel='核心数',ylabel='校准集平均降低率（%）');axs[0].legend(frameon=False)
for n in range(2,6):
 s=sorted([x for x in cal if x['parts_factor']==1 and x['cores']==n],key=lambda x:x['seed'])
 axs[1].plot([x['seed'] for x in s],[x['mean_reduction_pct'] for x in s],'o-',label=f'{n}核',lw=1)
axs[1].set(xlabel='METIS 随机种子',ylabel='校准集平均降低率（%）',xticks=range(5));axs[1].legend(frameon=False,fontsize=8,ncol=2)
for ax in axs:clean(ax)
fig.tight_layout()
save(fig,'figS1_sensitivity',['../../03_implementation/cabp/figures/calibration_data.json'],'前10图：N/2N seed0；N分区seed0-4，非全量消融')
merge=json.loads((R/'reports/merge_audit.json').read_text());labels={'conservative_capacity_bound':'容量上界','preserve_task_parallelism':'保留任务数','accepted':'接受','quotient_cycle':'商图环','already_merged':'对象已合并','load_balance_guard':'负载保护'}
fig,ax=plt.subplots(figsize=(6.1,3.1));items=sorted(merge['reasons'].items(),key=lambda kv:kv[1]);ax.barh([labels[k] for k,v in items],[v for k,v in items],color=[colors['portfolio'] if k=='accepted' else '#A5B5BF' for k,v in items]);ax.set(xlabel='筛选事件数',xlim=(0,1120))
for y,(k,v) in enumerate(items):ax.text(v+10,y,str(v),va='center')
ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True);fig.tight_layout()
save(fig,'figS2_merge',['../../03_implementation/cabp/reports/merge_audit.json'],'按 reason 统计1421个事件；并非性能收益消融')
(F/'source/figure_manifest.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
print('Generated',len(ledger),'figures')

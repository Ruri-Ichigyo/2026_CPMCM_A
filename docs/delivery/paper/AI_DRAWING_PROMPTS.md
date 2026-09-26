# 多核NPU执行机制示意图 - AI绘图提示词

## 图1：多核NPU硬件架构图

### Midjourney提示词
```
Technical diagram of multi-core NPU architecture, showing 5 processing cores arranged in a grid, each core contains L1 cache and UB (unified buffer), shared DDR memory pool at the center, shared L2 FIFO cache layer, data buses connecting all components, clean white background, minimal modern style, vector graphics, technical illustration, isometric view, blue and gray color scheme, labeled components in English, professional engineering diagram --ar 16:9 --style raw --v 6.0
```

### DALL-E 3 / Stable Diffusion提示词
```
A clean technical diagram illustrating multi-core NPU architecture. Features: 5 processor cores in a circular arrangement, each core has small L1 cache (red) and UB buffer (blue) boxes inside. Center shows large DDR memory pool (gray). L2 FIFO cache layer (green) connects all cores. Thin lines represent data buses. White background, minimal design, professional technical illustration, labeled in English, top-down view, modern flat style, engineering schematic.
```

---

## 图2：问题一场景A - 独立任务执行

### Midjourney提示词
```
Technical flowchart showing Scene A execution model, computational graph with nodes (operations) connected by edges (data dependencies), nodes grouped into colored subgraphs, 4 processor cores at bottom each executing one subgraph as independent task, arrows showing data transfer between tasks with DMA notation, cross-core communication highlighted with dashed red lines, task boundaries clearly marked, clean white background, systematic layout, technical diagram style, blue nodes and orange edges, professional visualization --ar 16:9 --style raw --v 6.0
```

### DALL-E 3提示词
```
Technical diagram of Scene A execution model. Top section: directed acyclic graph with circular nodes (operations) connected by arrows (data flow). Middle section: nodes grouped into 4 colored regions (subgraphs). Bottom section: 4 rectangular cores, each assigned one subgraph with task boundaries shown. Red dashed arrows indicate cross-core data transfers with "DMA" labels. Clean layout, white background, professional technical illustration, engineering style.
```

---

## 图3：问题二场景B - 同核张量复用

### Midjourney提示词
```
Technical diagram comparing Scene A vs Scene B execution, split view showing two execution models side by side, left side: Scene A with task boundaries blocking tensor reuse, right side: Scene B with same-core operations sharing tensors directly (shown with green curved arrows), cross-core transfers still using DMA (red arrows), cache icons showing tensor lifetime, zero-copy optimization highlighted, clean comparison layout, white background, technical illustration style, color-coded arrows for different transfer types --ar 16:9 --style raw --v 6.0
```

### DALL-E 3提示词
```
Side-by-side comparison diagram. Left panel labeled "Scene A": operations in boxes with hard task boundaries, all data transfers via DMA (red arrows). Right panel labeled "Scene B": same layout but operations on same core connected by green curved arrows (zero-copy reuse), only cross-core uses red DMA arrows. Small cache symbols showing tensor lifetime. White background, clean technical style, professional engineering diagram.
```

---

## 图4：问题三场景L2 - FIFO缓存机制

### Midjourney提示词
```
Technical diagram showing L2 FIFO cache mechanism, three-layer architecture: top layer shows 5 cores each with L1/UB, middle layer shows shared L2 FIFO cache with queue visualization (first-in-first-out blocks), bottom layer shows DDR memory, arrows indicating data flow path: DDR→L2→Core and Core→DDR, cache hit scenario in green, cache miss scenario in red, FIFO eviction policy illustrated with numbered blocks, clean white background, technical schematic style, color-coded data paths --ar 16:9 --style raw --v 6.0
```

### DALL-E 3提示词
```
Layered technical diagram showing L2 cache system. Top: 5 processor cores with small L1/UB boxes. Middle: large rectangular L2 FIFO cache showing queue with numbered blocks (1,2,3...) entering left and exiting right (FIFO order). Bottom: DDR memory pool. Arrows show data flow: green arrows for cache hits (L2→Core), red arrows for misses (DDR→L2→Core). Eviction shown with block leaving queue. Clean white background, technical illustration.
```

---

## 图5：CABP算法流程图

### Midjourney提示词
```
Flowchart diagram of CABP algorithm, four main stages arranged vertically: (1) weighted graph partitioning with METIS shown as graph splitting, (2) quotient graph repair with cycle detection and level-based fix, (3) communication hotspot merging with red highlighted edges, (4) HEFT scheduling with priority ranks, arrows connecting stages, input graph at top, final schedule at bottom, clean white background, algorithmic flowchart style, color-coded stages in blue/orange/green/purple --ar 9:16 --style raw --v 6.0
```

### DALL-E 3提示词
```
Vertical flowchart showing CABP algorithm stages. Stage 1 (top): graph icon splitting into partitions. Stage 2: quotient graph with cycle shown being fixed. Stage 3: subgraphs with red hot edges merging. Stage 4 (bottom): timeline bars showing scheduled tasks on cores. Arrows connecting stages downward. Each stage labeled. Clean white background, professional algorithm flowchart, engineering diagram style.
```

---

## 图6：消融实验结果对比图

### Midjourney提示词
```
Bar chart showing ablation study results, horizontal bars comparing 5 variants: Full CABP (baseline at 100%), No METIS (+18% degradation), No Merge (+15%), No HEFT (+11%), No Repair (+7%), bars color-coded from green (baseline) to red (worst degradation), clean grid background, professional data visualization style, labeled axes, modern infographic design, technical publication quality --ar 16:9 --style raw --v 6.0
```

### DALL-E 3提示词
```
Horizontal bar chart showing ablation study. Y-axis lists 5 methods: "Full CABP", "No METIS", "No Merge", "No HEFT", "No Repair". X-axis shows performance degradation (0-20%). First bar (Full CABP) is green at 0%. Other bars extend right showing degradation: 18%, 15%, 11%, 7%. Bars color gradient from green to red. Clean white background, professional chart, grid lines, clear labels.
```

---

## 图7：完整工作流程图（综合）

### Midjourney提示词
```
Comprehensive system diagram showing complete NPU scheduling workflow, top section: input computational graph, middle section: CABP algorithm pipeline (partition→repair→merge→schedule), bottom section: three execution scenarios (A, B, L2) with hardware architecture, arrows showing data flow through entire pipeline, color-coded sections, clean hierarchical layout, technical system architecture diagram, white background, professional engineering visualization --ar 16:9 --style raw --v 6.0
```

### DALL-E 3提示词
```
Large comprehensive diagram in three horizontal sections. Top: input DAG graph. Middle: four connected boxes showing CABP pipeline stages (arrows between). Bottom: three panels showing Scene A, Scene B, and Scene L2 execution models with core layouts. Vertical arrows connect sections showing data flow top to bottom. Clean layout, white background, professional system architecture diagram, color-coded sections.
```

---

## 图8：性能对比可视化

### Midjourney提示词
```
Performance comparison visualization, line graph showing speedup vs number of cores (1-5 cores on x-axis), three lines for three problems, upward trend showing scaling efficiency, data points marked with symbols, grid background, modern chart design, color-coded lines (problem 1: blue, problem 2: orange, problem 3: green), clean white background, professional publication-quality chart --ar 16:9 --style raw --v 6.0
```

### DALL-E 3提示词
```
Line graph with x-axis "Number of Cores (1-5)" and y-axis "Speedup vs Single Core (1-5x)". Three upward trending lines: blue line (Problem 1), orange line (Problem 2), green line (Problem 3). Data points marked with circles/squares/triangles. Grid lines, legend in top right, clean white background, professional chart style.
```

---

## 图9：三个问题的递进关系与总体研究技术路线（GPT Image 2.5）

### 主提示词（竖版 1024×1536）
```
竖版学术技术路线图，比例3:4，纯白背景，扁平化矢量信息图风格，无照片、无渐变、无阴影、无装饰性图标，所有标注为清晰简体中文黑体，整体自上而下分四层，层间用深灰色细箭头连接，排版对齐、留白充足。

第一层"输入"：顶部一个蓝色圆角矩形，标题"输入：计算图DAG"，内部画一个含6个圆形节点与箭头的微型有向无环图，节点旁标注"点权=操作周期"，边旁标注"边权=张量字节数"；其右侧并排一个灰色小矩形，标注"官方执行模型"。

第二层"方法"：橙色横向流程带，四个依次相连的圆角矩形依次为"METIS加权划分""商图无环修复""通信热点安全合并""HEFT分核排序"；流程带下方一个托盘形框标注"候选池Portfolio：CABP-N、CABP-2N、Topological64"；再向下一个矩形标注"官方评价选优：Makespan更短优先、新增搬运更少，字典序排序"。本层右上角小字"三问共用同一候选生成框架"。

第三层"三问递进"：三个并排面板，面板间用两条粗箭头从左到右连接，第一条箭头上方标"更换执行机制"，第二条箭头上方标"固定方案，新增共享L2"。左面板（绿色）标题"问题一·场景A"，正文"子图=独立Task，跨子图经DDR中转"，脚注"输出：划分+分核+排序、加速比与新增搬运量"；中面板（青色）标题"问题二·场景B"，正文"同核子图合并为Task，L1/UB驻留复用，跨核DDR COPY加同步"，脚注"用场景B执行模型重新评价选优"；右面板（黄绿色）标题"问题三·场景B+L2"，正文"共享只读FIFO L2改变读取路径，不改分组与顺序"，脚注"无/有L2配对评价，定位退化组合"。

第四层"验证"：底部紫色横条内并排四个小格，分别标注"基准测试1500组：100例×5核×3场景""消融实验30组""参数敏感性分析""典型案例4个"。

配色：输入层蓝色、方法层橙色、三个问题面板分别为绿色、青色、黄绿色、验证层淡紫色，文字深灰近黑。整体呈现学术论文插图质感，信息层级分明。
```

### 简版提示词
```
竖版学术技术路线图，白底扁平矢量风格。自上而下四层：蓝色"输入计算图DAG"（点权=操作周期、边权=张量字节数）；橙色CABP方法流程"METIS加权划分→商图无环修复→通信热点安全合并→HEFT分核排序"，下接候选池与官方评价选优；绿色、青色、黄绿色三个并排面板展示"问题一场景A：子图独立Task经DDR中转""问题二场景B：同核Task合并与L1/UB复用""问题三场景B+L2：共享只读FIFO L2配对评价"，面板间粗箭头标注递进关系；底部紫色验证条含"1500组基准、30组消融、敏感性分析、典型案例"。简体中文标注，学术插图质感。
```

### 使用说明
1. 竖版选尺寸参数 1024×1536；若接口只支持文字描述比例，保留"比例3:4"即可。
2. GPT Image 渲染大段中文仍可能出错字：建议优先保证四层框架、配色与箭头结构正确，细节小字生成后用 drawio/Figma 校对替换。
3. 图中内容与论文 fig02_roadmap 同源（场景 A→B→B+L2 递进 + CABP 共用框架），若用于正文插图请与 drawio 版二选一，避免重复。

---

## 图10：场景 A 划分粒度的并行性—通信代价权衡（GPT Image 2.5）

### 主提示词（横版 1536×1024）
```
横版学术示意图，比例16:9，纯白背景，扁平化矢量信息图风格，无照片、无渐变、无阴影，标注为清晰简体中文黑体，画面分上下两个区域。

上区为左右对比的机制示意。左面板淡蓝色底、圆角矩形边框，标题"粗粒度划分（子图数少）"：面板内画一个由8个圆形节点和箭头组成的有向无环图，节点被两个大的半透明圆角框圈成两个子图，框内箭头密集，框间仅一条虚线箭头；框内箭头旁标注"依赖保留在子图内，切边少、搬运少"，面板底部画两条水平甘特条，各含一个大色块，旁注"可调度单元少，并行受限"。右面板淡橙色底，标题"细粒度划分（子图数多）"：同样布局的8节点有向无环图被六个小框圈住，框间虚线箭头密集，旁注"切边多，DDR中转与等待增加"，面板底部画四条水平甘特条，各含两三个小色块，旁注"可调度单元多，并行度高"。左右面板之间画一个双向箭头，标注"同一计算图，两种切法"。

下区为一幅定性权衡曲线图，置于浅灰色圆角卡片内：横轴箭头标注"划分粒度：粗→细（子图数K增大）"，纵轴箭头无刻度；图中有三条曲线：绿色曲线标注"并行度收益"，从左向右上升并趋缓；橙色曲线标注"通信代价"，从左向右持续上升；灰色粗虚线呈U形，标注"综合Makespan（定性）"，其最低点上方有一个浅黄色竖向条带，标注"折中区间"；U形曲线左右两翼各有一个圆点，分别标注"粗粒度候选CABP-N"与"细粒度候选CABP-2N"，两点间用带"官方评价择优"字样的箭头连接。卡片右下角小字"曲线为定性示意，不含实测数据"。

配色：左面板蓝色系、右面板橙色系、收益曲线绿色、代价曲线橙色、综合曲线深灰，文字深灰近黑，整体对齐、留白充足，学术论文插图质感。
```

### 简版提示词
```
横版学术示意图，白底扁平矢量风格。上半部分左右对比"同一计算图的两种切法"：左淡蓝面板"粗粒度划分"——DAG被两个大框圈住，框内依赖密集、框间仅一条虚线，注"切边少、搬运少，可调度单元少"；右淡橙面板"细粒度划分"——DAG被多个小框圈住，框间虚线密集，注"并行度高，DDR中转与等待增加"，各配甘特条。下半部分定性曲线：横轴"划分粒度粗→细"，绿色"并行度收益"上升趋缓，橙色"通信代价"持续上升，灰色U形虚线"综合Makespan"，最低点标"折中区间"，两翼圆点标"CABP-N""CABP-2N"，箭头注"官方评价择优"，角注"定性示意，不含实测数据"。简体中文标注，学术插图质感。
```

### 使用说明
1. 与 `fig03_granularity.drawio` 同一论证用途（正文插图二选一）；AI 版新增了下区权衡曲线，适合答辩/展示页。
2. 曲线刻意标注"定性示意，不含实测数据"，与论文图注"示意依赖用于解释机制，不对应任何算例的实测收益"口径一致，避免编造数值。
3. 图中甘特条块数、节点数仅示意机制；若生成图出现多余文字或乱码，以四层结构（左面板/右面板/曲线/角注）优先保留。

---

## 图11：通信感知多候选划分与调度求解流程（GPT Image 2.5）

### 主提示词（横版 1536×1024）
```
横版学术流程图，比例16:9，纯白背景，扁平化矢量风格，无照片、无渐变、无阴影，标注为清晰简体中文黑体，自左向右分三个阶段，用深灰色箭头连接，分支与汇聚清晰。

第一阶段（蓝色圆角框）标题"输入与加权构造"：内部上格"官方计算图G、核心数N"，配一个6节点微型有向无环图图标；下格"加权操作图：点权=操作周期，边权=张量字节（COPY收缩）"，框下小字"转换为无向邻接格式"。

第二阶段（橙色）为两条上下并行的流水线，结构完全相同：上通道标题"候选一：CABP-N（初始分区数K=N）"，下通道标题"候选二：CABP-2N（初始分区数K=2N）"；每条通道内四个依次相连的小框："METIS初始划分（seed=0）"→"商图无环修复（拓扑层号）"→"通信热点安全合并"→"HEFT分核排序（rank+EFT）"；"通信热点安全合并"框下方挂一个小标签"四重保护：任务数、L1/UB容量、负载上界、商图无环"；两条通道的输入端都从第一阶段框引出箭头，输出端汇向第三阶段。两条通道之间另有一条细灰色直通道，标注"候选三：Topological64（每64个操作一组）"，同样汇入第三阶段。

第三阶段（紫色圆角框）标题"候选池Portfolio与官方评价"：内部上方三个并列小色块，分别标注"CABP-N""CABP-2N""Topological64"；中间一个框"官方执行模型仿真"，其下两行指标"指标1：Makespan（主）""指标2：新增搬运（辅）"，再下一个框"字典序择优：先比Makespan，再比搬运，最后比候选名"。

最右侧（绿色框）标题"输出最优方案"：内部画一个含4条水平甘特条的小调度图，每条上有若干色块，标注"子图分组+核心分配+核内顺序"。

配色：输入蓝色、两条候选通道用深浅两种橙区分、Topological64灰色、评价紫色、输出绿色，文字深灰近黑，箭头深灰，整图对齐、留白充足，学术论文插图质感。
```

### 简版提示词
```
横版学术流程图，白底扁平矢量风格，自左向右三阶段：蓝色"输入与加权构造"（官方图G、核心数N；点权=操作周期、边权=张量字节）；中部橙色两条并行流水线"CABP-N（K=N）"与"CABP-2N（K=2N）"，各含四步"METIS初始划分→商图无环修复→通信热点安全合并（挂四重保护标签）→HEFT分核排序"，两线之间灰色细通道"Topological64（每64操作一组）"；右侧紫色"候选池Portfolio+官方评价"（三个候选色块、指标Makespan与新增搬运、字典序择优）；最右绿色"输出最优方案"（4条甘特条小图）。简体中文标注，学术插图质感。
```

### 使用说明
1. 内容对应附录算法 B1（候选生成）+ 算法 B2（固定预算评价配对）的合并全流程；现有 `fig04_algorithm.drawio` 只画单候选流水线，本图补足多候选 portfolio 结构，正文插图可二选一或分别用于正文/答辩。
2. 步骤名称与论文严格对齐：无环修复仅在商图有环时启动、热点合并取前 10% 通信对、四重保护条件、rank+EFT 追加式调度；提示词中"（seed=0）"等参数可视版面取舍。
3. 若生成图文字过多出错，优先保留骨架：两条并行通道 + 灰色基准通道 + 三色块候选池 + 甘特条输出。

---

## 图12：CABP 算法内部执行流程（输入图→多核调度，微观步骤）（GPT Image 2.5）

### 主提示词（竖版 1024×1536）
```
竖版学术算法流程图，比例9:16，纯白背景，扁平化矢量风格，无照片、无渐变、无阴影，标注为清晰简体中文黑体，流程自上而下，用深灰箭头连接，含两个菱形判断框和两处回环箭头，逻辑严谨。

顶部蓝色圆角框"输入：官方计算图G"，框内画一个由8个圆形节点和箭头组成的微型有向无环图，个别节点旁挂小方块表示张量，图例小字"节点=操作，箭头=依赖"。

向下进入蓝色框"预处理：排除COPY类操作，收缩COPY依赖"。

再向下进入蓝色框"加权构造"，框内两行小字"点权=max(1,操作周期)""边权=max(1,张量字节和)"，右下角小字"转为无向邻接格式"。

向下进入橙色框"METIS初始划分"，框内小字"初始分区数K0，固定随机种子"；框右侧画同一微型DAG被虚线切成4块的示意小图。

向下进入黄色菱形判断框"商图有环？"：右侧"是"箭头通向橙色框"层号重编号：按拓扑序赋层号，同层归组，跨分区边层号递增"，该框向下折回主干；下方"否"箭头直接下行，两条路径汇合。

汇合后进入橙色框"通信热点安全合并"，框内小字"按子图对通信量降序，逐对尝试合并"；框下方挂一个白色小清单标签，四行打勾项"子图数≥N""L1/UB容量不超""负载不超上界""合并后无环"；右侧一个小回环箭头标注"未通过则跳过该对"。

向下进入绿色框"HEFT分核排序"，框内小字"逆拓扑递推upward rank（关键路径长度）"；其下用一个灰色虚线圆角框表示循环体，内部三步"取rank最大子图→逐核计算最早完成时间EFT→追加到EFT最小的核心"，框左侧一个回环箭头标注"直至就绪集为空"。

底部绿色圆角框"输出：子图归属+各核调度列表"；框下方画多核执行甘特图：5条水平核心条（左端标"核1"至"核5"），每条上有3-4个不同颜色色块，跨条之间用红色虚线箭头连接并标注"跨核COPY经DDR"，最右侧一条灰色竖虚线标注"Makespan"。

配色：输入与预处理蓝色、划分与合并橙色、判断黄色、调度与输出绿色、跨核搬运红色虚线，文字深灰近黑，箭头深灰，整图纵向对齐、留白充足，学术论文插图质感。
```

### 简版提示词
```
竖版学术算法流程图，白底扁平矢量风格，自上而下：蓝色"输入计算图G"（微型DAG+张量小方块）→"排除并收缩COPY"→"加权构造（点权=操作周期、边权=张量字节）"→橙色"METIS初始划分"（旁配切分小图）→黄色菱形"商图有环？"（是→"层号重编号消环"后折回，否→直下）→橙色"通信热点安全合并"（挂四重保护清单，未通过回环跳过）→绿色"HEFT分核排序"（逆拓扑rank）+灰色虚线循环体"取rank最大→逐核EFT→追加最小EFT核心"（回环"直至就绪集为空"）→绿色"输出：子图归属+各核调度"，底部5核甘特图，红色虚线标"跨核COPY经DDR"，灰竖线标"Makespan"。简体中文标注，学术插图质感。
```

### 使用说明
1. 与图11分工：图11为宏观多候选 portfolio 全景（B1+B2），本图为单候选内部微观步骤（算法 B1 详版），对应并细化 `fig04_algorithm.drawio`。
2. "微观步骤"的视觉关键：两处菱形判断（商图有环？/合并未通过跳过）与两处回环箭头（合并循环、HEFT 就绪集循环），生成时优先保留；回环箭头若画错可后期在 drawio 补。
3. 甘特图为结构示意，不标注任何时间数值，与论文"示意不对应实测"口径一致。
4. 文字量大，乱码时优先保留骨架：七级主干框 + 菱形分支 + 循环框 + 底部甘特图，小字后补。

---

## 通用优化建议

### 对于所有图示添加的修饰词
```
+ high resolution, 4K quality
+ clean minimalist style
+ professional technical illustration
+ white background
+ clear labels in English
+ vector graphics style
+ suitable for academic publication
+ engineering diagram aesthetics
```

### 颜色方案建议
- **核心/处理器**：蓝色 (#3498db)
- **内存/缓存**：灰色/银色 (#95a5a6)
- **数据传输/通信**：橙色/红色 (#e74c3c)
- **优化/改进**：绿色 (#2ecc71)
- **问题/瓶颈**：红色 (#e74c3c)
- **背景**：纯白 (#ffffff)

### 风格统一建议
1. **所有图使用相同风格**：扁平化设计或等距投影
2. **保持配色一致**：使用相同的颜色方案
3. **标注规范**：英文标注，字体统一
4. **比例适当**：16:9适合横向流程，9:16适合纵向流程

---

## Banana / ImageFX 专用提示词

### 图1：多核NPU架构
```
isometric technical diagram, multi-core neural processing unit architecture, 5 processor cores arranged symmetrically, each core contains L1 cache and unified buffer, central DDR memory pool, L2 FIFO cache layer connecting cores, data buses shown as thin lines, minimal white background, blue and gray color palette, professional engineering style, clean vector graphics
```

### 图2-4：三个执行场景对比
```
technical comparison diagram showing three execution scenarios, Scene A with independent tasks and DMA transfers, Scene B with same-core tensor reuse and reduced transfers, Scene L2 with FIFO cache layer, horizontal layout showing progression, color-coded data flows, minimal design, white background, professional technical illustration, engineering diagram style
```

### 图5：CABP算法流程
```
vertical flowchart showing CABP algorithm stages, graph partitioning at top, quotient repair in middle, hotspot merging and scheduling at bottom, arrows connecting stages, color-coded boxes for each stage, clean layout, white background, algorithmic flowchart style, professional diagram
```

---

## 注意事项

1. **避免过于复杂的细节**：AI生成图像对过细的文字和线条支持不佳
2. **分步骤生成**：复杂图示可以分成多个简单图再组合
3. **多次尝试**：可能需要调整提示词多次生成选择最佳
4. **后期处理**：使用Figma/PPT等工具添加文字标注和调整布局
5. **保持一致性**：所有图使用相同的提示词结构和风格描述

---

生成时间：2026年9月26日
用途：03-2026-CPMCM竞赛论文插图
建议工具：GPT Image 2.5, Midjourney v6, DALL-E 3, Stable Diffusion, Banana, ImageFX

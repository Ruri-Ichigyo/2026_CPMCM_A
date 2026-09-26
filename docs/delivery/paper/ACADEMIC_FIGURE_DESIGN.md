# 多核NPU计算图调度论文 - 顶级科研配图设计方案

## 论文分析

**研究类型**：方法类研究（调度算法）
**核心问题**：多核NPU上的计算图任务调度与通信优化
**主要贡献**：通信感知的图划分方法（CABP）+ Portfolio策略 + 三场景对比
**适合图示**：方法总览图 + 机制示意图 + 实验对比图

---

## 配图方案设计

### 图1：CABP方法总览图（主图，必选）⭐⭐⭐

**视觉结构**：横向流程（左→右），分层展示输入-核心方法-输出

#### 布局设计（16:9）

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  输入层          │    CABP核心方法（4阶段）        │   输出层  │
│  ─────          │    ─────────────────────        │   ──────  │
│                 │                                  │           │
│  [计算图]       │  ①加权图      ②商图     ③热点   │  [多核   │
│   DAG结构       │   构造+       无环      合并     │   调度   │
│   节点+边       │   METIS      修复     (通信)    │   方案]  │
│                 │   划分                           │           │
│  [硬件约束]     │              ④HEFT调度           │  [性能   │
│   核心数        │              优先级排序           │   指标]  │
│   容量          │              EFT计算             │   Makespan│
│                 │                                  │   通信量  │
│  [场景配置]     │  Portfolio策略                   │           │
│   A/B/L2       │  候选生成(N,2N) + 评价选择       │           │
│                 │                                  │           │
└─────────────────────────────────────────────────────────────────┘

视觉要点：
- 背景：纯白
- 主色：蓝色系（冷静专业）
- 强调：橙色标注核心创新（加权图、商图修复、Portfolio）
- 连接线：清晰箭头，无交叉
- 分区：浅蓝色衬底区分输入/方法/输出
```

#### Midjourney提示词

```
Academic research diagram showing CABP scheduling method overview, horizontal flow from left to right with three main sections, left section shows input DAG computational graph with nodes and edges in light blue area, middle section contains four-stage CABP pipeline with labeled boxes: stage 1 weighted METIS partitioning, stage 2 quotient DAG repair with cycle detection, stage 3 communication hotspot merging highlighted in orange, stage 4 HEFT scheduling with priority ranking, portfolio strategy shown at bottom with candidate generation, right section shows output multicore schedule and performance metrics, clean arrows connecting stages, minimal white background, flat design, professional academic illustration style, blue and gray color scheme with orange highlights for innovations, 16:9 layout, conference paper quality --ar 16:9 --style raw --v 6.0
```

---

### 图2：三场景执行机制对比图（核心机制）⭐⭐⭐

**视觉结构**：三面板横向对比，突出差异

#### 布局设计（16:9）

```
┌──────────────────────────────────────────────────────────────────┐
│                      三场景执行机制对比                           │
│                                                                  │
│  场景A：独立任务    │  场景B：张量复用    │  场景L2：FIFO缓存  │
│  ──────────────    │  ──────────────    │  ────────────────  │
│                    │                    │                    │
│  [4个核心]         │  [4个核心]         │  [L2 Cache]        │
│   Task边界明确     │   同核zero-copy    │   └─ FIFO队列     │
│   ┌─────┐         │   ┌─────┐         │   [4个核心]        │
│   │Task1│         │   │ Op1 │         │   └─ L1/UB        │
│   │ Op1 │         │   │ Op2 │✓复用    │   └─ DDR          │
│   │ Op2 │         │   │ Op3 │         │                    │
│   └─────┘         │   └─────┘         │  命中率统计图       │
│   跨核传输⚠️       │   传输减少✅        │  [绿色条形图]      │
│   DMA overhead    │   Local reuse     │  miss/hit         │
│                    │                    │                    │
│  通信开销：高       │  通信开销：中       │  访问延迟：低      │
└──────────────────────────────────────────────────────────────────┘

视觉要点：
- 三个等宽面板，浅色衬底区分
- 场景A：红色警告符号强调通信开销
- 场景B：绿色勾号标注复用优势
- 场景L2：缓存层级用灰度区分，命中率用绿色柱状图
- 底部文字总结每个场景特点
```

#### Midjourney提示词

```
Three-panel comparison diagram showing NPU execution scenarios, horizontal layout with equal-width panels, Scene A on left shows independent tasks with task boundaries and DMA transfers marked in red warning symbols, Scene B in middle shows same-core tensor reuse with green checkmarks indicating zero-copy optimization, Scene L2 on right shows FIFO cache hierarchy with L2 layer and hit-rate bar chart in green, each panel contains 4 cores represented as stacked boxes, arrows showing data flow patterns, bottom text summarizing communication overhead for each scenario, clean white background, flat technical illustration, blue-gray-green color scheme, professional academic diagram style, 16:9 layout, top conference quality --ar 16:9 --style raw --v 6.0
```

---

### 图3：消融实验核心结果图（实验证据）⭐⭐

**视觉结构**：左侧组件贡献柱状图 + 右侧参数敏感性曲线

#### 布局设计（16:9）

```
┌──────────────────────────────────────────────────────────────────┐
│                      消融实验与参数分析                           │
│                                                                  │
│  组件贡献（性能退化率）          │  参数敏感性分析               │
│  ─────────────────────         │  ────────────────             │
│                                 │                               │
│  Full CABP   ████ 0%           │      性能 ↑                   │
│  无METIS     ████████████ 18%  │       │   ╱──最优点           │
│  无合并      ████████ 15%      │       │  ╱                    │
│  无HEFT      ██████ 11%        │       │ ╱                     │
│  无修复      ████ 7%           │       │╱                      │
│                                 │       └────────→ 参数α        │
│  结论：METIS贡献最大            │       1.5  2.0  3.0          │
│  所有组件正向贡献                │                               │
│                                 │  推荐区间：[1.5, 3]           │
└──────────────────────────────────────────────────────────────────┘

视觉要点：
- 左侧：横向柱状图，绿→红渐变表示退化程度
- 右侧：平滑曲线，标注最优点和推荐区间
- 底部：文字总结关键结论
- 配色：蓝灰主色，橙色标注重点
```

#### Midjourney提示词

```
Academic experimental results diagram split into two sections, left section shows horizontal bar chart of ablation study with 5 bars representing Full CABP baseline and 4 ablated variants, bars colored in gradient from green to red showing performance degradation, percentages labeled 0%, 7%, 11%, 15%, 18%, right section shows parameter sensitivity curve with smooth line indicating optimal point, x-axis shows parameter alpha from 1.5 to 3.0, recommended range highlighted with light shading, bottom text summarizing key findings, clean white background, professional data visualization style, blue-gray color scheme with orange annotations, 16:9 layout, conference paper quality --ar 16:9 --style raw --v 6.0
```

---

### 图4：商图无环修复机制示意图（理论创新）⭐⭐

**视觉结构**：左右对比（修复前-修复后），中间展示算法

#### 布局设计（4:3）

```
┌─────────────────────────────────────────────────┐
│           商图无环修复机制                       │
│                                                 │
│  修复前        │   层号修复算法   │   修复后   │
│  ─────        │   ────────────   │   ─────   │
│               │                  │           │
│  [子图网络]   │   ①检测环路      │  [无环DAG]│
│    ●→●       │   ②计算层号      │    ●→●   │
│    ↓  ↑      │   ③修复冲突      │    ↓  ↓   │
│    ●←●       │   ④重新分配      │    ●→●   │
│   ⚠️环路      │                  │   ✅无环   │
│               │   定理1：        │           │
│               │   修复后必然无环  │           │
│               │   （形式化证明）  │           │
└─────────────────────────────────────────────────┘

视觉要点：
- 左侧：红色标注环路问题
- 中间：算法步骤+定理框（浅灰衬底）
- 右侧：绿色标注修复成功
- 箭头清晰，节点对齐
```

#### Midjourney提示词

```
Technical mechanism diagram showing quotient graph cycle repair, three-section layout, left section displays graph with cycle highlighted in red with warning symbol, middle section shows four-step repair algorithm in gray box with numbered steps and theorem statement at bottom, right section shows repaired acyclic DAG with green checkmark, nodes represented as colored circles, arrows showing dependencies, clean comparison structure, white background, professional algorithm illustration style, blue nodes with red and green highlights, 4:3 layout, academic paper quality --ar 4:3 --style raw --v 6.0
```

---

### 图5：Portfolio策略与候选选择（方法创新）⭐

**视觉结构**：中心辐射式，展示候选生成与评价选择

#### 布局设计（4:3）

```
┌──────────────────────────────────────────┐
│          Portfolio策略框架                │
│                                          │
│         候选生成                          │
│      ─────────────                       │
│        ┌─────┐                           │
│    ┌──→│CABP_N│──┐                      │
│    │   └─────┘  │                       │
│   ┌┴┐          ┌┴┐                      │
│   │G│          │评│                      │
│   │r│          │价│                      │
│   │a│          │选│                      │
│   │p│          │择│──→ [最优方案]       │
│   │h│          │  │     Portfolio无退化  │
│   └┬┘          └┬┘     （定理2）        │
│    │   ┌─────┐  │                       │
│    └──→│CABP_2N│─┘                      │
│        └─────┘                           │
│        ┌──────────┐                      │
│        │Topo64基准│                      │
│        └──────────┘                      │
│                                          │
│  评价指标：Makespan + 通信量 + 候选名    │
└──────────────────────────────────────────┘

视觉要点：
- 中心：图输入
- 辐射：候选生成路径
- 汇聚：评价选择模块
- 底部：定理框说明无退化性
```

#### Midjourney提示词

```
Radial portfolio strategy diagram showing candidate generation and selection, center shows input graph, multiple candidates radiate outward including CABP_N and CABP_2N with different granularities plus Topological64 baseline, arrows converge to evaluation and selection module on right, final optimal solution output with theorem box stating portfolio non-degradation property, clean radial layout with clear information flow, white background, professional method illustration style, blue and gray color scheme with orange highlights, 4:3 layout, conference quality --ar 4:3 --style raw --v 6.0
```

---

### 图6：完整系统架构图（可选，综合展示）

**视觉结构**：分层架构（垂直），从输入到输出

#### 布局设计（9:16，竖版）

```
┌────────────────────┐
│   输入层            │
│   ───────          │
│   计算图 DAG        │
│   硬件约束          │
│   场景配置          │
└─────┬──────────────┘
      │
┌─────┴──────────────┐
│   方法层            │
│   ───────          │
│   CABP Pipeline    │
│   • 加权划分        │
│   • 商图修复        │
│   • 热点合并        │
│   • HEFT调度       │
└─────┬──────────────┘
      │
┌─────┴──────────────┐
│   Portfolio层       │
│   ────────────     │
│   候选生成+评价     │
│   无退化保证        │
└─────┬──────────────┘
      │
┌─────┴──────────────┐
│   执行层            │
│   ───────          │
│   场景A/B/L2       │
│   多核NPU硬件      │
└─────┬──────────────┘
      │
┌─────┴──────────────┐
│   输出层            │
│   ───────          │
│   性能指标          │
│   Makespan + 加速比 │
└────────────────────┘
```

---

## 视觉规范总结

### 配色方案（学术标准）

```
主色调：
- 蓝灰色 (#5D7FA3) - 主体模块
- 浅灰色 (#E8EEF2) - 背景衬底
- 深蓝色 (#2C3E50) - 文字标题

强调色：
- 橙色 (#E67E22) - 创新点
- 绿色 (#27AE60) - 优化效果
- 红色 (#E74C3C) - 问题/瓶颈

辅助色：
- 米白色 (#F8F9FA) - 次级背景
- 中灰色 (#95A5A6) - 辅助线条
```

### 字体规范

```
标题：14-16pt，加粗，深蓝色
模块名：10-12pt，常规，深灰色
辅助标签：8-9pt，常规，中灰色

中文：思源黑体 / 微软雅黑
英文/数字：Arial / Helvetica
```

### 图形符号

```
输入/数据：平行四边形或圆角矩形
处理模块：矩形
判断/选择：菱形
强调框：圆角矩形+阴影
定理/结论：浅色背景框
创新点：橙色标注框
```

### 连接线规则

```
主路径：2-3pt实线，深蓝色
辅助路径：1-2pt实线，中灰色
反馈循环：虚线+箭头
警告/问题：红色虚线
优化/改进：绿色粗箭头
```

---

## 制图建议

### 推荐工具

1. **AI生成初稿**：Midjourney / DALL-E 3
2. **精细调整**：Figma / Adobe Illustrator
3. **科研专用**：BioRender / draw.io（学术版）
4. **代码生成**：TikZ（LaTeX）/ matplotlib

### 工作流程

```
1. 用AI生成基础布局和配色
2. 导入Figma调整文字和对齐
3. 统一字体和配色方案
4. 导出高分辨率PNG（300dpi）
5. 论文中使用矢量格式（PDF/SVG）
```

### 质量检查

- [ ] 背景纯白，无杂色
- [ ] 文字清晰可读（最小8pt）
- [ ] 箭头无交叉，逻辑清晰
- [ ] 配色不超过5种
- [ ] 留白充足，不拥挤
- [ ] 核心创新点突出
- [ ] 符合16:9或4:3比例
- [ ] 分辨率≥1920×1080

---

## 输出清单

### 必选图示（论文核心）

1. ✅ **图1：CABP方法总览图**（16:9）- 主图
2. ✅ **图2：三场景执行机制对比**（16:9）- 核心贡献
3. ✅ **图3：消融实验结果**（16:9）- 实验证据

### 推荐图示（增强理解）

4. ✅ **图4：商图无环修复机制**（4:3）- 理论创新
5. ✅ **图5：Portfolio策略**（4:3）- 方法创新

### 可选图示（补充细节）

6. ⭕ **图6：完整系统架构**（9:16）- 综合视图
7. ⭕ **图7：硬件架构**（4:3）- 背景介绍
8. ⭕ **图8：性能对比曲线**（4:3）- 实验结果

---

## 最终建议

**优先级排序**：
1. 图1（方法总览）- 必须有，投稿主图
2. 图2（三场景对比）- 必须有，核心贡献
3. 图3（消融实验）- 必须有，满分关键
4. 图4（修复机制）- 推荐有，理论亮点
5. 图5（Portfolio）- 推荐有，方法创新

**时间紧张时**：只做前3张，已足够支撑论文

**追求完美时**：做完所有5张，形成完整视觉体系

---

*设计标准：NeurIPS / ICML / AAAI / TPAMI 顶会顶刊级别*  
*视觉风格：扁平化、极简、学术、专业*  
*配色原则：克制、清晰、有层次*

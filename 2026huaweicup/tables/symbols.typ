== 符号说明

为便于后续模型建立与算法描述，本文主要符号及其含义如下。

#align(center)[
  *表 1 主要符号及其含义*
]

#table(
  columns: (1.8cm, 1fr, 3.6cm),
  inset: 6pt,
  align: (center, left, center),
  stroke: 0.6pt,

  table.header(
    repeat: true,
    [*符号*],
    [*含义*],
    [*备注*],
  ),

  [$G=(V,E)$],
  [原始计算图],
  [$V$ 为节点集合，$E$ 为有向边集合],

  [$T$],
  [张量节点集合],
  [$T subset V$],

  [$O$],
  [操作节点集合],
  [$O subset V$],

  [$O^("comp")$],
  [非 COPY 操作集合],
  [实际参与子图划分的操作节点],

  [$cal(C)$],
  [NPU 核心集合],
  [$c in cal(C)$],

  [$N$],
  [NPU 核心数量],
  [评价时取 1～5 核],

  [$cal(G)$],
  [切分后得到的子图集合],
  [$g in cal(G)$],

  [$cal(P)$],
  [硬件 Pipe 集合],
  [包括 PIPE_M、PIPE_V、PIPE_MTE2、PIPE_MTE3],

  [$s_t$],
  [张量 $t$ 的数据大小],
  [bytes],

  [$c_o$],
  [计算操作 $o$ 的执行时间],
  [cycles],

  [$p_o$],
  [操作 $o$ 所占用的硬件 Pipe],
  [],

  [$"pos"_t$],
  [张量 $t$ 的逻辑存储位置],
  [DDR、L1 或 UB],

  [$B_"DDR"$],
  [DDR 总带宽],
  [$60 space "bytes/cycle"$],

  [$C_"L1"$],
  [单核 L1 缓存容量],
  [$524288 space "bytes"$],

  [$C_"UB"$],
  [单核 UB 缓存容量],
  [$131072 space "bytes"$],

  [$C_"L2"$],
  [共享只读 L2 Cache 容量],
  [$1048576 space "bytes"$，问题 3],

  [$B_"L2"$],
  [L2 Cache 读取带宽],
  [$250 space "bytes/cycle"$，问题 3],

  [$tau_s^A$],
  [场景 A 中同核 Task 切换等待时间],
  [$100 space "cycles"$],

  [$tau_c^A$],
  [场景 A 中跨核前驱等待时间],
  [$1000 space "cycles"$],

  [$tau_"sync"^B$],
  [场景 B 中跨核同步延迟],
  [$500 space "cycles"$],

  [$"sg"(o)$],
  [非 COPY 操作 $o$ 所属的子图编号],
  [核心决策变量],

  [$pi_c$],
  [核心 $c$ 上各子图的执行序列],
  [核心决策变量],

  [$"core"(g)$],
  [子图 $g$ 所分配的 NPU 核心],  [派生变量],

  [$E_"cut"$],
  [跨越不同子图的依赖集合],
  [由切图方案确定],

  [$E_"core"$],
  [跨越不同 NPU 核心的依赖集合],
  [由分核方案确定],

  [$V_(g g')$],
  [子图 $g$ 与 $g'$ 之间的边界数据量],
  [由相关边界张量大小确定],

  [$M_k$],
  [$k$ 核条件下的总体任务执行时间],
  [Makespan，单位 cycles],

  [$M_1$],
  [单核基准总体任务执行时间],
  [cycles],

  [$S_k$],
  [$k$ 核相对单核的加速比],
  [$S_k = M_1 / M_k$],

  [$D_"add"$],
  [调度产生的额外 DDR 数据搬运量],
  [bytes],

  [$R_"cache"$],
  [只读 L2 Cache 命中率],
  [问题 3 评价指标],
)
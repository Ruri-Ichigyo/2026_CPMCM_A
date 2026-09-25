# 04_solution — 求解交付

最优方案：**CABP++**（通信感知负载均衡分区 + 划分多样性候选择优，10 候选组合）。

## 布局

- **cabp/** — 唯一保留的方案（CABP++）
  - `code/` — 全部代码。核心：`full_suite.py`（10 候选择优 + 1500 组官方验证）、`cabp.py`（划分/HEFT/合并）、`official.py`（官方评估接口，官方件位于 `00_problem/official_attachment`）、`official_dns.py`（拓扑块候选工具，源码在 `../phase0_dns/code`）、`stage2_p23.py`（问题 2/3 扩展 runner）
  - `code/outputs/cabp_plus_full/` — **最终交付结果**：100 用例 × 5 核 × 3 问题 = 1500 组官方评估（summary.csv / all_results.json / manifest.json 含哈希）
  - `reports/` `figures/` — 论文用聚合与图表
  - `STAGE1_探索结果.md` `STAGE2_诊断结果.md` — 候选扩展与剩余空间诊断（含否证记录）
- **phase0_dns/** — DNS Phase 0（已否决方案），保留仅因 `code/official_dns.py` 是 CABP++ 拓扑候选的工具依赖；`Phase0_实验报告.md` 为失败数据出处

## 关键数字（官方评估器，vs 拓扑基准）

| 问题 | 2核 | 3核 | 4核 | 5核 |
|---|---|---|---|---|
| P1 | +28.37% | +38.81% | **+44.85%** | +48.58% |
| P2 | +25.75% | +36.33% | **+42.37%** | +45.97% |
| P3 | 同 P2 计划，L2 下 212/500 组进一步加速 |||

对冻结交付逐行对比（1500 行）：更优 802 / 相同 689 / 更差 9（全部 P3，选择约定效应）。

## 复跑

```bash
cd cabp && .venv/bin/python code/full_suite.py --cases 1:100 --cores 1 2 3 4 5 --workers 8 --output code/outputs/cabp_plus_full
```

已否决方案（DNS 细节、CCIS 凸聚类实现与文档、分裂/盆地原型）归档于 `99_archive/`。

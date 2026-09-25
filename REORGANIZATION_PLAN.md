# 目录重构方案（整洁架构原则）

## 问题诊断

### 1. 重复目录
- `02_Phase0_DNS失败/` 与 `phase0_dns/` **完全重复**
- `03_CABP新方案/` 与 `cabp/` **完全重复**
- `01_建模阶段/` 与 `03_modeling/` 职责重叠
- `04_参考文献/` 与 `02_references/` 职责重叠

### 2. 命名不一致
- 中英文混用（`01_rules` vs `01_建模阶段`）
- 编号跳号（缺少统一规则）
- 描述性命名与编号命名混用

### 3. 职责不清
- 文档散落在多个位置
- 归档内容 (`99_archive`) 与活动内容混在一起
- `2026huaweicup/` 竞赛包独立存在但与主目录重复

---

## 重构目标

1. **单一职责**：每个目录只负责一类内容
2. **消除重复**：合并所有重复目录
3. **统一命名**：采用英文编号+描述的一致命名
4. **清晰层次**：问题→文献→建模→实现→交付

---

## 新目录结构

```
04_solution/
├── 00_problem/              # 问题定义（保持不变）
│   └── official_attachment/
├── 01_references/           # 文献与规范（合并）
│   ├── papers/              # 14篇PDF文献
│   ├── notes/               # 文献笔记与综述
│   └── rules/               # 竞赛规范文档
├── 02_modeling/             # 建模方案（合并）
│   ├── phase0_dns/          # DNS方案（已废弃但保留记录）
│   ├── phase1_cabp/         # CABP方案设计文档
│   └── comparison/          # 方案对比分析
├── 03_implementation/       # 代码实现（活跃开发）
│   ├── dns/                 # DNS实现（工具依赖）
│   │   ├── code/
│   │   ├── results/
│   │   └── README.md
│   └── cabp/                # CABP++最终方案
│       ├── code/
│       ├── tests/
│       ├── reports/
│       ├── figures/
│       └── README.md
├── 04_delivery/             # 竞赛交付包
│   ├── paper/               # 论文相关
│   ├── code_package/        # 代码打包
│   └── PACKAGE_CONTENTS.md
├── 99_archive/              # 历史归档（保持不变）
└── README.md
```

---

## 重构操作清单

### Phase 1: 合并重复目录

```bash
# 1. 删除phase0_dns（与02_Phase0_DNS失败完全重复）
rm -rf phase0_dns/

# 2. 删除03_CABP新方案（与cabp完全重复）
rm -rf 03_CABP新方案/

# 3. 合并文献目录
mkdir -p 01_references/rules
mv 01_rules/* 01_references/rules/
mv 04_参考文献/* 01_references/
mv 02_references/* 01_references/
rmdir 01_rules 04_参考文献 02_references

# 4. 合并建模文档
mkdir -p 02_modeling/{phase0_dns,phase1_cabp,comparison}
mv 01_建模阶段/* 02_modeling/phase0_dns/
mv 03_modeling/A题_CABP算法重新设计.md 02_modeling/phase1_cabp/
mv 03_modeling/CABP深度优化方案.md 02_modeling/phase1_cabp/
mv 03_modeling/三方案效果对比*.md 02_modeling/comparison/
mv 02_Phase0_DNS失败/*.md 02_modeling/phase0_dns/
rmdir 01_建模阶段 03_modeling 05_竞赛规范
```

### Phase 2: 重命名实现目录

```bash
# 5. 创建实现目录
mkdir -p 03_implementation/{dns,cabp}

# 6. 移动DNS实现
mv 02_Phase0_DNS失败/code 03_implementation/dns/
mv 02_Phase0_DNS失败/results 03_implementation/dns/
mv 02_Phase0_DNS失败/README_编程阶段.md 03_implementation/dns/README.md
rmdir 02_Phase0_DNS失败

# 7. 移动CABP实现
mv cabp/* 03_implementation/cabp/
rmdir cabp
```

### Phase 3: 整理竞赛交付

```bash
# 8. 创建交付目录
mkdir -p 04_delivery/{paper,code_package}

# 9. 移动论文材料
mv 2026huaweicup/paper/* 04_delivery/paper/
mv 2026huaweicup/official/* 04_delivery/paper/
mv 2026huaweicup/PACKAGE_CONTENTS.md 04_delivery/
rmdir 2026huaweicup
```

---

## 路径更新

需要更新以下文件中的路径引用：

1. **03_implementation/cabp/code/official.py**
   - `ATTACHMENT` → `../../00_problem/official_attachment`
   - `LEGACY` → `../dns`

2. **03_implementation/cabp/code/ccis_official.py**
   - 官方评测代码路径更新

3. **03_implementation/cabp/code/summarize_ccis_real.py**
   - DNS基线结果路径 → `../dns/results`

4. **03_implementation/dns/code/evaluator_wrapper.py**
   - 官方评测器 → `../../00_problem/official_attachment/code`

5. **04_delivery/paper/*.md**
   - 更新所有实现代码的相对路径引用

6. **README.md**
   - 更新主目录结构说明

---

## 验证清单

- [ ] 所有Python代码可正常导入
- [ ] 测试套件通过
- [ ] 官方评测器可正常调用
- [ ] 打包脚本正常工作
- [ ] 文档链接有效
- [ ] Git历史保持完整

---

## 收益

1. **消除冗余**：删除4个重复目录，节省空间和维护成本
2. **清晰职责**：每层目录职责单一明确
3. **统一命名**：采用编号+英文描述的一致规范
4. **易于导航**：从问题→文献→建模→实现→交付的清晰流程
5. **便于维护**：新内容有明确的归属位置

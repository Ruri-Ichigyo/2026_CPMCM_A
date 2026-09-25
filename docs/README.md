# 文档生命周期索引

本目录管理**规划文档与代码评审**的生命周期。竞赛交付物（题解、建模报告、实验报告、论文）仍按编号目录组织（`00_problem` … `04_delivery`），不迁入此处。

## 目录结构

```
docs/
├── README.md          # 本索引与分类规则
├── archive/           # 已完成的工作
│   ├── plans/         # 已完成的实施计划
│   └── codereview/    # 已通过的代码评审
├── active/            # 进行中
├── planned/           # 未开始
├── codereview/        # 进行中的代码评审
└── templates/         # 文档模板（plan.md、codereview.md）
```

## 分类规则（何时移动文档）

| 状态 | 判定依据 | 目标位置 |
|---|---|---|
| `completed` | 头部 `**Status:** completed`，或 git 显示已合并/模块已落地 | `archive/plans/`（评审 → `archive/codereview/`） |
| `in-progress` | 头部 `**Status:** in-progress`，或有近期提交 | `active/` |
| `planned` | 头部 `**Status:** planned`，且无提交记录 | `planned/` |
| 评审进行中 | 内容含 `changes-requested` / `pending` | `codereview/` |

冲突时以 git 为准（如已合并但头部仍写 in-progress，则更新头部为 completed 并归档）。

## 命名规范

```
YYYY-MM-DD-<kebab-case-description>.md
```

## 文档头部要求

每个计划文档必须包含以下字段（用于自动分类）：

```markdown
**Status:** planned | in-progress | completed
**Created:** YYYY-MM-DD
**Completed:** YYYY-MM-DD
**PR:** #xxx or "merged"
```

## 进行中的计划

| 日期 | 文档 | 状态 |
|---|---|---|
| — | （暂无） | — |

## 未开始的计划

| 日期 | 文档 | 状态 |
|---|---|---|
| — | （暂无） | — |

## 归档索引

| 日期 | 文档 | 状态 / PR |
|---|---|---|
| — | （暂无） | — |

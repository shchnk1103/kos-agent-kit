# Plan: KOS-TASK-WORKSPACE-003 — Task Workspace 续接澄清（Task ID 恢复、检查点、跨 Agent 接力）

> 依据 `ops/planning-lifecycle.md`（F-01）标准路径，共一个阶段。基线：kos-agent-kit `main` `85f81357050d62cfa4d5d5c53ec8e3ea3bd5e3fe`。
> 本文件只定义阶段。当前阶段的状态只记在 Assignment envelope 中（F-01 第七节）。

## 阶段

| 阶段 | 目标 | 交付 | Entry | Exit | 授权 | 验证 |
|---|---|---|---|---|---|---|
| P1 | 澄清 `ops/task-workspace.md` 第三至八节：按 Task ID 恢复、检查点内容与触发、`HANDOFF` 释放与 `ACCEPT` 获得写权的时点（Q-01）、以 log 推出的 `W` 为所有权唯一来源（Q-02）、Human 确认旧执行者停止后的异常接管、`REVIEW` 的 `independence` 标注 | phase doc `docs/plans/KOS-TASK-WORKSPACE-003/phase-P1.md` 第 2 节 | Plan Decision 与 Phase Decision 为 `accepted`；`origin/main == 85f81357` | phase doc 第 5 节验收全部满足 | 一份 `phase_execution` AUTH | `bash tests/run.sh` 与 hosted CI；Human 审 diff |

## 不在本计划范围内

- 改动其他 `ops/` 合同、schema、validator、scripts、tests、templates、CI、registry。
- PR 59、KTW002 记录、Open Gate 与已有 Finding 的处置。
- Universe Keyboard 的采用与试用。
- 新数据库、锁服务、自动路由或额度监控。

merge、分支删除、`VERSION`、tag、Release 另行授权。

## Revision log

- Rev 1：初版。

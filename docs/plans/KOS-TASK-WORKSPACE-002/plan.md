# Plan: KOS-TASK-WORKSPACE-002 — Task Workspace V0 P1b（packet 发现、报告交接与跨 AI 试点）

> 依据 `ops/planning-lifecycle.md`（F-01）标准路径，共一个阶段。基线：kos-agent-kit `main` `85f81357050d62cfa4d5d5c53ec8e3ea3bd5e3fe`。
> 本文件只定义阶段。当前阶段的状态只记在 Assignment envelope 中（F-01 第七节）。

## 阶段

| 阶段 | 目标 | 交付 | Entry | Exit | 授权 | 验证 |
|---|---|---|---|---|---|---|
| P1b | 让 Reviewer 只凭 Task ID 和 lane 就能确定性地发现冻结 packet，并校验其完整性；统一报告的接收与归档；完成一次真实、隔离的跨 AI 交接试点 | phase doc `docs/plans/KOS-TASK-WORKSPACE-002/phase-P1b.md` 第 2 节 D1–D4 | Plan Decision 与 Phase Decision 均为 `accepted`；phase AUTH 为 `active`；`origin/main` 等于基线 | phase doc 第 5 节的验收全部满足；两条审阅 lane 的结论为 Pass 或 Pass with conditions；所有 finding 已按 M-03 处置 | `PD-KOS-TASK-WORKSPACE-002-PLAN`、`PD-KOS-TASK-WORKSPACE-002-PHASE-P1B`、`AUTH-KOS-TASK-WORKSPACE-002-P1B`（`phase_execution`） | phase doc 第 5 节 |

## 不在本计划范围内

- 自动发现与收件的辅助脚本。
- Preflight Consolidation（只评估并给出建议）。
- 跨主机协作。
- 采用项目（包括 Universe Keyboard）的采用工作。
- KTW001-R-02 action 词汇问题。
- R-01 / KAC001-R-01 环境兼容问题。
- 收紧 "closed + active AUTH" 的行为。

merge、分支删除、M-02 closeout 另行授权。

## Revision log

- Rev 1：初版。

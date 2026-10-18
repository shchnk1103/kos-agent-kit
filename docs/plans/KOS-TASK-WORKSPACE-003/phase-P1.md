# Phase doc：KOS-TASK-WORKSPACE-003 — P1

> 本文件依据 F-01 标准路径，由 `PD-KOS-TASK-WORKSPACE-003-PHASE-P1` 以 path + sha256 + git blob 三元组批准。批准前它只是草案。
> 本文件不包含可变状态头，也不记录自身的 sha。基线：`main` `85f81357050d62cfa4d5d5c53ec8e3ea3bd5e3fe`。

## 1. 目标与非目标

- **目标：** 把 Human 产品方向（见 `docs/product-decisions/human-seen/2026-10-18-2050-KTW003-Human-direction.md`）的四项能力落成合同文字：A Task ID 恢复、B 动态阶段计划、C 持续 Checkpoint、D 跨 Agent 接力（含 Q-01、Q-02 与异常接管）。
- **非目标：** 不改 `ops/` 其他合同、schema、validator、scripts、tests、templates、CI、registry；不碰 PR 59、KTW002 记录、KW002、PR #53、Universe Keyboard；不新增字段、状态机、数据库、锁服务或工具；不声称实现了强制排他锁。

## 2. 交付

1. `ops/task-workspace.md` 第三至八节的合同文字：请求包 Rev 1（`docs/product-decisions/human-seen/2026-10-18-2104-KTW003-request-rev1.md`）第 6 节的 unified diff，逐字应用；不碰第九、十节。
2. `CHANGELOG.md` 一条 Unreleased。
3. 本任务的治理记录与 human-seen 文件（共 11 个路径，见 AUTH `scope`）。
4. 推送分支 `kos-task-workspace-003/p1`，开一个 PR。

Environment reservation：无。Expected resources：无（不采用 L-01）。

## 3. 权限与写入

| lane | 允许的写入 | 不允许 |
|---|---|---|
| executor（Claude 独立会话） | 上述 11 个路径；在分支 `kos-task-workspace-003/p1` 上提交与推送；开一个 PR | allowlist 外的路径；merge；删分支 |
| Human | 审 diff；merge 与其他授权 | — |

没有审阅 lane。同一时刻只有一个 writer。

## 4. 审阅

不派发 AI 审阅 lane（Human 决定）。Human 审 diff 与 CI。reviewer 与 verdict 映射：不适用。之后若要审阅，另行授权派发。

## 5. 验收

1. `git diff --name-only 85f81357..HEAD` 只含 AUTH `scope` 的 11 个路径；`ops/task-workspace.md` 中第九节之后没有改动。
2. 合同文字与请求包 Rev 1 第 6 节逐字一致。
3. `bash tests/run.sh` 退出码 0，如实记录测试数与跳过数；hosted CI 通过。
4. 与 PR 59 头 `e07e17a3af8a731ca07cbb8419a77acd419e1177` 试合并无冲突。
5. 未修改 `docs/tasks/KOS-TASK-WORKSPACE-002/`、`docs/reviews/KOS-TASK-WORKSPACE-002-P1B-quality.md`。

## 6. 调用预算

| # | 调用 | lane |
|---|---|---|
| 1 | Claude，独立执行会话 | executor：落库、测试、推送、开 PR |

修复轮需要 Human 书面批准；预算耗尽记 Partial，Gate 不关闭；merge 另行授权。

## 7. 停止条件

需要 allowlist 外的路径；需要第二个阶段；基线变化；diff 与请求包第 6 节不一致；测试失败（不自行修复，报告后停止）；出现第二个 writer 或冲突。

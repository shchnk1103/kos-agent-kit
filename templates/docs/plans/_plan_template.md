# Plan: <TASK-ID — Title>

> 可选 F-01 模板（Kit `ops/planning-lifecycle.md`）。复制到 `docs/plans/<TASK-ID>/plan.md`（Profile `extensions` 可改写路径）。
> 本文件被 Plan Approval Decision 以三元组（repo 相对 path、原始字节 SHA-256、git blob）绑定，**不写可变状态头**：
> lifecycle、批准状态、当前阶段与 AUTH 只写在 Assignment（envelope `extensions["kos.planning"]`）。删除本段说明后再提交批准。

## 1. Goal、scope 与 non-scope

- Goal:
- Scope:
- Non-scope:
- 依据（Approach Decision、设计，均写完整 64 位 SHA-256）:

## 2. 阶段

每个阶段 `P0..Pn` 一张表；entry / exit 必须可测（命令、记录或可核验的观察）。

### P1 — <name>

| 项 | 内容 |
|---|---|
| Goal | |
| Deliverables | |
| Entry（可测） | |
| Exit（可测） | |
| Verification | |
| Environment reservation（L-02） | `needs`、`env_policy`；无需求时写 `none` |
| Expected resources（L-01 预登记） | 预计的 worktree / branch / derived data 等；分支命名规则 |
| Reviewer | 各 lane 与独立性要求 |
| Phase doc | 开始前写 `docs/plans/<TASK-ID>/phase-P1.md`，由单独的 `accepted` Decision 绑定 |

## 3. Review verdict 映射与条件闭环

必须声明（`ops/planning-lifecycle.md` 第 4.3 节）：

- 各 lane verdict 之间的对应关系（例如某 lane 的 “Bounded Pass with conditions” 是否等同 “Pass with conditions”）；
- verdict 如何映射为 Gate 结果（Pass / Pass with conditions 满足；Fail 不满足）；
- 记录类条件（只要求补记、更正或原字节落库，不改被绑定字节）如何闭环；对被绑定文件或实现的 substantive 修改需要新的冻结 review。

## 4. 授权边界

- Plan Approval 之前 Assignment `authorization_action` 只能是 `plan_only`，此前签发的 AUTH 均含 exclusion `source_change`；
- Plan Approval 只批准计划，不签发各阶段 AUTH，也不签发 cleanup AUTH；
- 每个阶段的 AUTH 的 `decision_source` 指向该阶段 phase doc 的批准 Decision，并以 `{"kind": "sha256"}` 绑定同一 digest；
- 各需独立授权的动作（列出，不得省略）：merge、tag、release、cleanup、远端分支删除、host / 环境动作、……

## 5. Revision 规则

- **substantive**：改变 scope、阶段 goal / deliverables / entry / exit、verification、environment、resources、reviewer 或授权边界；删除或放宽任一授权边界表述；
  无法判定时按 substantive。需要新的 `accepted` Decision。
- **editorial**：不改变上述任何项；分类由 Executor 提出，须附相对已批准 git blob 的 diff，由独立 reviewer 或 Human 确认，确认前依赖该 digest 的绑定为 `UNKNOWN`。

## Revision log

| Rev | Date | Trigger | Change | Affected phases | Approval ref | Supersedes |
|---|---|---|---|---|---|---|
| 1 | | | 初版 | | | — |

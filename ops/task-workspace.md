# 可选运行合同：Task Workspace V0（Git 同步式交接）

> **Status:** Optional ops contract；opt-in。不新增角色、Assignment lifecycle 状态、schema、Profile 字段、分支规范或锁，
> 不改变 `core/`、schema v1 或 validator 默认行为。采用由 adopter 自己的 Upgrade Review 决定
>
> **复用：** R-07 Handoff Snapshot（[`kos-2.2-operational-reliability.md`](kos-2.2-operational-reliability.md)、
> [`templates/docs/kos/HANDOFF_SNAPSHOT.md`](../templates/docs/kos/HANDOFF_SNAPSHOT.md)）、A-01 授权解析、
> [`planning-lifecycle.md`](planning-lifecycle.md) 第七节状态归属、[`agent-orchestration.md`](agent-orchestration.md) 的 writer lease

本合同规定多个 lane（可以来自不同 provider）如何通过 Git 中的一份交接索引接力同一个任务。它不授权任何动作；每个动作仍需按
A-01 解析有效的 Authorization。

## 一、定位与启用

- 默认不生效。项目在 Upgrade Review 中写明采用后，只对此后新开、并在 Assignment 中写明使用本合同的任务生效；上游 Kit 中出现
  本文件不等于任何项目已经采用。
- V0 是 **Git 同步式交接**：只有提交并推送到分支上的内容才算交接。它不是实时共享，也不是 Source of Truth。
- 冲突时以 Assignment envelope、A-01 链与 frontier 为准；BRIEF 与它们不一致时，BRIEF 失效。
- 不新增角色、生命周期、schema、Profile 字段、分支规范或锁。

## 二、文件

| 路径 | 性质 | 写法 |
|---|---|---|
| `docs/tasks/<TASK-ID>/BRIEF.md` | R-07 Handoff Snapshot 的实例 | 每次同步时整份覆盖 |
| `docs/tasks/<TASK-ID>/log.md` | 同步日志 | 只追加；每个同步点一条，另外允许 `ACCEPT` 条目 |

- `<TASK-ID>` 就是 Assignment 的 `record_id`。没有 Assignment 的任务不建目录。
- log 条目类型：`CHECKPOINT`、`HANDOFF`、`ACCEPT`、`PROGRESS`、`BLOCKER`、`REVIEW`。每条带唯一 ID、时间（含时区）与写入方 lane ID。

## 三、BRIEF 字段

- 使用 [`HANDOFF_SNAPSHOT.md`](../templates/docs/kos/HANDOFF_SNAPSHOT.md) 的字段。状态类字段写成 `观测值 @ path@commit`，其中
  commit 必须是**写入前已经存在**的提交。
- 附加字段：
  - `based_on`：写入时所在分支的 HEAD，也就是快照提交的父提交；
  - `snapshot_rev`：BRIEF 的修订序号，每次覆盖加 1；
  - `log_cursor`：写入时 `log.md` 最后一条条目的 ID；
  - `read_on_demand`：接收方按需读取的文件，不超过 5 个 `path@commit`。
- **BRIEF 不记录包含它自身的那个提交的 SHA。** 该 SHA 由读取方推出（第四节）。
- BRIEF 只记录决定的指针，不复制 Decision、AUTH 或 Review 的内容，也不产生授权（R-07）。
- **检查点内容。** 每次 BRIEF 加 `CHECKPOINT` 要让接收方回答六件事，只用上面已有的字段：当前阶段与进度（`Canonical lifecycle/status`、
  `Completed outputs`）；已完成事项及可复核证据（`Completed outputs`、`Evidence and freshness`，写 `path@commit`）；未完成事项与下一步
  （`Open Gates and owners`、`Next safest action`）；当前 HEAD（`based_on`）；已知风险与阻塞（`Residual findings / debt`，阻塞另写
  `BLOCKER`）；需要 Human 决定的事项（`Human Dependencies`）。不新增字段，不保存聊天历史。

## 四、快照提交与交接条目

- 快照提交 `S` 由读取方推出：

  ```bash
  git log -1 --format=%H <branch> -- docs/tasks/<TASK-ID>/BRIEF.md
  ```

- 一次同步只产生**一个提交**，其中包括新的 BRIEF 和一条 log 条目（`CHECKPOINT` 或 `HANDOFF`）。`HANDOFF` 写明接收方的 lane ID。
- 接收方按第八节核对通过后，提交一条 `ACCEPT` 条目，写明它接受的 `HANDOFF` 条目 ID 与观测到的 `S`。此时 `S` 已经存在，不构成
  自引用。这个提交只追加 `log.md`。
- `ACCEPT` 之后，接收方成为 writer。
- 以下两项都由读取方从 `H` 上的 `log.md` 推出：
  - **当前 writer `W`**：最后一条已被 `ACCEPT` 的 `HANDOFF` 的接收方；从未有 `HANDOFF` 被 `ACCEPT` 时，是第一条 `CHECKPOINT` 的写入方；
  - **待接收交接 `P`**：最后一条还没有被 `ACCEPT` 的 `HANDOFF`；没有时记为无 `P`。
- `P` 存在期间 `W` 不变；只有合法的 `ACCEPT` 落库后，writer 才转移。
- 同一时刻至多一条待接收的 `HANDOFF`：`P` 存在期间，`W` 不再写 `CHECKPOINT` 或 `HANDOFF`；违反时按第八节第 2 行处理。
- log 的第一条必须是 `CHECKPOINT`，并声明 writer lane。
- 只有 `W` 可以写 `CHECKPOINT` 与 `HANDOFF`。
- **`W` 与写权。** `W` 是读取方从 log 推出的身份，用于恢复。写权是 writer lease 的实际写入权限，覆盖该任务 AUTH allowlist 内的全部路径
  （代码、测试、文档与 `docs/tasks/`），不只是 `docs/tasks/`：
  - 原 `W` 的写权在其 `HANDOFF` 提交**推送成功**时释放；此后原 `W` 不再写任何受 lease 覆盖的路径；
  - 接收方的写权在其 `ACCEPT` 提交**推送成功**时获得；此前接收方只读，不改任务代码；
  - 两个时点之间无人持有写权，所以任何时刻最多只有一个有效写权。这是协议约束，不是操作系统或 Git 服务端的排他锁。
- **所有权的唯一来源。** 读取方 fetch 后，由 carrier 分支 head 上的 `log.md` 按本节推出 `W` 与 `P`。Assignment 的 Current Status、
  Next handoff、调用表和 BRIEF 中的同类字段只是镜像，不授予也不转移写权。动手写之前，镜像在 writer 或 handoff 上滞后或与推出值冲突，
  或者无法确认唯一的 `W`：停止写入并报告，由当前 `W` 或 Human 对账，不得推测所有权。
- **异常接管。** 额度耗尽、会话丢失等无法正常 `HANDOFF` 时，只有 Human 确认旧执行者已经停止，才能授权新执行者接管；无法确认，就停止写入，
  不接管。确认后由 Human 署名一条 `HANDOFF`，写明原因和「已确认旧执行者停止」；新执行者先 fetch 并核对最新远端 head 与 `W` / `P`，再照常
  提交 `ACCEPT`。Human 的 `HANDOFF` 推送成功后旧执行者不得继续写入；新执行者在 `ACCEPT` 推送成功前不得改任务代码。旧执行者未推送的工作
  视为不存在（第九节）。Git 的非快进拒绝和第八节核对只能发现部分冲突，不是强制排他锁：旧执行者若 fetch 后再推送，Git 不会拒绝。所以这条
  靠 Human 确认旧执行者已停止，而不是靠 Git 阻止；本合同不为此新增锁服务或其他基础设施。
- 不是 `W` 的 Reviewer 与 Executor 从不向 `docs/tasks/` 提交（`P` 的接收方提交 `ACCEPT` 除外）。他们的 `REVIEW` / `PROGRESS` /
  `BLOCKER` 由 `W` 代为追加，条目写明 `by: <lane>` 并指向对应记录。允许写明 Human 署名的条目。

## 五、同步点

- 只在三种情况下提交同步：阶段切换；正式交接；必要的检查点（会话结束、预算将尽、Human Gate 之前）。
- 同步跟随当前 carrier 工作分支提交，不开同步专用 PR。
- 没有可用分支时由 Human 决定，不推断授权。
- 重要进度变化（完成一个可复核的成果、出现阻塞、风险变化）也可以作检查点；不必每条命令都记，也不保存完整聊天历史。`W` 可以只向
  `log.md` 追加 `PROGRESS` / `BLOCKER`、不改 BRIEF（第八节第 6 行允许）。
- 阶段实施细节（不触及 [`planning-lifecycle.md`](planning-lifecycle.md) 4.1 所列项）的调整，由当前 `W` 在授权范围内决定，并写入下一次
  `CHECKPOINT`；触及 4.1 所列项或无法判定，一律停止，交 Human 批准（substantive revision）。

## 六、角色与写入

| 角色 | 可写内容 |
|---|---|
| Program Coordinator | 维护 BRIEF；只记录决定的指针，不获得决定权；不是 `W` 时，由 `W` 按原字节提交其 BRIEF |
| Executor | 是 `W` 时：提交 BRIEF、`CHECKPOINT`、`HANDOFF` 与 `PROGRESS` / `BLOCKER`；不是 `W` 时：不提交，由 `W` 代为追加（`by: <lane>`） |
| Reviewer | 不提交，不改 BRIEF；`REVIEW` 指针（指向审阅记录）由 `W` 代为追加（`by: <lane>`） |
| Human | 任何条目（Human 署名） |

- 同一时刻只有一个 writer，沿用 [`agent-orchestration.md`](agent-orchestration.md) 的 writer lease；`docs/tasks/<TASK-ID>/` 是该
  lease 的一个可变责任区。writer 只通过 `HANDOFF` → `ACCEPT` 转移。
- 出现冲突、推送被拒或第二个 writer 时，一律停止并报告；禁止自动或静默合并。
- lane 身份由写入方自报，是协作约定，不是认证（与 L-02 的威胁模型相同，见
  [`workspace-resources.md`](workspace-resources.md) 6.5）。
- `REVIEW` 条目正文写明 `independence: independent | collaborative`。independent：审阅者只读，且没有参与该实现（沿用
  [`agent-orchestration.md`](agent-orchestration.md) 的 reviewer 独立性）。collaborative：接续者审阅自己或前任 `W` 的工作，或继承其他
  Agent 已形成的审阅结论或 Findings。跨 provider 本身不等于 independent。collaborative 结论不能充当独立的 Quality / Architecture
  Gate，也不得与 independent 结论混写。这是 log 条目里的文字约定，不是 schema 字段。

## 七、按 Task ID 定位与恢复

默认上下文是当前仓库。Agent 只拿到 Task ID（`<TASK-ID>` 即 Assignment 的 `record_id`）时，依次：

1. 找 Assignment：在默认分支的 `docs/assignments/` 按 `record_id` 查找；找不到，按 Task ID 搜索 PR（标题、正文、head 分支名）和远端分支。
2. 找 carrier 分支，依次查找，取第一个命中的：Assignment 台账的 `carrier_prefix`（启用 L-01 时）；BRIEF 的 `Frozen branch`；
   Assignment 的 Handoff 或 PR 引用。
3. fetch 后在该分支 head 读取 `docs/tasks/<TASK-ID>/BRIEF.md` 与 `log.md`，按第八节核对；然后按 AUTH、Plan / phase doc 的引用和
   `read_on_demand` 读取必要证据，不读无关文件。

读取方式不限于本地 clone：本地仓库、GitHub 等已授权的只读来源，或 Human 粘贴都可以。无法访问仓库的 Agent 只能读；写入由 Human
中转，条目写明 Human 署名。任务记录以 Git 为准，不建立全局任务数据库。

找不到唯一的 Assignment 或 carrier 分支，就记为 `UNKNOWN` 并停止。

## 八、恢复核对

记 `H` 为分支 head，`S` 为第四节推出的快照提交。

**共同前置条件（任何一项不满足即停止）：**

1. 分支是按第七节发现的，并且已经 fetch。
2. `git rev-parse S^` 等于 BRIEF 的 `based_on`，并且 `S` 中的 BRIEF blob 与读到的字节相同
   （`git rev-parse S:docs/tasks/<TASK-ID>/BRIEF.md` 等于读到字节的 `git hash-object`）。
3. `S` 是 `H` 的祖先（`git merge-base --is-ancestor S H`），并且 `S..H` 之间没有 merge 提交
   （`git rev-list --merges S..H` 为空）。
4. 如果 `main` 上也有一份 BRIEF，它所在的提交与 `S` 必须一方是另一方的祖先。
5. 当前 Assignment envelope 的 `lifecycle` 和 `current_phase` 与 BRIEF 中的观测值相同。
6. 被引用的 AUTH 仍然是 `active`、未消费、未过期，并且 scope 覆盖下一步动作。
7. log 可以解析，`HANDOFF` 和 `ACCEPT` 的指向唯一。

**按顺序判定（自上而下，取第一个命中的行）：**

`W`、`P` 按第四节从 `H` 上的 `log.md` 推出。

| # | 条件 | 情形 | 结果 |
|---|---|---|---|
| 1 | 共同前置条件 3 或 4 不成立 | ⑤ 分叉或历史不线性 | 停止 |
| 2 | 共同前置条件 5–7 不成立，`W` / `P` 无法唯一推出，或 log 违反第四节的写入规则（例如首条不是 `CHECKPOINT`，或 `CHECKPOINT` / `HANDOFF` 不是当时的 `W` 写的） | ⑥ 状态失效或未知 | 停止，以 Assignment 和 frontier 为准 |
| 3 | 有 `P`，`P` 指向本 lane，`H == S` | ① 新交接 | 继续：提交 `ACCEPT` 后开始工作 |
| 4 | 有 `P`，`P` 指向本 lane，`H != S` | ③ 未同步的变化 | 停止，询问发出 `P` 的一方 |
| 5 | 有 `P`，`P` 指向其他 lane | ④ 非接收方 | 只能读，不能动手 |
| 6 | 无 `P`，`W` 是本 lane；`S..H` 中 `docs/tasks/` 下的每一处变化都是 `W` 对 `log.md` 的追加（含 `W` 代为追加、署名其他 lane 的条目）或 Human 署名的条目 | ② writer 本人恢复 | 继续，不需要再次 `ACCEPT`（`ACCEPT` 之后与 `CHECKPOINT` 之后都适用） |
| 7 | 无 `P`，`W` 是本 lane，但 `S..H` 中 `docs/tasks/` 下有其他变化 | ③ 第二个 writer | 停止并报告 |
| 8 | 无 `P`，`W` 不是本 lane | ④ 非接收方 | 只能读，不能动手；需要成为 writer 时，要求 `W` 新做一次 `HANDOFF` |

共同前置条件 1、2 不成立时同样停止。任何状态恰好命中表中一行：第 1、2 行先排除分叉、AUTH 失效与未知状态，它们总是先停止；
其余状态按「有无 `P`、`P` 是否指向本 lane」或「`W` 是否本 lane」互斥地落入第 3–8 行。BRIEF 的任何修改都会产生新的 `S`，所以
`S..H` 不会修改 BRIEF。镜像字段（Assignment 的 Next handoff、调用表等）与推出的 `W` / `P` 冲突时按第 2 行处理，不改变推出的 `W`
（第四节「所有权的唯一来源」）。Human 署名的条目（含异常接管的 `HANDOFF`）不算第 2 行所说的「不是当时的 `W` 写的」。

全部通过之后，只读 `read_on_demand` 列出的文件。动手前的授权，以核对过的 frontier 为准，不以 BRIEF 为准。

## 九、Non-claims 与已知限制

- 不提供实时同步，不支持并发写。
- 未同步（未提交并推送）的工作对接收方来说不存在。
- 纯聊天 AI 无法读写仓库，需要 Human 中转。
- 不替代 Assignment History、Review 或 Evidence；BRIEF 与 log 都不是这些记录的 owner。
- lane 身份可以自报冒用，这不是安全边界。
- V0 不规定如何撤回待接收的 `HANDOFF`；需要撤回时由 Human 决定。
- 与 [`ai-budget-governance.md`](ai-budget-governance.md) 互不修改对方的规则。

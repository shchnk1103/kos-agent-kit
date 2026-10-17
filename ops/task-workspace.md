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
- 不是 `W` 的 Reviewer 与 Executor 从不向 `docs/tasks/` 提交（`P` 的接收方提交 `ACCEPT` 除外）。他们的 `REVIEW` / `PROGRESS` /
  `BLOCKER` 由 `W` 代为追加，条目写明 `by: <lane>` 并指向对应记录。允许写明 Human 署名的条目。

## 五、同步点

- 只在三种情况下提交同步：阶段切换；正式交接；必要的检查点（会话结束、预算将尽、Human Gate 之前）。
- 同步跟随当前 carrier 工作分支提交，不开同步专用 PR。
- 没有可用分支时由 Human 决定，不推断授权。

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

## 七、分支发现

依次查找，取第一个命中的：

1. Assignment 台账的 `carrier_prefix`（启用 L-01 时）；
2. BRIEF 的 `Frozen branch`；
3. Assignment 的 Handoff 或 PR 引用。

三处都没有，就记为 `UNKNOWN` 并停止。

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
`S..H` 不会修改 BRIEF。

全部通过之后，只读 `read_on_demand` 列出的文件。动手前的授权，以核对过的 frontier 为准，不以 BRIEF 为准。

## 九、Non-claims 与已知限制

- 不提供实时同步，不支持并发写。
- 未同步（未提交并推送）的工作对接收方来说不存在。
- 纯聊天 AI 无法读写仓库，需要 Human 中转。
- 不替代 Assignment History、Review 或 Evidence；BRIEF 与 log 都不是这些记录的 owner。
- lane 身份可以自报冒用，这不是安全边界。
- V0 不规定如何撤回待接收的 `HANDOFF`；需要撤回时由 Human 决定。
- 与 [`ai-budget-governance.md`](ai-budget-governance.md) 互不修改对方的规则。
- 第十节的发现与交接规则是合同里的确定性步骤，不是自动化工具；跨主机不在范围内。

## 十、Review packet 的发现与报告交接（host-local）

本节只规定 Reviewer 如何凭 Task ID 与 lane 找到冻结的 packet，以及报告如何从出口交接进 Git。它不新增角色或授权；每一步仍需按
A-01 解析有效的 Authorization。映射：`ACCEPT` 的时间即 writer lease 的获取时间，`HANDOFF` 的时间即释放点。

**发现（D1）。** 索引是 `~/.kos-work/<repo>/<TASK-ID>/review-packets/index.json`，host-local，唯一写者是 Coordinator。

- 格式：`<repo>` 匹配 `^[a-z0-9][a-z0-9._-]*$` 且不是 `.` 或 `..`；`<TASK-ID>` 匹配 `^[A-Z][A-Z0-9_.-]+$` 且不含 `..`；`round`
  为正整数；`lane_slug` 匹配 `^[a-z0-9][a-z0-9-]{0,31}$`，与完整 lane ID 一一对应、互不重复。文件名只用 `lane_slug`。
- `path` 只能是不含 `/` 的文件名；读写前取 realpath，必须仍在对应目录内，且路径中任何一段都不能是 symlink。不满足即停止。
- `packets[]` 字段：`lane`、`lane_slug`、`round`、`path`、`sha256`、`frozen_head`、`pr`、`auth_ref`、`status`（`active` /
  `superseded` / `consumed`）、`frozen_at`，可选 `superseded_by`。
- Reviewer 依次核对，任何一步不符即停止并报告「未启动」：(1) 本 lane 有且仅有一条 `active`；(2) packet 的 sha256 等于条目值；
  (3) `gh pr view <pr> --json headRefOid` 等于 `frozen_head`；(4) 从 `frozen_head` 用 `git show` 读取 `auth_ref` 及其链，按 A-01
  逐项核对（`active`、`unconsumed`、在有效期内、未被替代或撤销、`target`、`action`、`issuer_role`、`decision_source` 解析到
  `accepted` Decision、`scope` 覆盖下一步动作），任一项不满足按 `UNKNOWN`；(5) packet 正文中的 lane、`lane_slug`、round、head
  与条目一致。

**交接（D2）：接收与归档分离。**

- 出口（只由 Reviewer 写）：`/tmp/kos-reviews/<repo>/<TASK-ID>/<lane_slug>-r<round>.md` 与同名 `.sha256`（`<64 位 hex>  <文件名>`）。
  Reviewer 不写 Git，不写任务根目录；写不了 `/tmp` 时报告实际路径与 sha256。
- 接收（只由 Coordinator 写）：校验 sha256；按原字节复制到 `~/.kos-work/<repo>/<TASK-ID>/reviews/` 并再校验；在 `reports[]` 追加
  `lane`、`round`、`packet_sha256`、`outbox_path`、`sha256`、`bytes`、`received_at`、`task_root_path`、`state: received`。此时不改 packet 的 `status`。
- 归档（只由 Executor 写，且在 AUTH 范围内）：按原字节写入 `docs/reviews/`，提交并推送，校验提交里该文件的 sha256 等于
  `reports[].sha256`。通过后 Coordinator 把 report 改为 `state: archived`（补 `archive_path`、`archive_commit`），同时把 packet 改为
  `consumed`。`consumed` 只在归档并验证之后才写。
- 恢复：`received` 但未 `archived` 时只重做归档，不重新派发审阅；任务根目录副本缺失或 sha 不符时从出口重新接收；出口也丢失则停止并
  报告，不伪造；同一 `packet_sha256` 已有 `received` 或 `archived` 的报告时，禁止再派发同一轮。
- Coordinator 的 host-local 写入只限 `review-packets/`、`reviews/`、`human-seen/`，不含 Git 写入、审阅结论、finding 处置或 merge。

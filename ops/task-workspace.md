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

## 五、同步点

- 只在三种情况下提交同步：阶段切换；正式交接；必要的检查点（会话结束、预算将尽、Human Gate 之前）。
- 同步跟随当前 carrier 工作分支提交，不开同步专用 PR。
- 没有可用分支时由 Human 决定，不推断授权。

## 六、角色与写入

| 角色 | 可写内容 |
|---|---|
| Program Coordinator | 维护 BRIEF；只记录决定的指针，不获得决定权 |
| Executor | 追加 `PROGRESS` / `BLOCKER`；可以按原字节提交 Coordinator 给出的 BRIEF |
| Reviewer | 只追加 `REVIEW` 指针（指向审阅记录），不改 BRIEF |
| Human | 任何条目 |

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

**按 `S..H` 区间的情况判定：**

| 情形 | 条件 | 结果 |
|---|---|---|
| ① 新交接 | `H == S`；`S` 中最后一条 `HANDOFF` 指向本 lane，并且还没有被 `ACCEPT` | 继续：提交 `ACCEPT` 后开始工作 |
| ② 已接受，writer 本人恢复 | `S..H` 中第一个触及 `docs/tasks/<TASK-ID>/` 的提交，是本 lane 对 `S` 中最后一条 `HANDOFF` 的 `ACCEPT`；`S..H` 不修改 BRIEF；`docs/tasks/` 下只有本 lane 对 `log.md` 的追加；其余提交是本 lane 授权范围内的工作 | 继续，不需要再次 `ACCEPT` |
| ③ 未同步的变化 | `H != S`，并且不满足 ② | 停止，询问当前 writer |
| ④ 非接收方 | `HANDOFF` 不指向本 lane，或者已经被其他 lane `ACCEPT` | 只能读，不能动手；需要成为 writer 时，要求当前 writer 新做一次 `HANDOFF` |
| ⑤ 分叉或历史不线性 | 共同前置条件 3 或 4 不成立 | 停止 |
| ⑥ 状态失效或未知 | Assignment 与 BRIEF 不一致、AUTH 失效、log 无法解析或指向不唯一（共同前置条件 5–7 不成立） | 停止，以 Assignment 和 frontier 为准 |

全部通过之后，只读 `read_on_demand` 列出的文件。动手前的授权，以核对过的 frontier 为准，不以 BRIEF 为准。

## 九、Non-claims 与已知限制

- 不提供实时同步，不支持并发写。
- 未同步（未提交并推送）的工作对接收方来说不存在。
- 纯聊天 AI 无法读写仓库，需要 Human 中转。
- 不替代 Assignment History、Review 或 Evidence；BRIEF 与 log 都不是这些记录的 owner。
- lane 身份可以自报冒用，这不是安全边界。
- 与 [`ai-budget-governance.md`](ai-budget-governance.md) 互不修改对方的规则。

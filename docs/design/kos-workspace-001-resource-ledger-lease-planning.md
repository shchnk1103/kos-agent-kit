# KOS Workspace 001：资源台账、环境租约与规划生命周期

> 本文件是被 Decision 以 path + SHA-256 + git blob 绑定的设计正文，**不含可变状态**。批准状态、
> 阶段状态与当前进度只由 Assignment envelope 与引用本文件的 Decision 记录拥有（见 F-01“状态归属”）。
>
> **Assignment:** [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
> **Plan:** [`kos-workspace-001-plan.md`](kos-workspace-001-plan.md)
> **Revision:** Rev 3（R1 修订，substantive；见文末 Revision log）
> **Baseline:** 设计起点 Kit `v0.9.0`, `main` `37e8f11f6870b4592cd68426e5ef391c094502c6`；R1 修订起点 `main` `27ab55225c1026f79602a1e059219702871e79ee`
> **Version intent:** compatible `minor`；`v0.10.0` 仅为候选名称，版本选择、`VERSION`、merge、tag 与 Release 均需独立 Product 授权
> **Review inputs:** [Architecture R1](../reviews/KOS-WORKSPACE-001-R1-architecture-review.md)、[Quality R1](../reviews/KOS-WORKSPACE-001-R1-quality-review.md)、[处置记录](../reviews/KOS-WORKSPACE-001-R1-disposition.md)。正文中的 `（ARCH-nn）` / `（Q-nn）` 标注指向对应 finding。

## Boundary and ownership

本提案只设计三份新的**可选** ops 合同。它不改变 KOS 2.0 `core/` 的 authority、lifecycle 或
Assignment 必填项；不修改 `schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`
或 `required`；不自动迁移 adopter 或 Active Assignment；不创建任何人类批准。

采用后，机器字段只进入既有 envelope 的 `extensions` 对象。schema v1 的 `extensions` 是任意
object，因此 v1 record 在不升级 schema 的前提下结构有效；但**现行 validator 并非完全不看
extensions**，见下文“现行 validator 行为”（ARCH-07 更正 Rev 2 的“validator 当前不解释其内容”）。

| Contract | Future Kit contract owner | Adopter fact owner |
|---|---|---|
| L-01 resource ledger / closeout gate / task-resource cleanup | future `ops/workspace-resources.md`；字段骨架进入 `templates/docs/assignments/_template.md` 与一份 cleanup Authorization 示例 | adopter 的 Assignment 拥有该任务的台账行；host-local 实际状态由 Environment Executor 观察，台账是登记而非真相替代 |
| L-02 environment lease | future `ops/workspace-resources.md`（同一文件的 lease 章节） | adopter 的 Assignment 拥有 Environment reservation；host-local lease 文件拥有租约运行态；Apple/`simctl` 等 adapter 由 adopter 自己的 Playbook 拥有 |
| F-01 planning lifecycle | future `ops/planning-lifecycle.md`；plan / phase 模板进入 `templates/docs/` | adopter 的 plan、phase doc 与 Plan Approval Decision 拥有计划事实；Active Work 只链接 |

未来 `ops/workspace-resources.md` 与 `ops/planning-lifecycle.md` 只承载通用合同，不携带任何
adopter（含 Universe Keyboard）的主机数据或试点事实（ARCH-20）。

### `extensions` 命名空间与 fail-closed 规则（HD-2；ARCH-06）

1. `kos.` 前缀保留给 Kit 的可选合同（先例：`kos.release-evidence`）；项目自有命名空间不得使用
   `kos.` 前缀。`docs/project-adaptation.md` 的 extensions 规则据此澄清（HD-2）。
2. extensions **只能收窄**授权，不能放宽，也不能单独产生授权。任何收窄约束必须同时以人类可读
   文本写入 Authorization 的 `scope` 与/或 `exclusions`，使不认识该 extension 的读者也不会得到
   更宽的授权。
3. 消费者无法解释 Authorization 上的某个 `kos.*` extension（未知命名空间、未知 `version`、
   字段不合其 schema）时，该 Authorization 的解析结果为 `UNKNOWN`（fail-closed），不得忽略
   extension 继续执行。
4. `version` 规则：合同采用前的自用记录写 `"<major>.<minor>-proposed"`（本 Assignment 为
   `"1.0-proposed"`）；Kit 发布后的合同版本写 `"<major>.<minor>"`（首版 `"1.0"`）。消费者只接受
   其声明支持的版本，其余按第 3 条为 `UNKNOWN`。
5. 需要表达“未解析”的 extension 字段使用 `null` 加显式状态字段（如 `"resolution_state":
   "unresolved"`），不写字面 `UNKNOWN`，以免触发 KOS2219（见下表）；采用 L-01/L-02 的 Assignment
   在未解析时仍不得进入 `ready`。

命名空间登记（ARCH-15 的映射部分；全 Kit 的 ID/命名空间登记表属于 R2 交付）：

| Namespace | Record type | Contract |
|---|---|---|
| `kos.resource-ledger` | assignment（台账行）；authorization（cleanup 快照与有界类别） | L-01 |
| `kos.environment-reservation` | assignment | L-02 |
| `kos.environment-lease` | authorization（租约绑定） | L-02 |
| `kos.planning` | assignment | F-01 |

每个命名空间在 R2 发布 JSON Schema 与参考 evaluator；R5 若把某字段正式化为 schema minor，
必须写明双读期与弃用路径（R2/R5 carried-forward，见处置记录）。

### 现行 validator 行为（ARCH-07；R2 phase doc 必须复述并补充）

| Code | 触发 | 对本提案的影响 | 对策 |
|---|---|---|---|
| KOS2219 | envelope 任意位置（含 `extensions`）出现字符串 `UNKNOWN` / `TODO` | 字面 `UNKNOWN` 的台账/预约字段会报 warning | 按上文第 5 条使用 `null` + 状态字段 |
| KOS2402 | `authorization_refs` 中的 ID 不存在 | 悬空的 phase / plan AUTH 引用 | Assignment 只引用已签发的 AUTH；本 Assignment 已签发真实 `plan_only` AUTH（HD-8） |
| KOS2437 | Assignment 引用的 AUTH 不满足 `status == active`、`action == authorization_action`、`target == record_id`、`issuer_role == responsibilities.product_approver` | 单一 `authorization_action` 使 phase AUTH 与 cleanup AUTH 无法同时进入 `authorization_refs` | 见 F-01“多份 AUTH 并存约定”；`issuer_role` 必须逐字等于 `product_approver` |
| KOS2113 | envelope 超过 Profile `max_envelope_bytes`（模板 65536） | 大型台账会让整条记录不被解析 | R2 规定台账大小策略（如已释放行归档到 History 摘要）；carried-forward |

以上来自源码阅读与 scratch-root 实测（`Executor-recorded`）。若确需改 validator，按 R5 单独决策，
并在兼容性表中写明 `required` 模式下的已知不兼容。

### ID selection

Kit 已使用的合同 ID：M-01–M-05、E-01、A-01、B-01、G-01–G-05、H-01、H-02、P-01、D-01、
R-01–R-08、S-02/S-03，以及仅处于 Proposed 的 W-01（Proposed Work Package header，见
[`KOS-EVOLUTION-001` proposal](kos-evolution-portable-ops-proposal.md)）。此外，编排合同使用
能力标签 `C0`–`C2`、`E0`–`E3`、`H`；设计 validation matrix 使用 `V-` 行前缀；review finding
使用 `ARCH-` / `AR-` / `Q-` 前缀。

| ID | 选择理由 |
|---|---|
| **L-01** Resource Ledger | `L` 未被使用。W（workspace）已被 W-01 占用，不得复用或改义。 |
| **L-02** Environment Lease | 与 L-01 同族：lease 本身登记为台账行（`kind: lease`），二者共享 task root、release trigger 与 closeout gate。不用 `E`（E-01 与 E0–E3 已存在）或 `V`（validation 行前缀）。 |
| **F-01** Planning Flow | `P` 已被 P-01 占用；`C` 易与能力等级 `C0`–`C2` 混淆；`F` 未被使用。 |

标签消歧（HD-9；ARCH-15）：

- F-01 默认的计划阶段标签 `P0..Pn` 是 plan 内部局部标签，无连字符，不属于合同 ID 空间；
- 本 Assignment 的 plan 使用 Human 指定的阶段标签 `R1..R5`（保留不改名）。它们**不是** KOS 2.2
  合同 ID `R-01`–`R-08`，也**不是** review round。文中阶段一律写作“阶段 R<n>”/“phase R<n>”，
  review 轮次一律写作“round <n>”（既有 review 文件名中的 `-r<n>` 后缀表示轮次，如
  `KOS-EXECUTION-001-architecture-r2.md`）；
- L-01 的失败行状态命名为 `release-failed`（Rev 2 为 `cleanup-failed`），与 H-01 运行状态
  `cleanup-failed` 无关，避免同名异义。

## Trigger evidence（non-authoritative adopter input）

2026-09-29 在 Universe Keyboard 所在 Mac 上执行的一次 Human 授权清理提供了本提案的动机数据。
这些数值是 host-local snapshot（`Executor-recorded`，采集者为当次 host 会话），不是 Kit 事实，
也不构成任何 adopter 的 Gate 证据；它们只留在本设计文档中，不进入未来 ops 合同（ARCH-20）：

| # | 观察 | 对合同的含义 |
|---|---|---|
| 1 | 可用空间从约 14 GB 恢复到约 50 GB | 无台账时，资源回收只能靠一次性人工排查 |
| 2 | 主要占用：`/tmp` 约 43 GB、iOS `DeviceSupport` 约 38 GB、`DerivedData` 约 12 GB；worktree 合计仅约 2.3 GB | 必须登记 derived data、result bundle、capture、环境 clone 等非 Git 资源，而非只管 worktree |
| 3 | 约 150 个 `/tmp` 目录已被系统自动清空 | `/tmp` / `/private/tmp` 不能承载 worktree 或证据；证据在清理前就可能丢失 |
| 4 | `CoreDevice` / `DeviceFS` 显示约 219 GB，但它是虚拟挂载 | 清理工具只能操作台账内、realpath 可确认的真实路径；不得按 `du` 大小挑选目标 |
| 5 | `lsof` 守卫命中了执行清理的 agent 自己的 cwd | no-open-files 守卫必须把调用者自身进程计入，并要求从目标外运行 |
| 6 | 一次多余的 shell 重定向在“只读盘点”中创建了文件 | “只读”脚本必须经 review；盘点不得有写副作用，发现写入即作废该次盘点 |
| 7 | 一个 `/private/tmp` 证据目录在经验证的 tar+zstd 归档后删除，并需要在 docs 中追加归档指针 | 需要统一的归档—校验—删除—指针更新规则，且不得改写历史记录 |

## L-01 — Resource Ledger、closeout hard gate 与预授权任务资源清理（proposed）

### 适用范围

采用 L-01 的新 Assignment 必须为其创建或占用的每个 host-local 或远端临时资源登记一行，
包括 worktree、分支、DerivedData、环境 clone、capture、export、clone、result bundle、cache
与 L-02 lease。不登记的资源不能被清理工具删除（只进入 orphan 报告）。

对台账内资源的删除只能二选一（Q-01）：（a）走 L-01 流程（`kos-cleanup` 或下文 reconcile 中
记录在案的释放）；（b）台账外删除（如 `gh pr merge --delete-branch`、托管平台自动删除）后
**24 小时内**由台账 writer 通过 reconcile 回写。

### 台账位置与唯一 writer

- 机器字段：Assignment envelope 的 `extensions["kos.resource-ledger"]`：
  `{"version": "1.0", "rows": [ ... ], "authorization_refs": [ ... ]}`，是台账的 canonical 形式；
- Markdown：Assignment 正文的 `## Resource Ledger` 表格是 envelope 的**派生视图**（ARCH-13）。
  它逐字重复 envelope 的值（commit 写全长 SHA，Q-16），唯一允许的显示差异是 Markdown 代码格式；
  envelope 中任一行非空的字段都必须有对应列，或在表前声明省略的列。冲突时以 envelope 为准；
  R2 提供一致性 evaluator（carried-forward）；
- 唯一 writer（ARCH-11）：台账与所在 Assignment 记录只由该记录 writer lease 的持有者写入。
  Environment Executor 或其他 host 上的观察者通过 handoff packet 提交观察（`res_id`、观察值、
  `observed_at`、方法、证据指针），由 writer 应用；
- Handoff Snapshot 的 `Environment state:` 只写台账指针和按 `state` 的计数，不复制行。

### 字段（Q-06）

| Field | Type | Required | Values / rule |
|---|---|---|---|
| `res_id` | string | 是 | 任务内唯一，建议 `RES-<n>`；不复用，被替代时新增行 |
| `kind` | string | 是 | `worktree` \| `branch` \| `derived_data` \| `env_clone` \| `capture` \| `export` \| `clone` \| `result_bundle` \| `cache` \| `lease`；adopter 可在 Profile `extensions` 中登记 `<project-namespace>.<kind>`（ARCH-10）。未登记的 kind 阻止 cleanup |
| `host` | string | 是 | 可核验的主机标识：`hostname` 的实际输出，或托管服务域名（如 `github.com`）（Q-16） |
| `locator` | string | 是 | 绝对 realpath、稳定资源 ID，或分支 `remote:branch`；登记时解析 realpath，symlink 目标变化使行失效 |
| `owner_lane` | string | 是 | 创建该资源的逻辑 lane（如 `<TASK>/executor`），不是 runtime 名 |
| `owner` | string | 是 | 对该行负责的角色；跨生命周期保留的行在关闭前必须改为常设 owner（见“关闭后的 owner 与移交”）（ARCH-05） |
| `created_at` | string (ISO-8601, 含时区) | 是 | |
| `baseline` | string | 是 | commit、base 环境、源路径或 `not-applicable`；worktree/branch 必填全长 commit |
| `retention` | object | 是 | 见下文结构（Q-05） |
| `release_trigger` | string 或 object | 是 | `assignment_close` \| `handoff` \| `phase_exit` \| `pr_merge` \| `{"date": "<ISO-8601>"}` |
| `state` | string | 是 | `live` \| `observed_absent` \| `released` \| `retained` \| `transferred` \| `release-failed`；见状态转移表 |
| `release_evidence` | object | `released` / `observed_absent` 必填 | `{"released_by": <actor 或 "unknown-external">, "observed_at": <ISO-8601>, "method": <text>, "evidence_ref": <pointer>}`；禁止无证据从 `live` 直接变 `released`（Q-01） |
| `evidence_refs` | array of string | `evidence-hold` 必填 | 引用该资源的 docs 指针 |
| `archive_ref` | string | 归档后必填 | 归档台账行或归档 manifest 指针 |
| `receiver` | object | `transferred` 必填 | `{"owner": <常设角色>, "record_ref": <接收记录 ID 或路径>, "accepted_at": <ISO-8601>}`（ARCH-05、ARCH-13） |
| `failure_reason` | string | `release-failed` 必填 | 守卫 token 或删除错误 |

`release_trigger` 语义：`assignment_close` 在 **closeout 开始**时触发（`reviewed` 之后、`closed`
之前，见 closeout 次序）；`pr_merge` 在引用该分支的 PR 合并时触发（分支类资源的推荐值）；
`handoff` / `phase_exit` 在对应事件时触发。

`retention` 结构（Q-05）：

```json
{"class": "ephemeral"}
{"class": "evidence-hold", "owner": "Quality lane", "until": "2026-12-31T00:00:00+08:00"}
{"class": "evidence-hold", "owner": "Quality lane", "until": {"event": "gate_closed", "ref": "GATE-EXAMPLE"}}
{"class": "keep", "owner": "Architecture & Knowledge Steward", "reason": "project archive", "review_by": "2027-03-31T00:00:00+08:00"}
```

`until.event` 枚举：`gate_closed`（`ref` = Gate ID）、`review_closed`（`ref` = Review ID）、
`assignment_closed`（`ref` = Assignment ID）。未列出的 event 为未解析，阻止删除与 closeout。

合法台账行示例（与本 Assignment 自用格式一致）：

```json
{
  "res_id": "RES-2",
  "kind": "branch",
  "host": "github.com",
  "locator": "origin:docs/example-branch",
  "owner_lane": "EXAMPLE-TASK/executor",
  "owner": "EXAMPLE-TASK/executor",
  "created_at": "2026-01-01T10:00:00+08:00",
  "baseline": "0123456789abcdef0123456789abcdef01234567",
  "retention": {"class": "ephemeral"},
  "release_trigger": "pr_merge",
  "state": "released",
  "release_evidence": {
    "released_by": "example-account",
    "observed_at": "2026-01-01T12:00:00+08:00",
    "method": "PR issue events: merged, then head_ref_deleted",
    "evidence_ref": "docs/assignments/EXAMPLE-TASK.md#history"
  }
}
```

### 状态转移表（Q-07；ARCH-15 改名）

| From | To | 条件 |
|---|---|---|
| `live` | `released` | `kos-cleanup` apply 成功，或 writer 记录的授权释放；须有 `release_evidence` |
| `live` | `observed_absent` | reconcile 观察到资源不存在（台账外删除或自然消失）；须有观察证据 |
| `observed_absent` | `released` | 查明释放者、时间与方式（`release_evidence.released_by` 不为未知） |
| `observed_absent` | `release-failed` | 无法查明释放来源，或释放违反其 retention；进入残余处置 |
| `live` | `retained` | retention 为 `evidence-hold` 或 `keep` 且字段完整 |
| `retained` | `retained` | `keep` 复核后续期（更新 `review_by`，History 追加理由） |
| `retained` | `released` | `evidence-hold` 到期或 event 满足，**且**另有独立授权的删除完成（不属于预授权） |
| `retained` | `transferred` | 关闭前移交给常设 owner 记录，`receiver` 完整 |
| `live` / `retained` | `release-failed` | 任一守卫命中或删除失败；写 `failure_reason` |
| `release-failed` | `released` | 重试成功 |
| `release-failed` | `transferred` | 移交给 `tech_debt:<ID>` 或常设 owner 记录 |

守卫命中后的确定状态：守卫命中一律进入 `release-failed`（`failure_reason` = 守卫 token），
不“保持 `live`”；只有 dry-run 不改变状态。任何排除项命中都不得“换个方式删”。

### Reconcile（Q-01）

- **时点：** 每次 handoff、`phase_exit`、任务相关 PR 合并后 24 小时内、生成 Handoff Snapshot 前、
  closeout 开始时；
- **方法：** 逐行观察实际资源（路径 `stat`/realpath；分支用托管 API 或 `git ls-remote`；
  lease 读 host-local lease 文件），输出确定性报告：`res_id / recorded_state / observed /
  drift / observer / observed_at / method`；
- **落点：** 报告以 append-only 条目进入 Assignment History（或作为 `evidence` 记录提交）；
  漂移行按状态转移表更新（`observed_absent`，而非直接 `released`）；
- **只读：** reconcile 只观察，不删除；观察来自其他 host 时按“唯一 writer”经 handoff 提交。

### Closeout 次序与 hard gate（ARCH-04）

次序：Assignment `reviewed` → closeout 开始（`assignment_close` 触发器触发）→ reconcile →
cleanup（仅限已授权行）→ 跨生命周期行移交 → 台账终态 → Assignment `closed`。

进入 `closed` 前，台账每一行必须是：

1. `released`（带 `release_evidence`）；
2. `transferred`（`receiver` 完整且接收记录已接受）；
3. `retained` 且 retention 字段完整，并且保留期不超出本 Assignment 生命周期；超出者必须先
   `transferred` 给常设 owner。

`live`、`observed_absent`、`release-failed`、字段未解析或台账缺失（Assignment 已声明采用 L-01）
均阻止 `closed`。

- **24h 守卫与 closeout：** closeout 时，仅 `retention.class == ephemeral`、`kind` 为
  `derived_data` 或 `cache`、且无 `evidence_refs` 的行豁免 `recent_write_24h`；其余守卫仍全部
  适用。其他行命中 24h 守卫即 `release-failed`，closeout 可等待后重试，或以
  `release-failed → transferred` 收尾；
- **残余处置：** 合规的 `retained` / `transferred` 行**不是**残余项，也不需要风险接受。只有例外
  （`release-failed` 转交、超出 retention policy 的 `keep`、无法查明来源的 `observed_absent`）作为
  M-03 残余项登记，处置沿用**完整** M-03 词表 `fix` / `accept` / `tech_debt:<ID>`；`accept`
  须绑定有权 risk owner 的 Decision（R-06）；
- **M-02：** 台账终态是 Assignment 关闭同一 closeout transaction 的一部分，不单独形成新的
  M-02 trigger；
- **R-07：** Handoff Snapshot 的 Environment state 指向台账；本合同不改变 Snapshot 的非授权性质。

### 关闭后的 owner 与移交（ARCH-05）

- 跨生命周期保留的行（证据归档、`keep` 行）在关闭前移交给**常设 owner 记录**：项目级 retention
  登记（由长期角色拥有，如 Architecture & Knowledge Steward）或 `tech_debt` 记录；`receiver`
  写明接收角色与记录；
- 项目级归档目录（`~/.kos-work/<repo>/archive/`）不作为任务台账的长期行：任务台账只记录其创建
  （`kind: export`），并在关闭前 `transferred` 给项目级 retention 登记；
- 已关闭 Assignment 的台账只能以 append-only History 条目更正（如事后发现的漂移），不重开
  Assignment、不改写既有行；该更正是一次独立的记录更正事件，按 M-02 记录其 trigger identity，
  其同步只涉及该 History 与接收方记录（非递归）。

### 预授权任务资源清理类：`cleanup_task_resources`

Human 于 2026-09-29 接受“带固定排除项的 ephemeral 预授权清理”这一方向（Assignment 的 Human
inputs 第 1 条）。它只覆盖 **ephemeral** 行；`evidence-hold` 原件的删除**不在任何预授权之内**
（HD-4；ARCH-02）。采用后，该授权以普通 KOS Authorization 记录表达（下列 JSON 为 envelope
内容示例；故意不使用 `kos-record` fence，以免被当作本仓库记录）：

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-EXAMPLE-TASK-CLEANUP",
  "record_type": "authorization",
  "title": "Example only — pre-authorized task-resource cleanup",
  "status": "active",
  "updated_at": "2026-01-01T00:00:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "resource_ledger_changed"],
  "authorization": {
    "action": "cleanup_task_resources",
    "target": "EXAMPLE-TASK",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/assignments/EXAMPLE-TASK.md#kos.resource-ledger.rows", "sha256": "0000000000000000000000000000000000000000000000000000000000000000"}
    ],
    "scope": "EXAMPLE-TASK resource ledger rows RES-1 and RES-3 on hosts example-host only, plus future rows of kind derived_data or cache, retention ephemeral, under task root ~/.kos-work/example/EXAMPLE-TASK/, at most 20 rows and 50 GB; only rows whose release_trigger fired",
    "exclusions": [
      "dirty_worktree",
      "ignored_files_in_worktree",
      "unmerged_or_unarchived_branch",
      "remote_branch_delete",
      "path_not_in_ledger",
      "row_outside_snapshot_or_bounds",
      "evidence_hold_original",
      "keep_row",
      "other_task",
      "symlink_or_root_escape",
      "virtual_or_foreign_mount",
      "recent_write_24h",
      "open_files",
      "erase_or_delete_base_device",
      "operate_non_leased_resource",
      "force_flags",
      "merge",
      "release"
    ],
    "issuer_role": "<exactly the Assignment responsibilities.product_approver>",
    "decision_source": "PD-EXAMPLE-TASK",
    "issued_at": "2026-01-01T00:00:00+08:00",
    "expires_at": "2026-02-01T00:00:00+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  },
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0",
      "hosts": ["example-host"],
      "snapshot_sha256": "0000000000000000000000000000000000000000000000000000000000000000",
      "res_ids": ["RES-1", "RES-3"],
      "future_rows": {"kinds": ["derived_data", "cache"], "retention": "ephemeral", "task_root_prefix": "~/.kos-work/example/EXAMPLE-TASK/", "max_rows": 20, "max_bytes": 53687091200}
    }
  }
}
```

上例仅为格式示例，不是本仓库的有效记录（占位 digest 全为 0）。规则：

- **签发时有界（ARCH-01）：** AUTH 绑定台账快照（规范化 `rows` 的 SHA-256；规范化算法由 R2 定义，
  carried-forward）与 `res_id` 白名单；可选的“有界未来类别”必须同时限定 kind 白名单、`ephemeral`、
  host 列表、task root 前缀与行数/字节上限，并在 `scope` 文本中重复。快照与类别之外的行一律
  `UNKNOWN`；
- **target 与 host：** `target` 写 Assignment ID（与现行 validator 的 KOS2437 约定一致）；host 列表写入
  `scope` 与 extension。跨 host 执行需各 host 均在列表内；
- **远端分支删除拆分：** 删除远端分支是外部可见写入，不属于本类（固定 exclusion
  `remote_branch_delete`），须另设 action（如 `delete_task_remote_branch`）与独立 AUTH；
- **固定下限 exclusions（ARCH-12；Q-10）：** 上例 `exclusions` 列出的 **18** 个 token 全部是固定下限，
  adopter 不得删除或弱化，只能增加。Rev 2 所说“六项”作废；
- **签发时点：** 授权在 Assignment 进入 `ready` 时随任务签发；Plan Approval 不签发 cleanup AUTH
  （删除 Rev 2 的“或随 Plan Approval”，ARCH-08）；
- **多 AUTH 并存：** cleanup AUTH 不进入 Assignment 顶层 `authorization_refs`，而由
  `extensions["kos.resource-ledger"].authorization_refs` 引用（见 F-01“多份 AUTH 并存约定”）；
- **消费模型（ARCH-03；Q-11）：** 一份 AUTH 可覆盖任务期内多次执行。每次 `--apply` 写一条
  append-only **receipt**（run ID、AUTH ID、已解析的 A-01 链、所用默认分支 commit、触发者、逐行
  动作与结果），落入 Assignment History 或作为 `evidence` 记录提交；AUTH 在此期间保持
  `unconsumed`，由 closeout 的最后一次执行后标 `consumed`。receipt 同时是 reconcile 的输入；
- **revalidation trigger（Q-11）：** `resource_ledger_changed` 只在“已授权行的 kind / host /
  locator / retention 改变”或“快照与有界类别之外的行将被纳入”时触发；新增行本身不触发；
- 它不覆盖台账外路径，不覆盖其他任务，不覆盖 `keep` 行与 `evidence-hold` 原件。

### 证据归档规则

删除 `evidence-hold` 原件是**独立的**破坏性动作：需要单独的 Human AUTH，不属于
`cleanup_task_resources`（HD-4）。除该 AUTH 外，删除前必须同时满足（ARCH-02）：

1. 引用该证据的 Gate 已 `passed` 或 `closed`（`retention.until.event` 已满足或到期）；
2. 项目 retention policy 已解析并允许删除（H-01：测试环境 cleanup 与审核证据 retention 是两个
   独立动作）；
3. 以 `tar` + 压缩打包（压缩格式与依赖下限由 R2 固定，ARCH-19 carried-forward），并生成逐文件
   SHA-256 清单（如 `files.sha256`）、机器可读 `manifest.json`（源路径、host、时间、文件数、字节数、
   排除类别及理由）与归档本身的 `SHA256SUMS`；
4. 可再生构建产物（如 build、module cache、index、依赖 checkout）可排除，但必须在 manifest
   中按类别列出数量与体积；
5. 将归档**完整解包**到临时校验目录，逐行校验清单，确认 docs 引用的每个路径存在，且 docs
   记录的每个 SHA-256 与解包文件一致；校验失败时原件保留，该行 `release-failed`，半成品归档与
   校验目录登记为 ephemeral 行后清理；
6. 只有第 5 步全部通过后，原目录才可删除；
7. 用**追加式**说明（如 `Archive relocation` 小节或 History 条目）把 docs 指针更新到归档位置；
   不改写历史正文和已记录的 SHA 值；
8. 归档本身登记为新台账行（`kind: export`，`retention: {"class": "keep", ...}`），关闭前移交给
   项目级 retention 登记（见“关闭后的 owner 与移交”）。host-local 归档不进入 Git。

### Task root 约定

- 新任务的 host-local 资源默认位于 `~/.kos-work/<repo>/<TASK-ID>/`（建议子目录：`worktrees/`、
  `derived/`、`captures/`、`exports/`）；项目级归档位于 `~/.kos-work/<repo>/archive/<name>/`；
- 禁止在 `/private/tmp` 或 `/tmp` 下创建 worktree 或存放证据（系统会自动清空，见 trigger #3）；
  短命 scratch 仍可用临时目录，但不得被 docs 作为证据引用；
- provider 管理的 worktree 根（例如某 provider 的 `~/.<provider>/worktrees`）保持原位，但必须
  登记为台账行；KOS 不移动它们；
- 既有 `/private/tmp` worktree 与历史 docs 指针不自动迁移。

### 未来 `kos-cleanup` 工具规格（R2 参考实现，非本轮交付）

| Rule | Requirement |
|---|---|
| 默认模式 | dry-run |
| `--apply` 前置（ARCH-03） | 由有权操作者显式触发并记录触发者；先取默认分支最新 HEAD 并记下 commit；在该 commit 上完整解析 Assignment → AUTH → `accepted` Decision 的 A-01 链，逐字段精确覆盖（action、target、scope、exclusions、issuer、时间、supersession、consumption、快照 digest、extension 版本）；任一不满足为 `UNKNOWN` 并拒绝 |
| 输入 | 仅台账行中位于快照或有界类别内的行；台账外路径永不删除 |
| Worktree | `git status --porcelain --untracked-files=all` 为空，且无 ignored 文件（`--ignored`）；不是主 worktree；未 locked；使用不带 `--force` 的删除 |
| Branch | 只处理本地分支：默认要求是 `origin/<default>` 的 ancestor，否则必须存在已推送的归档 tag；远端分支删除不在本工具的 apply 范围 |
| 路径 | realpath 必须包含于登记的 task root 或已登记 provider 根；拒绝 symlink 逃逸与虚拟/外部挂载 |
| 24h no-write guard | 目标内最近写入不足 24 小时则 `release-failed`（`recent_write_24h`），closeout 豁免见上文 |
| No-open-files guard | 任何进程（含调用者自身及其 cwd）持有目标内文件则 `release-failed`（`open_files`）；检测工具不可用或无权限时 fail-closed；工具必须从目标外运行 |
| Environment clone | 只处理台账内且由本任务 lease 持有的 `env_clone`；从不 erase/delete base 环境设备 |
| Force | 永不传递任何 force 类参数 |
| Orphan | task root 下未登记内容只报告，不删除 |
| 输出 | 每行 `res_id / action / result / reason` 的确定性报告；任一失败非零退出；dry-run 与 apply 报告可比对；apply 报告即 receipt，落点见消费模型 |
| 盘点只读性 | 盘点阶段不得产生写入；实现须经 review 排除意外重定向，测试 fixture 覆盖“盘点前后文件树不变” |

各守卫的实现级判定（挂载检测、时间戳种类与递归、symlink/TOCTOU、ignored 文件、squash-merge
后的分支判定、工具不可用时 fail-closed 等）由 R2 phase doc 写成可测判定并补 V 行（Q-12
carried-forward）。

## L-02 — Environment lease（proposed）

### 通用合同

Lease 是对 host-local 独占资源的短期、可验证占用声明，`kind` 至少包括 `simulator`、`device`、
`port`，adopter 可在 Profile 中登记 `<project-namespace>.<kind>`。每个 lease 同时登记为 L-01
台账行（`kind: lease`，`locator` = lease 文件路径）。它与编排合同的 **writer lease** 不同：
writer lease 约束仓库内可变责任区；L-02 约束运行时资源。一项任务可同时持有两者；台账与
Assignment 记录的写入仍只由 writer lease 持有者执行（ARCH-11）。

### Assignment Environment reservation（Q-09；ARCH-10）

采用 L-02 的新 Assignment 增加 `## Environment reservation`，机器字段位于
`extensions["kos.environment-reservation"]`：

| Field | Type | Rule |
|---|---|---|
| `version` | string | 见命名空间规则 |
| `needs` | array of string | 本任务需要的环境资源 kind（`simulator` / `device` / `port` / 已登记的 adopter kind）；空数组表示不需要 |
| `env_policy` | string | `none` \| `clone-per-task` \| `designated-exclusive`；`needs` 非空时不得为 `none`；未解析时写 `null` 并阻止 `ready` |
| `reservations` | array of object | `needs` 中每个 kind 至少一项；字段见下表 |

`reservations[]` 字段与按 policy 的必填矩阵：

| Field | `clone-per-task` | `designated-exclusive` | 说明 |
|---|---|---|---|
| `kind` | 必填 | 必填 | 取自 `needs` |
| `base_env_id` | 必填 | 不适用 | adopter 注册的 base/golden 环境 ID |
| `resource_id` | 执行前必填 | 必填 | 解析出的稳定资源 ID（设备 ID、端口号等）；未解析写 `null` + `resolution_state: "unresolved"` |
| `device_type` / `runtime` | 可选 | 可选 | adapter 词汇 |
| `allowed_ops` | 必填 | 必填 | 如 `boot`、`install`、`test`、`erase_clone`；未列出的操作不授权 |
| `lease_ref` | 执行前必填 | 执行前必填 | lease 文件 ID |
| `release_trigger` | 必填 | 必填 | 同 L-01 |

### Authorization 绑定

- 逻辑绑定 `environment_lease{kind, resource_id, lease_id}`。schema v1 的 binding `kind` 只允许
  `commit`/`build`/`archive`/`file`/`sha256`，因此 v1 中该绑定写入 Authorization envelope 的
  `extensions["kos.environment-lease"].leases[]`，并按命名空间规则在 `scope` 文本中重复；是否
  新增正式 binding kind 属于 schema minor，另行决定（R5）；
- 固定 exclusions：`operate_non_leased_resource`、`erase_or_delete_base_device`（同时并入 L-01 固定
  下限，ARCH-12）；
- revalidation trigger：`environment_lease_lost_or_expired`。租约丢失或过期时，依赖该租约的授权
  动作必须停止。

### Host-local lease 文件

- 位置：`~/.kos/leases/<kind>/<id>.json`；不进入 Git；
- 字段：`lease_id`、`kind`、`resource_id`、`owner`、`mode`（`exclusive` | `shared-read`）、
  `acquired_at`、`heartbeat_at`、`ttl_seconds`、`expires_at`、`purpose`；
- **owner 身份（ARCH-11；Q-08）：** `owner = {task, lane, host, runtime_instance, pid,
  pid_start_time, boot_id}`。`pid` 指持有租约的常驻 lease helper 进程（“每条命令一个短命
  shell”的 agent 必须通过 helper 持有）；`pid` 存活但 `pid_start_time` 或 `boot_id` 不同视为
  owner 已不存在（处理 PID 复用）；
- `expires_at = heartbeat_at + ttl_seconds`；获取必须原子化（排他创建，已存在即失败），不得覆盖；
- 续约只由 owner 通过 heartbeat 延长 `expires_at`；非 owner 续约被拒绝；
- mode 兼容：`exclusive` 与任何其他 lease 互斥；多个 `shared-read` 可共存，但不得与 `exclusive`
  共存；
- **移交（ARCH-11）：** lane replacement 时，新 runtime 通过带 receiver 确认的 transfer 记录接管
  （原 owner 释放或确认；原 owner 已不存在时按回收规则），不需等待 TTL；transfer 不继承原 owner
  之外的任何授权；
- 回收仅当 `expires_at` 已过**且** owner 按上述身份已不存在；回收写入 reclaim 记录（原 owner、
  原因、回收者、时间）；
- **审计（ARCH-11）：** acquire、最后一次 renew、release、transfer、reclaim 事件以 append-only 方式
  镜像到 Assignment History 或 `evidence` 记录，使事后可证明被授权的环境操作发生时持有租约；
- 只有在该 host 上执行的 agent 可以持有 lease。仅远程执行的 agent 使用 `env_policy: none`，
  需要环境操作时交给 Environment Executor；
- lease JSON Schema、心跳间隔与相应 V 行的完整规格由 R2 phase doc 固定（Q-08 carried-forward）。

### Golden environment 与 per-task clone

- `base_env_id` 指向的设备是**只读模板**：不启动用于测试、不 erase、不 delete；
- `clone-per-task` 由 adapter 从 base 克隆，命名 `kos-<TASK>-<lane>`，登记为 L-01 `env_clone`
  行，并在 release trigger 触发时由 `cleanup_task_resources` 删除；
- 命令按解析出的稳定资源 ID（`resource_id`）绑定设备，不以名称匹配（ARCH-10）；
- 历史 Authorization 中已绑定的设备 ID 不改写；新规则只适用于采用后的新 Assignment；
- 平台 adapter（克隆、删除、命令参数构造）保留在 adopter 的项目 Playbook；Kit 只拥有通用合同与
  参考 lease 工具。Apple 示例见附录（non-normative）。

## F-01 — Planning lifecycle（proposed）

F-01 不新增 Assignment lifecycle 状态；它规定 Assignment 从讨论走到分阶段执行，以及每个阶段
需要什么权威记录。

### 词汇（ARCH-08）

- **`plan_only`**：一个 `authorization_action` / Authorization `action` 值。它只授权规划生命周期内的
  文档工作（设计、plan、phase doc 草案、Decision 与 review 记录的起草和更正），不授权任何
  `source_change`、阶段执行、host/环境动作、清理、merge、tag 或 Release。它是普通 A-01
  Authorization：`target` = Assignment ID，`issuer_role` 逐字等于 Assignment
  `responsibilities.product_approver`，`decision_source` 解析到 `accepted` Decision；B-01 批准简报
  规则不变；
- **`source_change`**：exclusion token，指对可执行代码、脚本、schema、validator、测试 fixture、
  `core/`、ops 合同、记录模板或 CI 配置的任何修改。需要此类修改必须由另行批准的 phase AUTH 或
  Decision 明确授权；
- Plan Approval 之前，Assignment `authorization_action` 只能是 `plan_only`，且此前签发的任何 AUTH
  必须含 exclusion `source_change`。

| Stage | Output | Authority rule |
|---|---|---|
| Discuss | intake 记录或 Proposed work package（W-01，仍为 proposal），以及 Approach Decision（`proposed`） | 仅 `plan_only` |
| Plan | `plan.md`：阶段 `P0..Pn`，每阶段含 goal、deliverables、可测 entry/exit、verification、environment reservation（L-02）、expected resources（L-01 预登记）、reviewer；以及 Revision log | 仅 `plan_only` |
| Plan Approval | 一份 `accepted` Decision（Product Lead），`scope` 绑定 plan 的 path + SHA-256 + git blob | 只批准计划，不签发各阶段 AUTH，也不签发 cleanup AUTH |
| Phase Doc | 每阶段开始前写 `phase-Pn.md`；其批准是一份 `accepted` Decision，`scope` 绑定 phase doc 的 path + SHA-256 + git blob | 该阶段 AUTH 的 `decision_source` 指向这份 Decision，并以 `{"kind": "sha256"}` 绑定同一 digest；digest 不一致时 AUTH 为 `UNKNOWN` |
| Execute | 仅在 phase 范围内工作 | 需要超范围时停止，写 Revision log，按性质请求批准 |
| Phase closeout | exit 证据、`phase_exit` 台账行释放、phase AUTH `consumed`、偏差写入 Revision log | 最后一个阶段后走 Assignment closeout（含 L-01 hard gate） |

### 绑定与可达性（ARCH-08；HD-7）

- 被 Decision 绑定的文件（plan、phase doc、设计）**不含可变状态头**；状态只写在 Assignment；
- 绑定三元组：repo 相对 path、文件原始字节的 SHA-256（要求 UTF-8、LF，不做其他规范化）、git blob
  SHA。blob 与 SHA-256 在 merge 前即可确定，且不受 squash 影响；
- 被绑定文件 merge 后，在 Assignment History（不在被绑定文件内）补记默认分支上可达的 squash
  commit；
- 被批准的历史字节若不在默认分支上（如 PR head 提交），必须逐字落库到稳定路径，使普通 clone
  可复核（本 Assignment 的 plan Rev 1 即如此处理）。

### 多份 AUTH 并存约定（ARCH-07）

- Assignment `authorization_action` 表示**当前阶段**的动作；顶层 `authorization_refs` 只列当前阶段
  状态为 `active` 且 action 与之相同的 AUTH。阶段切换时以新 AUTH 替换引用（旧 AUTH 标
  `consumed` 或 `superseded`，替换写入 History），因为现行 validator 对每个引用都检查 KOS2437；
- cleanup AUTH、远端分支删除 AUTH 等非阶段 AUTH 由 `extensions["kos.resource-ledger"].authorization_refs`
  引用，不进入顶层 `authorization_refs`。它们仍须满足 A-01 全链解析。

### Revision 规则（Q-04）

- 每次修订写一条 Revision log：`Rev | Date | Trigger | Change | Affected phases | Approval ref |
  Supersedes`；
- **substantive**：改变 scope、阶段 goal/deliverables/entry/exit、验证、环境、资源或授权边界；
  需要新的 `accepted` Decision（新 record ID，旧 Decision `superseded`，S-03 banner）。
  **editorial**：不改变上述任何项。无法判定时按 substantive；
- 分类由 Executor 提出，不能自行定案：editorial 修订必须附相对已批准 blob 的 diff，并由独立
  reviewer 或 Human 事后确认；确认前，依赖该文件 digest 的绑定视为 `UNKNOWN`。确认后，以
  append-only 方式在原 Decision 追加新的 path + SHA-256 + blob；
- 删除或放宽任何授权边界表述（如从“各需独立授权”清单中删去一项）一律为 substantive。

### Fast path（Q-13）

- 适用：单阶段且根因清楚的修复，或 docs-only 工作；可在 Assignment 中使用 inline plan 段，并用一份
  合并的 Approach + Plan Decision；inline plan 即 phase doc，仍需 Human Product Lead 批准；
- **docs-only** 以路径 allowlist 定义：只修改 adopter 声明为普通文档的路径；以下 authority-bearing
  路径**不属于** docs-only：`core/`、`ops/` 合同、`schemas/`、`scripts/`、`tests/`、`templates/`
  下的记录模板、CI 配置、任何 Authorization / Decision / Gate 记录；
- **根因清楚**：Decision 中写明根因、证据指针与认定人；
- 资格在 Decision 中逐项勾选（单阶段 / 根因证据 / 路径 allowlist / 无环境需求）；
- 执行中出现第二阶段、环境/设备需求或 allowlist 外路径时，停止 fast path，写一条 substantive
  revision 并转完整路径；
- 采用 L-01 的项目中，fast path 任务仍需台账（分支、clone 等照常登记）。

### 状态归属（ARCH-16）

plan 只拥有阶段**定义**；Assignment envelope `current_phase` 拥有当前阶段**状态**。采用 F-01 后，
Assignment 的 Stage dependencies 表（`ops/agent-execution.md` 与 Assignment 模板中的既有表）只保留
链接，不重复状态；plan 文首、Decision 的 Current Status 与 Active Work 都不复制阶段状态（与 M-05
一致）。

### 根 Decision 的 Human 确认（HD-6；ARCH-18）

当 Human 与 Executor 共用同一 Git 托管账号时（GitHub 不允许作者 approve 自己的 PR），根
Decision 以 Human 的**明示会话确认**为确认机制：Decision 记录逐字引用 Human 原话并写明时间与
时区。本 Assignment 自 2026-09-30 起采用此机制；是否推广为通用规则由 R2 phase doc 决定
（carried-forward）。

### 文档位置与 Active Work

默认路径 `docs/plans/<TASK-ID>/plan.md` 与 `docs/plans/<TASK-ID>/phase-Pn.md`，adopter 可在
Profile `extensions` 中改写。plan 自身的 lifecycle 声明遵循 adopter 的文档治理。Active Work
只链接 plan 与 Assignment，不复制阶段状态（与 M-05 一致）。

### 分阶段 enforcement（R-08 渐进采用）

1. 模板与 AGENTS 规则；
2. opt-in 检查脚本（R2，如 `kos-plan-check`）：`authorization_action` 不是 `plan_only` 的 F-01
   Assignment 必须有 `extensions["kos.planning"].plan_ref` 且解析到 `accepted` Decision；它不改变
   validator 默认行为（Q-02）；
3. validator advisory 检查与可选 PR/CI 检查（R5 单独决定）；
4. `required` 最后，并且只能由 adopter 自己的 Upgrade Assignment 启用。

## Compatibility and migration

| Adopter state | Required disposition | Effect |
|---|---|---|
| 不需要这些能力 | `Not applicable`（附理由） | 既有记录不变 |
| 延期 | `Deferred`（原因、到期、下一复核人） | 既有记录不变 |
| 为新工作采用 | Upgrade Review `Adopted`，逐项选择 L-01 / L-02 / F-01 | 只有采用后的新 Assignment opt in |
| 迁移 Active Assignment | 独立 migration Decision | 冻结新旧基线；未解析即停止；不自动复用证据；不改写历史 AUTH 绑定 |

`core/`、schema v1、validator 代码与 `required` 不变；但现行 validator 对 extensions 与多 AUTH 有
上文所列行为，采用方须按对策书写记录。三份合同彼此可独立采用，但 L-02 的 clone 清理依赖
L-01 台账。

V-MIG-1 的输入组合与期望（Q-02）：

| 输入组合 | 期望 |
|---|---|
| legacy Assignment（未声明采用）+ advisory Profile | 不检查 L-01/L-02/F-01；无新 diagnostics |
| 新 Assignment 声明采用 + 字段完整 | 检查脚本通过 |
| 新 Assignment 声明采用 + 台账缺失或字段未解析 | 检查脚本报告并阻止 `ready` / `closed` |
| Active Assignment 无 migration Decision | 不自动迁移；检查脚本跳过并注明 |
| `required` Profile 未经 adopter Upgrade Assignment 启用 | 视为配置错误，停止 |

## Validation matrix（planned, not run）

每行在 R2 必须成为具体 fixture/test，写明命令、期望输出与证据等级；“Executor（R2）”列是
V 行 → 执行者映射（Q-02），均为 opt-in 工具，不改变 validator 默认行为。本表不是测试结果。

| ID | Fixed input | Expected result | Failure condition | Executor（R2） |
|---|---|---|---|---|
| V-L01-1 | 全部行 `released` / 合格 `retained` / `transferred` | closeout gate 满足 | 缺 owner/到期仍放行 | `kos-ledger-check --closeout` |
| V-L01-2 | 任一行 `live`、`observed_absent`、`release-failed` 或字段未解析 | 阻止 `closed` | 被放行 | `kos-ledger-check --closeout` |
| V-L01-3 | dirty worktree、ignored 文件、未合并且无归档 tag 的分支、台账外路径、symlink 逃逸 | `release-failed` 并报告 | 被删除 | `kos-cleanup` |
| V-L01-4 | 24h 内有写入、目标有打开文件（含调用者 cwd） | `release-failed` 并报告 | 被删除 | `kos-cleanup` |
| V-L01-5 | `evidence-hold` 原件出现在 cleanup apply 输入中 | 拒绝（`evidence_hold_original`） | 原件被删除 | `kos-cleanup` |
| V-L01-6 | 盘点前后文件树比对 | 无变化 | 盘点产生写入 | `kos-cleanup` |
| V-L01-7 | 台账外删除一个 `live` 分支/路径后运行 reconcile | 报告漂移，行变 `observed_absent` | 仍报 `live` 或直接 `released` | `kos-ledger-check --reconcile` |
| V-L01-8 | 快照外或超出有界类别的行；快照 digest 不一致 | AUTH 视为 `UNKNOWN`，不删除 | 被删除 | `kos-cleanup` |
| V-L01-9 | 无有效 A-01 链（缺 AUTH、Decision 非 accepted、issuer 不符、未知 `kos.*` 版本）却 `--apply` | 拒绝并非零退出 | 执行删除 | `kos-cleanup` |
| V-L02-1 | 两个 owner 同时 acquire | 恰一个成功 | 两个都成功 | `kos-sim`（fake adapter） |
| V-L02-2 | 过期但 owner 存活 / 未过期但 owner 不存在 | 均不回收 | 被回收 | `kos-sim` |
| V-L02-3 | 过期且 owner 不存在 | 回收并写 reclaim 记录 | 无记录 | `kos-sim` |
| V-L02-4 | `needs` 含环境资源而 `env_policy` 未解析或为 `none` | 阻止 `ready` | 进入 ready | `kos-ledger-check --ready` |
| V-L02-5 | 对 base 设备的 erase/delete 或非租约设备操作 | 拒绝 | 执行 | `kos-sim` |
| V-L02-6 | `shared-read` 与 `exclusive` 并存请求；多个 `shared-read` | 前者拒绝，后者允许 | 反之 | `kos-sim` |
| V-L02-7 | 非 owner 续约 | 拒绝 | 续约成功 | `kos-sim` |
| V-L02-8 | pid 存活但 `pid_start_time` / `boot_id` 不同且已过期 | 视为 owner 不存在，可回收 | 永不回收 | `kos-sim` |
| V-F01-1 | Plan Approval 前 `authorization_action` 非 `plan_only`，或 AUTH 缺 `source_change` exclusion | 报告 | 静默通过 | `kos-plan-check` |
| V-F01-2 | phase doc digest / blob 与 Decision 或 AUTH 绑定不一致 | AUTH 视为 `UNKNOWN` | 被当作已授权 | `kos-plan-check` |
| V-F01-3 | 未标注、无法判定或未经确认的 editorial revision | 按 substantive 处理 | 被当作 editorial | `kos-plan-check` |
| V-X-1 | Authorization 带未知 `kos.*` 命名空间或版本 | `UNKNOWN` | 被当作更宽授权 | `kos-cleanup` / `kos-plan-check` |
| V-MIG-1 | 见上文 V-MIG-1 表 | 按该表 | 自动迁移 | `kos-ledger-check` / `kos-plan-check` |

Q-12 要求的其余守卫 V 行（虚拟挂载、orphan 只报告、force 参数等）由 R2 phase doc 补充
（carried-forward）。

## Alternatives not selected

| Alternative | Position |
|---|---|
| 仅依赖定期人工磁盘清理 | Not selected：无法区分证据与可再生产物，trigger #3/#6 表明风险 |
| 按目录大小或时间自动清理 `/tmp` 类路径 | Not selected：会命中虚拟挂载和未归档证据 |
| 台账放在单独的全局文件或数据库 | Not selected：与 Assignment 的 Source of Truth 竞争；host 运行态由 lease 文件承担 |
| 在 schema v1 直接新增 binding kind / ledger 字段 | Deferred：属于 schema minor，需另行决定（R5） |
| 共享 golden 环境由多任务直接使用 | Not selected：状态污染且无法证明隔离 |
| 规划阶段新增 Assignment lifecycle 状态 | Not selected：会改变冻结 KOS 2.0 lifecycle |
| 所有任务强制多阶段计划 | Not selected：保留 fast path |
| 一次 cleanup 事件一份 AUTH | Not selected：与 Human 输入第 1 条的预授权方向不符；以 receipt 模型提供逐次审计 |

这些是提案立场，不是 Product 或 Architecture 否决。

## Risks

- 台账与 host 实际状态漂移：reconcile 时点、`observed_absent` 状态与 24h 回写规则；台账不是实际
  状态证明；
- 预授权清理被误读为通用删除权限：签发时有界、固定下限 exclusions、A-01 全链解析、dry-run 默认；
- lease 在 agent 崩溃后残留：TTL + heartbeat + 含进程启动时间的 owner 身份 + 双条件回收；
- 规划仪式成本：fast path 与分阶段 enforcement；
- adapter 泄漏进 Kit：平台细节只在附录作示例，adapter 留在 adopter；
- 归档不可达（host-local）：归档登记为 `keep` 行并移交项目级 retention 登记；异地备份另由 adopter
  决定；
- extensions 被未知消费者忽略：fail-closed 规则与 `scope`/`exclusions` 文本镜像。

## Stop and next decision

若 review 要求修改 `core/`、KOS 2.0 lifecycle、schema v1 或 validator 默认行为，或要求 Kit 承载
项目特有 adapter，则停止并交回 Human Product。本文件的批准状态见 Assignment 与引用本文件的
Decision。R2 phase doc 批准、R2 实施、版本、merge、tag 与 Release 各需独立授权（HD-3 恢复
Rev 2 删去的 “merge”）。

## Appendix A — Apple adopter example（non-normative）

以下仅为 adopter Playbook 可能的写法示例，不是 Kit 合同：`kind: simulator` 的 `resource_id`
为解析出的 simulator UDID；`xcodebuild` 以 `-destination id=<UDID>` 绑定该 ID；`env_clone`
由 `simctl clone` 从 `base_env_id` 创建；`derived_data` 指向该任务的 DerivedData 目录。

## Revision log

| Rev | Date | Trigger | Change | Affected sections | Approval ref | Supersedes |
|---|---|---|---|---|---|---|
| 1 | 2026-09-29 Asia/Shanghai | Human 要求为 2026-09-29 清理暴露的问题形成设计 | 初版设计（commit `320cbadffc2721832e110444ced8b8811a053be1`，PR #10 head，不在 `main` 上；git blob `59341ba555ce21573b7d2d8b07da8e375326bbc1`；sha256 `0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2`） | 全部 | Approach 接受对象：`PD-KOS-WORKSPACE-001-APPROACH`（2026-09-29 22:27 Asia/Shanghai） | none |
| 2 | 2026-09-29 Asia/Shanghai | 记录 Approach / Plan Decision | 文首状态与链接（editorial）；**另删去 “Stop and next decision” 中的 “merge”**，触及授权边界，应属 **substantive**，当时未作 revision 记录、未经批准（Q-03；HD-3 追认为 substantive）。PR head `76a93d6e1b68bccf7bfd9bd996aee5a7ca5e1c2f`，squash 为 `main` `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`；git blob `4c5b20bc00961992fecd004d36fca368dde541f5`；sha256 `58bdb866ff1d7185348cbcfdfe2866001a9b275492028371e65ffa473286b067` | 文首；Stop and next decision | 无（缺失；本表补记） | none |
| 3 | 2026-09-30 Asia/Shanghai | R1 独立 review（ARCH-01..20、Q-01..19）与 Human 决定 HD-1..HD-12 | R1 修订（substantive）：恢复 merge；去除状态头；extensions 规则与 validator 行为更正；台账字段/状态机/reconcile/closeout 次序/移交；cleanup AUTH 签发时有界、固定下限 exclusions、receipt 消费模型、evidence-hold 移出预授权；L-02 唯一 writer、owner 身份、移交与审计、通用 reservation；F-01 词汇、绑定与可达性、多 AUTH 并存、revision 规则、fast path、状态归属；V 行执行者映射。逐条见[处置记录](../reviews/KOS-WORKSPACE-001-R1-disposition.md) | 全部 | `PD-KOS-WORKSPACE-001-APPROACH-2`（批准状态见该 Decision） | Rev 2 |

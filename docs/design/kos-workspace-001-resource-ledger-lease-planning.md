# KOS Workspace 001：资源台账、环境租约与规划生命周期

> **Status:** Approach accepted（2026-09-29 22:27 Asia/Shanghai）；design-only，not implementation-authorized；三份合同在 R2 实施与采用前仍为 proposed contract text
>
> **Assignment:** [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)（`acknowledged`）
> **Approach Decision:** [`PD-KOS-WORKSPACE-001-APPROACH`](../product-decisions/KOS-WORKSPACE-001-approach.md)（`accepted`）
> **Plan:** [`KOS-WORKSPACE-001 plan`](kos-workspace-001-plan.md)（Rev 1 approved via [`PD-KOS-WORKSPACE-001-PLAN`](../product-decisions/KOS-WORKSPACE-001-plan-approval.md)）
> **Baseline:** Kit `v0.9.0`, `main` `37e8f11f6870b4592cd68426e5ef391c094502c6`
> **Version intent:** compatible `minor`；`v0.10.0` 仅为候选名称，版本选择、`VERSION`、tag 与 Release 均需独立 Product 授权

## Boundary and ownership

本提案只设计三份新的**可选** ops 合同。它不改变 KOS 2.0 `core/` 的 authority、lifecycle 或
Assignment 必填项；不修改 `schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`
或 `required`；不自动迁移 adopter 或 Active Assignment；不创建任何人类批准。

采用后，机器字段只进入既有 envelope 的 `extensions` 对象（schema v1 已允许任意 object，
validator 当前不解释其内容），因此 v1 record 在不升级 schema 的前提下保持有效。

| Contract | Future Kit contract owner | Adopter fact owner |
|---|---|---|
| L-01 resource ledger / closeout gate / task-resource cleanup | future `ops/workspace-resources.md`；字段骨架进入 `templates/docs/assignments/_template.md` 与一份 cleanup Authorization 示例 | adopter 的 Assignment 拥有该任务的台账行；host-local 实际状态由 Environment Executor 观察，台账是登记而非真相替代 |
| L-02 environment lease | future `ops/workspace-resources.md`（同一文件的 lease 章节） | adopter 的 Assignment 拥有 Environment reservation；host-local lease 文件拥有租约运行态；Apple/`simctl` 等 adapter 由 adopter 自己的 Playbook 拥有 |
| F-01 planning lifecycle | future `ops/planning-lifecycle.md`；plan / phase 模板进入 `templates/docs/` | adopter 的 plan、phase doc 与 Plan Approval Decision 拥有计划事实；Active Work 只链接 |

### ID selection

Kit 已使用的合同 ID：M-01–M-05、E-01、A-01、B-01、G-01–G-05、H-01、H-02、P-01、D-01、
R-01–R-08、S-02/S-03，以及仅处于 Proposed 的 W-01（Proposed Work Package header，见
[`KOS-EVOLUTION-001` proposal](kos-evolution-portable-ops-proposal.md)）。此外，编排合同使用
能力标签 `C0`–`C2`、`E0`–`E3`、`H`；设计 validation matrix 使用 `V-` 行前缀；review finding
使用 `AR-` / `Q-` 前缀。

| ID | 选择理由 |
|---|---|
| **L-01** Resource Ledger | `L` 未被使用。W（workspace）已被 W-01 占用，不得复用或改义。 |
| **L-02** Environment Lease | 与 L-01 同族：lease 本身就是一种被台账登记的 host-local 资源，二者共享 task root、release trigger 与 closeout gate。不用 `E`（E-01 与 E0–E3 已存在）或 `V`（validation 行前缀）。 |
| **F-01** Planning Flow | `P` 已被 P-01 占用；`C` 易与能力等级 `C0`–`C2` 混淆；`F` 未被使用。 |

计划阶段标签（`P0..Pn`）是 plan 内部的局部标签，格式无连字符，不属于合同 ID 空间。

## Trigger evidence（non-authoritative adopter input）

2026-09-29 在 Universe Keyboard 所在 Mac 上执行的一次 Human 授权清理提供了本提案的动机数据。
这些数值是 host-local snapshot（`Executor-recorded`，采集者为当次 host 会话），不是 Kit 事实，
也不构成任何 adopter 的 Gate 证据：

| # | 观察 | 对合同的含义 |
|---|---|---|
| 1 | 可用空间从约 14 GB 恢复到约 50 GB | 无台账时，资源回收只能靠一次性人工排查 |
| 2 | 主要占用：`/tmp` 约 43 GB、iOS `DeviceSupport` 约 38 GB、`DerivedData` 约 12 GB；worktree 合计仅约 2.3 GB | 必须登记 derived data、result bundle、capture、sim clone 等非 Git 资源，而非只管 worktree |
| 3 | 约 150 个 `/tmp` 目录已被系统自动清空 | `/tmp` / `/private/tmp` 不能承载 worktree 或证据；证据在清理前就可能丢失 |
| 4 | `CoreDevice` / `DeviceFS` 显示约 219 GB，但它是虚拟挂载 | 清理工具只能操作台账内、realpath 可确认的真实路径；不得按 `du` 大小挑选目标 |
| 5 | `lsof` 守卫命中了执行清理的 agent 自己的 cwd | no-open-files 守卫必须把调用者自身进程计入，并要求从目标外运行 |
| 6 | 一次多余的 shell 重定向在“只读盘点”中创建了文件 | “只读”脚本必须经 review；盘点不得有写副作用，发现写入即作废该次盘点 |
| 7 | 一个 `/private/tmp` 证据目录在经验证的 tar+zstd 归档后删除，并需要在 docs 中追加归档指针 | 需要统一的归档—校验—删除—指针更新规则，且不得改写历史记录 |

## L-01 — Resource Ledger、closeout hard gate 与预授权任务资源清理（proposed）

### 适用范围

采用 L-01 的新 Assignment 必须为其创建或占用的每个 host-local 或远端临时资源登记一行，
包括 worktree、分支、DerivedData、simulator clone、capture、export、clone、result bundle
与 cache。不登记的资源不能被清理工具删除（只进入 orphan 报告）。

### 台账位置

- Markdown：Assignment 正文的 `## Resource Ledger` 表格，供人阅读；
- 机器字段：同一 Assignment envelope 的 `extensions["kos.resource-ledger"]`：
  `{"version": "1.0", "rows": [ ... ]}`。两者是同记录 mirror，冲突时以 envelope 为准；
- Handoff Snapshot 的 `Environment state:` 只写台账指针和 `live` / `retained` / `cleanup-failed`
  计数，不复制行。

### 字段

| Field | Values / format | Rule |
|---|---|---|
| `res_id` | 任务内唯一，建议 `RES-<n>` | 不复用；被替代时新增行 |
| `kind` | `worktree` \| `branch` \| `derived_data` \| `sim_clone` \| `capture` \| `export` \| `clone` \| `result_bundle` \| `cache` | 未列出的类型为 `UNKNOWN`，阻止 cleanup |
| `host` | 主机标识（如 `hostname` 或 `github.com`） | 远端分支使用托管主机名 |
| `locator` | `path`（绝对 realpath）或 `udid`，分支写 `remote:branch` | 登记时解析 realpath；symlink 目标变化使行失效 |
| `owner_lane` | 逻辑 lane（如 `<TASK>/executor`） | 与编排合同 lane 一致；不是 runtime 名 |
| `created_at` | ISO-8601，含时区 | |
| `baseline` | commit、base device、源路径或 `not-applicable` | worktree/branch 必填 commit |
| `retention_class` | `ephemeral` \| `evidence-hold(until=<ISO-8601 or event>)` \| `keep(reason=<text>, review_by=<ISO-8601>)` | `keep` 必须同时有 owner 与 `review_by` |
| `release_trigger` | `assignment_close` \| `handoff` \| `phase_exit` \| `date(<ISO-8601>)` | |
| `state` | `live` \| `released` \| `retained` \| `transferred` \| `cleanup-failed` | 见状态规则 |
| `evidence_refs` | 可选，引用该资源的 docs 指针 | `evidence-hold` 必填 |
| `archive_ref` / `transfer_ref` | 可选 | `transferred` 必须有 receiver 与接收记录 |

状态规则：`live → released`（经 cleanup 或自然消失并核实）、`live → retained`
（`evidence-hold` 或 `keep`，有 owner 与到期/复核日）、`live → transferred`（接收记录接受）、
`live → cleanup-failed`（任一守卫或删除失败，保留原因）。`cleanup-failed` 只能经重试进入
`released`，或以 `transferred` 移交给 `tech_debt:<ID>` 记录。

### Closeout hard gate

Assignment 进入 `closed` 前，台账每一行必须是以下之一：

1. `released`；
2. `retained` 且具有 owner 与到期（`evidence-hold(until)`）或复核日（`keep(review_by)`）；
3. `transferred` 且 `transfer_ref` 解析到接收方记录。

`live`、`cleanup-failed`、字段 `UNKNOWN` 或台账缺失（Assignment 已声明采用 L-01）均阻止
`closed`。与既有合同的集成：

- **M-02：** 台账终态是 Assignment 关闭同一 closeout transaction 的一部分，不单独形成新的
  M-02 trigger；
- **M-03：** 超出 Assignment 生命周期的 `retained` 行，以及转交的 `cleanup-failed` 行，作为
  残余项登记，处置只能是 `accept`（有权 risk owner、到期/复核日）或 `tech_debt:<ID>`；
- **R-07：** Handoff Snapshot 的 Environment state 指向台账；本合同不改变 Snapshot 的非授权性质。

### 预授权任务资源清理类：`cleanup_task_resources`

Human 于 2026-09-29 已表达接受“带固定排除项的 ephemeral 预授权清理”这一方向（见 Assignment
的 Human inputs；本提案仍为 Proposed）。采用后，该授权以普通 KOS Authorization 记录表达（下列 JSON 为 envelope 内容示例；故意不使用
`kos-record` fence，以免被当作本仓库记录）：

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
    "target": "EXAMPLE-TASK resource ledger on host example-host",
    "artifact_bindings": [
      {"kind": "file", "identity": "docs/assignments/EXAMPLE-TASK.md#resource-ledger"}
    ],
    "scope": "ledger rows of EXAMPLE-TASK whose release_trigger fired and whose retention_class is ephemeral, or evidence-hold after a verified archive",
    "exclusions": [
      "dirty_worktree",
      "unmerged_or_unarchived_branch",
      "path_not_in_ledger",
      "evidence-hold_before_archive",
      "base_simulator_device",
      "force_flags",
      "merge",
      "release"
    ],
    "issuer_role": "Product Lead",
    "decision_source": "PD-EXAMPLE-TASK",
    "issued_at": "2026-01-01T00:00:00+08:00",
    "expires_at": "2026-02-01T00:00:00+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

上例仅为格式示例，不是本仓库的有效记录。规则：

- 六项固定 exclusions 不得被 adopter 删除或弱化，只能增加；
- 授权在 Assignment 进入 `ready` 时随任务签发（或随 Plan Approval），在关闭 cleanup 执行后记为
  `consumed`；它不覆盖台账外路径，不覆盖其他任务，不覆盖 `keep` 行；
- 任何排除项命中时该行进入 `cleanup-failed` 或保持 `live`，并报告原因，不得“换个方式删”。

### 证据归档规则

删除 `evidence-hold` 资源前必须：

1. 以 `tar` + `zstd` 打包，并生成逐文件 SHA-256 清单（如 `files.sha256`）、机器可读
   `manifest.json`（源路径、host、时间、文件数、字节数、排除类别及理由）与归档本身的
   `SHA256SUMS`；
2. 可再生构建产物（如 build、module cache、index、依赖 checkout）可排除，但必须在 manifest
   中按类别列出数量与体积；
3. 将归档**完整解包**到临时校验目录，逐行校验清单，确认 docs 引用的每个路径存在，且 docs
   记录的每个 SHA-256 与解包文件一致；
4. 只有第 3 步全部通过后，原目录才可删除；
5. 用**追加式**说明（如 `Archive relocation` 小节或 History 条目）把 docs 指针更新到归档位置；
   不改写历史正文和已记录的 SHA 值；
6. 归档本身登记为新台账行（`kind: export`，`retention_class: keep(reason, review_by)`）。
   host-local 归档不进入 Git。

### Task root 约定

- 新任务的 host-local 资源默认位于 `~/.kos-work/<repo>/<TASK-ID>/`（建议子目录：`worktrees/`、
  `derived/`、`captures/`、`exports/`）；项目级归档位于 `~/.kos-work/<repo>/archive/<name>/`；
- 禁止在 `/private/tmp` 或 `/tmp` 下创建 worktree 或存放证据（系统会自动清空，见 trigger #3）；
  短命 scratch 仍可用临时目录，但不得被 docs 作为证据引用；
- provider 管理的 worktree 根（例如 `~/.codex/worktrees`）保持原位，但必须登记为台账行；
  KOS 不移动它们；
- 既有 `/private/tmp` worktree 与历史 docs 指针不自动迁移。

### 未来 `kos-cleanup` 工具规格（R2 参考实现，非本轮交付）

| Rule | Requirement |
|---|---|
| 默认模式 | dry-run；只有显式 `--apply` 且提供解析到 active、未消费 `cleanup_task_resources` 的 AUTH 引用才执行 |
| 输入 | 仅台账行；台账外路径永不删除 |
| Worktree | `git status --porcelain --untracked-files=all` 为空；不是主 worktree；未 locked；使用不带 `--force` 的删除 |
| Branch | 默认要求是 `origin/<default>` 的 ancestor；否则必须存在已推送的归档 tag；使用安全删除，不用强制删除 |
| 路径 | realpath 必须包含于登记的 task root 或已登记 provider 根；拒绝 symlink 逃逸与虚拟挂载 |
| 24h no-write guard | 目标内最近写入不足 24 小时则跳过并报告 |
| No-open-files guard | 任何进程（含调用者自身及其 cwd）持有目标内文件则跳过；工具必须从目标外运行 |
| Simulator | 只处理台账内且由本任务 lease 持有的 `sim_clone`；从不 erase/delete base device |
| Force | 永不传递任何 force 类参数 |
| Orphan | task root 下未登记内容只报告，不删除 |
| 输出 | 每行 `res_id / action / result / reason` 的确定性报告；任一失败非零退出；dry-run 与 apply 报告可比对 |
| 盘点只读性 | 盘点阶段不得产生写入；实现须经 review 排除意外重定向，测试 fixture 覆盖“盘点前后文件树不变” |

## L-02 — Environment lease（proposed）

### 通用合同

Lease 是对 host-local 独占资源的短期、可验证占用声明，`kind` 至少包括 `simulator`、`device`、
`port`，adopter 可登记更多。它与编排合同的 **writer lease** 不同：writer lease 约束仓库内可变
责任区；L-02 约束运行时资源。一项任务可同时持有两者。

### Assignment Environment reservation

采用 L-02 的新 Assignment 增加 `## Environment reservation`，机器字段位于
`extensions["kos.environment-reservation"]`：

| Field | Values | Rule |
|---|---|---|
| `sim_policy` | `none` \| `clone-per-task` \| `designated-exclusive` | 需要 simulator 时为 `UNKNOWN` 则阻止 `ready` |
| `base_env_id` | adopter 注册的 base/golden 环境 ID | `clone-per-task` 必填 |
| `device_type` / `runtime` | adapter 词汇 | |
| `resolved_udid` | 实际 UDID 或 `UNKNOWN` | 执行前必须解析 |
| `allowed_ops` | 如 `boot`、`install`、`test`、`erase_clone` | 未列出的操作不授权 |
| `lease_ref` | lease 文件 ID | |
| `release_trigger` | 同 L-01 | |

### Authorization 绑定

- 逻辑绑定 `simulator_lease{udid, lease_id}`。schema v1 的 binding `kind` 只允许
  `commit`/`build`/`archive`/`file`/`sha256`，因此 v1 中该绑定写入 Authorization envelope 的
  `extensions["kos.environment-lease"].simulator_lease`；是否新增正式 binding kind 属于 schema
  minor，另行决定（见 R5）；
- 固定 exclusions：`operate_non_leased_simulator`、`erase_or_delete_base_device`；
- revalidation trigger：`simulator_lease_lost_or_expired`。租约丢失或过期时，依赖该租约的授权
  动作必须停止。

### Host-local lease 文件

- 位置：`~/.kos/leases/<kind>/<id>.json`；不进入 Git；
- 字段：`lease_id`、`kind`、`resource_id`（UDID/端口/设备 ID）、`owner`
  `{task, lane, provider, worktree, host, pid}`、`mode`（`exclusive` | `shared-read`）、
  `acquired_at`、`expires_at`、`heartbeat_at`、`ttl_seconds`、`purpose`；
- 获取必须原子化（排他创建，已存在即失败），不得覆盖；
- 续约只由 owner 通过 heartbeat 延长 `expires_at`；
- 回收仅当 `expires_at` 已过**且** owner pid 在同一 host 上已不存在；回收写入 reclaim 记录
  （原 owner、原因、回收者、时间），并不继承原 owner 的任何授权；
- 只有在该 host 上执行的 agent 可以持有 lease。仅远程执行的 agent 使用 `sim_policy: none`，
  需要环境操作时交给 Environment Executor。

### Golden device 与 per-task clone

- `base_env_id` 指向的设备是**只读模板**：不 boot 用于测试、不 erase、不 delete；
- `clone-per-task` 由 adapter 从 base 克隆，命名 `kos-<TASK>-<lane>`，登记为 L-01 `sim_clone`
  行，并在 release trigger 触发时由 `cleanup_task_resources` 删除；
- 本地命令以 `-destination id=<UDID>` 绑定解析出的设备，不以名称匹配；
- 历史 Authorization 中已绑定的 UDID 不改写；新规则只适用于采用后的新 Assignment；
- Apple / `simctl` adapter（克隆、删除、destination 构造）保留在 adopter 的项目 Playbook；
  Kit 只拥有通用合同与参考 lease 工具。

## F-01 — Planning lifecycle（proposed）

F-01 不新增 Assignment lifecycle 状态；它规定 Assignment 在 `active` 期间如何从讨论走到分阶段
执行，以及每个阶段需要什么权威记录。

| Stage | Output | Authority rule |
|---|---|---|
| Discuss | intake 记录或 Proposed work package（W-01，仍为 proposal），以及 Approach Decision（`proposed`） | 无执行授权 |
| Plan | `plan.md`：阶段 `P0..Pn`，每阶段含 goal、deliverables、entry/exit、verification、environment reservation（L-02）、expected resources（L-01 预登记）、reviewer；以及 Revision log | Plan Approval 前 Assignment `authorization_action` 只能是 `plan_only`；此前的任何 AUTH 必须含 exclusion `source_change` |
| Plan Approval | 一份 `accepted` Decision（Product Lead） | 只批准计划，不自动签发各阶段 AUTH |
| Phase Doc | 每阶段开始前写 `phase-Pn.md`，由 Human Product Lead 批准 | 该阶段 AUTH 用 `{"kind": "sha256"}` / `{"kind": "file"}` 绑定 phase doc 的路径与 digest；phase doc 变化使 AUTH 失效 |
| Execute | 仅在 phase 范围内工作 | 需要超范围时停止，写 Revision log，按性质请求批准 |
| Phase closeout | exit 证据、`phase_exit` 台账行释放、phase AUTH `consumed`、偏差写入 Revision log | 最后一个阶段后走 Assignment closeout（含 L-01 hard gate） |

### Revision log

| Rev | Date | Trigger | Change | Affected phases | Approval ref | Supersedes |
|---|---|---|---|---|---|---|

`Approval ref` 必须标明 **substantive**（改变 scope、阶段 exit、验证、环境、资源或授权边界，需要
新的 accepted Decision）或 **editorial**（不改变上述任何项，记录即可）。无法判定时按 substantive。

### Fast path

单阶段且根因清楚的修复，或 docs-only 工作，可在 Assignment 中使用 inline plan 段，并用一份合并的
Approach + Plan Decision；inline plan 即 phase doc，仍需 Human Product Lead 批准。多阶段、根因
不明或涉及环境/设备的工作不得使用 fast path。

### 文档位置与 Active Work

默认路径 `docs/plans/<TASK-ID>/plan.md` 与 `docs/plans/<TASK-ID>/phase-Pn.md`，adopter 可在
Profile `extensions` 中改写。plan 自身的 lifecycle 声明遵循 adopter 的文档治理。Active Work
只链接 plan 与 Assignment，不复制阶段状态（与 M-05 一致）。

### 分阶段 enforcement（R-08 渐进采用）

1. 模板与 AGENTS 规则；
2. validator 的 advisory 检查：`authorization_action` 不是 `plan_only` 的 F-01 Assignment 必须有
   `extensions["kos.planning"].plan_ref`，且解析到 `accepted` Decision；
3. 可选 PR/CI 检查；
4. `required` 最后，并且只能由 adopter 自己的 Upgrade Assignment 启用。

第 2 步涉及 validator 行为，属于 R5 的单独决定，不在本 minor 候选的默认范围内。

## Compatibility and migration

| Adopter state | Required disposition | Effect |
|---|---|---|
| 不需要这些能力 | `Not applicable`（附理由） | 既有记录不变 |
| 延期 | `Deferred`（原因、到期、下一复核人） | 既有记录不变 |
| 为新工作采用 | Upgrade Review `Adopted`，逐项选择 L-01 / L-02 / F-01 | 只有采用后的新 Assignment opt in |
| 迁移 Active Assignment | 独立 migration Decision | 冻结新旧基线；UNKNOWN 停止；不自动复用证据；不改写历史 AUTH 绑定 |

`core/`、schema v1、validator 与 `required` 不变；三份合同彼此可独立采用，但 L-02 的 clone
清理依赖 L-01 台账。

## Validation matrix（planned, not run）

| ID | Fixed input | Expected result | Failure condition |
|---|---|---|---|
| V-L01-1 | 全部行 `released` / 合格 `retained` / `transferred` | closeout gate 满足 | 缺 owner/到期仍放行 |
| V-L01-2 | 任一行 `live`、`cleanup-failed` 或 `UNKNOWN` | 阻止 `closed` | 被放行 |
| V-L01-3 | dirty worktree、未合并且无归档 tag 的分支、台账外路径、symlink 逃逸 | 跳过并报告 | 被删除 |
| V-L01-4 | 24h 内有写入、目标有打开文件（含调用者 cwd） | 跳过并报告 | 被删除 |
| V-L01-5 | `evidence-hold` 未归档或解包校验失败 | 原件保留 | 原件被删除 |
| V-L01-6 | 盘点前后文件树比对 | 无变化 | 盘点产生写入 |
| V-L02-1 | 两个 owner 同时 acquire | 恰一个成功 | 两个都成功 |
| V-L02-2 | 过期但 owner pid 存活 / 未过期但 pid 死亡 | 均不回收 | 被回收 |
| V-L02-3 | 过期且 owner 死亡 | 回收并写 reclaim 记录 | 无记录 |
| V-L02-4 | 需要 simulator 且 `sim_policy` 为 `UNKNOWN` | 阻止 `ready` | 进入 ready |
| V-L02-5 | 对 base device 的 erase/delete 或非租约设备操作 | 拒绝 | 执行 |
| V-F01-1 | Plan Approval 前 `authorization_action` 非 `plan_only`，或 AUTH 缺 `source_change` exclusion | advisory 报告 | 静默通过 |
| V-F01-2 | phase doc digest 与 AUTH 绑定不一致 | AUTH 视为 `UNKNOWN` | 被当作已授权 |
| V-F01-3 | 未标注或无法判定的 revision | 按 substantive 处理 | 被当作 editorial |
| V-MIG-1 | legacy / 新 / Active / required 组合 | 按上表处置 | 自动迁移 |

实施时每一行必须成为具体 fixture/test，并写明命令、期望输出与证据等级。本表不是测试结果。

## Alternatives not selected

| Alternative | Position |
|---|---|
| 仅依赖定期人工磁盘清理 | Not selected：无法区分证据与可再生产物，trigger #3/#6 表明风险 |
| 按目录大小或时间自动清理 `/tmp` 类路径 | Not selected：会命中虚拟挂载和未归档证据 |
| 台账放在单独的全局文件或数据库 | Not selected：与 Assignment 的 Source of Truth 竞争；host 运行态由 lease 文件承担 |
| 在 schema v1 直接新增 binding kind / ledger 字段 | Deferred：属于 schema minor，需另行决定（R5） |
| 共享 golden simulator 由多任务直接使用 | Not selected：状态污染且无法证明隔离 |
| 规划阶段新增 Assignment lifecycle 状态 | Not selected：会改变冻结 KOS 2.0 lifecycle |
| 所有任务强制多阶段计划 | Not selected：保留 fast path |

这些是提案立场，不是 Product 或 Architecture 否决。

## Risks

- 台账与 host 实际状态漂移：closeout 前必须重新观察，台账不是实际状态证明；
- 预授权清理被误读为通用删除权限：固定 exclusions、台账绑定与 dry-run 默认降低该风险；
- lease 在 agent 崩溃后残留：TTL + heartbeat + 双条件回收；
- 规划仪式成本：fast path 与分阶段 enforcement；
- adapter 泄漏进 Kit：Apple 细节只作示例，adapter 留在 adopter；
- 归档不可达（host-local）：归档登记为 `keep` 行并有 `review_by`；异地备份另由 adopter 决定。

## Stop and next decision

若 review 要求修改 `core/`、KOS 2.0 lifecycle、schema v1 或 validator 默认行为，或要求 Kit 承载
项目特有 adapter，则停止并交回 Human Product。Approach Decision 与 [plan](kos-workspace-001-plan.md)
Rev 1 已于 2026-09-29 22:27 Asia/Shanghai 被 Human Product 接受 / 批准。下一项决定：R2 phase doc 批准
与绑定其 digest 的 AUTH；R2 实施、版本、tag 与 Release 各需独立授权。

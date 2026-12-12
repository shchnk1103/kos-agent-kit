# 可选运行合同：资源台账、预授权清理、远端分支删除与环境租约（L-01 / L-02）

> **Status:** Optional ops contract（proposed）；R2 参考实现，全部 opt-in，不改变 `core/`、schema v1 或 validator 默认行为。
> 采用由 adopter 自己的 Upgrade Assignment 决定
>
> **Schema:** [`schemas/kos-resource-ledger-v1.schema.json`](../schemas/kos-resource-ledger-v1.schema.json)、
> [`schemas/kos-environment-reservation-v1.schema.json`](../schemas/kos-environment-reservation-v1.schema.json)、
> [`schemas/kos-environment-lease-v1.schema.json`](../schemas/kos-environment-lease-v1.schema.json)、
> [`schemas/kos-lease-file-v1.schema.json`](../schemas/kos-lease-file-v1.schema.json)、
> [`schemas/kos-workspace-reports-v1.schema.json`](../schemas/kos-workspace-reports-v1.schema.json)
>
> **Reference tools:** [`scripts/kos_ledger_check.py`](../scripts/kos_ledger_check.py)、
> [`scripts/kos_cleanup.py`](../scripts/kos_cleanup.py)、[`scripts/kos_lease.py`](../scripts/kos_lease.py)；共享库
> [`scripts/kos_workspace.py`](../scripts/kos_workspace.py)
>
> **Registry:** 合同标识、命名空间、诊断码、action、exclusion、trigger 与词汇见 [`contract-registry.md`](contract-registry.md)

本合同规定任务资源（host-local 与远端临时资源）如何登记、观察、释放和关闭，以及共享环境如何以租约协调。它只规定记录形状、
判定规则与 fail-closed 条件；不授权任何删除、合并或环境动作。每一个破坏性或外部可见的动作仍需一份按 A-01 解析有效的 KOS
Authorization。平台相关的示例只出现在文末的 non-normative 附录 A。

## 一、边界与版本

- **KOS 拥有：** 台账字段、状态转移、reconcile 报告形状、closeout hard gate、两个授权类别（`cleanup_task_resources`、
  `delete_task_remote_branch`）的形态与固定下限、承载分支规则、lease 文件格式与语义、诊断码。
- **adopter 拥有：** 具体资源种类的扩展（`<project-namespace>.<kind>`）、task root 位置、平台 adapter、retention policy、
  归档存放位置与 Human 授权本身。
- **版本：** 本合同的 extension（`kos.resource-ledger`、`kos.environment-reservation`、`kos.environment-lease`）`version` 的规范值
  为 `"1.0"`。值为 `"1.0-proposed"` 的记录（合同发布前的试点记录）只能以 `--accept-proposed` 读取，输出带
  `proposed_version_non_authoritative` 与 `non_authoritative: true`，不能作为授权依据；其他任何值 fail-closed
  （`extension_version_unsupported`）；未知的 `kos.*` 命名空间同样 fail-closed（`extension_namespace_unknown`）。
- **extension 引用只是指针：** 由 `extensions` 引用的 AUTH 必须满足与顶层引用相同的存在性与 target 检查（KOS2402 / KOS2437
  的等价检查：`authorization_missing`、`authorization_target_mismatch`），并且参与授权解析的任何 `kos.*` 命名空间都 fail-closed。

## 二、L-01 资源台账

### 2.1 位置与唯一 writer

- canonical 形式是 Assignment envelope 的 `extensions["kos.resource-ledger"]`：`{"version": "1.0", "rows": [...],
  "authorization_refs": [...]}`；
- 正文 `## Resource Ledger` 表是 envelope 的**派生视图**：逐字重复 envelope 的值（commit 写全长 SHA），只允许 Markdown 代码
  格式的显示差异；省略的列须在表前声明。冲突时以 envelope 为准，`kos-ledger-check --consistency` 检查（`ledger_table_mismatch`、
  `ledger_column_undeclared`）；
- 台账与所在 Assignment 只由该记录 writer 写入。其他 host 上的观察者通过 handoff 提交观察（`res_id`、观察值、`observed_at`、
  方法、证据指针），由 writer 应用；
- Handoff Snapshot 的 `Environment state:` 只写台账指针与按 `state` 的计数，不复制行。

### 2.2 字段

| 字段 | 必填 | 规则 |
|---|---|---|
| `res_id` | 是 | 任务内唯一（建议 `RES-<n>`）；不复用，被替代时新增行 |
| `kind` | 是 | `worktree`、`branch`、`derived_data`、`env_clone`、`capture`、`export`、`clone`、`result_bundle`、`cache`、`lease`；adopter 扩展为 `<project-namespace>.<kind>`；未登记的 kind 阻止 cleanup |
| `host` | 是 | 可核验的主机标识：主机名命令的实际输出，或托管服务域名 |
| `locator` | 是 | 绝对 realpath、稳定资源 ID，或分支 `remote:branch`；symlink 目标变化使行失效 |
| `owner_lane` / `owner` | 是 | 创建该资源的逻辑 lane / 对该行负责的角色；跨生命周期保留的行在关闭前改为常设 owner |
| `created_at` | 是 | ISO-8601，含时区 |
| `created_at_source` | 是 | `platform_event` \| `pr_created` \| `executor_clock`：`created_at` 的来源 |
| `baseline` | 是 | commit、base 环境、源路径或 `not-applicable`；worktree / branch 填全长 commit |
| `retention` | 是 | `{"class": "ephemeral"}`；`{"class": "evidence-hold", "owner", "until"}`（`until` 为时刻或 `{"event": gate_closed \| review_closed \| assignment_closed, "ref"}`）；`{"class": "keep", "owner", "reason", "review_by"}` |
| `release_trigger` | 是 | `assignment_close` \| `handoff` \| `phase_exit` \| `pr_merge` \| `{"date": <ISO-8601>}` |
| `state` | 是 | 见 2.3 |
| `release_evidence` | `released` / `observed_absent` 必填 | `{"released_by", "observed_at", "method", "evidence_ref"}`，可选 `executor_statement`；`method` 是平台可观察的方式（如 `receipt`、PR 事件、托管 API 观察），Executor 的命令陈述只写入 `executor_statement`（含 `stated_at`），二者分列 |
| `pr_ref` | `kind: branch` 且 `release_trigger: pr_merge` 时应填 | 同上四键 `{"number", "head_sha", "merge_commit", "merge_authorization_ref"}`；`t1-t5` 下 merge 前未知的值为 `null`，合并后由下一个记录 PR 补齐。`carrier_rules: "w-doc-1"` 时：`merge_authorization_ref` 在合并前写入；`number` 可以省略，由 head 分支名经托管 API 查得；`head_sha` / `merge_commit` 在合并前省略，**不另开 PR 补齐**，由查询派生（第五节 w-doc-1），只在下一个工作 PR 或 closeout 定稿时写入；工具对省略的键做查询，查询失败一律 `UNKNOWN` |
| `evidence_refs` | `evidence-hold` 必填 | 引用该资源的 docs 指针 |
| `archive_ref` | 归档后必填 | 归档台账行或 manifest 指针 |
| `receiver` | `transferred` 必填 | `{"owner", "record_ref", "accepted_at"}` |
| `failure_reason` | `release-failed` 必填 | 守卫 token 或删除错误 |

`release_trigger` 语义：`assignment_close` 在 closeout 开始时触发（`reviewed` 之后、`closed` 之前）；`pr_merge` 在引用该分支的
PR 合并时触发（分支类资源的推荐值）；`handoff` / `phase_exit` 在对应事件时触发。

### 2.2a 信封级 `archive` 与行级 `archive_ref`

`extensions["kos.resource-ledger"].archive` 是信封上的只追加批次数组（R5 S1，阶段文档第 3.4 节）。每一项含
`seq`、`count`、`res_ids`、`rows_sha256`、`evidence_ref`、`archived_at`，指向仍保存原行的 evidence。它不是行字段。

上表的 `archive_ref` 仍是行字段：`evidence-hold` 资源归档之后，指向归档台账行或 manifest。两个字段不同，不能互相代替。

### 2.3 状态转移

| From | To | 条件 |
|---|---|---|
| `live` | `released` | cleanup apply 成功，或 writer 记录的授权释放；须有 `release_evidence` |
| `live` | `observed_absent` | reconcile 观察到资源不存在；须有观察证据 |
| `observed_absent` | `released` | 查明释放者、时间与方式 |
| `observed_absent` | `release-failed` | 无法查明来源，或释放违反 retention |
| `live` | `retained` | retention 为 `evidence-hold` / `keep` 且字段完整 |
| `retained` | `retained` | `keep` 复核后续期（更新 `review_by`，History 写理由） |
| `retained` | `released` | 保留期到期或 event 满足，**且**另有独立授权的删除完成 |
| `retained` | `transferred` | 关闭前移交给常设 owner 记录，`receiver` 完整 |
| `live` / `retained` | `release-failed` | 任一守卫命中或删除失败 |
| `release-failed` | `released` / `transferred` | 重试成功 / 移交给 `tech_debt:<ID>` 或常设 owner 记录 |

禁止无证据从 `live` 直接变 `released`。守卫命中一律进入 `release-failed`（`failure_reason` = 守卫 token），只有 dry-run 不改变
状态。任何排除项命中都不得“换个方式删”。对台账内资源的删除只能走本合同的流程，或在台账外删除（如托管平台的合并时删除分支
选项）后**自删除时刻起 24 小时内**由 writer 经 reconcile 回写。`carrier_rules: "w-doc-1"` 时，工作 PR 的 head 分支不登记为台账行，
合并时删除（merge 授权写明删除）不产生写回义务：删除由平台事件（`head_ref_deleted`、仓库 activity 的 `before`）证明，事实写入下一个
工作 PR 或 closeout 的 History（查询命令和响应体 sha256）。只有 merge 授权写明保留、因而登记为 `live` 行的分支，在台账外被删除时才
适用：行 `state` 在下一个工作 PR 或 closeout 定稿时改为 `released`（`method: platform_query`）；定稿之前派生视图显示
`released (derived)`，envelope 仍然是 `live`，不得写成 `released`。

### 2.4 Reconcile

- **时点：** 每次 handoff、`phase_exit`、生成 Handoff Snapshot 前、closeout 开始时；`t1-t5` 下另加任务相关 PR 合并后 24 小时内；
  `carrier_rules: "w-doc-1"` 下，后者改为下一个工作 PR 的 merge 之前，或 closeout 开始时，以先到者为准；
- **方法：** 逐行只读观察（路径 `lstat` / realpath；分支用托管 API 或 `git ls-remote`；lease 读 lease 文件），输出确定性报告
  `res_id / recorded_state / observed / drift / observer / observed_at / method`；
- **未登记资源：** 存在但从未登记的分支或路径在报告中为 `recorded_state: null`、`drift: unregistered`；
- **落点：** 报告以 append-only 条目进入 Assignment History（或 `evidence` 记录）；`w-doc-1` 下，报告随下一个工作 PR 或 closeout
  写入，不单独开 PR；漂移行按 2.3 更新（`observed_absent`，不直接 `released`）；
- **只读：** reconcile 永不删除。参考实现：`kos-ledger-check --reconcile`（可加 `--discover-remote` / `--discover-prefix` 列出
  未登记的远端分支）。

### 2.5 Closeout 次序与 hard gate

次序：Assignment `reviewed` → closeout 开始（`assignment_close` 触发）→ reconcile → cleanup（仅限已授权行）→ 跨生命周期行移交 →
台账终态 → Assignment `closed`。进入 `closed` 前每一行必须是：`released`（带证据）；`transferred`（`receiver` 完整且接收记录已
接受）；或 `retained` 且字段完整、保留期不超出本 Assignment 生命周期。`live`、`observed_absent`、`release-failed`、字段未解析或
台账缺失（已声明采用 L-01）均阻止 `closed`（`kos-ledger-check --closeout`；进入 `ready` 前另有 `--ready`）。

- closeout 时，仅 `retention.class == ephemeral`、`kind ∈ {derived_data, cache}` 且无 `evidence_refs` 的行豁免 24 小时守卫；
- 合规的 `retained` / `transferred` 行不是残余项。只有例外（`release-failed` 转交、超出 policy 的 `keep`、来源不明的
  `observed_absent`）作为 M-03 残余项登记，处置用 `fix` / `accept` / `tech_debt:<ID>`；
- 台账终态属于 Assignment 关闭的同一 closeout transaction，不单独形成 M-02 trigger；
- 已关闭 Assignment 的台账只能以 append-only History 条目更正，不改写既有行。

### 2.6 Owner 移交与 task root

- 跨生命周期保留的行在关闭前移交给常设 owner 记录（项目级 retention 登记或 `tech_debt` 记录）；项目级归档目录不作为任务台账的
  长期行：任务台账只记录其创建（`kind: export`），关闭前 `transferred`；
- 新任务的 host-local 资源默认位于 `~/.kos-work/<repo>/<TASK-ID>/`（建议子目录 `worktrees/`、`derived/`、`captures/`、
  `exports/`）；项目级归档位于 `~/.kos-work/<repo>/archive/<name>/`；
- 不得在系统会自动清空的临时目录下创建 worktree 或存放证据；短命 scratch 可以用临时目录，但不得被 docs 作为证据引用；
- provider 管理的 worktree 根保持原位，但必须登记为台账行；KOS 不移动它们。

## 三、`cleanup_task_resources`：预授权任务资源清理

### 3.1 AUTH 形态

普通 A-01 Authorization：`action: cleanup_task_resources`；`target` = Assignment ID；`issuer_role` 逐字等于 Assignment
`responsibilities.product_approver`；`decision_source` 解析到 `accepted` Decision；`expires_at` 必填；非空 `artifact_bindings`
（台账快照：规范化 `rows` 的 SHA-256，`kind: sha256`）；由 `extensions["kos.resource-ledger"].authorization_refs` 引用，不进入顶层
`authorization_refs`。extension 中写 `hosts`、`snapshot_sha256`、`res_ids` 白名单与可选的 `future_rows`（kind 白名单、`ephemeral`、
`task_root_prefix`、行数与字节上限），并在 `scope` 文本中逐字重复。快照与有界类别之外的行一律 `UNKNOWN`。

- **只覆盖 ephemeral 行。** `evidence-hold` 原件与 `keep` 行的删除不在任何预授权之内；
- **固定下限 exclusions（18 个，adopter 只能增加）：** 见登记表第 3.2 节 `cleanup_task_resources` 列；
- **签发时点：** Assignment 进入 `ready` 时随任务签发；Plan Approval 不签发 cleanup AUTH；
- **消费模型：** 一份 AUTH 可覆盖任务期内多次执行。每次 `--apply` 输出一份 receipt（run ID、AUTH ID、已解析 A-01 链的记录 ID 与
  blob、默认分支 commit、触发者、快照 digest、逐行 `res_id / action / result / token`、`bound_parameters`；路径行在删除前身份
  复核匹配时另附 optional `identity_check`：`{"check": "pre_delete_lstat", "result": "matched", "identity": {st_dev, st_ino}}`，
  记录的是检查时刻的事实、不等于删除是原子的），由 writer 追加到 History 或提交为 `evidence` 记录。AUTH 在此期间保持
  `unconsumed`，closeout 的最后一次执行后标 `consumed`；
- **trigger：** `resource_ledger_changed` 只在已授权行的 kind / host / locator / retention 改变，或快照与有界类别之外的行将被纳入
  时触发；新增行本身不触发。

### 3.2 守卫（全部 fail-closed）

| 守卫 | 判定 | token |
|---|---|---|
| clone 行的 git 状态（FIX-1 R2S5-01；FIX-2 R2F1-02 部分） | 目标须为其自身 work tree 的顶层；`git status --porcelain --untracked-files=all --ignore-submodules=none` 无输出；`--ignored` 无 `!!` 行；没有任何远端跟踪 ref 不包含的提交（本地分支、HEAD 以及 tag、notes 等除 `refs/remotes/*` 与 `refs/stash` 外全部 ref 可达的提交，减去 `--remotes`）；无 stash；git 子进程不继承任何 `GIT_*` 环境变量。任一探针失败为 `tool_unavailable`。过期 remote-tracking 与子模块内的未推送提交未覆盖（第七节 R2F1-02） | `dirty_worktree`、`ignored_files_in_worktree`、`tool_unavailable` |
| 虚拟 / 外部挂载 | 目标及全部后代与 task root 同一设备；目标内任一挂载点即拒绝；文件系统类型 allowlist（初值为常见本地磁盘文件系统，网络、FUSE、overlay、内存与自动挂载类型均拒绝）；只能收窄，不能扩大 | `virtual_or_foreign_mount` |
| 24 小时无写入 | 递归 `lstat` 取 `max(mtime, ctime)`；距今不足 86400 s 即命中；任一时间戳晚于 `now + 300 s` 拒绝 | `recent_write_24h`、`clock_skew` |
| symlink / 竞态 | realpath 须在 task root（或已登记的 provider 根）内；目标本身为 symlink 即拒绝；删除前重新 `lstat` 并比对盘点时的 `(st_dev, st_ino)`；匹配即把检查结果与目标身份写入 receipt 行的 `identity_check`（branch 行走 Git ref 锁内比较，无此字段）；检查结果无法记录时拒绝该行（`record_unreadable`，exit 2）；删除以父目录描述符加不跟随 symlink 的方式逐项进行；最后一次身份检查到按名删除之间仍是文档化的有界残余窗口（第七节 R2S5-09） | `symlink_or_root_escape`、`inventory_changed`、`record_unreadable` |
| dirty / ignored worktree | 无未提交、未跟踪或被忽略的文件；非主 worktree；未 locked；不带 force 类参数删除 | `dirty_worktree`、`ignored_files_in_worktree` |
| 本地分支 | 分支须为最新默认分支的 ancestor，或已推送的归档 tag 指向其 head；不得被任何 worktree 检出或为当前 HEAD；以比较后删除的方式删除 | `unmerged_or_unarchived_branch`、`branch_checked_out` |
| 远端分支 | 清理工具永不删除远端分支（见第四节） | `remote_branch_delete` |
| 打开文件 | 调用者 cwd 在目标内即拒绝；只有当平台探针对**全部**进程可见时才可判定“无占用”，否则 `tool_unavailable`；报告写 `visibility: global \| partial` | `open_files`、`tool_unavailable` |
| 探针不可用 | 任何探针缺失、权限不足或输出无法解析 → 拒绝；该 token 的诊断 `message` 以 `probe unavailable:` 开头（B16，文档化约定接口，退出码仍为 1） | `tool_unavailable` |
| force | 命令构造器的输出不含任何 force 类参数 | `force_flags` |
| orphan | task root 下未登记的内容只进报告，永不删除 | `orphan_reported` |
| 盘点只读 | dry-run 与盘点前后树快照完全相同 | — |
| evidence-hold 原件 | 一律拒绝 | `evidence_hold_original` |
| 操作者参数 | `--host` 须在 AUTH `hosts` 内；`--task-root` 须等于 `future_rows.task_root_prefix`（展开后）；否则 exit 2 且不删除 | `authorization_target_mismatch`、`record_unreadable` |

### 3.3 closeout 的执行方式

路径行的 `--apply` 需要全局可见的打开文件探针。非特权账户通常不能读取全部进程的打开文件表，此时工具对路径行一定返回
`tool_unavailable`（fail-closed，符合设计），不得为此放宽探针。因此：**closeout 计划必须写明路径行由谁、在哪个主机、以什么权限执行**
（具备全局可见探针的主机与账户，或由 Human 人工删除并记录 receipt 等价物），具体方式由 Human 在 closeout 之前决定。

### 3.4 证据归档（D-8）

删除 `evidence-hold` 原件是独立的破坏性动作，需单独的 Human AUTH。归档格式：`tar` + `gzip`（必选，依赖 POSIX `tar` 与 `gzip`
或 Python 标准库 `tarfile` / `gzip`）；`zstd` 可选，须外部 `zstd ≥ 1.4` 或 Python ≥ 3.14 的 `compression.zstd`，所用格式与依赖版本
写入 `manifest.json`。归档须附逐文件 SHA-256 清单、机器可读 manifest（源路径、host、时间、文件数、字节数、排除类别及理由）与
`SHA256SUMS`；完整解包到临时校验目录并逐项核对后，原件才可删除；指针更新以追加方式写入；归档本身登记为新行（`kind: export`、
`keep`），关闭前移交。参考实现 `scripts/kos_evidence_archive.py` 只做其中的复制与校验：默认 dry-run，`--apply` 必须带 `action` 为 `archive_evidence_hold` 且 `hold_id` 一致的授权文件；目标已存在、路径不在记录集合内、或 SHA-256 与 hold 不一致时拒绝，不留下归档。它从不删除原件。删除原件仍是独立的 Human AUTH，不在本工具内，清理工具对 `evidence-hold` 原件仍一律拒绝。

## 四、`delete_task_remote_branch`：已合并 PR head 分支的删除

远端分支删除是外部可见写入，不属于 `cleanup_task_resources`，须用本 action 与独立 AUTH。

- **AUTH 形态：** `action: delete_task_remote_branch`；`target` = Assignment ID；`issuer_role` = `product_approver`；`decision_source`
  = 授权它的 accepted Decision；非空 `artifact_bindings`（台账快照 digest）；`expires_at` 必填；`supersedes_ref: null`；经
  `extensions["kos.resource-ledger"].authorization_refs` 引用；
- **scope 与 extension 逐字一致：** 仓库标识；`res_id` 白名单（可为空）；可选的有界未来类别（`kind: branch`、`release_trigger:
  pr_merge`、ref 前缀、行数上限）；所绑定的 merge 授权列表（Decision ID + 条款 ID，或 Decision ID + PR 号）；
- **固定下限 exclusions（11 个，adopter 只能增加）：** 见登记表第 3.2 节 `delete_task_remote_branch` 列。

**执行前谓词（全部满足；任一不满足即不删，除 `UNKNOWN` 外进入 `release-failed`）：**

1. 行 `kind: branch`、`state: live`、`release_trigger: pr_merge`，在白名单或有界类别内，`owner` 属本 Assignment（`other_task`、
   `row_outside_snapshot_or_bounds`、`path_not_in_ledger`；退出 1）；
2. locator 的 remote 解析后等于 AUTH 所列仓库，ref 名与 locator 逐字相等（`repo_mismatch`；退出 1）；
3. 该 ref 不是默认分支、不受保护、不受任何仓库规则集约束：只读 GET 仓库默认分支、分支保护状态与该分支适用的规则集，规则集
   查询须返回成功且为空集合（`default_or_protected_branch`、`branch_rules_present`；退出 1）。分支 GET 非成功一律 `UNKNOWN`（退出 2）。
   **规则集功能不可用的判定：** 只有当托管平台对规则集端点给出**明确表示该功能对此仓库不可用**的响应时，才视为“不可能有规则集
   生效”；判定须同时满足：响应码与消息与平台常量表中的值整串相等（不接受子串或前缀）、同一会话另行核对仓库的可见性与所有者类型
   符合该常量的适用条件、分支保护状态另行核对，并把状态码与完整响应体写入 receipt；其他任何非成功响应 → `UNKNOWN`（退出 2）。
   平台常量表是共享库中的常量（参考实现 `scripts/kos_workspace.py`），措辞变化只能经修订与 Human 采纳后更新；具体平台示例见附录 A。
   参考实现的辅助输出在 `observed` 中把响应体保存为规范化 JSON 文本（键排序），不是原始字节；这是当前的存储格式（R2S3-03，Human 裁定 (b)）。
   FIX-2 已把各 GET 原始响应体的 SHA-256 写入 `raw_body_sha256`（见第七节该行）；
4. 行 `pr_ref` 与托管 API 一致：PR 已合并、head SHA 与 merge commit 相等（`pr_not_merged`；退出 1）；`merge_authorization_ref`
   属于 AUTH 所列 merge 授权且解析为 accepted（否则 `merge_authorization_unresolved`；退出 2）；
5. 删除前一刻 `git ls-remote <remote> refs/heads/<b>` 等于 `head_sha`（`remote_head_mismatch`；退出 1）；
6. AUTH 经 A-01 解析有效，且 `exclusions` 含全部固定下限（否则 `UNKNOWN` / `delete_auth_floor_missing`；退出 2）。

**删除与记录：** `git push <remote> --delete refs/heads/<b>`，不带任何 force 类参数；随后只读 GET 确认不存在，并输出 receipt
（AUTH 来源、谓词逐项结果与观察值、删除时间、不存在的证据），由 writer 写入承载 PR 的 History 与行 `release_evidence`，行
`live → released`。辅助检查：`kos-ledger-check --branch-delete-check <res_id>`（只读）。

**残余竞态：** git 没有不带 force 类参数的“比较后删除远端 ref”，谓词 5 与删除之间仍有短暂窗口。缓解：谓词 5 紧接删除在同一
会话执行；删除后若托管平台提供仓库活动记录，取 `timestamp` 不早于删除时刻的最早一条 branch-deletion 记录，复核其 `before` 等于
`head_sha`；查不到时在 24 小时窗口内至少间隔 5 分钟重试一次，仍查不到才在 receipt 写“事后 SHA 不可验证”；`ref` 不符按查不到处理；
`before` 不等于 `head_sha` 时行记 `release-failed`（`remote_head_mismatch`），停止并交 Human 处置，不自行恢复分支。

清理工具永不删除远端分支。`t1-t5` 下，merge 时不使用合并时删除分支的选项。`w-doc-1` 下，合并时删除 head 分支是**缺省**做法，
但必须由 merge 授权写明。谓词 3–5 由下面这组条件共同替代：(i) 删除由合并命令的 `--delete-branch` 在合并成功后按 head 分支名发出，
这是客户端行为，不是平台的原子语义，客户端可能吞掉删除失败；(ii) 合并命令带 `--match-head-commit H`，`H` 是被核对的最终 head，
且合并前默认分支当前的 tip 等于 PR 的 `base.sha`，并且是 `H` 的祖先；(iii) 合并前该 head 上恰好只有本 PR、没有以它为 base 的
open PR；(iv) 合并后只读核对：`merged: true`；合并提交的 tree 等于 `H` 的 tree；分支返回 404；issue events 有 `head_ref_deleted`；
仓库 activity（`repos/<o>/<r>/activity?activity_type=branch_deletion&ref=refs/heads/<branch>`）中该次 branch-deletion 记录的
`before` 等于 `H`——查不到时按上文“残余竞态”的重试规则（24 小时内至少间隔 5 分钟重试一次），仍查不到就在 History 与
`carrier_history` 中记为“事后 SHA 不可验证”（`deletion_before: "unverifiable"`）并交 Human；`before` 不等于 `H` 时立即停止；其余
任一不符也停止；停止时不重试删除、不恢复分支；(v) `merge_authorization_ref` 解析为 accepted 的 Decision 条款。merge 授权写明保留
时，按本节流程处理。

## 五、承载分支规则（T0–T5）

规则集由台账级键 `carrier_rules` 选择（`kos-resource-ledger-v1` 的加法修订）：缺省或 `"t1-t5"` 是下面 T0–T5 的现行规则；
`"w-doc-1"`（KOS-WORKSPACE-002 W-DOC 起）按本节末尾的 w-doc-1 表执行，并要求 `carrier_prefix`（以 `/` 结尾的 head 分支名前缀，
也是承载 PR 列举的依据）；`carrier_history` 只在 `w-doc-1` 下允许，记录已合并承载 PR 的定稿值，不是台账行。下面的 T0–T5
条目是 `t1-t5` 的规则。

- **T0 登记：** 分支行在该分支第一个推送提交中登记，`created_at_source: executor_clock`；**在同一 PR 内可更正一次**为
  `platform_event`（分支创建事件时刻），此后不得再改。第一个提交未含该行 → `registered_late`。注意：`--registration` 的
  `registration_rewritten` 只沿默认分支历史比较 `created_at` / `created_at_source`，承载分支内的改写在 squash 后不可见，因此
  “同一 PR 内只可更正一次”目前靠人工核对（第八节）。
- **T1 删除次序：** PR N 合并时保留 head 分支（行仍为如实的 `live`）。PR N+1：全部 check 绿 → 执行第四节谓词 → 删除 N 的分支 →
  推送写回提交（`released` + receipt + reconcile）→ 再次全绿 → squash-merge。
- **T2 滞后上界：** 从删除 N 到写回进入默认分支不超过 24 小时；否则停止 N+1，在期限内以 record-only PR 写回（有 receipt →
  `released`；无 receipt → `observed_absent`）。
- **T3 reconcile：** 每次任务相关 PR 合并后 24 小时内执行 reconcile，报告随下一个记录 PR 进入 History。台账外删除的写回期限自
  删除时刻起算；删除时刻不可观察时以观察时刻起算，报告写 `deleted_at: null` 与 `deletion_time_unknown`。
- **T4：** 只适用于非终端承载分支；最后一个 PR 的分支留作如实的 `live`，由下一次记录事件处理。
- **T5 破限：** T2 或 T3 期限被违反时，在 History 追加“24h 规则违反”记录（行、应写回时刻、实际时刻、原因），暂停相关 merge 条款，
  交 Human 处置并按 M-03 登记残余项。
- **可测性：** `kos-ledger-check --timeliness --events <json>` 对 T2 输出 `carrier_writeback_overdue`、对 T3 输出 `reconcile_overdue`，
  删除时刻未知时附 `deletion_time_unknown`。

**`carrier_rules: "w-doc-1"`（前 → 后）：**

| 规则 | `t1-t5`（摘要） | `w-doc-1` |
|---|---|---|
| T0 | 分支行在该分支第一个推送提交中登记 | 工作 PR 与例外名单 PR（下文）的 head 分支**不登记**；只有 merge 授权写明保留的分支才登记为 `live` 行（终止规则） |
| T1 | PR N 合并时保留 head；由 PR N+1 删除并写回 | **删除。** 改为：合并时删除 head（第四节末尾）；定稿随下一个工作 PR 或 closeout |
| T2 | 删除到写回不超过 24h，否则开 record-only PR | 改为：合并后 24h 内 head 分支必须已不存在。检查对象来自承载 PR 的列举（或离线 events），以（PR 号，head 分支名）为键（分支名可能被后来的 PR 重用），不依赖台账行；否则发出 `branch_lingering`，交 Human 处置（T5）。事实写入期限是下一个工作 PR 或 closeout |
| T3 | 合并后 24h 内 reconcile，报告随下一个记录 PR | 改为 2.4：下一个工作 PR 的 merge 之前已有 reconcile（或 closeout 时有） |
| T4 | 最后一个 PR 的分支留作 `live`，由下一次记录事件处理 | **删除**（这是循环的根源）。最后一个 PR 的分支同样不登记、在合并时删除，事实由 closeout 写入 |
| T5 | T2/T3 违约时追加记录、暂停 merge 条款 | 保留。违约记录属于例外名单第 3 类 |

**合并后事实的列举、查询与定稿（`w-doc-1`）：** 承载 PR 的集合由平台列举得到：分页 GET
`repos/<o>/<r>/pulls?state=all&base=main&per_page=100`，按 `head.ref` 以 `carrier_prefix` 开头过滤；每页响应体记 raw sha256；
任何一页失败都报 `hosting_observation_unavailable`（退出 2），不以部分结果继续。对每个承载 PR 查 `pulls/<n>`、`issues/<n>/events`
（`head_ref_deleted`）与仓库 activity（`before`）。`kos-ledger-check --derive-merged`（只读）输出派生值、raw sha256 与
`derived: true`。下一个工作 PR 可以定稿，closeout **必须**定稿：未登记的承载 PR 写成 `carrier_history` 的一项（`pr`、`head_ref`、
`head_sha`、`merge_commit`、`merged_at`、`head_ref_deleted_at`、`deletion_before`、`raw_sha256`），History 正文另写一份叙述；保留后
登记的行写入派生值并改为 `released`（`method: platform_query`）。`--closeout` 要求列举出的每个已合并承载 PR 在 `carrier_history`
中有一项且与查询一致（open 的承载 PR 不计入），缺项或不一致报 `ledger_drift`。Assignment closeout PR 无法写入自身的合并后事实，
它在合并前于 `carrier_history` 末尾写一项终止项（只含 `pr`、`head_ref` 与 `closeout_carrier: true`）；终止项至多 1 项且在末尾，
有终止项时 `lifecycle` 必须为 `closed`，且终止项必须是 closeout PR 本身（合并前是前缀下唯一 open 的承载 PR，合并后是 `merged_at`
最晚的已合并承载 PR，`head_ref` 一致）；任一不符报 `ledger_drift`。

**可测性（`w-doc-1`）：** `--timeliness` 读取 `pr_merge`（带 `pr` 与 `head_ref`）与 `branch_absent`（带 `pr`、`head_ref` 与 `at`）
事件，T2 违约报 `branch_lingering`，T3 违约报 `reconcile_overdue`；`branch_absent` 缺字段或早于对应的 `pr_merge` 时报
`observation_input_invalid`（退出 2），不当作已删除；带 `exception_class` 的 `pr_merge`（例外名单 PR）没有 T2/T3 条目。
`--reconcile --discover-prefix` 对前缀内存在而未登记的 ref 查 `pulls?head=<o>:<ref>&state=open`：恰好 1 条 open PR 且其
`head.sha` 等于该 ref 的 sha 时为 `open_pr_head`（信息项），否则 `resource_unregistered`，查询失败退出 2。

**允许单独开 docs PR 的例外名单（`w-doc-1`）。** 只有以下 4 类可以开不含工作改动的 PR：

1. Assignment closeout（定稿：把派生事实写入，行改为终态，`lifecycle` 改为 `closed`）。
2. Human Decision 原字节落库，而且当时没有对应的工作 PR 可以携带（例如明确拒绝或延后某阶段）。
3. 期限违约（T5）记录。
4. 安全事件记录。

已关闭 Assignment 的追加更正随该阶段的工作 PR 落库，不单列一类。每个例外 PR 都适用
[`kos-2.1-operational-maturity.md`](kos-2.1-operational-maturity.md) 的非递归收尾：分支不登记，在合并时删除，不引出新的记录义务。
`w-doc-1` 下，例外 PR 的 head 分支也必须在 `carrier_prefix` 之下，这样它们都在承载 PR 的列举中（第 1 类的终止项依赖这一点）。
除这 4 类以外，记录 PR 一律视为违规；这由合并前的只读核对与阶段 closeout 的区间核对（文本审阅）发现，交 Human，不由工具判定。

## 六、L-02 环境租约

### 6.1 Assignment environment reservation

Assignment 以 `extensions["kos.environment-reservation"]` 声明所需环境（kind、数量、模式、所需 lease 的种类与最长持有时间）。reservation
只是声明，不是授权，也不创建 lease。

### 6.2 Authorization 绑定

对共享环境的破坏性或会改变状态的操作，授权动作是 `environment_lease_op`（不复用 `cleanup_task_resources` 或其他既有动作）。结构化 `scope` 只在
[`environment-op-authorization.json`](environment-op-authorization.json) 写一次：`action`、`operations`、`resources`、`exclude`（`{operation, resource}`）、`lease_id`。
Human 于 2026-12-11 采纳该形状。自由文本不可判定，拒绝，且不会被解析成这个对象。排除项压过包含项。记录的 `action` 必须是该动作，`target` 必须是正在操作的 `resource_id`，`issuer_role` 必须等于调用方给出的 `--issuer-role`，`scope.lease_id` 与租约的 `resource_id` 必须对上正在生效的租约。缺字段或对不上就拒绝。不新增 `kos.environment-lease` 正式 binding kind。映射表本身不能把操作改成允许。只读的 `inspect` 不走允许路径。

### 6.3 Host-local lease 文件

- **位置：** `~/.kos/leases/<kind>/<lease_id>.json`（`--lease-root` 可覆盖）；schema `kos-lease-file-v1`；未知 `version`、不合
  schema、超过 64 KiB、含非有限数值或 `lease_id` / `kind` 与文件位置不一致 → 拒绝（`lease_file_invalid`，退出 2）；
- **获取：** 在 per-kind 锁下先扫描冲突再以排他创建写入，不覆盖既有文件；`exclusive` 与任何 lease 互斥，`shared-read` 可共存；
  过期 lease 不会被获取隐式回收；
- **TTL 与心跳：** `ttl_seconds ∈ [60, 3600]`，缺省 900；心跳间隔 ≤ `ttl_seconds / 3`；`expires_at = heartbeat_at + ttl_seconds`；
  只由 owner 续约（owner 元组全等），过期后不能续约（`lease_not_owner` 等）；
- **owner 身份：** owner 元组 = host、boot 标识、pid 与进程启动时间。host 不同或探针缺失为 `unknown`；boot 标识不同或 pid 不存在、
  启动时间不同为 `absent`；`unknown` 时不回收（`lease_owner_identity_unavailable`，退出 2）；
- **移交：** 原 owner 写 transfer offer，新 owner 以 receiver 确认原子接管；不等 TTL；移交事件写 `inherits_authorization: false`，
  不继承任何授权；
- **回收：** 通常仅当已过期且 owner 为 `absent`；时间异常的 lease 即使尚未到期，也必须确认 owner 为 `absent` 后才可回收。
  先写 `<lease_root>/<kind>/_reclaimed/<lease_id>.<UTC 时间>.json` 再删除；异常时间的默认回收理由为 `time_abnormal_owner_absent`；
- **时间异常（B10）：** `--clock-skew-seconds` 显式配置允许的时钟偏差，默认 300 秒。`acquired_at` / `heartbeat_at` 晚于
  `now + skew`，或 `expires_at` 晚于 `heartbeat_at + ttl_seconds + skew`，报 `lease_time_abnormal`（退出 2）。`status` 以
  `time_abnormal` 标出并给出诊断；`acquire` 不把异常 lease 当成普通冲突或空闲资源。容差仅用于既有文件分类，不放宽 renew /
  transfer / op 的严格 clock rollback；
- **审计：** acquire / 最后一次 renew / release / transfer / reclaim 事件以 `kos-workspace-reports-v1` 输出到 stdout，由记录 writer
  追加到 History 或 `evidence` 记录；`status` 只读，不创建目录；
- **base 环境只读：** base（golden）环境只能读取或克隆，不得 erase、delete 或用于测试启动；非租约资源不可操作
  （`erase_or_delete_base_device`、`operate_non_leased_resource`）。参考实现中只附带 fake adapter（`performed: false`）；
- **base 集合解析与失败语义（FIX-1 R2S6-01；FIX-2 R2F1-03 部分）：** 破坏性操作（`erase`、`delete`、`erase_clone`、`delete_clone`）与带
  `--assignment-id` 的任何操作，目标不在 `--base-env-id` 中时先解析 base 集合：`--base-env-id` 加上该 Assignment
  `extensions["kos.environment-reservation"]` 各 reservation 的 `base_env_id`。B08：Project Profile 顶层可选节
  `base_devices` 里显式列出的设备同样加入 base 集合（与 `--base-env-id`、reservation 的 `base_env_id` 取并集，只紧不松）。
  该节是显式列表制：没被点名的设备不是 base，绝不解释为「全部设备」；`base_devices: []` 是显式声明「本项目没有
  base 设备」，不是缺失；Profile 缺失、不可读或没有该节 → Profile 不贡献任何成员（回退上述 per-call 行为）；
  该节存在但不可解析（不是数组，或元素不是符合资源 id 规则的字符串）→ `profile_base_devices_invalid`
  （KOS3213，退出 2）fail-closed 拒绝，不回退。记录根取 `--records-root`（须为相对路径、在
  `--project-root` 之内，且在项目 Profile 列出 `record_envelopes.record_roots` 时为其一，否则用法错误 64）或 Profile 的
  `record_envelopes.record_roots`。无 `--assignment-id`、Profile 不可读或无 `record_roots`、记录加载出错、Assignment 不存在、无
  reservation 或 reservation 不可解释 → `record_unreadable`（退出 2）。任何 adapter 调用之前先完成判定：只要已有 `UNKNOWN`（退出 2）
  诊断，adapter 不被调用。B07：`boot` / `shutdown` / `install` / `test` 同样在调用 adapter 之前解析 base 集合；没有
  `--assignment-id` 时为 `record_unreadable`（退出 2），不调用 adapter，也不改 lease 文件。读操作（`inspect`、`clone`）
  仍不解析 base 集合（base 设备本来允许读取或克隆，且仍须持有 lease）。解析成功或因无 Assignment 而拒绝时，输出
  `base_set_provenance`：`rule`（`assignment_reservation_plus_cli`、`cli_base_env_id` 或 `unresolved_without_assignment`）、
  `assignment_id`、`cli_base_env_id`、`reservation_base_env_id`、`records_binding`、`profile_base_devices`
  （Profile `base_devices` 节贡献的成员；`null` 表示 Profile 未贡献任何成员，空数组表示显式声明无 base）。`records_binding` 为
  `working_tree_profile_roots` 时，集合来自工作区里已绑定的记录根，**不是**默认分支提交；绑定到默认分支提交仍未实现
  （第七节 R2F1-03）。

### 6.4 `lease_file_invalid` 的三种来源

`KOS3204` / `lease_file_invalid`（退出 2）有三种来源，各自以 `message` 前缀区分，前缀是约定接口（B09 / R2F1-05）：lease 文件本身不合
`kos-lease-file-v1`（`message` 以 `invalid lease file:` 开头，后接 schema 或语义错误列表）；时钟回拨（当前时刻早于文件中的时间，
状态无法安全判定，`message` 以 `clock rollback:` 开头，不写入任何文件）；工具内部异常（fail-closed 兜底，`message` 以
`internal error <异常类型名>:` 开头）。三者共用同一 token；专用 token 经 FIX-2 评估不新增（共同限定：不新增码），保持 `message`
前缀约定（见第七节 R2F1-05 行）。前缀全集即上述三项；`tests/test_kos_lease.py` 的 `B09LeaseInvalidPrefixTests` 固定每个来源的
前缀，并以 AST 守卫断言 `kos_lease.py` 中每个 `lease_file_invalid` 发射点都出自该全集。

### 6.5 威胁模型

owner 元组由调用方自报。**lease 是同一 uid 内进程之间的协作式约定，不是安全边界，也不是认证**：同一 uid 的进程可以冒用他人的
owner 元组。需要更强保证的环境须另行设计（例如每个 lease 一个不可猜测的 token，只交给持有者），不在本合同范围内。

### 6.6 已知限制（G-6）

- **未来时间的 lease（B10 已修复）：** 结构有效但 `acquired_at` / `heartbeat_at` 晚于 `now + 300 s`，或 `expires_at` 超出
  `heartbeat_at + ttl_seconds + 300 s` 的 lease，按专用 `lease_time_abnormal`（KOS3212，退出 2）报告并拒绝普通获取；
  300 秒是显式可配置的小幅主机时钟漂移容差（`--clock-skew-seconds`），不是变更命令回拨保护的宽限期。`status` 输出
  `time_abnormal`；确认 owner absent 后，`reclaim` 即使面对未到期异常 lease 也可回收并保留凭据，不需手改文件；
- **上级路径与持久性（B11 已修复）：** lease root / kind / `_reclaimed` 的上级路径检查、`op` 读 lease 的锁与
  `link` / `replace` 后的目录 `fsync` 已由 B11 补齐。

## 七、已知限制与解除禁令的前置条件

下表列出 R2 参考实现已知但未修复，或只部分修复的问题。FIX-2 已经合并。两项禁令仍然有效：对任何真实路径
执行 `kos-cleanup --apply`；任何真实 lease 或 adapter 操作。“前置条件”列写**明确前置条件**（解除该禁令前必须先修复）。
写“无”的行不是解除条件。即使前置条件全部满足，解除仍须 Human 另签授权：`--apply` 需逐行点名的 `cleanup_task_resources` AUTH
并先做 dry-run，真实 adapter 需另立 Decision。FIX-2 的合并与其后的只读复核都不解除这两项禁令。
行首编号用来对照既有复核记录。规范要求是表中的限制、前置条件与上面两项禁令。本表仍是规范正文。

非规范跟踪清单见 [Workspace 与 planning 已知限制待办](../docs/known-limitations-backlog.md)；处理限制时同步核对本表与清单。

| ID | 内容 | 承接方 | 前置条件 |
|---|---|---|---|
| R2F1-01 / R2S5-02 剩余部分 | `--trigger` / `--closeout` 只回显到 `bound_parameters`，不从记录推出也不 fail-closed；receipt 不记录 task_root / triggers / closeout / host（schema 字段属另行决定，FIX-2 第 3 节 X-3 否） | 已知限制（FIX-2 停止该项：从记录推出的 fail-closed 绑定使既有测试 `test_apply_exit_zero_when_every_due_row_releases` 失败（其 fixture Assignment 为 `active`），FIX-2 不得删改既有测试；承接：R5 或另立 Decision） | `--apply` 禁令（G-1）；**未满足**；R2S5-02 保持部分完成 |
| R2S5-04 | Profile 没有文件系统类型字段；只能用 `--fstype-deny` 在 CLI 收窄；adopter 在 Profile 中的收窄不会被读取 | 已知限制（FIX-2 第 3 节 X-1 否，不改 Profile schema；承接：R5） | `--apply` 禁令（G-1）；**未满足**，R2 内不能以“已修复”满足，只能由 Human 另行接受为残余 |
| R2F1-02 | clone 守卫的三种绕过：过期的 remote-tracking 引用使未推送提交被当作已推送；只被本地 tag 或其他 ref 引用的提交不在检查范围；子模块的 ignore 设置隐藏修改与未推送提交；另 git 继承 `GIT_*` 环境变量 | 部分修复（FIX-2）：tag / notes 等非远端 ref 可达的提交计入未推送检查，两个 `git status` 探针带 `--ignore-submodules=none`，`kos-cleanup` 与 `kos-ledger-check` 的 git 子进程不继承 `GIT_*`（第 3.2 节）。未修：以 `ls-remote` 核对过期 remote-tracking、逐个子模块递归核对未推送提交（任一新探针都使既有测试 `test_fix1_clone_rows_require_clean_git_state` 的 fake git 序列失败，FIX-2 停止）；承接：已知限制（R5） | `--apply` 禁令（G-2）；**未满足** |
| R2S5-09 残余窗口 | 身份比对与逐项删除之间仍有极短窗口；目录情形只能删空目录。B04 已实测并以测试固定（`tests/test_kos_cleanup.py` 的 `B04IdentityWindowTests`）：删除前 re-lstat 匹配即记录 `identity_check`，无法记录即 `record_unreadable` 拒绝删除；最终身份检查到按名 unlink / rmdir 之间的替换不再被复核——窗口内换入的替换物会被删除而记录仍是旧身份（目录换入空目录时同理，属有界残余）。决定：继续接受该有记录、有界的残余；不加锁、不声称原子性（POSIX 无按 inode 的 unlink） | 已知限制（B04 已实现记录与拒绝语义） | 无（可接受） |
| R2S5-06 | 非特权账户下路径行的 `--apply` 一定 `tool_unavailable` | 已知限制（第 3.3 节：closeout 方式由 Human 事先决定） | 无（但 closeout 的路径行受 `--apply` 禁令约束） |
| S6-Q-04 | 在 overlay 等联合文件系统上，同一目录树的 `st_dev` 可能不一致，挂载守卫会误判为外部挂载（fail-closed 的误报） | 已知限制 | 无（误报只会拒绝） |
| R2F1-03 / FIX1-Q-04 | 不带 `--assignment-id` 时，持有 lease 的调用方可对 base 设备执行非破坏性操作；base 集合来自操作者选择的记录根，伪造记录可改变 base 集合 | 部分修复（FIX-2 + B07）：`--records-root` 须为相对路径、在 `--project-root` 之内，且在 Profile 列出 `record_roots` 时为其一，否则用法错误（64）；任何 adapter 调用之前先判定，有 `UNKNOWN` 诊断即不调用。B07：不带 `--assignment-id` 的 boot / shutdown / install / test 改为 `record_unreadable`（退出 2），并写入 `base_set_provenance`（第 6.3 节）。未修：记录根未绑定到默认分支提交（`records_binding` 仍是 `working_tree_profile_roots`）；承接：已知限制（R5） | 真实 adapter 禁令（G-2）；**未满足**（默认分支绑定仍缺） |
| R2S6-01 Profile 部分 | Profile 没有 base 设备字段（无法在 Profile 集中声明哪些设备是租约操作的 base 候选） | 已修复（B08）：Profile 顶层可选 `base_devices` 节（第 6.3 节）——显式列表制，未被点名的设备不是 base；Profile 缺失或无该节则回退 per-call 行为，该节不可解析则以 KOS3213 fail-closed 拒绝 | 无（base 集合的解析见上一行） |
| R2F1-05 | `lease_file_invalid` 的三种来源共用 token（第 6.4 节） | 已评估（FIX-2）：不新增码（共同限定），保持 `message` 前缀约定；评估见 R2 实施证据 FIX-2 节；承接：已知限制（R5） | 无 |
| R2S6-03 / R2S6-05 | B10 未来时间 lease 已修复（第 6.3 / 6.6 节）：超容差的未来时间 / 异常远期到期报 KOS3212，可经 status 识别、owner absent 后经 reclaim 回收；owner present / unknown 仍拒绝，时钟回拨仍走 KOS3204。B11 上级 symlink、`op` 无锁、无目录 fsync 已修复 | 已修复（B10 / B11） | 无 |
| R2S6-04 / S6-Q-06 | lease 不是安全边界（第 6.5 节） | 已知限制 | 无 |
| `op` 绑定 | 状态变更的 `kos-lease op` 按 [environment-op-authorization.json](environment-op-authorization.json) 的结构化 scope 放行或拒绝（第 6.2 节）。正式 `kos.environment-lease` binding kind 仍不引入 | 已按 2026-12-11 的 Human 决定采纳 scope；映射表本身仍不能放行 | 无 |
| FIX1-Q-01 | Quality lane 的独立变异中有 20 个有意义的存活（cleanup 9、lease 6、`kos-ledger-check` 4、`kos-plan-check` 1） | FIX-2 已补测试：按 FIX-2 合并前提交的 git-archive 副本复现，19 个被杀死。QK14 是 CLI 不可达的防御检查（schema 要求 `pr_ref.number` 为 ≥ 1 的整数，非整数先报 `extension_schema_invalid`，调用点的整数检查不可达，有用例锁住）。“已满足”的来源是 Assignment History 2026-10-08 的 R2F2-06 (1)，以及 [`docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md`](../docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md) 第 2.2 节的 Quality 复跑。见 R2 实施证据 FIX-2 节。该来源仍受 `--apply` 禁令约束 | 清理工具相关的 9 个存活变异须已杀死（含 QB4c、QH6）方可解除 `--apply` 禁令：**已满足**（来源见本行；禁令仍受本表其他未满足行约束）；QL14、QL15 等 lease 项为解除真实 adapter 禁令的前置条件：**已满足**（禁令仍受本表其他行约束，且须 Human 另签授权） |
| FIX1-Q-07 / G-5 | T0 “只可更正一次”无工具检查；`--registration` 不报告分支内的多次改写（第五节） | 已修复（FIX-2）：`--registration --branch` 输出 `branch_rewrites`（每次 `created_at` / `created_at_source` 改变，`t0_correction` / `rewrite`），只报不拦、无新 token；人工核对仍为权威 | 无 |
| R2F1-06 / FIX1-Q-03 | allowlist 步骤行的 `authorization_ref`、“测试只插入”“allowlist 只加一行”、`kos-sim` token 守卫的覆盖 | 部分修复（FIX-2）：步骤行与补充条目的 `authorization_ref` 经 A-01 解析（失败为既有 `authorization_*` token，exit 2）；token 守卫按实际发出的 token 核对（4 个转发 token，见登记表第 2 节）。“测试只插入”“allowlist 只加一行”仍靠人工核对（已知限制） | 无 |
| R2S5-08 | AUTH 生命周期迁移（标 `consumed` / `superseded`）的规则见 [`planning-lifecycle.md`](planning-lifecycle.md) 第五节 | 已修复（FIX-2）：`--assignment-diff` 对 AUTH 文件做字段级核对，允许的迁移通过，其余仍报 `path_outside_allowlist` | 无 |
| `--consistency` 与早期行 | `--consistency` 不复查合同发布前已释放、无 `pr_ref` 的早期行 | 已知限制 | 无 |
| R2S4-05 共享库部分 | `kos_workspace.py` 的记录 fence 提取曾用正则，与 `kos_validate` 对未闭合、多个或嵌套 fence 的处理不一致 | 已修复（FIX-2）：共享库公开的逐行抽取函数，与 `kos_validate` 对照测试 | 无 |
| R2F1-08 | `kos_ledger_check.py` 曾调用冻结模块 `kos_validate` 的私有函数 `_extract_record` | 已修复（FIX-2）：改用共享库公开函数，加签名 guard 测试 | 无 |
| R2S3-03 | 谓词 3 的响应体在辅助输出的 `observed` 中以规范化 JSON 文本（键排序）保存，不是平台返回的原始字节。按 Human 裁定 (b)（Human 2026-10-03 15:48 +08:00 裁定，[`human-seen/2026-10-03-1528-S7-premerge-rulings.md`](../docs/product-decisions/human-seen/2026-10-03-1528-S7-premerge-rulings.md)），合同以此现状为准 | 已补（FIX-2）：实时观察时 `observed` 另写各 GET 原始响应体（`gh api --include` 头部之后的 UTF-8 文本）的 SHA-256（`*_body_raw_sha256` 与 `raw_body_sha256_basis`）；注入观察写 `raw_body_sha256: "unavailable: …"`，不伪造 | 无 |
| KOS3517 / KOS3527 | 见登记表第 2 节附注 | KOS3527：已修复（FIX-2，退出映射 0 → 2，保留码与 token）；KOS3517：FIX-2 评估后保持退出 1（改为 2 会改变既有测试的总退出码），已知限制（R2S3-06 / R2S4-06）；B16 起 `tool_unavailable` 诊断以 `message` 前缀 `probe unavailable:` 区分，退出码不变 | 无 |

**两项禁令的状态（FIX-2 已合并；合并后的只读复核已经完成，复核本身不解除任何禁令）：** 两项禁令均**持续有效**。`--apply` 禁令的前置条件中，清理工具相关的 9 个有意义存活变异已满足（来源见本表清理工具变异那一行）；从记录推出并 fail-closed、Profile 没有文件系统类型字段、以及 clone 守卫不以 `ls-remote` 核对过期的 remote-tracking 引用，仍未满足。真实 adapter 禁令的前置条件中，lease 相关存活变异已满足；B07 已让不带 `--assignment-id` 的 boot / shutdown / install / test 在 adapter 之前拒绝，但记录根仍未绑定到默认分支提交。即使全部满足，解除仍须 Human 另签授权（见上文）。

## 八、人工核对

记录版本为 `"1.0-proposed"` 的 Assignment，工具输出只是辅助证据（`non_authoritative: true`）；删除、merge 与登记规则以该
Assignment phase doc 中的人工核对清单为权威依据，二者不一致即停止。T0 “只可更正一次”仍只报不拦。AUTH 生命周期迁移（见
[`planning-lifecycle.md`](planning-lifecycle.md) 第五节）中，允许的字段迁移由 `kos-plan-check --assignment-diff` 放行，其余仍报
`path_outside_allowlist`。allowlist 的“只追加”约束仍只能人工核对。

## 附录 A：平台示例（non-normative）

以下示例只说明一种平台上的做法，不是合同的一部分。

- **规则集功能不可用（某托管平台）：** 对私有、个人所有的仓库，`GET repos/<owner>/<repo>/rules/branches/<b>` 返回 HTTP 403，
  `message` 为 “Upgrade to GitHub Pro or make this repository public to enable this feature.”。参考实现中的常量为
  `RULESET_UNAVAILABLE_MESSAGE`；仓库转为公开、转入组织或端点返回 200 时该规则失效；
- **仓库活动记录：** `GET repos/<owner>/<repo>/activity?activity_type=branch_deletion&ref=refs/heads/<b>` 的记录含 `before` 与
  `timestamp`；PR 的 `head_ref_deleted` 事件只证明删除发生，不含 SHA；
- **打开文件探针：** Linux 扫描 `/proc/*/fd`（需每个 `/proc/<pid>/fd` 可读，通常需要 root）；macOS 用
  `lsof -n -P -F pn +D <target>`（需 euid 0；退出 1 只有在 stdout 与 stderr 均为空时视为无匹配）；
- **owner 身份探针：** Linux 取 `/proc/<pid>/stat` 第 22 字段并结合 boot 时间与时钟频率、`/proc/sys/kernel/random/boot_id`；
  macOS 用 `ps -o lstart=` 与 `sysctl -n kern.boottime`；
- **文件系统类型：** allowlist 初值 Linux `ext4`、`xfs`、`btrfs`，macOS `apfs`、`hfs`；拒绝 `nfs*`、`smbfs`、`cifs`、`fuse*`、
  `overlay`、`tmpfs`、`devfs`、`autofs`；
- **移动开发环境：** 设备模拟器类 lease 的 kind 可登记为 `simulator`；平台专有的设备标识、构建工具参数与派生数据目录只出现在
  adopter 的 Profile 与 adapter 中，不进入本合同；
- **临时目录：** 例如 macOS 的 `/private/tmp` 与 Linux 的 `/tmp` 可能被系统清空，不得存放证据。

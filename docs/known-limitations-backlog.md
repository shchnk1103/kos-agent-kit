# Workspace 与 planning 已知限制待办

本页是跟踪清单，不是合同、授权或修复决定。状态为「待」表示来源所述限制仍需处理或明确接受；优先级只是建议。合同原文及其禁令仍是权威，处理完成时应同时核对并更新对应来源和本页，记录证据与决定，避免两处漂移。真实路径 `kos-cleanup --apply` 和真实 lease / adapter 操作的禁令及额外授权要求仍以资源合同第七节为准。

范围逐项说明：L-01、L-02、F-01 合同由 adopter 选择采用；这里的工具限制仅在对应工具或模式被调用时出现。涉及试点记录的条目只针对所述记录；不由此推断其他 validator 或项目的默认行为。

## 待处理

### B01 — 清理触发条件与 receipt

- 状态：实现待复核。receipt 按 Human 批准的最小字段集实现：`trigger`（封闭集合 assignment_close / handoff / phase_exit / pr_merge 中的恰好一个，经 `--receipt-trigger` 提供）、`evidence`（`--evidence` 指向的文件 + `--evidence-sha256` 声明的哈希，哈希与文件实际内容必须一致，无默认填充）、`scope_hash`（`--scope-hash`）。任一缺失、`trigger` 不在封闭集合、或证据哈希与文件不符时，apply 在删除任何内容之前拒绝（`record_unreadable`，exit 2，任务树逐字节不变），receipt 不产出且 `receipt_status.missing` 列出缺口。可重复的 `--trigger`（行级 release_trigger 绑定）保持原语义不变。仍未实现：从记录推导触发条件并 fail-closed 绑定（B01 原始缺口），receipt 仍缺 task root、closeout 与 host 字段——这些属于合同 §3.1 / §7 的剩余决定，仍待 Human。
- 来源：[资源合同 §7 R2F1-01 / R2S5-02](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，另见 §3.1；receipt schema 字段另待决定。
- 影响及对象：触发条件不能由工具可靠绑定，审计信息不完整；`kos-cleanup`、workspace reports schema。
- 待 Human 决定的精确缺口：`assignment_close` / `--closeout` 表示 reviewed 之后的 closeout 已开始，但现有 lifecycle 的 `reviewed` 本身不能证明该事件；需指定可验证的记录、字段及其与 Assignment 的绑定。`handoff`、`phase_exit` 亦需指定事件记录及绑定方式；`pr_merge` 需明确本地 `pr_ref` 是否足以证明合并、缺失时如何获取权威观察。不得把操作者参数当成证据。
- receipt 缺口：现有 `cleanup_receipt` schema 禁止额外字段，且合同 §3.1 要求 `bound_parameters`，但 schema 未定义该字段；需决定 host、task root、triggers、closeout 及核验依据的字段、必填性与兼容策略。新拒绝码须按登记表同步登记，具体码和语义亦需确定。
- 验证：`tests/test_kos_cleanup.py::CleanupFix1Tests.test_b01_receipt_fields_are_required_and_checked` 覆盖合法 receipt（schema + validator 双重校验）、trigger 越集合、evidence 缺失 / 哈希不匹配 / 文件不可读、scope_hash 缺失，每个拒绝用例断言诊断码、exit 2、无 receipt 且任务树不变；既有 apply 用例经 `Env.argv(receipt=True)` 默认携带合法 receipt 字段。仅使用临时 fixture；真实 --apply 禁令未动。
- 范围：显式调用清理工具时；适用 opt-in L-01，默认 dry-run，真实 apply 仍被禁用。
- 优先级：P1；这是解除 apply 禁令的未满足前置条件。

### B02 — Profile 的文件系统收窄

- 状态：实现待复核。Human 已批准 Profile 增加 `filesystem` 块（`allowed_roots` 与 `deny`，均为绝对路径）。比较前先规范化（折叠 `.` / `..` 并解析符号链接）；目标不在任一允许根内、经符号链接逃逸、或落在 `deny` 内都拒绝，`deny` 优先于允许根。块存在但不可解析时，任何触及文件系统的清理一律拒绝；块整体缺失则不加这层收窄。文件系统类型的固定允许集合与 `--fstype-deny` 维持原样，只能收窄不能扩大。
- 证据：`schemas/project-profile-v2.schema.json` 的 `filesystem`，`scripts/kos_validate.py` 的 `PROFILE_KEYS`，`scripts/kos_workspace.py` 的 `profile_filesystem`，`scripts/kos_cleanup.py` 的 `filesystem_scope`。`tests/test_kos_cleanup.py::GuardTests.test_filesystem_scope_narrowing` 钉住允许根外、符号链接逃逸、`deny` 优先、不可解析块拒绝、缺失块不收窄与合法放行，并核对拒绝时磁盘无变化。真实 `--apply` 禁令未动。
- 来源：[资源合同 §7 R2S5-04](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§3.2。
- 影响及对象：只能用 `--fstype-deny` 收窄；Project Profile schema、`kos-cleanup`。
- 验证：若字段经批准引入，测试 Profile 收窄被读取且不能扩大固定下限。
- 范围：显式使用清理工具及相关 Profile 时；L-01 为 opt-in。
- 优先级：P1；这是解除 apply 禁令的未满足前置条件，或须由 Human 接受残余。

### B03 — clone 的远端与子模块检查

- 状态：实现待复核。clone 守卫核对远端追踪引用与远端实际引用，并递归检查子模块未推送提交；无法可靠检查时拒绝。合同 §7 的前置条件状态仍为未满足，不能据此解除禁令。
- 来源：[资源合同 §7 R2F1-02](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§3.2。
- 影响及对象：可能漏掉未推送提交；`kos-cleanup` clone 守卫。
- 验证：`tests/test_kos_cleanup.py::CleanupFix1Tests.test_b03_remote_and_submodule_guards` 覆盖远端引用不一致、子模块未推送提交、stash、路径歧义、探针失败和合法模拟案例；仅使用临时 fixture。
- 范围：显式检查或清理 clone 行时；L-01 为 opt-in。
- 优先级：P1；真实 task 的 apply 禁令仍须另行解除。

### B04 — 删除前身份检查的残余窗口

- 状态：实现待复核（窗口已实测、已记录、已决定接受为有界残余；窗口本身在 POSIX 下不可用现有机制关闭）。限制：身份比对与逐项删除之间仍有短窗口，目录只能删除空目录。
- 来源：[资源合同 §7 R2S5-09](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§3.2。
- 影响及对象：删除期间对象可能变化，非空目录不能按该方式删除；`kos-cleanup`。
- 实现与实测窗口（R2S5-09 / B04）：路径行在删除前重新 `lstat` 并与盘点身份比较，匹配后把观测（`check=pre_delete_lstat`、`result=matched`、`identity={st_dev, st_ino}`）写入该行的 `identity_check` 记录，随 executed_rows 与 cleanup receipt 落盘；观测无法记录时拒绝删除（`record_unreadable`，exit 2，目标保留），不发明新码。比较后的删除是按名 `unlink`/`rmdir`：最终检查与按名删除之间没有 POSIX 可用的按 inode 删除，记录只证明检查时刻的身份，不使两次系统调用原子——替换发生在最终检查之后时，替换物会被删除，而 receipt 保留的仍是检查时刻的旧身份（用于事后归因）。目录分支经 `O_NOFOLLOW` 打开并 `fstat` 比对后经描述符清空、按名 `rmdir`：`rmdir` 只能删空目录，最终检查到 `rmdir` 之间换入空目录仍会被删（有界）；`_empty_dir` 对子目录有打开前后身份比较，普通子文件按名 unlink 无独立复核。branch 行不经此路径：SHA 比较与 `update-ref -d` 在 Git ref 锁内完成。
- 决定：继续接受该有记录、有界的残余窗口；不添加伪锁、不声称原子性，合同 §7 R2S5-09 的前置条件状态不变。
- 验证：`tests/test_kos_cleanup.py::B04IdentityWindowTests` 六个用例——匹配即记录且随后删除；删除前替换被拒（无 matched 记录、替换物保留）；记录失败即拒绝且目标保留；以测试 seam 固定文件「最终检查→unlink」窗口的真实行为（替换物被删、记录仍是旧身份）及其边界（最终检查可见的替换被拒）；以 `before_rmdir` seam 固定目录「最终检查→rmdir」窗口（换入空目录被删）。窗口测试用真实身份（真实 `st_dev`/`st_ino`），未来任何扩大窗口的改动会使其失败。仅使用临时 fixture；真实 `--apply` 禁令未动。
- 范围：显式执行清理路径行时；L-01 为 opt-in，真实 apply 仍被禁用。
- 优先级：P2；残余已按 Human 要求显式记录并决定接受，仍保留跟踪。

### B05 — 非特权路径清理

- 状态：待。限制：非特权账户下路径行的 `--apply` 返回 `tool_unavailable`。
- 来源：[资源合同 §7 R2S5-06](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§3.3。
- 影响及对象：无法确认全局打开文件时无法自动清理；`kos-cleanup` 打开文件探针。
- 验证：在权限不足及全局可见两种环境验证拒绝与探针结果；人工替代方案须有等价 receipt。
- 范围：显式对路径行执行 apply 时；L-01 为 opt-in。
- 优先级：P3；这是 fail-closed 的预期边界，合同已有人工 closeout 方案，不应放宽探针。

### B06 — 联合文件系统误报

- 状态：待。限制：overlay 等联合文件系统同一目录树的 `st_dev` 可不一致。
- 来源：[资源合同 §7 S6-Q-04](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§3.2。
- 影响及对象：挂载守卫可能误判为外部挂载而拒绝；`kos-cleanup`。
- 验证：在代表性联合文件系统构造不同设备号，验证诊断；任何改进仍须拒绝真实外部挂载。
- 范围：调用清理挂载守卫时；L-01 为 opt-in。
- 优先级：P3；误报会拒绝而非放行，且合同默认拒绝 overlay 类型。

### B07 — base 集合来源与无 Assignment 操作

- 状态：部分。已关闭：不带 `--assignment-id` 的 boot / shutdown / install / test 在调用 adapter 之前拒绝（`record_unreadable`，退出 2），lease 文件不改。解析结果写入 `base_set_provenance`（`rule`、`assignment_id`、`cli_base_env_id`、`reservation_base_env_id`、`records_binding`），合同 §6.3 指向该字段。仍开：记录根未绑定默认分支提交；`records_binding` 为 `working_tree_profile_roots` 或 `not_consulted`，工作区里的记录仍可改变集合。要关上这一半，须另有决定：base 集合只从默认分支提交中的记录根读取，工作区改动不算数；在此之前不实现。
- 来源：[资源合同 §7 R2F1-03 / FIX1-Q-04](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§6.3。
- 影响及对象：无 Assignment 的非读操作不再打到 base 设备；伪造或改写工作区记录仍可改变已解析的集合；`kos-sim` / `kos-lease` helper。
- 验证：`tests/test_kos_lease.py` 的 `BaseSetB07Tests`（四种操作各一条拒绝、Assignment 支撑的非 base clone 仍到达授权门、CLI 来源单独成规则）。伪造记录根仍由 FIX-2 的用法错误（64）覆盖。
- 范围：显式调用相关 lease helper 操作时；L-02 为 opt-in，真实 adapter 操作仍被禁用。
- 优先级：P1；默认分支绑定仍是解除真实 adapter 禁令的未满足前置条件。

### B08 — Profile 缺少 base 设备字段

- 状态：已实现（B08）。Profile 增加顶层可选节 `base_devices`（纯字符串数组，元素是符合资源 id 规则的设备/资源 id）。显式列表制：只有被点名的设备才是 base，没被点名的一律不是，绝不解释为「全部设备」。四态语义：Profile 缺失或没有该节 → Profile 不贡献任何成员，回退现行 per-call 行为（`--base-env-id` + Assignment reservation）；`base_devices: []` → 显式声明「本项目没有 base 设备」，不是缺失；该节存在但不可解析（不是数组，或元素不是合法资源 id 字符串）→ 新诊断码 KOS3213 `profile_base_devices_invalid`（退出 2）fail-closed 拒绝，不回退、不当成「没有 base」。Profile 与 per-call 合并取并集，只紧不松。字段采用资源 ID 规则，允许混合大小写及横杠。
- 证据：`schemas/project-profile-v2.schema.json` 的 `base_devices`，`scripts/kos_validate.py` 的 `PROFILE_KEYS`，`scripts/kos_workspace.py` 的 `profile_base_devices`，`scripts/kos_lease.py` 的 `base_set` 与 `base_set_provenance`。provenance 新增 `profile_base_devices` 字段：`null` 表示 Profile 未贡献任何成员，空数组表示显式声明无 base。
- 来源：[资源合同 §7 R2S6-01 Profile 部分](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§6.3。
- 影响及对象：仍不能通过 Profile 声明 base 集合（修复前）；Project Profile schema 与 lease helper，集合解析的独立问题见 B07。
- 验证：`tests/test_kos_lease.py` 的 Profile base 设备用例覆盖：有效节 admit bases、空节是声明而非缺失、缺节回退并记未贡献、坏节以专用码拒绝、Profile 与 per-call 合并取并集。
- 范围：使用 L-02 Profile 与 lease helper 时；L-02 为 opt-in。
- 优先级：P2；影响集中配置，合同未列为解除禁令的独立前置条件。

### B09 — lease 错误共用诊断码

- 状态：部分。已关闭：三种来源的 `message` 前缀成为约定接口并写入登记表（B09）：lease 文件不合规以 `invalid lease file:` 开头（原先是无前缀的裸错误列表，不可区分）；时钟回拨以 `clock rollback:` 开头；内部异常以 `internal error <类型>:` 开头（后两者原有前缀由常量固定）。`tests/test_kos_lease.py` 的 `B09LeaseInvalidPrefixTests` 逐来源断言精确前缀，并以 AST 守卫覆盖全部发射点（每处 message 必须出自文档化前缀全集）。仍开（须合同决定）：新增专用诊断码（独立的 `lease_file_invalid` 拆分码）——FIX-2 已按共同限定评估为不新增码（R2F1-05）；在决定改变之前，前缀是唯一区分手段，新码须先经合同要求的决定并验证兼容性。
- 来源：[资源合同 §7 R2F1-05](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§6.4。
- 影响及对象：调用方现可靠文档化前缀区分三种原因，不再依赖偶然格式；`kos-lease` 及诊断登记表。
- 验证：`tests/test_kos_lease.py` 的 `B09LeaseInvalidPrefixTests`（renew / release / reclaim / accept-transfer / op / status / acquire 各路径上的 `invalid lease file:` 前缀；回拨与内部异常前缀；前缀常量与登记表 KOS3204 行一致；AST 完备性守卫）。
- 范围：调用 lease 工具时；L-02 为 opt-in。
- 优先级：P2；可区分性已交付；专用新码仍受 FIX-2 共同限定约束。

### B10 — 未来时间的 lease

- 状态：实现待复核。正常 acquire 只采用探针时钟，TTL 限为 60–3600 秒，不接受外部传入的时间戳；既有结构合法但时间异常的 lease 现在明确报 `lease_time_abnormal`（KOS3212，退出 2），不再仅显示普通冲突。`acquired_at` / `heartbeat_at` 晚于 `now + --clock-skew-seconds`，或 `expires_at` 晚于 `heartbeat_at + ttl_seconds + skew`，即拒绝普通获取；`status` 另以 `time_abnormal: true` 标出。默认容差 300 秒，沿用合同 §6.6 的小幅主机时钟漂移建议，显式可配置；它不放宽 renew / transfer / op 的严格时钟回拨拒绝。
- 来源：[资源合同 §7 R2S6-03 / R2S6-05](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§6.3、§6.6。
- 影响及对象：异常 lease 不再静默无限占用资源；`kos-lease`、诊断登记表。恢复路径是 `status` 识别异常 → 确认 owner 已不存在 → `reclaim`：即使 lease 尚未到期也可回收，先写默认理由为 `time_abnormal_owner_absent` 的 reclaim record，再删除 lease 并发事件，无需手改文件。
- 仍待 Human / 操作者决定：owner 存活时不能回收（`lease_not_reclaimable`），owner 身份不可观察时 fail-closed（`lease_owner_identity_unavailable`）；异常时间本身不构成强制回收授权。lease schema 的跨字段等式仍要求 `expires_at = heartbeat_at + ttl_seconds`，因此不能直接以不符合 schema 的远未来 expiry 作为测试 fixture；通过合法文件配合 fake clock 覆盖获取时间、心跳时间及远期到期情形。
- 验证：`tests/test_kos_lease.py::B10LeaseTimeGuardTests` 使用临时 lease root 与 fake clock，覆盖超容差的未来获取时间 / 心跳、远期到期、300 秒内接受、显式缩窄容差、负容差拒绝、owner absent 后可回收，以及原 30 秒回拨拒绝不变。未修改 cleanup apply 禁令、B11 实现或授权映射。
- 范围：显式使用 lease 工具时；L-02 为 opt-in，真实 lease / adapter 操作仍被禁用。
- 优先级：P2；原异常占用已有工具内恢复路径，owner 身份与存活判定仍需人工确认。

### B11 — lease 路径、并发与持久性

- 状态：待。限制：lease 不检查上级路径 symlink，`op` 读 lease 无锁，link / replace 后不对目录 fsync。
- 来源：[资源合同 §7 R2S6-03 / R2S6-05](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§6.6。
- 影响及对象：路径、并发读取和崩溃持久性缺少这些保证；`kos-lease`。
- 验证：分别测试上级 symlink、并发 op 与状态变更，并以适用平台的故障注入验证目录持久性。
- 范围：显式使用 lease 工具时；L-02 为 opt-in。
- 优先级：P2；涉及租约状态可靠性，但不是表列解除禁令的前置条件。

### B12 — lease 的协作边界

- 状态：待（设计边界）。限制：owner 元组由调用方自报，同 uid 的进程可冒用，lease 不是认证或安全边界。
- 来源：[资源合同 §7 R2S6-04 / S6-Q-06](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§6.5。
- 影响及对象：不能用 lease 抵御同 uid 恶意进程；`kos-lease` 和 lease 文件 schema。
- 验证：复现相同 uid 冒用；若另行设计认证，验证凭证不可由未持有者使用并明确新威胁模型。
- 范围：使用 L-02 lease 的环境；合同为 opt-in，更强保证明确不在现合同范围。
- 优先级：P3；这是明确的协作式设计选择，任何增强需另行设计。

### B13 — op 未检查 AUTH 绑定

- 状态：部分。限制：状态变更的 `kos-lease op` 只在一份 `environment_lease_op` 授权的结构化 `scope` 对上动作、目标、签发人、操作、资源与租约时才调用适配器；否则拒绝。自由文本仍不可判定并拒绝。映射表不能把任何操作改成允许。`kos.environment-lease` 正式 binding kind 仍未引入，租约绑定写在 scope 对象里。只读的 `inspect` 不走允许路径。
- 来源：[环境操作授权映射](../ops/environment-op-authorization.json)（schema 只写这一处）；[资源合同 §7 op 绑定](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§6.2。结构化 scope 由 Human 于 2026-12-11 决定采纳。
- 影响及对象：正确范围的授权可以放行对应操作；缺字段、排除项、租约号或资源对不上则拒绝。对象是 `kos-lease` 与授权记录的 `scope`。
- 验证：每个状态变更操作有一条正向用例（适配器被调用），以及缺操作、资源不在列表、排除项、租约号不符各一条拒绝。自由文本范围仍拒绝。无授权时租约文件不变。
- 范围：显式调用 `kos-lease op`；L-02 为 opt-in，真实操作仍被禁用。
- 优先级：P1；涉及状态变更操作的授权关联。

### B14 — 测试与 allowlist 的只追加约束

- 状态：部分。新增独立 diff 检查器及 CI 检查，识别部分测试、fixture 和 allowlist 的删除与断言改写；有疑义的测试代码改写只报告。历史 FIX-1 / FIX-2 的特定授权范围、结构化 step 条目数量与语义削弱仍须人工核对，不能将新检查视为完整执行原合同。范围、基线、例外标记及检测边界见 [检查说明](append-only-check.md)。
- 来源：[资源合同 §7 R2F1-06 / FIX1-Q-03](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)；[规划合同 §11 R2F1-06](../ops/planning-lifecycle.md#十一已知限制)。两处描述同一限制，合并跟踪。
- 影响及对象：违规修改可能只靠人工发现；`kos-plan-check --assignment-diff` 和 allowlist fixture。
- 验证：构造删除、改写及多行追加的 diff，并验证工具按经批准的约束识别；合法追加通过。
- 范围：显式使用相关修复批次 allowlist 检查时；F-01 为 opt-in，人工核对仍有效。
- 优先级：P2；影响受约束变更的自动核对。

### B15 — 早期已释放行的一致性

- 状态：待。限制：`--consistency` 不复查合同发布前已释放且无 `pr_ref` 的早期行。
- 来源：[资源合同 §7 `--consistency` 与早期行](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)，§2.1。
- 影响及对象：这部分历史行缺少该工具复查；`kos-ledger-check --consistency`、资源台账。
- 验证：用符合描述的历史行测试检查范围和明确报告，避免把缺失的历史证据当作已核实。
- 范围：显式使用一致性检查且记录包含这些早期行时；L-01 为 opt-in。
- 优先级：P3；仅影响特定历史记录。

### B16 — KOS3517 退出码

- 状态：部分完成（B16 标记已落地，退出码仍待 substantive 决定）。限制：`tool_unavailable` KOS3517 保持退出 1 而非 2。
- 来源：[资源合同 §7 KOS3517 / KOS3527](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)；[登记表 §2](../ops/contract-registry.md)。
- 影响及对象：调用方不能仅凭退出码将该探针不可用情况与其他退出 1 情况区分；`kos-cleanup`、`kos-ledger-check --registration`、诊断登记表。
- 验证：覆盖相关调用点及总退出码；若改变码，先取得登记表要求的 substantive 决定并验证兼容性。
- 范围：显式调用受影响工具路径时；不改变 validator 默认行为。
- 优先级：P3；FIX-2 已评估维持现状，调用点仍 fail-closed。
- B16 已落地部分（可区分性，不改退出码）：`tool_unavailable` 的诊断 `message` 一律以文档化前缀 `probe unavailable: ` 开头
  （常量 `kw.PREFIX_TOOL_UNAVAILABLE`，登记表的 KOS3517 行即约定接口，与 B09 的 lease 前缀同机制）；`kos-cleanup` 与
  `kos-ledger-check` 的全部 44 处发射点均已加此前缀，其他 exit-1 token 不带此前缀，退出码仍为 1，fail-closed 语义不变。
- 仍需 substantive 决定：把 `tool_unavailable` 的退出码由 1 改为 2（须依登记表第 6 节开新 Decision，并复核受影响调用的总退出码）。

### B17 — supplements 命名

- 状态：待。限制：`--assignment-diff` allowlist 中以 AUTH ID 为键的 `supplements` 有术语风险，键和字段尚未改名。
- 来源：[规划合同 §11 R2S4-04 / S4-Q-03](../ops/planning-lifecycle.md#十一已知限制)。
- 影响及对象：步骤补充路径容易被误认为补充授权；`kos-plan-check` 与 `tests/fixtures/kos_plan_r2_allowlist.json`。
- 验证：经决定改名后核对 fixture、调用者和兼容性，确认 A-01 检查仍有效。
- 范围：使用该 allowlist 与 `--assignment-diff` 时；F-01 为 opt-in。
- 优先级：P3；属于术语歧义，权威范围仍靠人工核对。

### B18 — 试点分步 AUTH 可达性

- 状态：部分完成（`kos-plan-check --lifecycle` 已从 envelope 遍历分步 AUTH 并逐条报告状态；validator 侧覆盖仍在范围外）。限制：validator 仍不解析 `kos.planning.authorization_history`，分步 AUTH 的记录缺失或状态不符目前只有 `--lifecycle` 能发现。
- 来源：[规划合同 §11 R2S4-08](../ops/planning-lifecycle.md#十一已知限制)，§3。
- 影响及对象：validator 不检查这些 AUTH 的状态；试点 Assignment、`kos.planning.authorization_history`、`kos-plan-check` 和 validator。
- 验证：按适用授权处理试点记录后，从 envelope 追踪每个分步 AUTH，并验证两个检查器的实际覆盖与未覆盖范围。
- 范围：仅所述试点记录；涉及 validator 对该记录的检查覆盖，不能概括为只有 opt-in 工具受影响。
- 优先级：P2；影响试点授权历史的机器可达性。
- B18 已落地部分（`--lifecycle` 遍历与 fail-closed 报告）：`--lifecycle` 报告新增 `authorization_history_coverage`，逐条列出
  `authorization_history` 声明的每个 AUTH（`found` / `actual_status` / `actual_consumption_state` / `coverage`）并给出
  `summary` 计数；记录缺失或 `action`/`status`/`consumption_state` 与声明值不符时，发 `authorization_history_unverifiable`
  （KOS3313，退出码 2，fail-closed），绝不静默当作已验证；声明在 envelope 任何槽位之外的 AUTH 列在 `unregistered_auths`，
  标注 `reachable_via: record_scan_only`，只报告不拦截。试点实跑：3 条分步 AUTH 全部 verified，1 条 live 槽位由 A-01 处理，
  7 条未注册 AUTH 列入报告，validator 与 `--lifecycle` 默认行为均未改变。
- 仍余项（超出本次范围）：validator 不解析 `authorization_history` 与 `kos.resource-ledger` 槽位，分步 AUTH 的机器核验目前
  只存在于 opt-in 的 `--lifecycle`；ledger 槽位的 AUTH 也不在 `--lifecycle` 的核验范围内。

### B19 — 被绑定文档的定义与 verdict

- 状态：待。限制：被绑定 plan 与设计正文尚未同步 verdict 映射和 substantive 定义。
- 来源：[规划合同 §11 第 22、23 项](../ops/planning-lifecycle.md#十一已知限制)，§4.1、§4.3。
- 影响及对象：阅读者须跨文档采用较严格解释；被绑定 plan、设计正文及其 Decision digest。
- 验证：各自下一次 substantive revision 时对照合同逐项核对并重新完成必要批准与绑定。
- 范围：所述被绑定文档及其采用的 F-01 流程；不涉及 validator 默认行为。
- 优先级：P3；合同已规定较严格者优先并明确延后时机。

### B20 — evidence-hold 归档流程实现

- 状态：归档复制已有参考实现；删除仍未实现，也仍被拒绝。`scripts/kos_evidence_archive.py` 默认 dry-run，`--apply` 需授权文件（`action` = `archive_evidence_hold` 且 `hold_id` 一致）。拒绝条件：无授权、路径越出记录集合、hash 与 hold 不符、归档目标（`.tar.gz` 或 manifest / `files.sha256` / `SHA256SUMS` / receipt）已存在。收据字段：`tool`、`mode`、`hold_id`、`host`、`source_root`、`archive_path`、`authorization_sha256`、`files`（path、sha256、bytes）、`file_count`、`byte_count`、`exclusions`、`archive_sha256`、`manifest_sha256`、`verified`、`originals_retained`、`created_at`。`verified` 只在重读归档和原件都与 hold 一致后为真。原件只复制，不删除。
- 来源：[资源合同 §3.4](../ops/workspace-resources.md#34-证据归档d-8)；表外补充。
- 影响及对象：清理工具仍一律拒绝 evidence-hold 原件；归档工具不代替该拒绝，也不代替删除所需的独立授权。
- 验证：`tests/test_kos_evidence_archive.py`（临时目录）：dry-run 不落盘、无授权的 `--apply` 拒绝、hash 不符拒绝、目标已存在拒绝、干净一次写出可复核的收据。
- 范围：采用 L-01 且处理 evidence-hold 原件时；真实删除仍须独立授权和遵守现有禁令。
- 优先级：P2；复制步骤已有参考工具，删除仍不在任何预授权内。

### B21 — 远端删除残余竞态

- 状态：部分缓解。`pr_flow.py land` 的远端删除尝试后重新查询，记录已消失、仍存在、删除命令失败或查询不可用；查询失败和分支仍存在均停止，不记删除成功。删除失败后即使复查显示分支已消失也仍报告失败。
- 仍有的限制：第三方可在检查与删除之间推送，也可在复查之后重新创建分支；一次复查不能发现已被删除的中间推送，也不能证明删除的 SHA 或 PR 未被重新打开。合同要求的 activity `before` 核对、重试及 Human 处置仍须另行执行；本改动不实现该合同的完整删除流程。
- 来源：[资源合同 §4](../ops/workspace-resources.md#四delete_task_remote_branch已合并-pr-head-分支的删除)；表外补充。
- 影响及对象：删除可能针对检查后发生变化的 ref；远端分支删除流程与 `kos-ledger-check --branch-delete-check`。
- 验证：`tests/test_pr_flow.py::test_remote_delete_requires_post_delete_observation` 用模拟命令覆盖成功、拒绝、删除后分支仍在及复查不可用；合同的 activity 缺失与 before 不匹配另由 `tests/test_kos_ledger_check.py` 覆盖。
- 范围：执行该远端删除流程或 w-doc-1 合并时删除时；L-01 为 opt-in，动作需独立授权。
- 优先级：P2；涉及外部删除，合同已有事后核对与 Human 处置。

### B22 — docs-only fast path 放宽

- 状态：已修复（实现收紧，不是再放宽）。规则：快路径只接受 Profile `docs_only_paths` 里、且不在 authority 前缀上的路径；文件里没有 `kos-record` 围栏，或围栏能读出来但 `record_type` 不是 authorization / decision / gate。两份围栏、畸形 JSON、未闭合、过大、过深、以及套在别的围栏里的 `kos-record`，在 docs-only 路径上是 `unreadable`（退出 2，`record_unreadable`），不再是 `docs_only` 退出 0。authority 前缀（`core/`、`ops/`、`schemas/`、`scripts/`、`tests/`、`templates/`、`.github/`）和上述三种记录类型仍是 `fast_path_path_out_of_bounds`（退出 1），写进 `docs_only_paths` 也不生效。
- 来源：[CHANGELOG Unreleased，R2F2-01](../CHANGELOG.md)；规划合同 [§6](../ops/planning-lifecycle.md#六fast-path) 为相关规则，表外补充。
- 影响及对象：异常记录不再被当成普通文档放行；`kos-plan-check --fast-path`。
- 验证：`tests/test_kos_plan_check.py` 的 `FastPathTests`（`test_fast_path_paths`、`test_fast_path_malformed_or_unclosed_record_is_unreadable`、`test_fast_path_other_extraction_failures_are_unreadable`）。普通文档（无围栏、以及可读但不是上述三种记录的对象）仍为退出 0。
- 未决、不在本次决定内：`record_type` 为 review、evidence、assignment 的文件，只要路径在 `docs_only_paths` 里且围栏可读，今天仍走快路径。合同 §6 只点名 Authorization / Decision / Gate。把评审报告和冻结任务包也挡在外面，需要 Human 另定一类。
- 范围：显式调用 fast path 且满足所述路径条件时；F-01 为 opt-in。
- 优先级：P1；原放宽已按合同收回。

### B23 — 例外 PR 的人工判定

- 状态：待（设计边界）。限制：w-doc-1 的例外名单与违规记录 PR 由文本审阅发现，工具不判定。
- 来源：[资源合同 §5 w-doc-1](../ops/workspace-resources.md#五承载分支规则t0t5)；表外补充。
- 影响及对象：须依赖合并前与 closeout 人工核对；承载 PR 流程、`kos-ledger-check`。
- 验证：准备四类合法例外及一类违规记录 PR，核对人工清单；若另决定自动化，再测试对应分类。
- 范围：选择 `carrier_rules: w-doc-1` 的记录；L-01 为 opt-in。
- 优先级：P3；合同明确选择人工审阅，自动化需另行决定。

### B24 — kos_state_verify 的秒边界竞态

- 状态：已修复（PR #92，合并提交 `68707025`；主干 Python 3.10 / 3.12 CI 通过，既有 flaky，非 B18 引入）。证据：https://github.com/shchnk1103/kos-agent-kit/actions/runs/48791902721 。限制：修复前 `kos_state_verify.py` 比对两个现场根时，只从 `kos_board.py show --json`
  的输出里剔除 `work_dir`，却保留了秒级 `generated_at` 时间戳；两次读取一旦跨过秒边界，两个明明相同的现场
  就会被判为「存在差异」，退出码 1。
- 来源：B18 任务期间在本机复现（`a5f0814`，不含 B18 改动）：`tests.test_kos_state_home.VerifyToolTests.test_identical_homes_exit_zero`
  连续 60 次重复中失败 5 次；单次运行常绿，故 CI 多半放行，但会随机变红。
- 影响及对象：`tests/test_kos_state_home.py` 与 `kos_state_verify.py`；两个现场根内容相同时仍可能报差异。
- 验证：连续重复该用例足够多次，失败率应降到 0；或让比对忽略 `generated_at` 一类时间戳字段。
- 范围：状态核验工具与其测试；不影响任何记录的校验语义，也不改变任何退出码契约。
- 优先级：P2；低频但会让 CI 随机变红，干扰真实失败的识别。

### B25 — CI 封版的空格检查与 Markdown 硬换行冲突；seal tag 可能打在错误提交

- 状态：待处理。2026-12-20 adopter（Universe Keyboard）1.0.8 首次执行全量封版时暴露两处问题，属于封版机制缺陷，不是发布内容缺陷。问题一：轻量检查用 `git diff --check <base> <head>` 拦行尾空格，而 Markdown 的行尾两个空格是合法硬换行语法；首次封版没有前序 seal 标签时基线回落到根提交，把全仓历史新增行一起算入（实测 5391 处，集中在 `docs/`），六项重活 job 因 `needs` 级联跳过（steps=0），封版必然失败。问题二：`seal_run.py` 打标签执行 `git tag -a <tag> -m <msg>` 而未指定目标提交，标签指向**检出工作树的 HEAD** 而非本次封版的 tip；本次实测标签一度指向另一分支的 `6bd2ed1`，而 tip 是 `f7ecb7d`，靠人工删除重建才纠正，期间报告已按错误对象写过一次。
- 来源：adopter 封版 run 50604469224（失败，基线回落根提交）与 50606185390（通过，显式 `--base e400901`）；记录 `REL-108-PAPERWORK-20261220`。
- 影响及对象：adopter 仓库的 `scripts/ci/run_lightweight_checks.sh`、`scripts/ci/seal_run.py`（实现位置在 adopter 侧，不在本 Kit）；封版结论可信度与 tag 的可追溯性。
- 待决定：空格检查是否放过 Markdown 硬换行（或全量模式下改用与基线无关的检查）；首次封版是否必须显式给基线而不回落到根提交；标签创建是否必须绑定 tip，且错位时 fail-closed 而不是静默打错。
- 优先级：P1；标签指向错误提交会让「已封版」这一结论失真，且下游引用它时无法察觉。

## 已修复、已满足与决定

以下不是未完成修复条目；保留定位供复核。资源合同 §7 的 FIX1-Q-01 变异前置条件已满足，证据为 [Quality 复跑 §2.2](reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md)；两项禁令仍有效。FIX1-Q-07 / G-5 的 `--registration --branch` 报告已实现，但只报不拦、人工核对仍权威；R2S5-08 的 AUTH 生命周期字段检查已实现，亦见规划合同 §5 和 §11；R2S4-05 的 fence 提取及 R2F1-08 的私有函数依赖已由共享库公开函数和测试修复。R2S3-03 依 Human 裁定保留规范化 JSON，同时补原始响应 hash；KOS3527 的退出映射已改为 2，且登记表注明它是工具不发出的死表项。以上均见[资源合同 §7](../ops/workspace-resources.md#七已知限制与解除禁令的前置条件)。

R2F1-02 的 tag / notes、远端引用及递归子模块检查和 `GIT_*` 隔离已实现；R2F1-03 的记录根约束及 UNKNOWN 阻止 adapter、R2F1-06 的 A-01 解析和 token 核对、R2S4-04 的 A-01 解析与 fixture 去重均为部分修复，未修部分分别保留在 B07、B14、B17。

规划合同 §9 建议使用独立账号或签名提交，是仓库与账号结构的长期建议，合同明确只能建议；不作为 Kit 缺陷。资源合同 §3.3 的非特权拒绝、§6.5 的协作式 lease，以及 §5 的人工判定均为明确设计边界，分别保留在 B05、B12、B23 跟踪其限制。§4 的规范化响应格式是 Human 已裁定的存储选择，不作为缺陷。

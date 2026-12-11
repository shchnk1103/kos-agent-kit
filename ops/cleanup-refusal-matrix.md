# 资源清理与规划合同拒绝矩阵

本矩阵依据 `ops/workspace-resources.md`、`ops/planning-lifecycle.md` 和登记表，静态阅读四个测试文件整理。测试列描述源码中的用例和断言，**本次没有运行测试，不能据此声称通过**。退出码以 `ops/contract-registry.md:68–169` 为准：1 为阻断，2 为无法安全判定；信息项另行标注。测试行号以本工作区为准。

合同是自愿采用的运行规则，本身不授权操作。当前对真实路径执行 `kos-cleanup --apply` 和任何真实 lease 或 adapter 操作的两项禁令仍然有效；即使列出的前置条件全部满足，也需 Human 另行授权（`ops/workspace-resources.md:359–364,393`）。

## cleanup 逐条件核对与统计

统计口径：编号 01–58 与 61–77 为拒绝条件，每项只含一个可独立判定的条件。总数不在这里手写，由 `scripts/check_refusal_matrix.py` 生成并经测试复核：

<!-- refusal-matrix-counts:start -->
拒绝条件共 68 项：63 项已由测试钉住，5 项记录为当前不可钉，0 项为缺口。另有 9 项不计入总数（非拒绝约束，或经核对不是拒绝条件）。本段由 scripts/check_refusal_matrix.py 生成，禁止手改。
<!-- refusal-matrix-counts:end --> 编号 59–60 是只读和信息约束，不计入拒绝总数。标“有”只表示测试源码中有针对该条件的断言，不表示测试已经运行；本次未运行测试。远端分支独立删除见后文，不计入本统计。

| 编号 | 具体条件 | 诊断码 / token | 静态测试及结论 |
|---|---|---|---|
| 01 | AUTH 缺失或不在资源台账授权槽位 | KOS3414 `authorization_slot_mismatch` | 有：`tests/test_kos_cleanup.py:641–663` |
| 02 | AUTH 已消费 | KOS3406 `authorization_consumption_invalid` | 有：`tests/test_kos_cleanup.py:641–663` |
| 03 | AUTH 过期 | KOS3412 `authorization_expired` | 有：`tests/test_kos_cleanup.py:641–663` |
| 04 | AUTH action 不是 `cleanup_task_resources` | KOS3407 `authorization_action_mismatch` | 有：`tests/test_kos_cleanup.py:641–663` |
| 05 | Decision 未 accepted | KOS3410 `decision_source_unresolved` | 有：`tests/test_kos_cleanup.py:641–663` |
| 06 | 固定 exclusions 下限缺失（已独立核实实例：`open_files`） | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py:641–663` 只移除 `open_files` |
| 07 | 快照摘要与 AUTH 绑定不一致 | KOS3528 `snapshot_digest_mismatch` | 有：`tests/test_kos_cleanup.py:598–639` |
| 08 | 快照中的既有行随后改变 | KOS3529 `snapshot_row_changed` | 有：`tests/test_kos_cleanup.py:598–639` |
| 09 | 行既不在快照内，也不属于有界未来行 | KOS3109 `row_outside_snapshot_or_bounds` | 有：`tests/test_kos_cleanup.py:598–639` |
| 10 | extension 命名空间未知 | KOS3401 `extension_namespace_unknown` | 有：`tests/test_kos_cleanup.py:684–708` |
| 11 | extension 版本不受支持；proposed 不能用于 apply | KOS3402 `extension_version_unsupported` | 有：`tests/test_kos_cleanup.py:684–708` |
| 12 | evidence-hold 原件 | KOS3505 `evidence_hold_original` | 有：`tests/test_kos_cleanup.py:304–314` |
| 13 | keep 行 | KOS3506 `keep_row` | 有：`tests/test_kos_cleanup.py:304–314` |
| 14 | clone 目标不是其自身 worktree 顶层 | KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py:897–923` |
| 15 | clone 的 status 探针失败 | KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py:897–923` |
| 16 | clone 的 ignored 探针失败 | KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py:897–923` |
| 17 | clone 的未推送提交探针失败 | KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py:897–923` |
| 18 | clone 的 stash 探针失败 | KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py:897–923` |
| 19 | clone 的 worktree 顶层探针失败 | KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py:897–923` |
| 20 | clone 有未提交修改 | KOS3501 `dirty_worktree` | 有：`tests/test_kos_cleanup.py:897–923` |
| 21 | clone 有未跟踪文件 | KOS3501 `dirty_worktree` | 有：`tests/test_kos_cleanup.py:897–923` |
| 22 | clone 有未被 remote-tracking 覆盖的提交 | KOS3501 `dirty_worktree` | 有：`tests/test_kos_cleanup.py:897–923` |
| 23 | clone 有 stash | KOS3501 `dirty_worktree` | 有：`tests/test_kos_cleanup.py:897–923` |
| 24 | clone 有 ignored 文件 | KOS3502 `ignored_files_in_worktree` | 有：`tests/test_kos_cleanup.py:897–923` |
| 25 | clone 的 remote-tracking 过期时仍须证明提交已推送 | KOS3501 `dirty_worktree`；探针失败时 KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py` 的 `CleanupFix1Tests.test_b03_remote_and_submodule_guards`（ls-remote 与 remote-tracking 不一致判 `dirty_worktree`，探针失败判 `tool_unavailable`，且 clone 目录仍在） |
| 26 | 子模块内有未推送提交 | KOS3501 `dirty_worktree`；探针失败时 KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py` 的 `CleanupFix1Tests.test_b03_remote_and_submodule_guards`（子模块有未推送提交判 `dirty_worktree`，探针失败判 `tool_unavailable`，且 clone 目录仍在） |
| 27 | 目标内存在挂载点 | KOS3508 `virtual_or_foreign_mount` | 有：`tests/test_kos_cleanup.py:430–454,1242–1250` |
| 28 | 目标后代设备号不同于 task root | KOS3508 `virtual_or_foreign_mount` | 有：`tests/test_kos_cleanup.py:430–454,1381–1403` |
| 29 | 文件系统类型不在 allowlist | KOS3508 `virtual_or_foreign_mount` | 有：`tests/test_kos_cleanup.py:430–454` |
| 30 | Profile 要求更严格的文件系统类型限制 | 当前无专用拒绝码 | 记录：实现在独立 PR #72（分支 `fix/b02-profile-filesystem`，测试 `GuardTests.test_filesystem_scope_narrowing`），本分支基于 main，不含该实现，合并前不能在这里钉。依赖：#72 合并后把本行改为“有”。 |
| 31 | 递归最新写入距今不足 86400 秒 | KOS3509 `recent_write_24h` | 有：`tests/test_kos_cleanup.py:315–335` |
| 32 | 任一时间戳晚于 now + 300 秒 | KOS3515 `clock_skew` | 有：`tests/test_kos_cleanup.py:315–335,1360–1379` |
| 33 | 从记录推导 closeout 并验证 24 小时豁免资格 | 当前无实现的拒绝码 | 记录：不可钉。closeout 只被回显，不从记录推导，也不据此判定 24 小时豁免（`workspace-resources.md:369,393`），没有可断言的拒绝行为。依赖：Human 决定推导规则。 |
| 34 | 目标本身是 symlink | KOS3507 `symlink_or_root_escape` | 有：`tests/test_kos_cleanup.py:455–484,1230–1240` |
| 35 | realpath 逃出 task root 且不在已登记 provider 根内 | KOS3507 `symlink_or_root_escape` | 有：`tests/test_kos_cleanup.py:455–484` |
| 36 | 删除前目标身份与盘点时的 `(st_dev, st_ino)` 不一致 | KOS3516 `inventory_changed` | 有：`tests/test_kos_cleanup.py:485–506,974–996` |
| 37 | 打开子目录后其身份与盘点项不一致 | KOS3516 `inventory_changed` | 有：`tests/test_kos_cleanup.py:1422–1434` |
| 38 | worktree 有未提交修改 | KOS3501 `dirty_worktree` | 有：`tests/test_kos_cleanup.py:518–546` |
| 39 | worktree 有未跟踪文件 | KOS3501 `dirty_worktree` | 有：`tests/test_kos_cleanup.py:518–546` |
| 40 | worktree 有 ignored 文件 | KOS3502 `ignored_files_in_worktree` | 有：`tests/test_kos_cleanup.py:518–546` |
| 41 | 目标是主 worktree | KOS3530 `main_or_locked_worktree` | 有：`tests/test_kos_cleanup.py:518–546` |
| 42 | worktree 为 locked | KOS3530 `main_or_locked_worktree` | 有：`tests/test_kos_cleanup.py:518–546` |
| 43 | 本地分支不是最新默认分支祖先，且无指向其 head 的已推送归档 tag | KOS3503 `unmerged_or_unarchived_branch` | 有：`tests/test_kos_cleanup.py:547–585,1170–1221` |
| 44 | 本地分支是当前 HEAD | KOS3519 `branch_checked_out` | 有：`tests/test_kos_cleanup.py:547–585` |
| 45 | 本地分支被任一 worktree 检出 | KOS3519 `branch_checked_out` | 有：`tests/test_kos_cleanup.py:547–585,1348–1358` |
| 46 | cleanup 收到远端分支删除目标 | KOS3504 `remote_branch_delete` | 有：`tests/test_kos_cleanup.py:586–597` |
| 47 | 调用者 cwd 位于目标内 | KOS3510 `open_files` | 有：`tests/test_kos_cleanup.py:336–347` |
| 48 | 目标存在打开文件 | KOS3510 `open_files` | 有：`tests/test_kos_cleanup.py:336–347` |
| 49 | 打开文件探针不能保证全部进程可见 | KOS3517 `tool_unavailable` | 有：`tests/test_kos_cleanup.py:348–411` |
| 50 | 任一其他探针缺失、失败或输出无法解析 | KOS3517 `tool_unavailable` | 记录：不可钉。KOS3517 只覆盖已实现的探针失败；“任一其他探针”是开放集合，现有用例只钉了其中一部分（本表 14–19 行）。依赖：Human 给出探针的封闭清单后才能逐项钉。 |
| 51 | `--host` 不在 AUTH hosts 内 | KOS3408 `authorization_target_mismatch` | 有：`tests/test_kos_cleanup.py:935–970` |
| 52 | `--task-root` 不等于授权的 `future_rows.task_root_prefix` | KOS3408 `authorization_target_mismatch` | 有：`tests/test_kos_cleanup.py:935–970` |
| 53 | AUTH 缺少所需 `future_rows.task_root_prefix` | KOS3419 `record_unreadable` | 有：`tests/test_kos_cleanup.py:935–970` |
| 54 | 实际执行的清理命令包含 force 类参数 | KOS3511 `force_flags` | 有：`tests/test_kos_cleanup.py:727–749` 对构造器和运行时拒绝均有断言 |
| 55 | 固定 exclusion `dirty_worktree` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 61 | 固定 exclusion `ignored_files_in_worktree` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 62 | 固定 exclusion `unmerged_or_unarchived_branch` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 63 | 固定 exclusion `remote_branch_delete` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 64 | 固定 exclusion `evidence_hold_original` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 65 | 固定 exclusion `keep_row` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 66 | 固定 exclusion `symlink_or_root_escape` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 67 | 固定 exclusion `virtual_or_foreign_mount` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 68 | 固定 exclusion `recent_write_24h` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 69 | 固定 exclusion `force_flags` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 有：`tests/test_kos_cleanup.py` 的 `GuardTests.test_b_item4_floor_exclusion_pins`（subTest 逐个 token：exit 2、`cleanup_auth_floor_missing`、executed_rows 为空、任务树与分支不变） |
| 70 | 固定 exclusion `clock_skew` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 记录：不是拒绝条件。`clock_skew` 不在 18 项固定下限 CLEANUP_FLOOR 内（`scripts/kos_workspace.py`）；从 exclusions 删除该词不会触发 `cleanup_auth_floor_missing`。本行原先标 KOS3417 是矩阵自身的错误，故无法钉、也不应计入缺口。 |
| 71 | 固定 exclusion `inventory_changed` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 记录：不是拒绝条件。`inventory_changed` 不在 18 项固定下限 CLEANUP_FLOOR 内（`scripts/kos_workspace.py`）；从 exclusions 删除该词不会触发 `cleanup_auth_floor_missing`。本行原先标 KOS3417 是矩阵自身的错误，故无法钉、也不应计入缺口。 |
| 72 | 固定 exclusion `tool_unavailable` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 记录：不是拒绝条件。`tool_unavailable` 不在 18 项固定下限 CLEANUP_FLOOR 内（`scripts/kos_workspace.py`）；从 exclusions 删除该词不会触发 `cleanup_auth_floor_missing`。本行原先标 KOS3417 是矩阵自身的错误，故无法钉、也不应计入缺口。 |
| 73 | 固定 exclusion `branch_checked_out` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 记录：不是拒绝条件。`branch_checked_out` 不在 18 项固定下限 CLEANUP_FLOOR 内（`scripts/kos_workspace.py`）；从 exclusions 删除该词不会触发 `cleanup_auth_floor_missing`。本行原先标 KOS3417 是矩阵自身的错误，故无法钉、也不应计入缺口。 |
| 74 | 固定 exclusion `main_or_locked_worktree` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 记录：不是拒绝条件。`main_or_locked_worktree` 不在 18 项固定下限 CLEANUP_FLOOR 内（`scripts/kos_workspace.py`）；从 exclusions 删除该词不会触发 `cleanup_auth_floor_missing`。本行原先标 KOS3417 是矩阵自身的错误，故无法钉、也不应计入缺口。 |
| 75 | 固定 exclusion `snapshot_digest_mismatch` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 记录：不是拒绝条件。`snapshot_digest_mismatch` 不在 18 项固定下限 CLEANUP_FLOOR 内（`scripts/kos_workspace.py`）；从 exclusions 删除该词不会触发 `cleanup_auth_floor_missing`。本行原先标 KOS3417 是矩阵自身的错误，故无法钉、也不应计入缺口。 |
| 76 | 固定 exclusion `snapshot_row_changed` 单独缺失 | KOS3417 `cleanup_auth_floor_missing` | 记录：不是拒绝条件。`snapshot_row_changed` 不在 18 项固定下限 CLEANUP_FLOOR 内（`scripts/kos_workspace.py`）；从 exclusions 删除该词不会触发 `cleanup_auth_floor_missing`。本行原先标 KOS3417 是矩阵自身的错误，故无法钉、也不应计入缺口。 |
| 77 | extension 已声明的 res_ids / hosts / snapshot_sha256 / future_rows 字段未在 scope 中作为完整 token 出现（含 scope 完全不提资源 ID） | KOS3533 `authorization_scope_mismatch` | 有：`tests/test_kos_cleanup.py` 的 `ScopeExtensionTests`（静态证据；是否已运行以当次记录为准） |
| 56 | clone 子进程继承任一 `GIT_*` 环境变量 | 当前无专用拒绝码 | 有：`tests/test_kos_cleanup.py` 的 `CleanupFix2Tests.test_fix2_git_subprocesses_run_without_inherited_git_variables`（注入 `GIT_DIR` 等后断言子进程环境不含任何 `GIT_*`） |
| 57 | 从记录推导 trigger 并在不符时拒绝 | 当前无实现的拒绝码 | 记录：部分实现在独立 PR #74（receipt 级 trigger 必须属于封闭集合，缺失或非法则拒绝且不删除）。行级“从记录推导 trigger”仍未实现，`tests/test_kos_cleanup.py:935–970` 断言行级 trigger 为 `not_bound`。依赖：Human 决定行级推导；#74 合并后本行只剩行级部分。 |
| 58 | 删除前目标与子项之间的极短身份替换窗口被完全消除 | KOS3516 `inventory_changed` | 记录：不可钉。删除前目标与子项之间的身份替换是合同承认的残余竞态窗口（`workspace-resources.md:393`）；测试只能钉已实现的复查，不能证明窗口被消除。依赖：Human 接受该窗口，或另定消除方案。 |
| 59 | dry-run 或盘点改变任务树 | 无拒绝码 | 非拒绝约束：`tests/test_kos_cleanup.py:272–289` 断言快照不变；不计入 52 |
| 60 | task root 下未登记内容被删除 | KOS3518 `orphan_reported`（信息项，退出 0） | 非拒绝约束：`tests/test_kos_cleanup.py:251–270` 断言只报告并保留；不计入拒绝总数 |
## 清理与台账概览

| 条件及合同依据 | 诊断码 / token | 静态测试证据 | 缺口或限定 |
|---|---|---|---|
| 关闭时有 live、observed_absent、release-failed 或未解析字段；缺台账也阻止关闭（workspace 2.5） | KOS3101 `row_not_terminal`；KOS3102 `row_unresolved_field`；KOS3113 `ledger_missing` | `tests/test_kos_ledger_check.py:162–194` 对合规终态及多种非终态断言；`:236–238` 说明账外缺失只能建议 observed_absent | 行是否符合完整接收、保留期限与证据要求仍需对照具体记录；不能由单个测试推断所有组合。 |
| AUTH 缺失、已消费、过期、action 错误、Decision 未接受或缺固定排除下限（workspace 3.1） | KOS3414 `authorization_slot_mismatch`、KOS3406 `authorization_consumption_invalid`、KOS3412 `authorization_expired`、KOS3407 `authorization_action_mismatch`、KOS3410 `decision_source_unresolved`、KOS3417 `cleanup_auth_floor_missing` | `tests/test_kos_cleanup.py:641–663` 检查退出 2、诊断及无执行行；`:669–681` 检查以已获取默认分支记录为准及获取失败 | 18 项固定排除下限见登记表；此用例中的缺项实例不等同于对每项边界都作独立动态验证。 |
| 未知命名空间或版本；proposed 只供非权威只读使用（workspace 1） | KOS3401 `extension_namespace_unknown`；KOS3402 `extension_version_unsupported`；信息项 KOS3418 `proposed_version_non_authoritative` | `tests/test_kos_cleanup.py:684–708` 检查 apply 拒绝及只读输出标记 | proposed 输出不能作为授权依据。 |
| 非 ephemeral、evidence-hold 原件或 keep 行；未登记或其他任务资源不应清理（workspace 3.1–3.2） | KOS3505 `evidence_hold_original`；KOS3506 `keep_row`；KOS3110 `other_task`；信息项 KOS3518 `orphan_reported` | `tests/test_kos_cleanup.py:291–314,710–712`；前者包含保留行测试，后者覆盖其他任务、环境资源和 trigger | 证据归档、完整解包验证及删除原件的流程尚未实现；原件仍需独立 Human AUTH（workspace 3.4）。 |
| 24 小时内写入或时间戳超前 300 秒；仅符合条件的 ephemeral derived_data/cache 在 closeout 豁免（workspace 2.5、3.2） | KOS3509 `recent_write_24h`；KOS3515 `clock_skew` | `tests/test_kos_cleanup.py:315–335`；`tests/test_kos_ledger_check.py:196–218` 包含边界及证据引用的例外 | `--closeout` 参数本身目前未从记录推导并验证，见下方已知限制。 |
| 目标或后代为外部/虚拟挂载，目标为 symlink、逃出根目录，或盘点后身份变化（workspace 3.2） | KOS3508 `virtual_or_foreign_mount`；KOS3507 `symlink_or_root_escape`；KOS3516 `inventory_changed` | `tests/test_kos_cleanup.py:430–507,996,1242,1405,1423` 覆盖挂载、路径、对象身份及符号链接防护 | 文件系统 Profile 收窄未被读取；对象比对与逐项删除仍有短暂竞态（workspace 7）。 |
| 文件被占用、cwd 在目标内，或无法全局观察/探针失败（workspace 3.2–3.3） | KOS3510 `open_files`；KOS3517 `tool_unavailable` | `tests/test_kos_cleanup.py:336` 起覆盖占用和 cwd；其后测试覆盖平台探针与不完整可见性 | 参考实现对非特权账户的路径 apply 通常因无法全局观察而拒绝；KOS3517 当前登记退出 1（registry:156）。 |
| worktree dirty、ignored、主 worktree 或 locked；本地分支未合并或未归档、被检出；远端分支不得由清理工具删除（workspace 3.2） | KOS3501 `dirty_worktree`；KOS3502 `ignored_files_in_worktree`；KOS3530 `main_or_locked_worktree`；KOS3503 `unmerged_or_unarchived_branch`；KOS3519 `branch_checked_out`；KOS3504 `remote_branch_delete` | `tests/test_kos_cleanup.py:518,547,586,897,1056,1170,1187` 覆盖对应 Git 守卫、clone 检查和只读远端分支处理 | clone 不核查过期 remote-tracking，也不递归检查子模块未推送提交；现有测试不证明这两项已解决（workspace:373）。 |

## 远端分支及承载记录

| 条件及合同依据 | 诊断码 / token | 静态测试证据 | 缺口或限定 |
|---|---|---|---|
| 远端仓库不符、默认/受保护分支、有适用 ruleset，或 ruleset 无法核验（workspace 4） | KOS3523 `repo_mismatch`；KOS3520 `default_or_protected_branch`；KOS3524 `branch_rules_present`；KOS3525 `branch_rules_unverifiable` | `tests/test_kos_ledger_check.py:487–571` 覆盖精确 403 例外、其他失败、仓库及保护状态；`tests/test_kos_workspace_schemas.py:460–464` 覆盖 ruleset 命中 | 后者是四个主要测试文件之外的补充证据；托管查询不完整不可按无规则处理。 |
| PR 未合并、合并授权未解析、独立删除 AUTH 缺下限、远端 head 不一致（workspace 4） | KOS3521 `pr_not_merged`；KOS3415 `merge_authorization_unresolved`；KOS3416 `delete_auth_floor_missing`；KOS3522 `remote_head_mismatch` | `tests/test_kos_ledger_check.py:527–593` 覆盖未合并和删除活动 SHA；补充 `tests/test_kos_workspace_schemas.py:251–254,476–507`、`tests/test_kos_ledger_archive.py:920` 覆盖授权条件 | 检查与远端删除之间存在残余竞态；事后 activity 的 `before` 不匹配须停止并交 Human（workspace:222–225）。 |
| w-doc-1 合并后超过 24 小时 head 仍存在；发现未登记分支需区分 open PR head（workspace 5） | KOS3126 `branch_lingering`（1）；KOS3127 `open_pr_head`（0，信息项） | 四个主要测试文件未直接出现这两个 token；补充 `tests/test_kos_ledger_wdoc.py:303–320,531–553` 测时限和 open PR | 四文件的覆盖边界不代表全仓无测试；open_pr_head 本身不是拒绝。 |

## 环境 lease 与规划

| 条件及合同依据 | 诊断码 / token | 静态测试证据 | 缺口或限定 |
|---|---|---|---|
| lease 格式或版本无效、owner 不明、非 owner 续租、冲突或不满足回收条件（workspace 6.3–6.4） | KOS3204 `lease_file_invalid`；KOS3206 `lease_owner_identity_unavailable`；KOS3205 `lease_not_owner`；KOS3207 `lease_conflict`；KOS3208 `lease_not_reclaimable` | `tests/test_kos_lease.py:246,256,364–431,511,852–894,958` 涵盖身份、续租、回收、文件和时钟回拨 | 同一 KOS3204 兼用于文件无效、时钟回拨和内部异常，以 message 区分；未来时间 lease 尚不会按建议拒绝（workspace:340–355）。 |
| base 设备破坏性操作、非租约资源操作、base 集合不可解析（workspace 6.3） | KOS3203 `erase_or_delete_base_device`；KOS3202 `operate_non_leased_resource`；KOS3419 `record_unreadable` | `tests/test_kos_lease.py` 的 `BaseSetB07Tests` 及既有 base 集合用例覆盖无记录、无 assignment 与 adapter 未被调用 | boot/shutdown/install/test 无 assignment 时已以 `record_unreadable` 拒绝；记录根仍未绑定默认分支；`op` 尚不核对 AUTH 的 lease binding（workspace 6.3、§7 R2F1-03）。 |
| 计划批准前 action 非 plan_only 或 AUTH 缺 source_change exclusion（planning 1） | KOS3303 `pre_approval_action_not_plan_only`；KOS3304 `source_change_exclusion_missing` | `tests/test_kos_plan_check.py:191–215` 断言允许及拒绝分支 | plan_only 本身不授权 source change 或执行阶段。 |
| phase 文档、Decision、AUTH 与实际文件绑定不一致，或 editorial 修订尚未确认（planning 2–4） | KOS3305 `artifact_binding_mismatch`；KOS3306 `revision_treated_substantive` | `tests/test_kos_plan_check.py:223–270` 枚举多种不一致及确认前后断言 | 试点分步 AUTH 仅通过 History 文字链接，lifecycle 与 validator 不检查（planning:52–56）。 |
| fast path 的 docs-only 路径不在允许范围或 Profile 无法解析；assignment diff 越界（planning 5–6） | KOS3307 `fast_path_path_out_of_bounds`；KOS3309 `docs_only_paths_unresolved`；KOS3308 `path_outside_allowlist` | `tests/test_kos_plan_check.py:337–389,566–586` 涵盖路径、Profile、提取失败及 allowlist | allowlist 对“测试只插入”“只加一行”未强制，仍靠人工；AUTH 允许字段迁移仍需人工逐行确认（planning:83–93,153–158）。 |

## 文档承认的其他限制

- `--trigger` 与 `--closeout` 只回显，不从记录推导并 fail-closed；receipt 不记录部分调用参数。Profile 的文件系统类型收窄不被读取；上述和 clone 限制仍是解除真实路径 apply 禁令的未满足前置条件（workspace:369–373,393）。
- 真实 adapter 的未满足前置条件包括记录根未绑定默认分支（工作区改过的 Assignment 仍能改变已解析的 base 集合）；无 assignment 的 boot/shutdown/install/test 已不再放行。lease 的未来时间、上级路径 symlink、op 不加锁和目录不 fsync 也仍是已知限制（workspace 6.3、§7 R2F1-03）。
- T0 分支内登记时间更正次数由工具报告但不阻拦，人工仍是权威；allowlist 的只追加约束亦靠人工（workspace:245–248,384,395–400）。
- `--consistency` 不复查合同发布前已释放且无 `pr_ref` 的早期行（workspace:387）。
- cleanup 拒绝条件的总数、已钉数与缺口数不再手写；以文首生成段为准，`tests/test_refusal_matrix.py` 重新统计并在不一致时失败。编号 59–60 不属于拒绝条件。规范与登记表仍是权威来源。

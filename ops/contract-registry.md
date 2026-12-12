# 合同登记表：合同标识、extension 命名空间、诊断码与词汇（可选）

> **Status:** Optional ops registry；随 L-01 / L-02 / F-01 的 proposed 合同发布，不改变 `core/`、schema v1、validator
> 默认行为或任何 adopter
>
> **Owner:** Kit（Architecture & Knowledge Steward）；常量表的唯一实现源是 [`scripts/kos_workspace.py`](../scripts/kos_workspace.py)
>
> **Check:** [`tests/test_kos_contract_registry.py`](../tests/test_kos_contract_registry.py)（V-REG-1、V-REG-2）

本登记表列出 Kit 已使用的合同标识、`extensions` 命名空间、`KOS3xxx` 诊断码与 token、action 词汇、exclusion token、
revalidation trigger 与台账词汇。它只登记名字与现值，不授权任何动作，也不改变任何合同的语义；语义以各合同正文为准。
登记表与 `kos_workspace.py` 的常量表由 V-REG-1 / V-REG-2 双向核对：任一方向出现差集，测试失败。

## 1. 合同标识与 extension 命名空间（分列；ARCH-15、ARCH-27）

“合同标识”是 ops 合同的条目 ID 或 JSON 输入顶层 `contract` 字段的值；“extension 命名空间”是 record envelope 或 Profile
`extensions` 对象的键。二者不是同一个空间：一个合同可以没有命名空间，一个命名空间只属于一个合同。

### 1.1 合同标识

| 合同标识 | 所在文件 | 状态 |
|---|---|---|
| M-01 – M-05 | [`kos-2.1-operational-maturity.md`](kos-2.1-operational-maturity.md) | 可选合同 |
| E-01 | [`kos-2.1-operational-maturity.md`](kos-2.1-operational-maturity.md) | 可选合同 |
| A-01 | [`kos-2.1-operational-maturity.md`](kos-2.1-operational-maturity.md) | 可选合同 |
| B-01 | [`agent-execution.md`](agent-execution.md) | 可选合同 |
| G-01 – G-05 | [`third-party-artifact-gate.md`](third-party-artifact-gate.md)（G-01 摘要另见 `kos-2.1-operational-maturity.md`） | 可选合同 |
| H-01 | [`human-operated-evidence-gate.md`](human-operated-evidence-gate.md) | 可选合同 |
| H-02 | [`../docs/design/kos-evolution-portable-ops-proposal.md`](../docs/design/kos-evolution-portable-ops-proposal.md)（H-01 manifest 的 observation 字段扩展） | Proposed |
| P-01、D-01 | [`release-evidence.md`](release-evidence.md) | 可选合同 |
| R-01 – R-08 | [`kos-2.2-operational-reliability.md`](kos-2.2-operational-reliability.md) | 可选合同 |
| S-02 / S-03 | [`kos-2.1-operational-maturity.md`](kos-2.1-operational-maturity.md) | 可选合同 |
| W-01 | [`../docs/design/kos-evolution-portable-ops-proposal.md`](../docs/design/kos-evolution-portable-ops-proposal.md)（Proposed Work Package header） | Proposed |
| L-01 | [`workspace-resources.md`](workspace-resources.md)（Resource Ledger、closeout hard gate、任务资源清理、远端分支删除） | Proposed |
| L-02 | [`workspace-resources.md`](workspace-resources.md)（Environment lease） | Proposed |
| F-01 | [`planning-lifecycle.md`](planning-lifecycle.md)（Planning lifecycle） | Proposed |
| `kos.release-evidence` | [`release-evidence.md`](release-evidence.md)：JSON 输入顶层 `contract` 的值（`contract_version` `1.0`） | 可选合同 |

不属于合同 ID 空间的标签：编排能力标签 `C0`–`C2`、`E0`–`E3`、`H`；validation 行前缀 `V-`；review finding 前缀
`ARCH-` / `AR-` / `Q-` 及各轮前缀；plan 内部阶段标签 `P0..Pn`（无连字符）；本 Kit 自用 Assignment 的阶段标签 `R1..R5`
（不是 `R-01`–`R-08`）。`kos.release-evidence` 虽带 `kos.` 前缀，但它是合同标识，**不是** extension 命名空间。

### 1.2 extension 命名空间

`kos.` 前缀保留给 Kit 可选合同；项目自有命名空间不得使用 `kos.` 前缀。

| 命名空间 | 合同 | 可出现的 record type | JSON Schema | 支持的 `version` |
|---|---|---|---|---|
| `kos.resource-ledger` | L-01 | assignment（台账行、非阶段 AUTH 引用）；authorization（cleanup 快照与有界类别、分支删除范围） | [`kos-resource-ledger-v1.schema.json`](../schemas/kos-resource-ledger-v1.schema.json) | `"1.0"`；`"1.0-proposed"` 只读 |
| `kos.environment-reservation` | L-02 | assignment | [`kos-environment-reservation-v1.schema.json`](../schemas/kos-environment-reservation-v1.schema.json) | 同上 |
| `kos.environment-lease` | L-02 | authorization（租约绑定） | [`kos-environment-lease-v1.schema.json`](../schemas/kos-environment-lease-v1.schema.json) | 同上 |
| `kos.planning` | F-01 | assignment；profile（`docs_only_paths` 等） | [`kos-planning-v1.schema.json`](../schemas/kos-planning-v1.schema.json) | 同上 |

非 extension 的 Kit 输入 / 输出 schema：[`kos-lease-file-v1.schema.json`](../schemas/kos-lease-file-v1.schema.json)（host-local lease 文件）、
[`kos-workspace-reports-v1.schema.json`](../schemas/kos-workspace-reports-v1.schema.json)（工具报告与 receipt）。

## 2. 诊断码与 token（`KOS3xxx`；V-REG-1）

退出码约定：`0` 通过（可带 info token）；`1` 至少一个阻止 token；`2` 授权或输入无法解析（`UNKNOWN`，fail-closed）；`64` 用法错误
（不对应诊断码）。每条诊断含 `code`、`token`、`path`、`res_id`（如有）。区段：`KOS31xx` 台账、`KOS32xx` reservation / lease、
`KOS33xx` planning、`KOS34xx` extension 与 A-01 解析、`KOS35xx` cleanup 与分支删除守卫。码与 token 一一对应，只追加，不复用、不改义。
现行 validator 只用 `KOS20xx`–`KOS24xx`，不在本表。

“来源”列为该码进入常量表的子步骤（S2 初始分配；S3–S6 原在 `kos_workspace.py` 末尾只追加）。FIX-2（S3-Q-05、S5-Q-09 的代码部分）起，
S3–S6 的码已并入 `CODES` 码表正文（码、token、顺序与退出码除 KOS3527 外逐项不变；token 重复即在 import 时抛错），`S3_CODES`–`S6_CODES`
保留为该表的只读视图，main guard 为文件最后一个顶层语句；V-REG-1 在重排前后结果相同。

<!-- registry:codes:begin -->
| Code | Token | 退出码 | 区段 | 来源 | 备注 |
|---|---|---|---|---|---|
| KOS3101 | `row_not_terminal` | 1 | L-01 台账 | S2 |  |
| KOS3102 | `row_unresolved_field` | 1 | L-01 台账 | S2 |  |
| KOS3103 | `envelope_size_budget` | 1 | L-01 台账 | S2 |  |
| KOS3104 | `registered_late` | 1 | L-01 台账 | S2 |  |
| KOS3105 | `carrier_writeback_overdue` | 1 | L-01 台账 | S2 |  |
| KOS3106 | `reconcile_overdue` | 1 | L-01 台账 | S2 |  |
| KOS3107 | `deletion_time_unknown` | 1 | L-01 台账 | S2 |  |
| KOS3108 | `path_not_in_ledger` | 1 | L-01 台账 | S2 |  |
| KOS3109 | `row_outside_snapshot_or_bounds` | 1 | L-01 台账 | S2 |  |
| KOS3110 | `other_task` | 1 | L-01 台账 | S2 |  |
| KOS3111 | `ledger_table_mismatch` | 1 | L-01 台账 | S3 |  |
| KOS3112 | `ledger_column_undeclared` | 1 | L-01 台账 | S3 |  |
| KOS3113 | `ledger_missing` | 1 | L-01 台账 | S3 |  |
| KOS3114 | `ledger_drift` | 1 | L-01 台账 | S3 |  |
| KOS3115 | `resource_unregistered` | 1 | L-01 台账 | S3 |  |
| KOS3116 | `registration_rewritten` | 1 | L-01 台账 | S3 |  |
| KOS3117 | `profile_mode_unsupported` | 2 | L-01 台账 | S3 | 读取类：Profile 模式不受支持时 fail-closed |
| KOS3118 | `observation_input_invalid` | 2 | L-01 台账 | S3 | 读取类：注入的观测输入不合格式 |
| KOS3119 | `archive_digest_mismatch` | 1 | L-01 台账 | S2 | 归档批次的 count、res_ids、rows_sha256 或 evidence 绑定与重算不一致 |
| KOS3120 | `archive_evidence_unreadable` | 1 | L-01 台账 | S2 | 归档 evidence 缺失、越界、符号链接或围栏不可读 |
| KOS3121 | `archive_res_id_reused` | 1 | L-01 台账 | S2 | 已归档 res_id 重现于 rows 或另一批次 |
| KOS3122 | `archive_not_append_only` | 1 | L-01 台账 | S2 | 相对 --archive-base，既有批次被改、被删，或 res_id 被复用 |
| KOS3123 | `archive_row_ineligible` | 1 | L-01 台账 | S2 | 归档行不满足 A-3 |
| KOS3124 | `archive_blocked_by_cleanup_auth` | 1 | L-01 台账 | S2 | 未消费的 cleanup_task_resources AUTH 绑定了当前 rows 摘要 |
| KOS3125 | `pr_ref_awaiting_number` | 0 | L-01 台账 | S2 | 当前分支首提交尚未写入 pr_ref；单独出现时退出码仍为 0 |
| KOS3126 | `branch_lingering` | 1 | L-01 台账 | W-DOC | `carrier_rules: "w-doc-1"` 下，已合并承载 PR 的 head 分支在合并后 24 小时仍存在（T2，以 PR 号与 head 分支名为键；KOS-WORKSPACE-002 W-DOC phase doc 3.5） |
| KOS3127 | `open_pr_head` | 0 | L-01 台账 | W-DOC | 信息项：`w-doc-1` 下 `--discover-prefix` 发现的未登记 ref 恰好是 1 条 open PR 的 head，且 sha 相等；单独出现时退出码仍为 0 |
| KOS3201 | `reservation_unresolved` | 1 | L-02 reservation / lease | S2 |  |
| KOS3202 | `operate_non_leased_resource` | 1 | L-02 reservation / lease | S2 |  |
| KOS3203 | `erase_or_delete_base_device` | 1 | L-02 reservation / lease | S2 |  |
| KOS3204 | `lease_file_invalid` | 2 | L-02 reservation / lease | S6 | 三种来源，以 `message` 前缀区分（B09 / R2F1-05，前缀为约定接口）：lease 文件不合 `kos-lease-file-v1`（`message` 以 `invalid lease file:` 开头，后接错误列表）；时钟回拨（`message` 以 `clock rollback:` 开头）；内部异常（`message` 以 `internal error <类型>:` 开头）。专用 exit-2 token 经 FIX-2 评估后不新增（共同限定：不新增码），保持 `message` 前缀约定（R2F1-05，评估见 R2 实施证据 FIX-2 节） |
| KOS3205 | `lease_not_owner` | 1 | L-02 reservation / lease | S6 |  |
| KOS3206 | `lease_owner_identity_unavailable` | 2 | L-02 reservation / lease | S6 |  |
| KOS3207 | `lease_conflict` | 1 | L-02 reservation / lease | S6 |  |
| KOS3208 | `lease_not_reclaimable` | 1 | L-02 reservation / lease | S6 |  |
| KOS3209 | `lease_transfer_unconfirmed` | 1 | L-02 reservation / lease | S6 |  |
| KOS3210 | `lease_expired` | 1 | L-02 reservation / lease | S6 |  |
| KOS3211 | `lease_absent` | 1 | L-02 reservation / lease | S6 |  |
| KOS3212 | `lease_time_abnormal` | 2 | L-02 reservation / lease | S6 | B10：既有 lease 的 `acquired_at` / `heartbeat_at` 晚于 `now + --clock-skew-seconds`（默认 300 秒），或 `expires_at` 超出 `heartbeat_at + ttl_seconds + skew`；`status` 明确报告，`acquire` 拒绝将异常租约视为普通冲突，owner absent 时可经 `reclaim` 回收并留下 `time_abnormal_owner_absent` 凭据；不放宽变更命令的严格 clock rollback |
| KOS3213 | `profile_base_devices_invalid` | 2 | L-02 reservation / lease | S6 | B08：Profile 存在 `base_devices` 节但不可解析（不是数组，或元素不是符合资源 id（RES_ID）规则的字符串）；base-set 解析在任何其他判定之前 fail-closed 拒绝（退出 2），绝不回退 per-call 行为；Profile 缺失或没有该节不触发本码（回退现行行为，provenance 记 Profile 未贡献） |
| KOS3301 | `cross_action_supersedes` | 1 | F-01 planning | S2 |  |
| KOS3302 | `assignment_change_out_of_bounds` | 1 | F-01 planning | S2 |  |
| KOS3303 | `pre_approval_action_not_plan_only` | 1 | F-01 planning | S4 |  |
| KOS3304 | `source_change_exclusion_missing` | 1 | F-01 planning | S4 |  |
| KOS3305 | `artifact_binding_mismatch` | 2 | F-01 planning | S4 |  |
| KOS3306 | `revision_treated_substantive` | 2 | F-01 planning | S4 |  |
| KOS3307 | `fast_path_path_out_of_bounds` | 1 | F-01 planning | S4 |  |
| KOS3308 | `path_outside_allowlist` | 1 | F-01 planning | S4 |  |
| KOS3309 | `docs_only_paths_unresolved` | 2 | F-01 planning | S4 |  |
| KOS3310 | `append_only_violation` | 1 | F-01 planning | S4 |  |
| KOS3311 | `updated_at_after_commit` | 1 | F-01 planning | S4 |  |
| KOS3312 | `allowlist_invalid` | 2 | F-01 planning | S4 |  |
| KOS3313 | `authorization_history_unverifiable` | 2 | F-01 planning | S4 | B18：envelope 声明的 authorization_history 条目记录缺失、或实际 action/status/consumption_state 与声明值不符；fail-closed |
| KOS3401 | `extension_namespace_unknown` | 2 | extension / A-01 解析 | S2 | kos-sim 经 `interpret_extensions` 转发（FIX1-Q-03） |
| KOS3402 | `extension_version_unsupported` | 2 | extension / A-01 解析 | S2 | kos-sim 经 `interpret_extensions` 转发（FIX1-Q-03） |
| KOS3403 | `extension_schema_invalid` | 2 | extension / A-01 解析 | S2 | kos-sim 经 `interpret_extensions` 转发（FIX1-Q-03） |
| KOS3404 | `authorization_missing` | 2 | extension / A-01 解析 | S2 |  |
| KOS3405 | `authorization_not_active` | 2 | extension / A-01 解析 | S2 |  |
| KOS3406 | `authorization_consumption_invalid` | 2 | extension / A-01 解析 | S2 |  |
| KOS3407 | `authorization_action_mismatch` | 2 | extension / A-01 解析 | S2 |  |
| KOS3408 | `authorization_target_mismatch` | 2 | extension / A-01 解析 | S2 |  |
| KOS3409 | `authorization_issuer_mismatch` | 2 | extension / A-01 解析 | S2 |  |
| KOS3410 | `decision_source_unresolved` | 2 | extension / A-01 解析 | S2 |  |
| KOS3411 | `authorization_bindings_empty` | 2 | extension / A-01 解析 | S2 |  |
| KOS3412 | `authorization_expired` | 2 | extension / A-01 解析 | S2 |  |
| KOS3413 | `supersedes_chain_invalid` | 2 | extension / A-01 解析 | S2 |  |
| KOS3414 | `authorization_slot_mismatch` | 2 | extension / A-01 解析 | S2 |  |
| KOS3415 | `merge_authorization_unresolved` | 2 | extension / A-01 解析 | S2 |  |
| KOS3416 | `delete_auth_floor_missing` | 2 | extension / A-01 解析 | S2 |  |
| KOS3417 | `cleanup_auth_floor_missing` | 2 | extension / A-01 解析 | S2 |  |
| KOS3418 | `proposed_version_non_authoritative` | 0 | extension / A-01 解析 | S2 | info token（退出 0）：`"1.0-proposed"` 只在只读模式经 `--accept-proposed` 读取，输出 `non_authoritative: true`；kos-sim 读取 Assignment 时过滤此 token、不转发（FIX-2 R2F1-06 更正 FIX1-Q-03 的登记） |
| KOS3419 | `record_unreadable` | 2 | extension / A-01 解析 | S2 | 记录或其所需字段无法读取 / 解析（fail-closed）；kos-sim 经 `load_records_checked` 转发（FIX1-Q-03）；FIX-1 起亦用于 cleanup AUTH 无 task root、lease base 集合无法解析、默认分支历史中路径不存在 |
| KOS3501 | `dirty_worktree` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3502 | `ignored_files_in_worktree` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3503 | `unmerged_or_unarchived_branch` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3504 | `remote_branch_delete` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3505 | `evidence_hold_original` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3506 | `keep_row` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3507 | `symlink_or_root_escape` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3508 | `virtual_or_foreign_mount` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3509 | `recent_write_24h` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3510 | `open_files` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3511 | `force_flags` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3512 | `merge` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3513 | `release` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3514 | `tag` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3515 | `clock_skew` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3516 | `inventory_changed` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3517 | `tool_unavailable` | 1 | L-01 cleanup 与分支删除守卫 | S2 | 退出 1（FIX-2 评估后不改）：改为 2 时每个调用点仍 fail-closed，但 `kos-cleanup` apply / dry-run 与 `kos-ledger-check --registration` 的既有测试的总退出码改变，不满足“测试全部通过”的前提，按 FIX-2 第 2.1 节保持 1；B16 起该 token 以 `message` 前缀区分（前缀为约定接口）：`kos-cleanup` 与 `kos-ledger-check` 的每一条 `tool_unavailable` 诊断的 `message` 均以 `probe unavailable:` 开头，其他 token 均不带此前缀，调用方据此无需解析散文即可识别「探针不可用」；退出码仍为 1（改为 2 仍须 substantive 修订，见下文），记为已知限制（R2S3-06 / R2S4-06） |
| KOS3518 | `orphan_reported` | 0 | L-01 cleanup 与分支删除守卫 | S2 | info token（退出 0）：task root 下未登记内容只报告，永不删除 |
| KOS3519 | `branch_checked_out` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3520 | `default_or_protected_branch` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3521 | `pr_not_merged` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3522 | `remote_head_mismatch` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3523 | `repo_mismatch` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3524 | `branch_rules_present` | 1 | L-01 cleanup 与分支删除守卫 | S2 |  |
| KOS3525 | `branch_rules_unverifiable` | 2 | L-01 cleanup 与分支删除守卫 | S2 | 谓词 3 无法核实时 fail-closed（N-1 / N-5） |
| KOS3526 | `hosting_observation_unavailable` | 2 | L-01 cleanup 与分支删除守卫 | S2 | 托管平台观测不可用时 fail-closed |
| KOS3527 | `remote_head_unverifiable` | 2 | L-01 cleanup 与分支删除守卫 | S2 | **死表项**（任何工具都不发出，测试断言）：保留码与 token，退出映射由 0 改为 2，`UNVERIFIABLE_EXIT0_EXCEPTIONS` 例外已去掉（FIX-2，按 Human 2026-10-03 15:48 +08:00 裁定 (a) 的默认与 2026-10-04 12:10 +08:00 确认的 FIX-2 原文，[`human-seen/2026-10-03-1528-S7-premerge-rulings.md`](../docs/product-decisions/human-seen/2026-10-03-1528-S7-premerge-rulings.md)、[`human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`](../docs/product-decisions/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md)；R2S3-02） |
| KOS3528 | `snapshot_digest_mismatch` | 2 | L-01 cleanup 与分支删除守卫 | S5 |  |
| KOS3529 | `snapshot_row_changed` | 2 | L-01 cleanup 与分支删除守卫 | S5 |  |
| KOS3530 | `main_or_locked_worktree` | 1 | L-01 cleanup 与分支删除守卫 | S5 |  |
| KOS3531 | `target_absent` | 1 | L-01 cleanup 与分支删除守卫 | S5 |  |
| KOS3532 | `future_rows_bound_exceeded` | 1 | L-01 cleanup 与分支删除守卫 | S5 |  |
| KOS3533 | `authorization_scope_mismatch` | 2 | L-01 cleanup 与分支删除守卫 | S5 | extension 已声明的 res_ids、hosts、snapshot_sha256，以及 future_rows 的 kinds / retention / task_root_prefix / max_rows / max_bytes，必须在 scope 中作为完整 token 逐项出现；scope 省略即 fail-closed。按分隔符切分后精确比较，禁止子串包含 |
<!-- registry:codes:end -->

计数：105 个码；退出码 `1` 66 个、`2` 35 个、`0` 4 个（KOS3125、KOS3127、KOS3418、KOS3518 为 info token；KOS3527 为死表项，退出 2）。

**工具逻辑名：** `kos-ledger-check` → `scripts/kos_ledger_check.py`；`kos-plan-check` → `scripts/kos_plan_check.py`；
`kos-cleanup` → `scripts/kos_cleanup.py`；`kos-sim` → `scripts/kos_lease.py`。共享库为 `scripts/kos_workspace.py`。

**转发 token（FIX1-Q-03）：** `kos-sim` 读取 Assignment 时经共享库 `load_records_checked` 与 `interpret_extensions`，会原样转发记录加载类
token，共 4 个：`record_unreadable`（KOS3419）、`extension_namespace_unknown`（KOS3401）、`extension_version_unsupported`（KOS3402）、
`extension_schema_invalid`（KOS3403）。`proposed_version_non_authoritative`（KOS3418）在 `kos_lease.py` 中被过滤，不转发。FIX-2（R2F1-06）：
`kos_lease.FORWARDED_TOKENS` 列出这 4 个；`tests/test_kos_lease.py` 的 FIX-2 守卫按实际发出的 token 核对（自身字面量加这 4 个，且 4 个都被观察到、
KOS3418 不出现），不再称“完整集合”。

## 3. Action 词汇与 exclusion token（分列；V-REG-2）

### 3.1 Action 词汇

`authorization.action` 与 Assignment `authorization_action` 的取值。

<!-- registry:actions:begin -->
| Action | 适用的 AUTH | 进入的引用位置 |
|---|---|---|
| `plan_only` | 规划生命周期 AUTH（F-01） | Assignment 顶层 `authorization_refs` |
| `phase_execution` | 阶段执行 AUTH（F-01） | Assignment 顶层 `authorization_refs` |
| `cleanup_task_resources` | 预授权任务资源清理 AUTH（L-01） | `extensions["kos.resource-ledger"].authorization_refs` |
| `delete_task_remote_branch` | 已合并 PR head 分支删除 AUTH（L-01） | `extensions["kos.resource-ledger"].authorization_refs` |
| `environment_lease_op` | 环境租约状态变更 AUTH（L-02） | 授权记录 `authorization.action`；结构化 `scope` 只写在 [environment-op-authorization.json](environment-op-authorization.json) |
<!-- registry:actions:end -->

### 3.2 Exclusion token

“下限”列标 ✓ 的 token 是该类 AUTH 的固定下限：adopter 不得删除或弱化，只能增加。“阶段 AUTH”列是 R2 phase doc §8.1 的阶段 AUTH
exclusions（本 Kit 自用阶段 AUTH 的取值，作为示例登记，不是固定下限）。

<!-- registry:exclusions:begin -->
| Token | `cleanup_task_resources` 下限（18） | `delete_task_remote_branch` 下限（11） | 阶段 AUTH（13） | 其他用法 |
|---|---|---|---|---|
| `dirty_worktree` | ✓ |  |  |  |
| `ignored_files_in_worktree` | ✓ |  |  |  |
| `unmerged_or_unarchived_branch` | ✓ |  |  |  |
| `remote_branch_delete` | ✓ |  | ✓ |  |
| `path_not_in_ledger` | ✓ | ✓ |  |  |
| `row_outside_snapshot_or_bounds` | ✓ | ✓ |  |  |
| `evidence_hold_original` | ✓ |  |  |  |
| `keep_row` | ✓ |  |  |  |
| `other_task` | ✓ | ✓ |  |  |
| `symlink_or_root_escape` | ✓ |  |  |  |
| `virtual_or_foreign_mount` | ✓ |  |  |  |
| `recent_write_24h` | ✓ |  |  |  |
| `open_files` | ✓ |  |  |  |
| `erase_or_delete_base_device` | ✓ |  |  |  |
| `operate_non_leased_resource` | ✓ |  |  |  |
| `force_flags` | ✓ | ✓ |  |  |
| `merge` | ✓ | ✓ | ✓ |  |
| `release` | ✓ | ✓ | ✓ |  |
| `default_or_protected_branch` |  | ✓ |  |  |
| `pr_not_merged` |  | ✓ |  |  |
| `remote_head_mismatch` |  | ✓ |  |  |
| `cleanup_task_resources` |  | ✓ | ✓ | 兼用，见 3.3 |
| `tag` |  | ✓ | ✓ |  |
| `core_change` |  |  | ✓ |  |
| `record_schema_v1_change` |  |  | ✓ |  |
| `validator_default_change` |  |  | ✓ |  |
| `required_mode_enable` |  |  | ✓ |  |
| `adopter_change` |  |  | ✓ |  |
| `host_or_environment_action` |  |  | ✓ |  |
| `real_environment_operation` |  |  | ✓ |  |
| `version_change` |  |  | ✓ |  |
| `source_change` |  |  |  | F-01：批准前签发的 AUTH 与任何 `plan_only` AUTH 必须排除 |
| `phase_execution` |  |  |  | F-01：`plan_only` AUTH 的批准前排除（兼用，见 3.3） |
<!-- registry:exclusions:end -->

AUTH 记录可以另加项目或任务自有的 exclusion token（例如本 Kit 自用 AUTH 中的 `implementation`、`tool_or_runtime_install`、`worktree`）；
它们不需登记，但不得与 3.1 的 action 词汇重名（3.3 的兼用集合除外）。

### 3.3 兼用规则

<!-- registry:dual-use:begin -->
允许同时作为 action 与 exclusion token 的集合显式为：`phase_execution`、`plan_only`、`cleanup_task_resources`。
<!-- registry:dual-use:end -->

此外两列不相交。兼用 token 只在对应种类的 AUTH 中作为 action：`plan_only` 只在规划生命周期 AUTH、`phase_execution` 只在阶段执行 AUTH、
`cleanup_task_resources` 只在任务资源清理 AUTH 中作为 action；在其他 AUTH 中只能作为 exclusion（例如阶段 AUTH 与分支删除 AUTH 都排除
`cleanup_task_resources`，`plan_only` AUTH 排除 `phase_execution`）。当前 Kit 记录中实际兼用的是 `phase_execution` 与 `cleanup_task_resources`；
`plan_only` 允许兼用但尚无 exclusion 用法。

## 4. Revalidation trigger（R2 phase doc §6.3；V-REG-2）

<!-- registry:triggers:begin -->
| Trigger | 命中条件 | 由谁 revalidate | 效果 |
|---|---|---|---|
| `scope_changed` | 记录 scope 所覆盖的对象或范围改变 | writer 提出，签发者决定 | 依赖该记录的授权为 `UNKNOWN` 直至重新确认 |
| `authority_revoked` | 签发者或其 Decision 被撤销 / 取代 | 签发者 | 同上 |
| `baseline_changed` | 记录声明的基线 commit / 版本变化 | writer | 重算绑定；不一致即 `UNKNOWN` |
| `independent_review_findings` | 任一 required-independent lane 提出指向该记录对象的 finding | 该记录 owner 按 M-03 处置 | 处置前不得据以签发新授权；对已签发 AUTH 的效果见 [`planning-lifecycle.md`](planning-lifecycle.md) |
| `architecture_review_findings` | 同上，限 Architecture lane | 同上 | 同上 |
| `quality_review_findings` | 同上，限 Quality lane | 同上 | 同上 |
| `design_digest_changed` | 被绑定的设计文件字节变化 | writer 提出分类；reviewer 或 Human 确认 | editorial 确认前绑定 `UNKNOWN`；substantive 需新 Decision |
| `plan_digest_changed` | 被绑定的 plan 字节变化 | 同上 | 同上 |
| `phase_doc_digest_changed` | 被绑定的 phase doc 字节变化 | 同上 | 同上 |
| `plan_revision_substantive` | plan 出现 substantive revision | Product Lead | 依赖旧 plan 的 Decision / AUTH 需重新批准 |
| `resource_ledger_changed` | 已授权行的 kind / host / locator / retention 改变，或快照与有界类别之外的行将被纳入；新增行本身不触发 | cleanup / 分支删除 AUTH 签发者 | 该 AUTH 对受影响行为 `UNKNOWN` |
| `environment_lease_lost_or_expired` | 依赖的 lease 丢失、过期或被回收 | 持有 lease 的 lane | 依赖该 lease 的授权动作立即停止 |
<!-- registry:triggers:end -->

## 5. 台账与 reservation 词汇（与 schema 及共享库常量一致；S2-Q-04）

<!-- registry:vocab:begin -->
| 词汇 | 取值 |
|---|---|
| ledger `kind` | `branch`、`cache`、`capture`、`clone`、`derived_data`、`env_clone`、`export`、`lease`、`result_bundle`、`worktree` |
| ledger `state` | `live`、`observed_absent`、`release-failed`、`released`、`retained`、`transferred` |
| `release_trigger`（字符串形式；另有 `{"date": "<ISO-8601>"}`） | `assignment_close`、`handoff`、`phase_exit`、`pr_merge` |
| `release_evidence.method` | `filesystem_stat`、`git_ls_remote`、`hosting_api`、`platform_event`、`receipt` |
| `created_at_source` | `executor_clock`、`platform_event`、`pr_created` |
| reservation `env_policy` | `clone-per-task`、`designated-exclusive`、`none` |
| lease `mode` | `exclusive`、`shared-read` |
| lease 审计事件 | `acquire`、`reclaim`、`release`、`renew`、`transfer` |
| `--timeliness` 事件 kind | `branch_absent`、`deletion`、`pr_merge`、`reconcile`、`writeback_merge` |
<!-- registry:vocab:end -->

adopter 可在 Profile `extensions` 中登记 `<project-namespace>.<kind>` 形式的台账 kind 与 lease kind；未登记的 kind 阻止 cleanup。

## 6. 维护规则

- 新码、新 token、新 action、新 trigger 先进 `kos_workspace.py` 常量表（只追加，碰撞即抛错），同一 PR 内更新本表；V-REG-1 / V-REG-2 失败即不得合并。
- 码的退出码改变、码的删除或改义属于合同的 substantive 修订，须新 Decision；登记表按现值记录，不提前写入未决定的值（例：KOS3517、KOS3527）。
  FIX-2 的 KOS3527 退出映射改变（0 → 2）即依 `PD-KOS-WORKSPACE-001-R2-FIX-2`；KOS3517 经评估保持 1。
- 本表不登记 adopter 数据、主机名或项目自有 token。

# Authorization: AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX — KOS-WORKSPACE-001 R2 S4 的 kos_ledger_check.py 限定修复（phase_execution）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R2 S4 scoped fix of scripts/kos_ledger_check.py (S3-Q-02 / R2S3-06, R2S3-05) and appended tests (phase_execution)",
  "status": "consumed",
  "updated_at": "2026-10-01T15:30:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55"},
      {"kind": "sha256", "identity": "scripts/kos_ledger_check.py", "sha256": "10b3bc7e14f14bf5ad58133bec308a3efff7329d05f6fef3ceb3f782e7c026b7"},
      {"kind": "sha256", "identity": "tests/test_kos_ledger_check.py", "sha256": "f8ca7c00966dfddae5aa16e22b19ac42bac309ce38495491ac66653337836dca"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2 sub-step S4 only (PR #22, branch kos-workspace-001/r2-s4-plan-check): in addition to the S4 file list of docs/design/kos-workspace-001-phase-R2.md section 3.2, (1) scripts/kos_ledger_check.py limited to making ledger_rows_at fail closed when git show fails (an empty result only when git ls-tree proves the path is absent at that commit; every other failure is unreadable and --registration exits 2 with an existing token, never silently passing) and to URL-encoding the branch name in the GitHub API paths of branch() and branch_rules() (urllib.parse.quote with safe='/'), with no other behavior, signature, exit code, diagnostic code or token change; (2) tests/test_kos_ledger_check.py limited to appending tests for those two fixes, with no existing test removed or weakened; (3) the S4 row of tests/fixtures/kos_plan_r2_allowlist.json may list those two paths, annotated with this authorization id; plus the R2 records of this change under the W allowance; merge only under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 after the section 7.4 open-finding count is 0",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release", "tool_or_runtime_install", "worktree", "registry_or_diagnostic_code_change", "other_s3_deliverable_change"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX",
    "issued_at": "2026-10-01T13:55:00+08:00",
    "expires_at": "2026-10-03T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "consumed"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | consumed |

---

本记录只证明一项权威决定被记录。它不是认证令牌，也不能让工具仅凭 `status: active` 执行外部、
破坏性、merge 或 release 动作。

- **来源：** Human 确认原文 [`human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`](../product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md)
  （sha256 `807d3af87769caae504d5a79a8d4df5ec1a6f5a69025b393e967fab3035ff482`）第 2 节；`action`、`target`、`decision_source`、`supersedes_ref`、`consumption_state`、`issuer_role`、`expires_at`、`artifact_bindings`、`scope`、`exclusions`、
  `revalidation_triggers` 逐字取自该节；`issued_at` 为 Human 确认该原文的聊天时间 2026-10-01 13:55 +08:00（原文“issued_at：Human 确认本文件的聊天时间”）。
- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md) History（S4 条目）→ 本 AUTH → `decision_source`
  [`PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`](../product-decisions/KOS-WORKSPACE-001-R2-S4-ledger-fix.md)（`accepted`）。按 W 限制与原文第 3 节，**不**改 Assignment 顶层
  `authorization_refs`（仍为 [`AUTH-KOS-WORKSPACE-001-R2`](KOS-WORKSPACE-001-R2.md)）。
- **`artifact_bindings`：** 后两项为 `scripts/kos_ledger_check.py` 与 `tests/test_kos_ledger_check.py` 在 `main` `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9` 上的 SHA-256（原文第 2 节；
  记录中的 `identity` 为仓库路径，提交点写在本说明）。PR #22 改动前两文件字节与之相同（Executor 在改动前复算，见 Assignment History），故本 AUTH 适用。
- **本 AUTH 上不放任何 `kos.*` extension**，因此无 scope 镜像要求。
- **`issuer_role`** 逐字等于 Assignment `responsibilities.product_approver`。
- **范围边界：** `merge` 与 `remote_branch_delete` 在 exclusions 中：PR #22 的 merge 由 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 授权（且须 §7.4 open 计数为 0），RES-12 的删除由
  [`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`](KOS-WORKSPACE-001-R2-branch-delete.md) 授权。
- **消费：** PR #22 squash-merge 后即用尽；在下一个记录 PR（S5 PR 或 `kos-workspace-001/r2-rec-<n>-<slug>`）中标 `consumed`（原文第 3 节）。
- **签发：** 由 Executor 按 Human 确认的原文记录；Executor 未作出任何授权决定。
- **消费（2026-10-01 追加；S5 记录 PR）：** 本 AUTH 的唯一用途（S4 PR [#22](https://github.com/shchnk1103/kos-agent-kit/pull/22) 内对 `scripts/kos_ledger_check.py` 的两处限定修复、
  `tests/test_kos_ledger_check.py` 的追加测试与 allowlist 标注）已随 PR #22 squash-merge 进入 `main`（`1b8aa1ce7e90777efed789f5c0f0a4aa01474161`，单 parent `a10cad9`，2026-10-01 14:16:43 +08:00；
  head `5a74d669821ba3941a251d73c4a8ba9721cde0f5`）完成，故标 `status: consumed`、`consumption_state: consumed`（原文第 3 节“PR #22 squash-merge 后即用尽……标 `consumed`”；Human 2026-10-01 14:54 +08:00
  逐字确认的 S4 findings 处置原文 [`human-seen/2026-10-01-1442-S4-findings-disposition.md`](../product-decisions/human-seen/2026-10-01-1442-S4-findings-disposition.md) 第 2、4 节）。
  S5 及以后的任何步骤不得据本 AUTH 改动 `scripts/kos_ledger_check.py` 或 `tests/test_kos_ledger_check.py`。上文各条描述签发时的状态，按 append-only 不改。

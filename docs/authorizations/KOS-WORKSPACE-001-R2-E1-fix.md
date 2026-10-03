# Authorization: AUTH-KOS-WORKSPACE-001-R2-E1-FIX — KOS-WORKSPACE-001 R2 E-1 合并修复批（子步骤 FIX-1，phase_execution）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2-E1-FIX",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R2 consolidated E-1 fix batch: sub-step FIX-1 scoped fixes of kos_cleanup, kos_ledger_check and kos_lease with appended tests (phase_execution)",
  "status": "consumed",
  "updated_at": "2026-10-03T15:00:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R2-E1-FIX"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55"},
      {"kind": "sha256", "identity": "scripts/kos_cleanup.py", "sha256": "ee9a35118f56b575e6385deeed6754e5190b48c3f277b9fa2f310dfd502aec79"},
      {"kind": "sha256", "identity": "tests/test_kos_cleanup.py", "sha256": "a20d068ce1b225ac300b69c5147dfb0734fb2139d9b5deb2f181e6a386896d3e"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_cleanup_world.json", "sha256": "45041a0f0986646778bad52ed1f696e8e3e81112b378645b4dfdb9b2f9937faf"},
      {"kind": "sha256", "identity": "scripts/kos_ledger_check.py", "sha256": "75f891bb099b99581d0edd9aa06ccd5c1cd52e6754c012a070cc2dfb8aacaa01"},
      {"kind": "sha256", "identity": "tests/test_kos_ledger_check.py", "sha256": "4d2f2b8b1403e4e91e82a83b732c413f632c50599c521656b3f50cca10c6c4b2"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_events.json", "sha256": "eaf216f3d0211b887980d849b2ee74598a3c6dbfaed6801c050c36ae25593fac"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_observations.json", "sha256": "eb5290ddb756979cc39163ceb12e204066289f3a5d8cf6476f55a8564b3229af"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_world.json", "sha256": "7b024837b7c918d9f21f69ca4ed5e0a7f1032a68dcef22355a9be853a230ab46"},
      {"kind": "sha256", "identity": "scripts/kos_lease.py", "sha256": "4357a3dfe5b58226f8680551eeebda3c84ed5e72ab06fdf148b1e6b7f5448e63"},
      {"kind": "sha256", "identity": "tests/test_kos_lease.py", "sha256": "db261a4135dfa2937b71600d1e9f1825ef8fcecb994d11bd67a82441e26b0eff"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_lease_cases.json", "sha256": "3da596dc44cd809b2decdab27e909b7f3982958d74c7e8ea5df522777223b1b1"},
      {"kind": "sha256", "identity": "tests/test_kos_plan_check.py", "sha256": "6f0535352aa84429e445d620a58097861aa62bdcd6025a8d788ecb010ed402cf"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_plan_r2_allowlist.json", "sha256": "b20596c61daed17ce324bc635307254149310a9afab9c677ffab81a5fb8e323c"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2 sub-step FIX-1 only (one PR, branch kos-workspace-001/r2-fix-1-e1-batch, inserted between S6 and S7 by PD-KOS-WORKSPACE-001-R2-E1-FIX), limited to the items of section 2 of the confirmed text, each failing closed with existing diagnostic codes and tokens only and with no schema, code-table or exit-code-mapping change: (1) scripts/kos_cleanup.py limited to R2S5-01, R2S5-02 (no receipt schema change), R2S5-04, R2S5-09, S5-Q-02, S5-Q-05 (no schema change) and file mode 100755 (S5-Q-06); (2) tests/test_kos_cleanup.py and tests/fixtures/kos_cleanup_*.json limited to appended tests and fixture entries for the S5-Q-01 surviving mutants G3 G14 G16 G17 W3 W5 W6 W9 B3 B4 B6 B9 B10 D1 D4 D13 D14 D16 D19, for (1) using the fake git runner only, and st_dev injection for host-filesystem independence (S6-Q-04, R2S6-08); (3) scripts/kos_ledger_check.py limited to R2S4-01 / S4-Q-02 / the remaining S3-Q-02 blind spot, the S3-Q-04 token preservation at the kos_ledger_check.py call site only, the S3-Q-06 docstring, S5-Q-08, S6-Q-05, the --consistency pr_ref check for pr_merge branch rows, fail-closed envelope extraction in ledger_rows_at (R2S4-05, this file only) and an added record_unreadable for --registration git failures (R2S4-06, this file only); (4) tests/test_kos_ledger_check.py and tests/fixtures/kos_ledger_*.json limited to appended tests for (3) and the LiveObserver.pull path (S4-Q-04 U8), and moving the existing main guard to the end of the test file (R2S4-09, S4-Q-07); (5) scripts/kos_lease.py limited to R2S6-01 and R2S6-02 / S6-Q-03, and tests/test_kos_lease.py and tests/fixtures/kos_lease_*.json limited to appended tests for those fixes, the S6-Q-02 surviving mutants A4 A5 A6 A7 A10 A11 R4 O5 O9 P1 P2 P4 X4 and M26 (S6-Q-01); (6) tests/test_kos_plan_check.py limited to appended tests for S4-Q-04 P4 and P5, scripts/kos_plan_check.py unchanged; (7) tests/fixtures/kos_plan_r2_allowlist.json limited to adding one FIX-1 step row that mirrors this scope, annotated with this authorization id; (8) the confirmed text verbatim, the new Decision and AUTH records of this change, the R2 records under the W allowance and SUPP-1 item 6, and for FIX-1 the envelope current_phase and the Stage dependencies R2 row; no existing test removed or weakened; no change to scripts/kos_workspace.py, scripts/kos_plan_check.py, scripts/kos_validate.py, schemas/, .github/, core/ or any other file; an item that needs anything beyond this is stopped and reported, not worked around; merge only under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 as declared by PD-KOS-WORKSPACE-001-R2-E1-FIX after the section 7.4 open-finding count is 0",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release", "tool_or_runtime_install", "worktree", "registry_or_diagnostic_code_change", "shared_library_change", "workspace_schema_change", "other_deliverable_change"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R2-E1-FIX",
    "issued_at": "2026-10-03T11:53:00+08:00",
    "expires_at": "2026-10-10T23:59:59+08:00",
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

- **来源：** Human 确认原文 [`human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`](../product-decisions/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md)
  （sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`）第 5 节；`record_id`、`title`、`status`、`revalidation_triggers`、`parent_refs`、`action`、`target`、`artifact_bindings`、`scope`、`exclusions`、`issuer_role`、
  `decision_source`、`expires_at`、`supersedes_ref`、`consumption_state` 逐字取自该节的 JSON；`issued_at` 与 `updated_at` 为 Human 确认该原文的聊天时间 2026-10-03 11:53 +08:00
  （原文“`issued_at` 在落库时填入确认时刻”）。
- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md) History（2026-10-03 11:53 条目）→ 本 AUTH → `decision_source`
  [`PD-KOS-WORKSPACE-001-R2-E1-FIX`](../product-decisions/KOS-WORKSPACE-001-R2-E1-fix.md)（`accepted`）。按 W 限制与原文第 5 节，**不**改 Assignment 顶层
  `authorization_refs`（仍为 [`AUTH-KOS-WORKSPACE-001-R2`](KOS-WORKSPACE-001-R2.md)）。
- **`artifact_bindings`：** 14 项均为 `main` `c2280de3ba399865e09aacfef35717f8d099ec26` 上的 SHA-256（`identity` 为仓库路径，提交点写在本说明）。FIX-1 改动前 Executor 在该提交上逐项复算，
  14 项全部一致（2026-10-03 11:56，Assignment History），故本 AUTH 适用。
- **本 AUTH 上不放任何 `kos.*` extension**，因此无 scope 镜像要求。
- **`issuer_role`** 逐字等于 Assignment `responsibilities.product_approver`。
- **范围边界：** `merge` 与 `remote_branch_delete` 在 exclusions 中：FIX-1 PR 的 merge 由 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`（经 `PD-KOS-WORKSPACE-001-R2-E1-FIX` 声明）授权，且须 §7.4 open 计数为 0；
  RES-16 的删除由 [`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`](KOS-WORKSPACE-001-R2-branch-delete.md) 授权。`cleanup_task_resources` 与 `real_environment_operation` 在 exclusions 中：本 AUTH
  不授权对任何真实路径运行 `kos_cleanup --apply`，也不授权任何真实 lease 操作（原文第 6 节）。
- **消费：** 只用于一个 PR（FIX-1）。FIX-1 squash-merge 后即用尽，在下一个记录 PR（S7 PR 或 `kos-workspace-001/r2-rec-<n>-<slug>`）中标 `consumed`；PR 中未完成的项如实列出，保持 carried，
  不得以本 AUTH 再开第二个 PR；到 `expires_at` 仍未合并即作废。
- **签发：** 由 Executor 按 Human 确认的原文记录；Executor 未作出任何授权决定。
- **消费（2026-10-03 追加；S7 记录 PR）：** 本 AUTH 的唯一用途（FIX-1 PR [#26](https://github.com/shchnk1103/kos-agent-kit/pull/26) 内 [E1] 第 2 节各项的限定修复、追加测试、fixture 追加与 allowlist FIX-1 行）已随 PR #26 squash-merge 进入 `main`
  （`6878b9a13c1f84e9904044d059cd9473878ae7ef`，单 parent `c2280de`，2026-10-03 12:55:49 +08:00；head `9f9f56e405875c7bb40729739594257fd4903796`）完成，故标 `status: consumed`、`consumption_state: consumed`
  （原文第 5 节“FIX-1 squash-merge 后即用尽……标 `consumed`”；Human 2026-10-03 14:43 +08:00 逐字确认的 FIX-1 findings 处置原文
  [`human-seen/2026-10-03-1329-FIX1-findings-disposition.md`](../product-decisions/human-seen/2026-10-03-1329-FIX1-findings-disposition.md) 第 4 节第 3 项）。PR #26 中未完成的项（R2S5-02 的 trigger / closeout / receipt、R2S5-04、
  R2S6-01 的 Profile 部分）保持 carried，载体按该原文 G-3 为 FIX-2（尚未签发）。S7 及以后的任何步骤不得据本 AUTH 改动代码、测试或 fixture；上文各条描述签发时的状态，按 append-only 不改。

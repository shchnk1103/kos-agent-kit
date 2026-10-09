# Authorization: AUTH-KOS-WORKSPACE-001-R5 — KOS-WORKSPACE-001 阶段 R5（phase_execution）

```kos-record
{
  "schema_version": {
    "major": 1,
    "minor": 0
  },
  "record_id": "AUTH-KOS-WORKSPACE-001-R5",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 phase R5 authorization (phase_execution, phase doc Rev 6: S1 ledger archive and record-only PRs)",
  "status": "active",
  "updated_at": "2026-10-09T21:02:00+08:00",
  "revalidation_triggers": [
    "scope_changed",
    "authority_revoked",
    "baseline_changed",
    "phase_doc_digest_changed",
    "plan_digest_changed",
    "design_digest_changed",
    "plan_revision_substantive",
    "independent_review_findings"
  ],
  "parent_refs": [
    "KOS-WORKSPACE-001",
    "PD-KOS-WORKSPACE-001-PHASE-R5"
  ],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {
        "kind": "sha256",
        "identity": "docs/design/kos-workspace-001-phase-R5.md",
        "sha256": "3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a"
      },
      {
        "kind": "sha256",
        "identity": "docs/design/kos-workspace-001-plan.md",
        "sha256": "b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24"
      },
      {
        "kind": "sha256",
        "identity": "docs/design/kos-workspace-001-resource-ledger-lease-planning.md",
        "sha256": "921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5"
      },
      {
        "kind": "sha256",
        "identity": "docs/product-decisions/human-seen/2026-10-08-1455-ledger-archive-decision-draft.md",
        "sha256": "58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb"
      }
    ],
    "scope": "KOS-WORKSPACE-001 phase R5 sub-step S1 and record-only PRs only, as specified in docs/design/kos-workspace-001-phase-R5.md (sha256 3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a, git blob d031beda37b3ccec80598e5e338dfb6099c44a89) sections 3.1-3.7 and 4: on branch kos-workspace-001/r5-s1-ledger-archive and record-only branches kos-workspace-001/r5-rec-<n>-<slug>, at most 2 kos-workspace-001/r5- rows in total including r5-rec branches, a third never registered; the files listed per sub-step in section 3.2 plus allowlist W5 (docs/assignments/KOS-WORKSPACE-001.md limited to envelope extensions[\"kos.resource-ledger\"] including the new archive pointer, updated_at and current_phase, the derived Resource Ledger table with its archive note paragraph, the Current Status mirror and append-only History entries, and in S1 c1 only the top-level authorization_refs switch, append-only extensions[\"kos.planning\"] phase_docs and authorization_history entries and the Stage dependencies R2/R5 rows; plus the append-only R5 evidence record); in S1 c1 the consumption fields of AUTH-KOS-WORKSPACE-001-R2 allowed by ops/planning-lifecycle.md section 5, and tests/test_kos_templates_scratch.py limited to making the V-TPL-1 negative controls target the AUTH named by the Assignment top-level authorization_refs and its expires_at, through one small helper reading that ref (glob limited to KOS-WORKSPACE-001-*.md) and the matching docstrings; byte-identical landing of human-seen texts, change maps and review reports, new files only, under docs/product-decisions/human-seen/ and docs/reviews/, append-only review index and disposition records, and byte-identical non-Markdown machine outputs, new files only, under docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ and docs/evidence/KOS-WORKSPACE-001-R5/; the ledger archive implementation of section 3.4 including the additive optional archive field in schemas/kos-resource-ledger-v1.schema.json and no other schema change, and scripts/kos_cleanup.py and scripts/kos_plan_check.py limited to passing Profile envelope limits, obtained through shared kos_workspace helpers (an unreadable Profile fails closed), to their record_envelope_text and load_records_checked calls, including an optional limits=None keyword parameter on the functions listed in section 3.4 (6), with append-only tests; the first archive (RES-8..RES-22) with its evidence record; fixture tests in temporary directories only; pushes, opening the R5 pull requests and, after the pull request is open, one pull request comment per push whose body is exactly @codex review (one re-request on no response); merge only under the merge clauses M-S1 and M-REC of the approval Decision; no other GitHub comment, reply, review or label; no host resource is touched; neither the real-path kos_cleanup --apply ban nor the real lease/adapter ban is lifted",
    "exclusions": [
      "core_change",
      "record_schema_v1_change",
      "validator_default_change",
      "required_mode_enable",
      "adopter_change",
      "host_or_environment_action",
      "real_environment_operation",
      "cleanup_task_resources",
      "remote_branch_delete",
      "version_change",
      "merge",
      "tag",
      "release",
      "tool_or_runtime_install",
      "worktree"
    ],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R5",
    "issued_at": "2026-10-09T21:02:00+08:00",
    "expires_at": "2027-03-31T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | active |

---

本记录只证明一项权威决定被记录。它不是认证令牌，也不能让工具仅凭 `status: active` 执行外部、
破坏性、merge 或 release 动作。

- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md) 顶层 `authorization_refs` → 本 AUTH →
  `decision_source` [`PD-KOS-WORKSPACE-001-PHASE-R5`](../product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md)（`accepted`）。
- **形态：** `action: phase_execution`。`artifact_bindings` 绑定 phase doc Rev 6、plan、设计文档与 ledger archive Decision 原文。本 AUTH 不放 `kos.*` extension。
- **`issuer_role`** 逐字等于 Assignment `responsibilities.product_approver`。
- **`expires_at`：** `2027-03-31T23:59:59+08:00`，由 Human 在 2026-10-09 21:02 的确认句中写出。
- **`supersedes_ref: null`：** R2A 以 `consumed` 与 `authorization_history.replaced_by` 接续，不把 R2A 标为 `superseded`。
- **范围边界：** `merge` 与 `remote_branch_delete` 留在 exclusions。merge 由 PD-R5 的 `#M-S1` / `#M-REC` 授权。远端分支删除由 [`AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`](KOS-WORKSPACE-001-R5-branch-delete.md) 授权。`tool_or_runtime_install` 与 `worktree` 在 exclusions 中。
- **禁令：** scope 写明两项禁令都不解除。`cleanup_task_resources`、`real_environment_operation`、`host_or_environment_action` 仍在 exclusions。
- **消费：** 保持 `unconsumed`。本 AUTH 授权的最后一个 PR 合并后，在下一阶段 Entry 的记录 PR 中标 `consumed`。
- **签发：** 由 Executor 按批准 Decision 记录；Executor 未作出任何授权决定。`issued_at` 与 `updated_at` 为 Human 确认时刻 `2026-10-09T21:02:00+08:00`。

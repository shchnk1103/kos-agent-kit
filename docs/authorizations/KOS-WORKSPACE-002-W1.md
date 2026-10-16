# Authorization: AUTH-KOS-WORKSPACE-002-W1 — KOS-WORKSPACE-002 阶段 W1（phase_execution，只含 S1）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-002-W1",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-002 phase W1 authorization (phase_execution, phase doc Rev 2, S1 only)",
  "status": "active",
  "updated_at": "2026-10-16T23:11:28+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-002", "PD-KOS-WORKSPACE-002-PHASE-W1"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-002",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-002-phase-W1.md", "sha256": "ff2d9f50070c3e1cd089c29db393a8e6785ed5952aec3cd29936aa64743f6ac2"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-002-plan.md", "sha256": "1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0"}
    ],
    "scope": "phase_execution of W1 step S1 only, limited to the exact path list of phase doc section 6.1: the W-DOC closeout commit (section 2: carrier_history entry for PR #52, AUTH-KOS-WORKSPACE-002-WDOC consumed, History, the final-H check report, the Human quotes attachment); new scripts/kos_inventory.py (read-only inventory, section 3) with tests/test_kos_inventory.py (V-W1-1..10), tests/fixtures/kos_workspace_vrows.json and tests/fixtures/kos_plan_w1_allowlist.json; CHANGELOG.md; contract registry files only where required; the phase doc section 10 Q3 fix in tests/test_kos_cleanup.py only; the W1 records; ledger row RES-1 (the box clone) only; one box run of the inventory landed as docs/evidence/KOS-WORKSPACE-002-W1-inventory.md; the read-only T3 reconcile of section 6.4 recorded in History; docs/reviews/ reports of section 9; fail-closed fixes revealed by tests only within these paths",
    "exclusions": ["merge", "remote_branch_delete", "cleanup_task_resources", "tag", "release", "version_change", "core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "worktree", "tool_or_runtime_install"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-002-PHASE-W1",
    "issued_at": "2026-10-16T23:04:00+08:00",
    "expires_at": "2026-12-31T23:59:59+08:00",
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

本记录不是认证令牌。链：Assignment（`phase_execution`）→ 本 AUTH → `PD-KOS-WORKSPACE-002-PHASE-W1`。执行者与硬规则同 phase doc 6.3。merge 与远端 head 删除只由 W1-3 授权。box 上的一次只读盘点运行与 phase doc 6.4 的只读 reconcile 不属于 `host_or_environment_action`；改动 git 配置、credential 或任何环境设置属于该排除项，不授权。不授权：任何资源的删除或移动、`git worktree prune`、`kos_cleanup --apply`、真实 lease 或 adapter、worktree、工具安装、W2 及以后的阶段。消费记录随 W1 closeout 写入（W1-4）。

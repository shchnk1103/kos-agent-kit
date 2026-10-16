# Authorization: AUTH-KOS-WORKSPACE-002-WDOC — KOS-WORKSPACE-002 阶段 W-DOC（phase_execution，只含 S1）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-002-WDOC",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-002 phase W-DOC authorization (phase_execution, phase doc Rev 7, S1 only)",
  "status": "consumed",
  "updated_at": "2026-10-16T23:08:37+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-002", "PD-KOS-WORKSPACE-002-PHASE-WDOC"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-002",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-002-phase-W-DOC.md", "sha256": "ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-002-plan.md", "sha256": "1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0"}
    ],
    "scope": "phase_execution of W-DOC step S1 only, limited to the exact path list of phase doc section 7.1: ops/workspace-resources.md, ops/planning-lifecycle.md, ops/kos-2.1-operational-maturity.md and ops/contract-registry.md (rule edits of phase doc section 3, new tokens and event kind); templates/docs/plans/_phase_template.md and templates/docs/assignments/_template.md; schemas/kos-resource-ledger-v1.schema.json (keys carrier_rules, carrier_prefix required under w-doc-1, carrier_history items of two shapes, full entry or closeout terminal item, shape only); scripts/kos_ledger_check.py and scripts/kos_workspace.py (w-doc-1 rule set per phase doc sections 4 and 5: carrier PR enumeration, carrier_history closeout with the terminal-item cutoff judged by --closeout as ledger_drift and bound to the closeout PR itself, T2 keyed by PR number and head ref, T3, --derive-merged, --query-prs, fail-closed --discover-prefix for open PR heads); tests/test_kos_ledger_check.py, tests/test_kos_ledger_archive.py (V-ARC-12 rewritten per phase doc section 5), tests/test_kos_workspace_schemas.py, tests/fixtures/kos_workspace_vrows.json, tests/test_kos_contract_registry.py and tests/test_kos_templates_scratch.py (only where required), new tests/test_kos_ledger_wdoc.py, new tests/fixtures/kos_plan_wdoc_allowlist.json and new tests/fixtures/kos_ledger_wdoc_*.json (V-WDOC-1..19, including T3, --query-prs, branch_absent and the closeout terminal item; no kos-plan-check advisory); CHANGELOG.md Unreleased entry; docs/design/kos-workspace-002-phase-W-DOC.md, docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md and this AUTH; docs/assignments/KOS-WORKSPACE-002.md (phase switch, kos.resource-ledger version 1.0-proposed with carrier_rules w-doc-1, carrier_prefix, no rows and the PR #51 carrier_history entry, Resource Ledger section, History); docs/authorizations/KOS-WORKSPACE-002-plan-only.md (consumed per WD-2 only); docs/product-decisions/human-seen/ (WA draft with its file name plus a .txt suffix, W-DOC confirmation file and W-DOC Rev 4 disposition, original bytes); docs/reviews/ (two W-DOC formal reports, two Rev 5, two Rev 6 and two Rev 7 diff-check reports, two S1 implementation reports, diff-only re-review reports per phase doc 7.3 item 4, the W0 PR #51 H-check report); fail-closed fixes revealed by tests only within these paths",
    "exclusions": ["merge", "remote_branch_delete", "cleanup_task_resources", "tag", "release", "version_change", "core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "worktree", "tool_or_runtime_install"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-002-PHASE-WDOC",
    "issued_at": "2026-10-16T20:31:00+08:00",
    "expires_at": "2026-12-31T23:59:59+08:00",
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

本记录只证明一项权威决定已被记录。它不是认证令牌，工具不能仅凭 `status: active` 就执行外部、破坏性、merge 或 release 动作。

- **A-01 链：** Assignment `KOS-WORKSPACE-002`（`authorization_action: phase_execution`）→ 本 AUTH → `decision_source` `PD-KOS-WORKSPACE-002-PHASE-WDOC`（`accepted`），该 Decision 批准的 phase doc 列在 `kos.planning.phase_docs`，digest 与本 AUTH 的 `artifact_bindings` 相同。
- **执行范围：** 由 agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）在 box clone `/workspace/kw001/kw002-work/kos-agent-kit` 中按 phase doc 7.2 的硬规则执行。GitHub 写入只限：push `kos-workspace-002/wdoc-s1`、开 S1 PR、编辑 PR 描述；不发 `@codex review`（Human 2026-10-16 15:56 关闭 Codex 自动审阅）。
- **不授权：** `merge` 和 `remote_branch_delete` 在 exclusions 里，S1 的 merge 与合并时删除由 Decision 条款 `WD-3` 单独授权（与 001 的做法一致）；任何路径上的 `kos_cleanup --apply`；真实 lease 或 adapter；worktree；工具安装；本地分支删除；改动 001；改动 Universe Keyboard；`VERSION`、tag、Release；W1 及以后的任何阶段。
- **`expires_at`：** `2026-12-31T23:59:59+08:00`，由 Executor 提议。它只收窄授权；Human 可以另行更改。
- **消费：** S1 合并后才消费；消费记录随 phase doc 第 8 节的 W-DOC closeout，不单独开 PR（phase doc 3.8 的新规则）。
- **消费记录（W-DOC closeout，追加）：** W-DOC S1（PR #52，最终 head `ede982122f9eb279b39701a7a01bbdc1322f2024`）已于 2026-10-16T21:42:20+08:00 squash-merge 为 `74e5035fcc8bacc54079d391b81323b869bcf70a`，远端 head 分支于 21:42:22 +08:00 删除，本 AUTH 的用途（W-DOC S1）已完成，于 `2026-10-16T23:08:37+08:00` 标为 `consumed`。依据：`PD-KOS-WORKSPACE-002-PHASE-W1` 条款 W1-2（按 WD-4，在 W1 S1 的第一个提交中标记）与 phase doc 第 8 节；这是合并后才发生的消费，写在下一个工作 PR（W1 S1，head `kos-workspace-002/w1-s1`）的 W-DOC closeout 提交中，并记入 Assignment History（`ops/planning-lifecycle.md` 第五节）。只改了 `status`、`updated_at`、`authorization.consumption_state`、Current Status 镜像行与本条追加说明；上文各条描述签发时的状态，按 append-only 不改。

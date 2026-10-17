# Authorization: AUTH-KOS-TASK-WORKSPACE-002-P1B — KOS-TASK-WORKSPACE-002 P1b（phase_execution）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-TASK-WORKSPACE-002-P1B",
  "record_type": "authorization",
  "title": "KOS-TASK-WORKSPACE-002 P1b authorization (phase_execution, phase doc Rev 3)",
  "status": "active",
  "updated_at": "2026-10-17T19:07:26+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-TASK-WORKSPACE-002", "PD-KOS-TASK-WORKSPACE-002-PHASE-P1B"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-TASK-WORKSPACE-002",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/plans/KOS-TASK-WORKSPACE-002/phase-P1b.md", "sha256": "20e7543ee969b6ad664e30a5aa798283d967a5294db9f577db35914166247a81"},
      {"kind": "file", "identity": "docs/product-decisions/human-seen/2026-10-17-1902-KTW002-request-rev5.md", "sha256": "8b174ba35648efac778f98c69ad4a4f9deff09b90459dbbd59c7b155fc5b0820"},
      {"kind": "file", "identity": "docs/product-decisions/human-seen/2026-10-17-1907-KTW002-Human-confirmation.md", "sha256": "d3d08a9e63e9bb85d509acee81ad4dc3468ce704e22e8560cac7c97d492e8d6b"}
    ],
    "scope": "P1b only, baseline main 85f81357050d62cfa4d5d5c53ec8e3ea3bd5e3fe, per the accepted phase doc. (1) Executor lane KOS-TASK-WORKSPACE-002/executor: write the allowlisted paths of request Rev 5 section 4, commit and push to carrier branch kos-task-workspace-002/p1b, open one PR; write the pilot CHECKPOINT/HANDOFF/ACCEPT entries in docs/tasks/KOS-TASK-WORKSPACE-002/; create the phase doc D4 fixtures only as isolated local clones under ~/.kos-work/kos-agent-kit/KOS-TASK-WORKSPACE-002/fixtures/<case>/ with origin removed, touching only allowlisted paths or empty commits, never pushed or merged; archive review reports byte-for-byte into docs/reviews/. (2) Pilot writer lane KOS-TASK-WORKSPACE-002/codex-pilot: after a valid HANDOFF to it, write ACCEPT, CHECKPOINT and HANDOFF entries in docs/tasks/KOS-TASK-WORKSPACE-002/BRIEF.md and log.md only, commit and push to kos-task-workspace-002/p1b only. (3) Reviewer and pilot-reader lanes are read-only: write only to /tmp/kos-reviews/kos-agent-kit/KOS-TASK-WORKSPACE-002/<lane_slug>-r<round>.md plus its .sha256 sidecar (or report the actual path) and never to Git or the task root; pilot-reader evaluates the phase doc D4 fixtures from the perspective lane named in its packet, read-only. (4) Coordinator host-local writes are limited to ~/.kos-work/kos-agent-kit/KOS-TASK-WORKSPACE-002/{review-packets,reviews,human-seen}/ and grant no Git write, review conclusion, finding disposition or merge.",
    "exclusions": ["reviewer_git_write", "schema_change", "validator_change", "script_change", "test_change", "template_change", "ci_change", "core_change", "other_ops_contract_change", "registry_change", "p1a_records", "f1_records", "kw002_records", "pr_53", "adopter_change", "universe_keyboard", "cross_host", "push_negative_fixtures", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-TASK-WORKSPACE-002-PHASE-P1B",
    "issued_at": "2026-10-17T19:07:26+08:00",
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

本记录只证明一项权威决定已被记录。它不是认证令牌，工具不能仅凭 `status: active` 就执行外部、破坏性、merge 或 release 动作。

- **A-01 链：** Assignment [`KOS-TASK-WORKSPACE-002`](../assignments/KOS-TASK-WORKSPACE-002.md)（`authorization_action: phase_execution`）→ 本 AUTH → `decision_source` [`PD-KOS-TASK-WORKSPACE-002-PHASE-P1B`](../product-decisions/KOS-TASK-WORKSPACE-002-PHASE-P1B.md)（`accepted`）。该 Decision 批准的 phase doc 列在 `kos.planning.phase_docs`，digest 与本 AUTH 的 `artifact_bindings` 相同。`issuer_role` 逐字等于 Assignment `responsibilities.product_approver`。
- **`artifact_bindings`：** phase doc（`sha256` 类，`20e7543e…` 完整值见上）与两份按原字节落库的 human-seen 文件（请求包 Rev 5、Human 确认原文）。`scope` 与 `exclusions` 逐字取自请求包 Rev 5 第 3 节。
- **`issued_at`：** `2026-10-17T19:07:26+08:00`，是确认原文落盘的时刻（host-local 文件 mtime），不是平台发送时间戳；本记录不声称二者相同。
- **调用预算：** 共 6 次，本次确认只授权调用 1（Executor）。调用 2–6 按顺序逐一另行派发；不授权 merge、分支删除、M-02 closeout、`VERSION`、tag 或 Release。
- **消费：** P1b PR 合并并完成 M-02 closeout 之后才消费；本记录创建时为 `active` / `unconsumed`。

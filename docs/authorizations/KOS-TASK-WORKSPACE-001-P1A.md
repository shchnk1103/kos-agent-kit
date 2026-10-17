# Authorization: AUTH-KOS-TASK-WORKSPACE-001-P1A — KOS-TASK-WORKSPACE-001 P1a（source_change）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-TASK-WORKSPACE-001-P1A",
  "record_type": "authorization",
  "title": "KOS-TASK-WORKSPACE-001 P1a authorization (source_change, optional ops contract and pointers)",
  "status": "consumed",
  "updated_at": "2026-10-17T18:05:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings"],
  "parent_refs": ["KOS-TASK-WORKSPACE-001", "PD-KOS-TASK-WORKSPACE-001-P1A"],
  "authorization": {
    "action": "source_change",
    "target": "KOS-TASK-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "file", "identity": "docs/product-decisions/human-seen/2026-10-17-1305-KTW001-P1a-request-rev3.md", "sha256": "797f8a4f195f62ce538da791b09c16f9cf3e0c11ce7619a0e805cfd3ef092174"},
      {"kind": "file", "identity": "docs/product-decisions/human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md", "sha256": "dd48f7db5a96ba92dfd69cb67d498a451b57c3cde3115b3fe6aa468bac0bbe32"}
    ],
    "scope": "P1a only, baseline main 72c73790b72d1f6dd5cea2b485e9d96b280142b2: create ops/task-workspace.md; add one pointer paragraph in README.md; add one Unreleased bullet in CHANGELOG.md after the ops/ai-budget-governance.md bullet; land this Assignment, PD-KOS-TASK-WORKSPACE-001-P1A, this AUTH, the human-seen confirmation file and the P1a review records; commit and push one carrier branch; open one PR",
    "exclusions": ["docs_tasks_creation", "pilot_assignment", "core_change", "schema_change", "validator_change", "script_change", "template_change", "test_change", "ci_change", "profile_change", "other_ops_contract_change", "kw002_records", "pr_53", "adopter_change", "remote_branch_delete", "version_change", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-TASK-WORKSPACE-001-P1A",
    "issued_at": "2026-10-17T13:10:27+08:00",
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

- **A-01 链：** Assignment [`KOS-TASK-WORKSPACE-001`](../assignments/KOS-TASK-WORKSPACE-001.md)（`authorization_action: source_change`）→ 本 AUTH → `decision_source` [`PD-KOS-TASK-WORKSPACE-001-P1A`](../product-decisions/KOS-TASK-WORKSPACE-001-P1A.md)（`accepted`）。`issuer_role` 逐字等于 Assignment `responsibilities.product_approver`。
- **`artifact_bindings`：** 绑定两份按原字节落库的 human-seen 文件：被确认的 Rev 3（digest 等于 Human 确认中引用的 digest）与 Human 确认原文。`scope` 与 `exclusions` 逐字取自 Rev 3 第 3 节；其中「the human-seen confirmation file」按 Human 确认的实施要求「按原字节分别保存 Rev 3 和本次 Human 确认」落为上述两份文件。
- **`issued_at`：** `2026-10-17T13:10:27+08:00`，是 Coordinator 观测到的 Human 确认收到时刻（Asia/Shanghai）。Human 写明以消息实际发送时间为准；平台发送时间戳未被观测，本记录不声称二者相同。
- **执行范围：** 由 Executor（Claude 独立执行会话）在 host-local task root `~/.kos-work/kos-agent-kit/KOS-TASK-WORKSPACE-001/repo` 中执行；GitHub 写入只限 push `kos-task-workspace-001/p1a` 与开一个 PR。P1a 审阅记录由 Reviewer lane 产出，Executor 不编写。
- **不授权：** merge、远端分支删除、P1b、`docs/tasks/`、试点 Assignment、KW002 记录、PR #53、`VERSION`、tag、Release，以及 Rev 3 第 4 节以外的任何路径。
- **消费：** P1a PR 合并后才消费；消费记录随后续由 Human 授权的记录更新落库。
- **消费（追加）：** 本 AUTH 于 `2026-10-17T14:39:52+08:00` 被 PR #55 的 squash 合并消费（merge commit `be0d373c49bdebcefeef6d73113cdb4da04e3303`，被授权 head `3c5341922d855a11a4fc499f7f1bd6823af9491f`）。依据 `ops/planning-lifecycle.md` 第五节（合并后才发生的消费写在 closeout，不单独开 record-only PR），记录在 M-02 closeout PR（head 分支 `kos-task-workspace-001/m02-closeout`）。本次只改 `status`、`authorization.consumption_state`、`updated_at` 与 Current Status 镜像行；`action`、`scope`、`exclusions`、`artifact_bindings`、`expires_at` 等其余字节不变。`action` 保持 `source_change`，与 action 登记表的不一致见 Assignment 残余 KTW001-R-02。

# Authorization: AUTH-KOS-WORKSPACE-002-PLAN — KOS-WORKSPACE-002 plan_only（W0 立项记录与 W-DOC phase doc 起草）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-002-PLAN",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-002 plan_only authorization (W0 founding records and W-DOC phase doc drafting only)",
  "status": "consumed",
  "updated_at": "2026-10-16T20:44:53+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-002", "PD-KOS-WORKSPACE-002-PLAN"],
  "authorization": {
    "action": "plan_only",
    "target": "KOS-WORKSPACE-002",
    "artifact_bindings": [
      {"kind": "file", "identity": "docs/design/kos-workspace-002-plan.md", "sha256": "1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0"},
      {"kind": "file", "identity": "docs/product-decisions/human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md", "sha256": "ea9c3458a8154e09bfe58e7897d843d62ff694ed97fda9fd4389e5a1c70a1730"}
    ],
    "scope": "plan_only: writing the KOS-WORKSPACE-002 W0 founding records listed in docs/product-decisions/human-seen/2026-10-16-1615-KW002-CM-rev3.md and drafting the W-DOC phase doc, its Decision draft and its AUTH draft on the agent box under /workspace/kw001/human-seen/ (not landed by this AUTH), against plan Rev 1 as bound in artifact_bindings; authorizes no phase doc approval, no phase AUTH, no implementation, no phase execution and no source_change",
    "exclusions": ["source_change", "phase_execution", "implementation", "phase_doc_approval", "phase_authorization_issuance", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "adopter_change", "version_change", "merge", "tag", "release", "core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "worktree", "tool_or_runtime_install"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-002-PLAN",
    "issued_at": "2026-10-16T17:22:00+08:00",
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

- **A-01 链：** Assignment `KOS-WORKSPACE-002`（`authorization_action: plan_only`）→ 本 AUTH → `decision_source` `PD-KOS-WORKSPACE-002-PLAN`（`accepted`）。`issuer_role` 与 Assignment 的 `responsibilities.product_approver` 逐字相同。
- **授权范围：** W0 立项记录的写入，以及 W-DOC phase doc、W-DOC Decision 草案、W-DOC AUTH 草案的起草。起草在 agent box 的 `/workspace/kw001/human-seen/` 进行，不由本 AUTH 落库。WD、WA 在本 AUTH 生效前已有的版本，是在 Human 方向输入下起草的草案；本 AUTH 生效之后的修订才属于授权起草。
- **立项 PR 的执行范围（随确认原话，不扩大本 AUTH 的 action）：** 由 agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）新建 box clone `/workspace/kw001/kw002-work/kos-agent-kit`（W0 期间不登记，W1 第一个登记对象）；不建 worktree；不安装任何工具，只用 box 上已有的 `git`、`gh`、`python3`。不发 `@codex review`（Human 2026-10-16 15:56 关闭 Codex 自动审阅）。GitHub 写入只限：push `kos-workspace-002/w0-founding`、开本 PR、编辑 PR 描述，以及 `PW0-M1` 规定的 squash-merge 与合并时删除远端 head 分支。
- **不授权：** 修改代码、脚本、schema、validator、CI、模板或 `ops/`；任何阶段执行；批准 phase doc；签发阶段 AUTH；`kos_cleanup --apply`（任何路径）；真实 lease 或 adapter 操作；host 或环境动作；worktree；工具安装；本地分支删除；除 `PW0-M1` 外的远端分支删除与 merge（`PW0-M1` 是 `PD-KOS-WORKSPACE-002-PLAN` 的条款，不由本 AUTH 授权）；修改 Universe Keyboard；`VERSION`、tag、Release。W0 不建台账（`kos.resource-ledger` 不加入 Assignment）。
- **`expires_at`：** `2026-12-31T23:59:59+08:00`，由 Executor 提议。它只收窄授权；Human 可以另行更改。
- **消费：** W-DOC phase doc 获批、W-DOC AUTH 签发时，由批准 Decision 写明本 AUTH 标为 `consumed`。这一变更和 W-DOC S1 一起落库，不单独开 PR；W-DOC 被拒、停止，或本 AUTH 在 S1 合并前到期时，随例外名单第 1 类或第 2 类的记录写入。
- **消费记录（W-DOC S1，追加）：** 按 `PD-KOS-WORKSPACE-002-PHASE-WDOC` 条款 `WD-2`（Human 2026-10-16T20:31:00+08:00 逐字确认），`AUTH-KOS-WORKSPACE-002-WDOC` 签发时本 AUTH 标为 `consumed`：其用途（W0 立项记录与 W-DOC phase doc、Decision 草案、AUTH 草案的起草）已完成，被批准的 phase doc 为 Rev 7（sha256 `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc`）。这是合并前可知的消费，按 phase doc 3.8 的新规则写在发生消费的同一 PR（W-DOC S1，head `kos-workspace-002/wdoc-s1`），并记入 Assignment History；只改了 `status`、`updated_at`、`authorization.consumption_state`、Current Status 镜像行与本条追加说明（`ops/planning-lifecycle.md` 第五节）。上文各条描述签发时的状态，按 append-only 不改。

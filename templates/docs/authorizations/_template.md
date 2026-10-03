# Authorization: <AUTH-ID — Title>

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-ID",
  "record_type": "authorization",
  "title": "Title",
  "status": "active",
  "updated_at": "TODO: ISO-8601 with timezone",
  "revalidation_triggers": ["scope_changed", "authority_revoked"],
  "authorization": {
    "action": "TODO",
    "target": "TODO",
    "artifact_bindings": [],
    "scope": "TODO",
    "exclusions": ["merge", "release"],
    "issuer_role": "Product Lead",
    "decision_source": "TODO",
    "issued_at": "TODO: ISO-8601 with timezone",
    "expires_at": "TODO: ISO-8601 with timezone",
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

本记录只证明一项权威决定被记录。它不是认证令牌，也不能让工具仅凭
`status: active` 执行外部、破坏性、merge 或 release 动作。

它必须由引用它的 Assignment 和一份 `accepted` Decision 的 action、target、scope、
exclusions、authority、issuer、时间、supersession 与 consumption state 共同解析。
`decision_source` 填可解析的 Decision ID、相对路径或 Markdown 链接；自由文本或不可解析来源为
`UNKNOWN`，不得展示已授权。仅在项目明确采用后用于新 Assignment；既有 Active Assignment 不自动迁移。

## 可选：非阶段 Authorization 的形态（L-01 / L-02）

仅当项目采用 Kit `ops/workspace-resources.md` 时使用。以下 AUTH 由 Assignment `extensions["kos.resource-ledger"].authorization_refs` 引用，
**不进入**顶层 `authorization_refs`；extension 引用只是指针，仍须按 A-01 完整解析。共同要求：`target` = Assignment ID；`issuer_role` 逐字等于
Assignment `responsibilities.product_approver`；`decision_source` 解析到 `accepted` Decision；`expires_at` 必填；`supersedes_ref: null`；
`artifact_bindings` 非空（台账快照：规范化 `rows` 的 SHA-256，`kind: sha256`）；extension 的内容在 `scope` 文本中逐字重复。exclusions 的固定下限只能增加，不能删减；
缺任一项时工具判 `UNKNOWN`（退出 2）。

**`cleanup_task_resources`**（预授权任务资源清理；只覆盖 `ephemeral` 行；Assignment 进入 `ready` 时随任务签发）：

```json
{
  "authorization": {
    "action": "cleanup_task_resources",
    "artifact_bindings": [{"kind": "sha256", "identity": "kos.resource-ledger rows @ <TASK-ID> @ <commit>", "sha256": "<64-hex>"}],
    "exclusions": [
      "dirty_worktree", "ignored_files_in_worktree", "unmerged_or_unarchived_branch", "remote_branch_delete",
      "path_not_in_ledger", "row_outside_snapshot_or_bounds", "evidence_hold_original", "keep_row", "other_task",
      "symlink_or_root_escape", "virtual_or_foreign_mount", "recent_write_24h", "open_files",
      "erase_or_delete_base_device", "operate_non_leased_resource", "force_flags", "merge", "release", "tag"
    ]
  },
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0",
      "hosts": ["<host>"],
      "snapshot_sha256": "<64-hex>",
      "res_ids": [],
      "future_rows": {"kinds": ["derived_data"], "retention": "ephemeral", "task_root_prefix": "~/.kos-work/<repo>/<TASK-ID>/", "max_rows": 10, "max_bytes": 1073741824}
    }
  }
}
```

前 18 个 token 是该 action 的固定下限；`tag` 不在下限内（下限仍为 18），建议另加。每次执行输出 receipt，AUTH 在任务期内保持 `unconsumed`，closeout 最后一次执行后标 `consumed`。

**`delete_task_remote_branch`**（已合并 PR head 分支的远端删除；清理工具永不删除远端分支）：

```json
{
  "authorization": {
    "action": "delete_task_remote_branch",
    "exclusions": [
      "default_or_protected_branch", "pr_not_merged", "remote_head_mismatch", "other_task",
      "row_outside_snapshot_or_bounds", "path_not_in_ledger", "force_flags", "cleanup_task_resources",
      "merge", "tag", "release"
    ]
  },
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0",
      "repository": "<hosting-domain>/<owner>/<repo>",
      "res_id_whitelist": [],
      "bounded_class": {"kind": "branch", "release_trigger": "pr_merge", "owner": "<TASK-ID>/executor", "ref_prefix": "<task-branch-prefix>/", "max_rows": 15},
      "merge_authorizations": ["<Decision ID>#<clause>"]
    }
  }
}
```

这 11 个 token 是该 action 的固定下限。删除只在合同第四节的执行前谓词全部满足后进行，不带任何 force 类参数，并输出 receipt。

**环境租约绑定（L-02）：** 对共享环境的破坏性或会改变状态的操作，AUTH 在 `extensions["kos.environment-lease"]` 写
`{"version": "1.0", "leases": [{"kind": "<env kind>", "resource_id": "<id>", "lease_id": "<id>"}]}`，并在 `scope` 中重复；正式 binding kind 延后。

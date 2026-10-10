# BDA-R5 草案：AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE（delete_task_remote_branch）

**性质：** 草案。本文件不签发、不消费任何 AUTH，不授权任何删除。它经批准文本（`2026-10-08-2010-R5-decision-auth-draft.md`）按 sha256 绑定，随该文本的 Human 确认签发，记录在 S1 c1 写入 `docs/authorizations/KOS-WORKSPACE-001-R5-branch-delete.md`（下文 envelope 加 R2 BDA 同式正文；BDA = `docs/authorizations/KOS-WORKSPACE-001-R2-branch-delete.md`）。单独确认格式：“确认 BDA-R5 草案 `2026-10-08-2010-R5-branch-delete-auth-draft.md`，sha256 `<本文件完整 sha256>`，P-21..P-24 按默认”。

## 1. 依据与绑定

- **R5 phase doc 草案 Rev 1：** `2026-10-08-2010-R5-phase-doc-draft.md`，20990 B，sha256 `f1fe7700423043cf6cb3846668ade5eb32db72481967b284627894cab5901f1e`，git blob `a0210fc1f66b9e597a94e737b19e27551bd622bb`（第 3.1、4.1–4.3、7.4 节）。R-a 修订后按 phase doc 第 8 节的顺序重填。
- **快照：** `717d06eb40416abd714e2a26f68cf6f0834718c8` 上 envelope `rows` 的规范化 digest `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`（P:489 命令，Executor 2026-10-08 20:02 复算；签发前再复算一次）。
- **为什么 `r2-` 类用白名单（P-21）：** [APR] Q-5 默认写“两个类别”，但 extension 只允许一个 `bounded_class`（KW:756–768），白名单行不计入类别（KW:1619–1626）。因此“`r2-` 类只点名 RES-23”实现为 `res_id_whitelist: ["RES-23"]`，`r5-` 为唯一 `bounded_class`。结果与 Q-5 相同：`r2-` 前缀下只有 RES-23 可删，其余 14 个 `r2-` 行已 `released`。
- **`max_rows` 2（P-22）：** 等于 [ARD]:19 的 2 行限制（RES-24 与 1 个后备）。archive 生效后需要更多行时，随后续步骤的 Decision 另签分支删除 AUTH，不改本 AUTH。计数包含已归档的同前缀行（phase doc P-5）。

## 2. envelope 草案

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R5 remote branch deletion authorization (delete_task_remote_branch: RES-23 by name, bounded R5 carrier branches)",
  "status": "active",
  "updated_at": "<签发时刻 +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "resource_ledger_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R5"],
  "authorization": {
    "action": "delete_task_remote_branch",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "kos.resource-ledger rows @ KOS-WORKSPACE-001 @ 717d06eb40416abd714e2a26f68cf6f0834718c8", "sha256": "3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R5.md", "sha256": "<R5 phase doc sha256>"}
    ],
    "scope": "delete_task_remote_branch for KOS-WORKSPACE-001 under docs/design/kos-workspace-001-phase-R5.md (sha256 <R5 phase doc sha256>) sections 4.2 and 4.3: repository github.com/shchnk1103/kos-agent-kit; res_id whitelist RES-23 only (ref kos-workspace-001/r2-s10-closeout, remote head 117f9f487934cfecf98c9cab1bfedd4c0b2f37d9, predicate 4 by the substitute criterion of phase doc section 4.2); bounded future class: kind branch, release_trigger pr_merge, owner KOS-WORKSPACE-001/executor, ref prefix kos-workspace-001/r5- (including kos-workspace-001/r5-rec-), at most 2 rows, archived rows counted; bound merge authorizations: the RES-23 row value verbatim, PD-KOS-WORKSPACE-001-PHASE-R5#M-S1, PD-KOS-WORKSPACE-001-PHASE-R5#M-REC; every deletion only after all section 4.2 predicates pass, without any force-type argument, with a receipt",
    "exclusions": ["default_or_protected_branch", "pr_not_merged", "remote_head_mismatch", "other_task", "row_outside_snapshot_or_bounds", "path_not_in_ledger", "force_flags", "cleanup_task_resources", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R5",
    "issued_at": "<签发时刻 +08:00>",
    "expires_at": "2026-12-31T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  },
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0-proposed",
      "repository": "github.com/shchnk1103/kos-agent-kit",
      "res_id_whitelist": ["RES-23"],
      "bounded_class": {"kind": "branch", "release_trigger": "pr_merge", "owner": "KOS-WORKSPACE-001/executor", "ref_prefix": "kos-workspace-001/r5-", "max_rows": 2},
      "merge_authorizations": ["Human R2 closeout confirmation (phase doc section 3.2 S10 row; not a D-2 clause)", "PD-KOS-WORKSPACE-001-PHASE-R5#M-S1", "PD-KOS-WORKSPACE-001-PHASE-R5#M-REC"],
      "snapshot_commit": "717d06eb40416abd714e2a26f68cf6f0834718c8"
    }
  }
}
```

`<R5 phase doc sha256>` 在 Human 确认后、c1 写入时填为批准文本所列值；落库时 `json` 围栏改为 `kos-record`。

## 3. 正文要点（落库时写入）

- **A-01 链：** Assignment `extensions["kos.resource-ledger"].authorization_refs` → 本 AUTH → `PD-KOS-WORKSPACE-001-PHASE-R5`（`accepted`）。本 AUTH 不进 Assignment 顶层 `authorization_refs`。
- **谓词与权威：** WR 第四节 / P 第 4.2 节谓词 1–6、403 ruleset 规则、11 个固定下限、删除后 `before` 核对；§7.4 人工核对为权威（D-14 (a)）；RES-23 谓词 4 的工具失败是预期差异（phase doc 第 4.2 节，P-13），其余不一致即停止。
- **覆盖：** RES-23；`r5-` 前缀至多 2 行（RES-24 与后备或 REC-1）。**不覆盖：** RES-1（clone）、任何 `r2-` 其他行、第 3 个起的 `r5-` 行、`main`。
- **时点：** RES-23 只在 S1 review 处置已确认、Human 逐字 merge 确认之后删除，删除到 S1 合并不超过 24 小时（T2）。
- **消费（P-23）：** 删除最后一个覆盖行（`r5-` 第 2 行）的写回提交中标 `consumed`；若该行不存在或先到期，剩余行另请 Human 授权。
- **签发：** 由 Executor 按批准 Decision 记录，Executor 未作出任何授权决定。本记录不是认证令牌。

## 4. 问题项（不答即按默认）

- **P-21：** `r2-` 部分用白名单实现（第 1 节）。备选：先改 schema 允许多个类别（超出 R5 S1 范围，不推荐）。
- **P-22：** `max_rows` 2，生效后不放宽本 AUTH。备选：`max_rows` 4，并在 scope 写“archive 生效前至多 2 行”（工具无法强制，只靠人工核对）。
- **P-23：** 消费时点如第 3 节；`expires_at` `2026-12-31T23:59:59+08:00`（与 R2 BDA 同）。
- **P-24：** 增加对 phase doc sha256 的第二个 binding（R2 BDA 只绑定 rows digest），使 `phase_doc_digest_changed` 可核验。备选：沿用 R2，只绑定 rows digest。

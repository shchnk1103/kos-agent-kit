# BDA-R5 草案 Rev 3：AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE（delete_task_remote_branch）

**性质：** 草案 Rev 3，按 R-a findings 处置 [RAD]（`95569139…9258`，Human 2026-10-08 20:29 +08:00 确认，G-1..G-13 按默认）与 Rev 2 增量复核处置 [RAD2]（`3d8ac732…1720`，Human 2026-10-08 20:59 +08:00 确认，H-1..H-12 按默认）修订。本文件不签发、不消费任何 AUTH，不授权任何删除。它只经批准文本 Rev 3（`2026-10-08-2100-R5-decision-auth-draft-rev3.md`）按 sha256 绑定，随该文本的 Human 确认签发，没有单独的确认路径（G-11）。签发后的记录在 S1 c1 写入 `docs/authorizations/KOS-WORKSPACE-001-R5-branch-delete.md`，由下文 envelope 加 R2 BDA 同式正文组成（R2 BDA = `docs/authorizations/KOS-WORKSPACE-001-R2-branch-delete.md`）。

## 1. 依据与绑定

- **R5 phase doc Rev 3：** `2026-10-08-2100-R5-phase-doc-draft-rev3.md`，43166 B，sha256 `220a06b84264bd946a31872708ab7036f943335370ca1d78e252257de7656dbb`，git blob `4d18af9c2c9e33f68a79cef782b22cfe13941a64`。本 AUTH 依据其第 3.1 节（`r5-` 预算）、4.1–4.3 节与 7.4 节。
- **快照：** `717d06eb40416abd714e2a26f68cf6f0834718c8` 上 envelope `rows` 的规范化 digest 为 `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`。按 P:489 命令复算（Executor 20:02；两条 lane R-a 复算一致）；签发前再复算一次。
- **`r2-` 部分用白名单（P-21）：** [APR] Q-5 默认写“两个类别”，但 extension 只允许一个 `bounded_class`（KW:756–768），白名单行不计入类别（KW:1619–1626）。因此“`r2-` 类只点名 RES-23”实现为 `res_id_whitelist: ["RES-23"]`，`r5-` 为唯一的 `bounded_class`。结果与 Q-5 相同：`r2-` 前缀下只有 RES-23 可删，其余 14 个 `r2-` 行已 `released`（H-12）。
- **`max_rows` 2（P-22）：** 等于 [ARD]:19 的 2 行限制。archive 生效后不放宽本 AUTH；更多行随后续 Decision 另签。类别计数包含已归档的同前缀行（phase doc 第 3.4 节 (8)）。

## 2. envelope 草案

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R5 remote branch deletion authorization (delete_task_remote_branch: RES-23 by name, at most two R5 carrier branches)",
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
    "scope": "delete_task_remote_branch for KOS-WORKSPACE-001 under docs/design/kos-workspace-001-phase-R5.md (sha256 <R5 phase doc sha256>) sections 3.1, 4.2 and 4.3: repository github.com/shchnk1103/kos-agent-kit; res_id whitelist RES-23 only (ref kos-workspace-001/r2-s10-closeout, remote head 117f9f487934cfecf98c9cab1bfedd4c0b2f37d9; predicate 4 by the substitute criterion of phase doc section 4.2, accepted only in the exact tool output form written there (predicates 1, 2, 3, 5, 6 pass; predicate 4 unknown with merge_authorization_unresolved; diagnostics exactly one KOS3415 at $.predicates[4] plus three KOS3418 proposed-version diagnostics; tool exit 2 and receipt exit_code 2), with its invalidation conditions, not a precedent); bounded future class: kind branch, release_trigger pr_merge, owner KOS-WORKSPACE-001/executor, ref prefix kos-workspace-001/r5- (including kos-workspace-001/r5-rec-), at most 2 rows, archived rows counted, a third row never registered; bound merge authorizations: the RES-23 row value verbatim, PD-KOS-WORKSPACE-001-PHASE-R5#M-S1, PD-KOS-WORKSPACE-001-PHASE-R5#M-REC; every deletion only after all section 4.2 predicates pass, without any force-type argument, with a receipt",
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

`<R5 phase doc sha256>` 在 c1 写入时填为批准文本 Rev 3 所列的值（即第 1 节的值）；`<签发时刻>` 为 Human 确认时刻。落库时 `json` 围栏改为 `kos-record`。

## 3. 正文要点（落库时写入）

- **A-01 链：** Assignment `extensions["kos.resource-ledger"].authorization_refs` → 本 AUTH → `PD-KOS-WORKSPACE-001-PHASE-R5`（`accepted`）。本 AUTH 不进 Assignment 顶层 `authorization_refs`。
- **谓词与权威：** WR 第四节与 P 第 4.2 节的谓词 1–6、403 ruleset 规则、11 个固定下限、删除后 `before` 核对；§7.4 人工核对为权威（D-14 (a)）。
- **RES-23（G-6）：**
  - 工具输出的唯一被接受形态（H-1，QR2 实测）：谓词 1、2、3、5、6 的 `result` 为 `pass`；谓词 4 为 `unknown` / `merge_authorization_unresolved`，其 `observed` 为 `merged: true`、`observed_head_sha` `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、`observed_merge_commit` `717d06eb40416abd714e2a26f68cf6f0834718c8`、`pull_status` 200；`tool_result.diagnostics` 恰为 4 条（顺序不计）：KOS3415（`$.predicates[4]`，`res_id` RES-23）与 3 条 KOS3418（`$assignment.extensions['kos.resource-ledger'].version`、`…['kos.environment-reservation'].version`、`…['kos.planning'].version`）；工具 exit 2，receipt `exit_code` 2。其他任何情况都停止。c1 推送后两条 lane 各实测一次，原文落入 `docs/evidence/KOS-WORKSPACE-001-R5/`，不符即停止。
  - 替代判据：PR #32 的 GET 事实，加上 AS:2874 Human 15:40 的逐字确认。
  - 失效条件：PR #32 事实不符；AS:2874 原话被取代；远端 head 不符；PD-R5 未 `accepted`。
  - 不构成先例。
  - 时点：S1 R 处置已确认、Human merge 确认之后执行；从删除到 S1 合并不超过 24 小时。
- **`r5-` 预算（G-3，G-3 式写法）：**

  | 行 | 用途 |
  |---|---|
  | 第 1 行 | RES-24（S1，`#M-S1`） |
  | 第 2 行 | 依优先级：T2 回落 > S1 重做 > REC-1（`#M-REC`）；先发生者占用 |

  - **超限后果：** 登记第 3 个 `r5-` 行会使**所有** `r5-` 行在谓词 1 失败（`row_outside_snapshot_or_bounds`），RES-24 也将无法删除。
  - **停止规则：** 任何情况下不得登记第 3 个 `r5-` 行；第 2 行被占用后，任何新的承载分支都须有新的 Decision 与新前缀的分支删除 AUTH。
- **覆盖：** RES-23；`r5-` 前缀至多 2 行。第 2 行只能由自身分支**不在** `kos-workspace-001/r5-` 前缀下的记录事件按本 AUTH 删除。**不覆盖：** RES-1（clone）、任何其他 `r2-` 行、`main`、关闭而未合并的 `r5-` 分支（`pr_not_merged`，保持 `live`，另请 Human 授权）。
- **消费（P-23）：** 在删除最后一个覆盖行的写回提交中标 `consumed`（通常是第 2 行，由上述非 `r5-` 事件删除）。若该行不存在，或本 AUTH 先到期，剩余行另请 Human 授权。
- **签发：** 由 Executor 按批准 Decision 记录，Executor 未作出任何授权决定。本记录不是认证令牌。

## 4. 问题项（不答即按默认；Rev 2 或 Rev 3 改动处标 *；备选按 [RAD2] H-12 恢复）

- **P-21：** `r2-` 部分用白名单实现（第 1 节）。备选：先改 schema 允许多个类别（超出 R5 S1 范围，不推荐）。
- **P-22*：** `max_rows` 2，生效后不放宽；预算与停止规则见第 3 节。备选：`max_rows` 4，并在 scope 写“archive 生效前至多 2 行”（工具无法强制，只靠人工核对）。
- **P-23*：** 消费时点见第 3 节（第 2 行由非 `r5-` 事件删除）；`expires_at` 2026-12-31T23:59:59+08:00（与 R2 BDA 同）。
- **P-24：** 增加对 phase doc sha256 的第二个 binding（R2 BDA 只绑定 rows digest），使 `phase_doc_digest_changed` 可核验。备选：沿用 R2，只绑定 rows digest。

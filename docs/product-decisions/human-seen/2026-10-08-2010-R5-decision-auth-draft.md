# R5 批准文本草案：PD-KOS-WORKSPACE-001-PHASE-R5 与 AUTH-KOS-WORKSPACE-001-R5

**性质：** 草案，待两条 lane 的 R-a 类 review（方案 Q-4）。在 Human 按下句确认之前，本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。确认格式：

> 确认 R5 批准文本 `2026-10-08-2010-R5-decision-auth-draft.md`，sha256 `<本文件完整 sha256>`：批准 R5 phase doc Rev 1（sha256 `f1fe7700423043cf6cb3846668ade5eb32db72481967b284627894cab5901f1e`）与 BDA-R5 草案（sha256 `0f5fb4fb23e9d260d32a2389b79af758cc2f1da12243ba17fdb9dbaf13277a4c`），P-1..P-24 按默认；AUTH-R5 expires_at 2027-03-31T23:59:59+08:00，BDA-R5 expires_at 2026-12-31T23:59:59+08:00；授权按 phase doc §4.2 替代判据删除 RES-23；两条审阅线认定为独立（共享主机与账号限制已记录）；开 R5-S1

**sha 绑定（无循环）：** phase doc → BDA-R5（其 scope 绑定 phase doc）→ 本文件（绑定前两者）。Human 只确认本文件的 sha256。本文件自身的 sha256 只能出现在确认原话与 PD 的 `decision_source` 中，以 `<本文件完整 sha256>` 占位，c1 写入时照抄确认原话。任何一份经 R-a 修订后，按同一顺序重算并重填。

## 1. 被批准文件（HD2-7）

| 文本 | 落库路径（S1 c1，原字节） | 字节 | git blob | SHA-256 |
|---|---|---|---|---|
| R5 phase doc Rev 1 | `docs/design/kos-workspace-001-phase-R5.md`（另存 `docs/product-decisions/human-seen/2026-10-08-2010-R5-phase-doc-draft.md`） | 20990 | `a0210fc1f66b9e597a94e737b19e27551bd622bb` | `f1fe7700423043cf6cb3846668ade5eb32db72481967b284627894cab5901f1e` |
| BDA-R5 草案 | `docs/product-decisions/human-seen/2026-10-08-2010-R5-branch-delete-auth-draft.md` | 6952 | `bfdf35199c2d0d777f5b2f079b8043702c3d21e6` | `0f5fb4fb23e9d260d32a2389b79af758cc2f1da12243ba17fdb9dbaf13277a4c` |
| 本文件 | `docs/product-decisions/human-seen/2026-10-08-2010-R5-decision-auth-draft.md` | — | — | `<本文件完整 sha256>` |

## 2. 批准条款（PD 逐字采纳；索引 PR5-n = 第 n 项）

1. **绑定：** phase doc 如第 1 节；c1 上 `docs/design/kos-workspace-001-phase-R5.md` 须与之逐字节相同。
2. **问题项：** phase doc P-1..P-15、本文件 P-16..P-20、BDA-R5 P-21..P-24 按默认（或按 Human 逐项答复）。
3. **merge 条款（逐条可撤回）：** `#M-S1`（S1 squash-merge；另需 Human 逐字 merge 确认，写明 `--match-head-commit` sha；分支保留，RES-24 `live`）、`#M-REC`（`kos-workspace-001/r5-rec-<n>-<slug>`，只改 W5）。每次 merge 前满足 phase doc 第 3.1 节全部条件，含未处置 finding 为零与 Codex 条件。T5 破限时两条同时暂停。revert 与任何 `--delete-branch` 不在条款内。行 `pr_ref.merge_authorization_ref` 写 `PD-KOS-WORKSPACE-001-PHASE-R5#M-S1` / `#M-REC`。
4. **分支删除：** 签发 `AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`，内容按 BDA-R5 草案第 2、3 节；授权按 phase doc 第 4.2 节替代判据删除 RES-23（`refs/heads/kos-workspace-001/r2-s10-closeout`，before `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`）。
5. **AUTH-R5：** 按第 4 节签发。
6. **R2A：** `AUTH-KOS-WORKSPACE-001-R2` 在 S1 c1 标 `consumed`，与 Assignment 顶层 `authorization_refs` 切换为 `["AUTH-KOS-WORKSPACE-001-R5"]` 同一提交（[R2AR]:14、:38）；`kos.planning.authorization_history` 追加 `{"auth_ref": "AUTH-KOS-WORKSPACE-001-R2", "action": "phase_execution", "state": "consumed", "replaced_by": "AUTH-KOS-WORKSPACE-001-R5", "decision_ref": "PD-KOS-WORKSPACE-001-PHASE-R5"}`；`phase_docs` 追加 R5 项（revision 1、上表 sha256 与 blob、`decision_ref` PD-R5、`accepted`）。
7. **[ARD] 记录：** `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE` 在 S1 c1 写入（[ARD] A-5 与第 4 节 envelope；`decision_source` 写 2026-10-08 19:51 +08:00 原话与 `58fcbfca…9fbb`）。
8. **GitHub 写操作（P-19）：** 只限 R5 授权分支的推送、开 R5 PR、按 M 条款 squash-merge、每次推送后一条正文恰为 `@codex review` 的 PR 评论，以及 BDA-R5 下的分支删除。其他评论、回复、review、resolve、label、关闭 PR 都不在内。
9. **沿用：** D-14 (a)（人工核对为权威）；trigger 效果按 PL 第八节（D-13 (a)）。
10. **审阅独立性（P-20）：** 两条 lane 认定为独立，共享主机与账号的限制已记录（同 PR2-12）。
11. **不包含：** 解除真实路径 `kos_cleanup --apply` 禁令或真实 lease / adapter 禁令（AS:2788）；任何真实 `cleanup --apply`、lease 或 adapter 操作；phase doc 第 3.3 节后续步骤；Kit 参考上限 65536 的修改；revert、tag、Release、`VERSION`、adopter 修改；Assignment closeout。

## 3. PD envelope 草案（落库于 `docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md`，正文按 PD-R2 结构：Human confirmation（逐字）、被确认文本表、Decisions 索引、What this decision does not mean）

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-PHASE-R5",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 phase R5 phase doc approval: phase doc Rev 1 (ledger archive first), merge clauses M-S1 / M-REC, R5 AUTH and branch-deletion AUTH, RES-23 deletion by substitute criterion, R2 AUTH consumption",
  "status": "accepted",
  "updated_at": "<确认时刻 +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2", "PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation <确认时刻>, verbatim: 「<确认原话>」; confirmed text docs/product-decisions/human-seen/2026-10-08-2010-R5-decision-auth-draft.md (sha256 <本文件完整 sha256>), as relayed verbatim to the Executor by the orchestrating agent",
    "scope": "KOS-WORKSPACE-001 phase R5: approval of docs/design/kos-workspace-001-phase-R5.md (sha256 <R5 phase doc sha256>, git blob <R5 phase doc git blob>); items 1-11 of the confirmed approval text adopted verbatim, including P-1..P-24, merge clauses M-S1 and M-REC, the branch-deletion AUTH, the RES-23 substitute criterion, AUTH-KOS-WORKSPACE-001-R2 consumed with the top-level switch, the ledger archive Decision record landing and the GitHub write limits",
    "outcome": "accepted: approves phase doc Rev 1 as bound above; issues AUTH-KOS-WORKSPACE-001-R5 (phase_execution, expiring 2027-03-31T23:59:59+08:00) and AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE (delete_task_remote_branch, expiring 2026-12-31T23:59:59+08:00); marks AUTH-KOS-WORKSPACE-001-R2 consumed in S1 c1; authorizes the S1 squash-merge under M-S1 and record-only merges under M-REC; authorizes deletion of RES-23 under phase doc section 4.2; does not lift either ban, does not authorize any real cleanup, lease or adapter operation, the later steps of phase doc section 3.3, any revert, tag, Release, VERSION or adopter change",
    "expires_at": null
  }
}
```

## 4. AUTH-R5 envelope 草案（落库于 `docs/authorizations/KOS-WORKSPACE-001-R5.md`，正文按 R2 AUTH 结构）

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R5",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 phase R5 authorization (phase_execution, phase doc Rev 1: S1 ledger archive and record-only PRs)",
  "status": "active",
  "updated_at": "<确认时刻 +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "design_digest_changed", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R5"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R5.md", "sha256": "<R5 phase doc sha256>"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-plan.md", "sha256": "b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-resource-ledger-lease-planning.md", "sha256": "921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5"},
      {"kind": "sha256", "identity": "docs/product-decisions/human-seen/2026-10-08-1455-ledger-archive-decision-draft.md", "sha256": "58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R5 sub-step S1 and record-only PRs only, as specified in docs/design/kos-workspace-001-phase-R5.md (sha256 <R5 phase doc sha256>, git blob <R5 phase doc git blob>) sections 3.1-3.4 and 4: on branch kos-workspace-001/r5-s1-ledger-archive, at most one more kos-workspace-001/r5- branch before archive is effective, and record-only branches kos-workspace-001/r5-rec-<n>-<slug>; the files listed per sub-step in section 3.2 plus allowlist W5 (docs/assignments/KOS-WORKSPACE-001.md limited to envelope extensions[\"kos.resource-ledger\"] including the new archive pointer, updated_at and current_phase, the derived Resource Ledger table, the Current Status mirror and append-only History entries, and in S1 c1 only the top-level authorization_refs switch, append-only extensions[\"kos.planning\"] phase_docs and authorization_history entries and the Stage dependencies R2/R5 rows; plus the append-only R5 evidence record); in S1 c1 the consumption fields of AUTH-KOS-WORKSPACE-001-R2 allowed by ops/planning-lifecycle.md section 5; byte-identical landing of human-seen texts and review reports under docs/product-decisions/human-seen/ and docs/reviews/, append-only review index and disposition records; the ledger archive implementation of section 3.4 including the additive optional archive field in schemas/kos-resource-ledger-v1.schema.json and no other schema change; the first archive (RES-8..RES-22) with its evidence record; fixture tests in temporary directories only; pushes, opening the R5 pull requests and, after each push, one pull request comment whose body is exactly @codex review; merge only under the merge clauses M-S1 and M-REC of the approval Decision; no other GitHub comment, reply, review or label; no host resource is touched; neither the real-path kos_cleanup --apply ban nor the real lease/adapter ban is lifted",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R5",
    "issued_at": "<确认时刻 +08:00>",
    "expires_at": "2027-03-31T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

占位符：`<R5 phase doc sha256>` / `<R5 phase doc git blob>` = 第 1 节表中值（c1 写入）；`<确认时刻>`、`<确认原话>`、`<本文件完整 sha256>` = Human 确认消息的时刻与原话（D-9 (a)）。AUTH 正文要点：A-01 链（Assignment 顶层 → 本 AUTH → PD-R5）；`issuer_role` 逐字等于 `responsibilities.product_approver`（KOS2437）；`merge` 与 `remote_branch_delete` 留在 exclusions，分别由 M 条款与 BDA-R5 授权；本 AUTH 不放 `kos.*` extension；消费：R5 最后一个由本 AUTH 授权的 PR 合并后，在下一阶段 Entry 的记录 PR 中标 `consumed`（同 R2A 先例，V-TPL-1）。

## 5. 本决定不意味着

不开 S1 以外的任何步骤；不授权第 3.3 节后续各组（各需 accepted Decision 与 AUTH）；不授权 BDA-R5 之外的远端分支删除，也不授权 `kos-cleanup --apply` 或任何 host 动作；不是 Architecture / Quality 结论，A-4 (ii) 的 review 另行进行。

## 6. 问题项（不答即按默认）

- **P-16：** AUTH-R5 `expires_at` = 2027-03-31T23:59:59+08:00（S1 含代码与 review，留余量）。备选：2026-12-31T23:59:59+08:00（与 R2 相同）。
- **P-17：** `artifact_bindings` 绑定 phase doc、PLAN、D（同 R2）与 [ARD] 原文。备选：只绑 phase doc。
- **P-18：** `supersedes_ref: null`，R2A 以 `consumed` 加 `authorization_history.replaced_by` 接续（同 PLAN-2 → R2 先例）。备选：同为 `phase_execution`，可写 `supersedes_ref: "AUTH-KOS-WORKSPACE-001-R2"`（KOS2436 只禁止跨 action），但会把 R2A 变为 `superseded`，与 [R2AR] 的 `consumed` 不符。
- **P-19：** GitHub 写操作限于第 2 节第 8 项。登记表没有表示“解除禁令”的 exclusion token（`ops/contract-registry.md`:196–232），所以禁令不解除写在 scope / outcome 中，并由 `cleanup_task_resources`、`real_environment_operation`、`host_or_environment_action` 三个 exclusion 覆盖。备选：登记新 token（须改登记表，不在 S1）。
- **P-20：** 审阅独立性按 PR2-12 先例认定。

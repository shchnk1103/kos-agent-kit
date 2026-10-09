# R5 批准文本草案 Rev 6：PD-KOS-WORKSPACE-001-PHASE-R5 与 AUTH-KOS-WORKSPACE-001-R5

**性质：** 草案 Rev 6，待两条 lane 对 Rev 5→6 差异的核对。在 Human 按下句确认之前，本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。确认格式：

> 确认 R5 批准文本 Rev 6 `2026-10-09-2038-R5-decision-auth-draft-rev6.md`，sha256 `<本文件完整 sha256>`：批准 R5 phase doc Rev 6（sha256 `3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a`）与 BDA-R5 草案 Rev 6（sha256 `e605de785aa16f389d290c5c70979a895957a12582d0cd905ff1e056877ab1ae`），Rev 6 change map（sha256 `6b2d7f6bf0646eb948f9fa02aa368da5d42cd458496a4291784a84f10ea025e0`）如实记载 Rev 5→6 改动，P-1..P-25 按默认；AUTH-R5 expires_at 2027-03-31T23:59:59+08:00，BDA-R5 expires_at 2026-12-31T23:59:59+08:00；授权按 phase doc §4.2 替代判据删除 RES-23；两条审阅线认定为独立（共享主机与账号限制已记录）；开 R5-S1

**sha 绑定（无循环）：** phase doc Rev 6 → BDA-R5 Rev 6（其第 1 节绑定 phase doc）→ Rev 6 change map（记载前两者的 sha256）→ 本文件（绑定前三者）。Human 只确认本文件的 sha256。本文件自身的 sha256 只出现在确认原话与 PD 的 `decision_source` 中，以占位表示，c1 写入时照抄确认原话。

**处置确认（逐字记录，聊天时间戳，分钟精度）：**

- Human 2026-10-08 20:29 +08:00：“确认 R5 R-a findings 处置 2026-10-08-2030-R5-Ra-findings-disposition.md，sha256 95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258，全部按默认（G-1..G-13）”。Rev 2 按该处置修订，逐项对照见 `2026-10-08-2035-R5-rev2-change-map.md`。
- Human 2026-10-08 20:59 +08:00：“确认 R5 Rev 2 增量复核处置 2026-10-08-2050-R5-Rev2-rereview-disposition.md，sha256 3d8ac7327ec51af29a52ba8e3fe79ef46cc3b3c7a77e004d0fca670169231720，全部按默认（H-1..H-12）”。Rev 3 按该处置修订，逐项对照见 `2026-10-08-2100-R5-rev3-change-map.md`。
- Human 2026-10-08 21:54 +08:00：“确认 R5 Rev 3 差异核对处置 2026-10-08-2150-R5-Rev3-diffcheck-disposition.md，sha256 7c461eea0105077269db7190b72fa17613a91dfbcc0d533be89bb37ebdc3ea12，全部按默认（J-1..J-11）”。Rev 4 按该处置修订，逐项对照见 `2026-10-08-2200-R5-rev4-change-map.md`。
- Human 2026-10-08 22:26 +08:00：“确认 R5 Rev 4 差异核对处置 2026-10-08-2220-R5-Rev4-diffcheck-disposition.md，sha256 b4640fbbf807878fe24691cf8d1ecfd4a8a74b160877562e3ac79fdb144aada7，全部按默认（K-1..K-7）”。Rev 5 按该处置修订，逐项对照见 `2026-10-08-2230-R5-rev5-change-map.md`。
- Human 2026-10-09 20:32 +08:00：“确认 R5 Rev 5 差异核对处置 2026-10-08-2250-R5-Rev5-diffcheck-disposition.md，sha256 2acc7cd5099b244d082c17b3d5867de40df3729aadfab0358b900900d65f13dd，全部按默认（L-1..L-8）”。Rev 6 按该处置修订，逐项对照见 `2026-10-09-2038-R5-rev6-change-map.md`。

G-13 的独立性认定在上面的确认句中重述。Rev 1 三份原文（`f1fe7700…1f1e`、`0f5fb4fb…7a4c`、`8a459c54…f569`）与 Rev 2 三份原文及其 change map（`4e798ed6…2a73`、`0a41daf6…ab42`、`f90859a7…fd1b`、`22c543ed…438b`）、Rev 3 三份原文及其 change map（`220a06b8…6dbb`、`62430ba9…d185`、`621fea25…7ab5`、`0e8093d7…5870`）、Rev 4 三份原文及其 change map（`42d280d3…3804`、`f3fa336e…e274`、`5a68299a…9830`、`ac7e6a8e…9e8a`）、Rev 5 三份原文及其 change map（`3526e60b…2862`、`48b3d36b…f3ac`、`6db9a5bb…e863`、`467ca778…3100`）不变，与 Rev 6 一起在 c1 落库。

## 1. 被批准文件（HD2-7）

| 文本 | 落库路径（S1 c1，原字节） | 字节 | git blob | SHA-256 |
|---|---|---|---|---|
| R5 phase doc Rev 6 | `docs/design/kos-workspace-001-phase-R5.md`（另存 `docs/product-decisions/human-seen/2026-10-09-2038-R5-phase-doc-draft-rev6.md`） | 57905 | `d031beda37b3ccec80598e5e338dfb6099c44a89` | `3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a` |
| BDA-R5 草案 Rev 6 | `docs/product-decisions/human-seen/2026-10-09-2038-R5-branch-delete-auth-draft-rev6.md` | 9355 | `31bbde86792cdd28914d41a8fef221fc22cdad80` | `e605de785aa16f389d290c5c70979a895957a12582d0cd905ff1e056877ab1ae` |
| Rev 6 change map | `docs/product-decisions/human-seen/2026-10-09-2038-R5-rev6-change-map.md` | 5994 | `f21b0597d0001c5a835e566e2c2248e0167e06c9` | `6b2d7f6bf0646eb948f9fa02aa368da5d42cd458496a4291784a84f10ea025e0` |
| R-a 处置（已确认 20:29） | `docs/product-decisions/human-seen/2026-10-08-2030-R5-Ra-findings-disposition.md` | 15773 | — | `95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258` |
| Rev 2 增量复核处置（已确认 20:59） | `docs/product-decisions/human-seen/2026-10-08-2050-R5-Rev2-rereview-disposition.md` | 14016 | — | `3d8ac7327ec51af29a52ba8e3fe79ef46cc3b3c7a77e004d0fca670169231720` |
| Rev 3 差异核对处置（已确认 21:54） | `docs/product-decisions/human-seen/2026-10-08-2150-R5-Rev3-diffcheck-disposition.md` | 14576 | — | `7c461eea0105077269db7190b72fa17613a91dfbcc0d533be89bb37ebdc3ea12` |
| Rev 4 差异核对处置（已确认 22:26） | `docs/product-decisions/human-seen/2026-10-08-2220-R5-Rev4-diffcheck-disposition.md` | 13719 | — | `b4640fbbf807878fe24691cf8d1ecfd4a8a74b160877562e3ac79fdb144aada7` |
| Rev 5 差异核对处置（已确认 2026-10-09 20:32） | `docs/product-decisions/human-seen/2026-10-08-2250-R5-Rev5-diffcheck-disposition.md` | 14602 | — | `2acc7cd5099b244d082c17b3d5867de40df3729aadfab0358b900900d65f13dd` |
| 本文件 | `docs/product-decisions/human-seen/2026-10-09-2038-R5-decision-auth-draft-rev6.md` | — | — | `<本文件完整 sha256>` |

## 2. 批准条款（PD 逐字采纳；索引 PR5-n = 第 n 项）

1. **绑定：** phase doc Rev 6 如第 1 节；c1 上的 `docs/design/kos-workspace-001-phase-R5.md` 须与之逐字节相同。
2. **问题项：** phase doc P-1..P-15、P-25，本文件 P-16..P-20，BDA-R5 P-21..P-24，按默认或按 Human 逐项答复。
3. **merge 条款（逐条可撤回）：**
   - `#M-S1`：S1 squash-merge。Human 的逐字 merge 确认写明 review 后的 head H，并授权“parent 为 H、H..cW 只改 W5 与 R5 evidence 新文件的写回提交 cW，CI 全绿且其后无其他提交时，以 `--match-head-commit` cW 合并”（G-4；phase doc 第 4.1 节）。cW 自身的 check run ID、Codex 结果与两条 lane 对 cW 的记录类核对，只须在 merge 前已向 Human 报告（box 报告 sha256），不要求已记入 History；merge 后由 REC-1 补记，原字节落入 `docs/evidence/KOS-WORKSPACE-001-R5/`。REC-1 只用 `r5-` 预算第 2 行；第 2 行已被占用时按 phase doc 第 3.1 节停止规则报 Human，补记随新 Decision 承载的第一次记录事件落库（H-2）。合并时分支保留，RES-24 为 `live`。
   - `#M-REC`：`kos-workspace-001/r5-rec-<n>-<slug>`，只改 W5 与 `docs/evidence/KOS-WORKSPACE-001-R5/`（只新增、非 `.md`，H-7）。
   - 每次 merge 前满足 phase doc 第 3.1 节全部条件，包括未处置 finding 为零、Codex 判据、逐提交 `--size` 与机器输出落库。
   - T5 破限时两条同时暂停；revert 与任何 `--delete-branch` 不在条款内。
   - 行的 `pr_ref.merge_authorization_ref` 写 `PD-KOS-WORKSPACE-001-PHASE-R5#M-S1` 或 `#M-REC`。
4. **分支删除：** 签发 `AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`，内容按 BDA-R5 Rev 6 第 2、3 节。授权按 phase doc 第 4.2 节删除 RES-23（`refs/heads/kos-workspace-001/r2-s10-closeout`，before `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`）：只接受写定的工具输出形态（KOS3415 加 3 条 KOS3418，exit 2；H-1）；适用失效条件；不构成先例。
5. **AUTH-R5：** 按第 4 节签发。
6. **R2A：** `AUTH-KOS-WORKSPACE-001-R2` 在 S1 c1 标 `consumed`。AUTH-R5 文件与顶层切换同时或更早，消费不早于切换；三者在同一提交（[R2AR]:14、:38；G-1）。`kos.planning.authorization_history` 追加 `{"auth_ref": "AUTH-KOS-WORKSPACE-001-R2", "action": "phase_execution", "state": "consumed", "replaced_by": "AUTH-KOS-WORKSPACE-001-R5", "decision_ref": "PD-KOS-WORKSPACE-001-PHASE-R5"}`；`phase_docs` 追加 R5 项（revision 6，上表的 sha256 与 blob，`decision_ref` PD-R5，`accepted`）。
7. **[ARD] 记录：** `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE` 在 S1 c1 写入（[ARD] A-5 与第 4 节 envelope；`decision_source` 写 2026-10-08 19:51 +08:00 的原话与 `58fcbfca…9fbb`）。
8. **GitHub 写操作（P-19；G-5）：** 只限以下几类：R5 授权分支的推送；开 R5 PR；按 M 条款 squash-merge；PR 打开后每次推送（含 c2）一条正文恰为 `@codex review` 的评论（PR 打开时的自动 review 只覆盖 PR 打开时的 head；无响应时可重新请求 1 次；H-10）；BDA-R5 下的分支删除。其他评论、回复、review、resolve、label、关闭 PR 都不在内。Codex 建议只在 DS 中处置。
9. **沿用：** D-14 (a)（人工核对为权威）；trigger 效果按 PL 第八节（D-13 (a)）。
10. **审阅独立性（P-20；[RAD] G-13，20:29 已确认）：** 两条审阅线认定为独立，共享主机与账号的限制已记录（同 PR2-12）。
11. **不包含：** 解除真实路径 `kos_cleanup --apply` 禁令或真实 lease / adapter 禁令（AS:2788）；任何真实 `cleanup --apply`、lease 或 adapter 操作；phase doc 第 3.3 节后续步骤；Kit 参考上限 65536 的修改；revert、tag、Release、`VERSION`、adopter 修改；Assignment closeout。

## 3. PD envelope 草案（落库于 `docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md`，正文按 PD-R2 结构）

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-PHASE-R5",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 phase R5 phase doc approval: phase doc Rev 6 (ledger archive first), merge clauses M-S1 / M-REC, R5 AUTH and branch-deletion AUTH, RES-23 deletion by substitute criterion, R2 AUTH consumption",
  "status": "accepted",
  "updated_at": "<确认时刻 +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2", "PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation <确认时刻>, verbatim: 「<确认原话>」; confirmed text docs/product-decisions/human-seen/2026-10-09-2038-R5-decision-auth-draft-rev6.md (sha256 <本文件完整 sha256>), after the R-a findings disposition docs/product-decisions/human-seen/2026-10-08-2030-R5-Ra-findings-disposition.md (sha256 95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258, confirmed 2026-10-08 20:29 +08:00（聊天时间戳，分钟精度）), the Rev 2 re-review disposition docs/product-decisions/human-seen/2026-10-08-2050-R5-Rev2-rereview-disposition.md (sha256 3d8ac7327ec51af29a52ba8e3fe79ef46cc3b3c7a77e004d0fca670169231720, confirmed 2026-10-08 20:59 +08:00（聊天时间戳，分钟精度）), the Rev 3 diff-check disposition docs/product-decisions/human-seen/2026-10-08-2150-R5-Rev3-diffcheck-disposition.md (sha256 7c461eea0105077269db7190b72fa17613a91dfbcc0d533be89bb37ebdc3ea12, confirmed 2026-10-08 21:54 +08:00（聊天时间戳，分钟精度）), the Rev 4 diff-check disposition docs/product-decisions/human-seen/2026-10-08-2220-R5-Rev4-diffcheck-disposition.md (sha256 b4640fbbf807878fe24691cf8d1ecfd4a8a74b160877562e3ac79fdb144aada7, confirmed 2026-10-08 22:26 +08:00（聊天时间戳，分钟精度）) and the Rev 5 diff-check disposition docs/product-decisions/human-seen/2026-10-08-2250-R5-Rev5-diffcheck-disposition.md (sha256 2acc7cd5099b244d082c17b3d5867de40df3729aadfab0358b900900d65f13dd, confirmed 2026-10-09 20:32 +08:00（聊天时间戳，分钟精度）); as relayed verbatim to the Executor by the orchestrating agent",
    "scope": "KOS-WORKSPACE-001 phase R5: approval of docs/design/kos-workspace-001-phase-R5.md (sha256 <R5 phase doc sha256>, git blob <R5 phase doc git blob>); items 1-11 of the confirmed approval text adopted verbatim, including P-1..P-25, merge clauses M-S1 and M-REC, the branch-deletion AUTH with the two-row R5 budget, the RES-23 substitute criterion, AUTH-KOS-WORKSPACE-001-R2 consumed with the top-level switch, the ledger archive Decision record landing, the GitHub write limits and the review independence finding",
    "outcome": "accepted: approves phase doc Rev 6 as bound above; issues AUTH-KOS-WORKSPACE-001-R5 (phase_execution, expiring 2027-03-31T23:59:59+08:00) and AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE (delete_task_remote_branch, expiring 2026-12-31T23:59:59+08:00); marks AUTH-KOS-WORKSPACE-001-R2 consumed in S1 c1; authorizes the S1 squash-merge under M-S1 and record-only merges under M-REC; authorizes deletion of RES-23 under phase doc section 4.2; does not lift either ban, does not authorize any real cleanup, lease or adapter operation, the later steps of phase doc section 3.3, any revert, tag, Release, VERSION or adopter change",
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
  "title": "KOS-WORKSPACE-001 phase R5 authorization (phase_execution, phase doc Rev 6: S1 ledger archive and record-only PRs)",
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
    "scope": "KOS-WORKSPACE-001 phase R5 sub-step S1 and record-only PRs only, as specified in docs/design/kos-workspace-001-phase-R5.md (sha256 <R5 phase doc sha256>, git blob <R5 phase doc git blob>) sections 3.1-3.7 and 4: on branch kos-workspace-001/r5-s1-ledger-archive and record-only branches kos-workspace-001/r5-rec-<n>-<slug>, at most 2 kos-workspace-001/r5- rows in total including r5-rec branches, a third never registered; the files listed per sub-step in section 3.2 plus allowlist W5 (docs/assignments/KOS-WORKSPACE-001.md limited to envelope extensions[\"kos.resource-ledger\"] including the new archive pointer, updated_at and current_phase, the derived Resource Ledger table with its archive note paragraph, the Current Status mirror and append-only History entries, and in S1 c1 only the top-level authorization_refs switch, append-only extensions[\"kos.planning\"] phase_docs and authorization_history entries and the Stage dependencies R2/R5 rows; plus the append-only R5 evidence record); in S1 c1 the consumption fields of AUTH-KOS-WORKSPACE-001-R2 allowed by ops/planning-lifecycle.md section 5, and tests/test_kos_templates_scratch.py limited to making the V-TPL-1 negative controls target the AUTH named by the Assignment top-level authorization_refs and its expires_at, through one small helper reading that ref (glob limited to KOS-WORKSPACE-001-*.md) and the matching docstrings; byte-identical landing of human-seen texts, change maps and review reports, new files only, under docs/product-decisions/human-seen/ and docs/reviews/, append-only review index and disposition records, and byte-identical non-Markdown machine outputs, new files only, under docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ and docs/evidence/KOS-WORKSPACE-001-R5/; the ledger archive implementation of section 3.4 including the additive optional archive field in schemas/kos-resource-ledger-v1.schema.json and no other schema change, and scripts/kos_cleanup.py and scripts/kos_plan_check.py limited to passing Profile envelope limits, obtained through shared kos_workspace helpers (an unreadable Profile fails closed), to their record_envelope_text and load_records_checked calls, including an optional limits=None keyword parameter on the functions listed in section 3.4 (6), with append-only tests; the first archive (RES-8..RES-22) with its evidence record; fixture tests in temporary directories only; pushes, opening the R5 pull requests and, after the pull request is open, one pull request comment per push whose body is exactly @codex review (one re-request on no response); merge only under the merge clauses M-S1 and M-REC of the approval Decision; no other GitHub comment, reply, review or label; no host resource is touched; neither the real-path kos_cleanup --apply ban nor the real lease/adapter ban is lifted",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release", "tool_or_runtime_install", "worktree"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R5",
    "issued_at": "<确认时刻 +08:00>",
    "expires_at": "2027-03-31T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

**占位符：** `<R5 phase doc sha256>` / `<R5 phase doc git blob>` 取第 1 节表中的值；`<确认时刻>`、`<确认原话>`、`<本文件完整 sha256>` 取 Human 确认消息（D-9 (a)）。落库后按 phase doc §7.4 第 10 项检查，必须无占位残留。

**AUTH 正文要点：**
- A-01 链：Assignment 顶层 → 本 AUTH → PD-R5。
- `issuer_role` 逐字等于 `responsibilities.product_approver`（KOS2437）。
- `merge` 与 `remote_branch_delete` 留在 exclusions，分别由 M 条款与 BDA-R5 授权。
- exclusions 新增 `tool_or_runtime_install`、`worktree`，沿用 FIX-2 先例（`docs/authorizations/KOS-WORKSPACE-001-R2-FIX-2.md` exclusions），属于项目自有 token（`ops/contract-registry.md`:234），只收窄范围（G-12）。
- 本 AUTH 不放 `kos.*` extension。
- 消费：本 AUTH 授权的最后一个 PR 合并后，在下一阶段 Entry 的记录 PR 中标 `consumed`（同 R2A 先例，V-TPL-1）。

## 5. 本决定不意味着

- 不开 S1 / REC 以外的任何步骤，也不授权第 3.3 节的后续各组。
- 不授权 BDA-R5 之外的远端分支删除，不授权 `kos-cleanup --apply` 或任何 host 动作。
- 不是 Architecture / Quality 结论；A-4 (ii) 的 review 另行进行。

## 6. 问题项（不答即按默认；Rev 2 或 Rev 3 改动处标 *；备选按 [RAD2] H-12 恢复）

- **P-16：** AUTH-R5 `expires_at` 为 2027-03-31T23:59:59+08:00（S1 含代码与 review，留余量）。备选：2026-12-31T23:59:59+08:00（与 R2 相同）。
- **P-17：** `artifact_bindings` 绑定 phase doc、PLAN、D（同 R2）与 [ARD] 原文。备选：只绑 phase doc。
- **P-18：** `supersedes_ref: null`；R2A 以 `consumed` 加 `authorization_history.replaced_by` 接续（同 PLAN-2 → R2 先例）。备选：同为 `phase_execution`，可写 `supersedes_ref: "AUTH-KOS-WORKSPACE-001-R2"`（KOS2436 只禁止跨 action），但会把 R2A 变为 `superseded`，与 [R2AR] 的 `consumed` 不符。
- **P-19*：** GitHub 写操作限于第 2 节第 8 项（Rev 3 按 H-10 收窄 Codex 请求）。登记表没有表示“解除禁令”的 exclusion token（`ops/contract-registry.md`:196–232），所以禁令不解除写在 scope / outcome 中，并由 `cleanup_task_resources`、`real_environment_operation`、`host_or_environment_action` 三个 exclusion 覆盖。备选：登记新 token（须改登记表，不在 S1）。
- **P-20*：** 审阅独立性已按 [RAD] G-13 认定（20:29），在确认句中重述。备选：不认定独立，另行安排独立主机或账号的审阅（[RAD] G-13 已确认默认）。

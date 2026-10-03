# Decision: PD-KOS-WORKSPACE-001-R2-E1-FIX — KOS-WORKSPACE-001 R2 E-1 合并修复批：子步骤 FIX-1（放置 (a)；选项 L、P、A 纳入）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-R2-E1-FIX",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 R2 consolidated E-1 fix batch: new sub-step FIX-1 between S6 and S7 (placement (a), options L, P and A included); issue AUTH-KOS-WORKSPACE-001-R2-E1-FIX",
  "status": "accepted",
  "updated_at": "2026-10-03T11:53:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, session confirmation 2026-10-03T11:53:00+08:00 of the text docs/product-decisions/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md (sha256 71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c) with the defaults of every section (placement (a); options L, P and A included; section 3 defaults), as relayed verbatim to the Executor by the orchestrating agent",
    "scope": "KOS-WORKSPACE-001 phase R2: per the 1615 S5 findings disposition E-1 (iii) (sha256 afbf6b2dc563fc7bfc202fe73e5571cabf71050d6ad870cc62e8dcc50aca4318), issue AUTH-KOS-WORKSPACE-001-R2-E1-FIX for the E-1 fix batch with the scope of sections 2 and 5 of the confirmed text (options L, P and A included); insert the R2 sub-step FIX-1 between S6 and S7 (one PR, branch kos-workspace-001/r2-fix-1-e1-batch), merged under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 with every section 3.1 condition unchanged; the FIX-1 PR deletes RES-16 per T1 (replacing 'deleted by S7' in the S6 row of the phase doc section 3.2) and keeps the FIX-1 branch at merge for S7 to delete per T1; the S7 Entry becomes 'S6 and FIX-1 merged'; R2S6-06 and the items found while drafting are ruled per section 3 (kos_ledger_check.py parts in this AUTH; the scripts/kos_workspace.py and scripts/kos_plan_check.py parts carried to a later FIX-2 Decision); not covered: scripts/kos_workspace.py and scripts/kos_plan_check.py code, all schemas/, scripts/kos_validate.py and other frozen paths, any revert, tag, Release, VERSION or adopter change; the E-1 (ii) kos_cleanup --apply ban on real paths and the real-adapter ban stay in force after the FIX-1 merge until a separate Human authorization (section 6); this is a new Decision, not a supplement clause to PD-KOS-WORKSPACE-001-PHASE-R2, AUTH-KOS-WORKSPACE-001-R2, AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE, the phase doc or the 1442 / 1615 / 2205 texts, whose bytes are unchanged",
    "outcome": "accepted: placement (a), sub-step FIX-1, options L, P and A included, section 3 defaults; issues AUTH-KOS-WORKSPACE-001-R2-E1-FIX (phase_execution, unconsumed, expires 2026-10-10T23:59:59+08:00); AUTH-KOS-WORKSPACE-001-R2, AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE, the phase doc and the earlier disposition texts are unchanged",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Decision state | 2026-10-03 11:53 Asia/Shanghai 决定（阶段状态不在此复述，见 Assignment envelope `current_phase`） |
| Material non-claims | 不授权 merge 与分支删除（分别由 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`（经本 Decision 声明 FIX-1 为 R2 子步骤）与 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 授权）；不覆盖 `scripts/kos_workspace.py`、`scripts/kos_plan_check.py` 的代码与全部 `schemas/`；不解除 E-1 (ii) `--apply` 禁令与真实 adapter 禁令；不是 Architecture / Quality 结论 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

本记录状态为 `accepted`，是 [`AUTH-KOS-WORKSPACE-001-R2-E1-FIX`](../authorizations/KOS-WORKSPACE-001-R2-E1-fix.md) 的 `decision_source`；它本身不是 Authorization。

## Human confirmation

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- 时间：2026-10-03 11:53 Asia/Shanghai（聊天时间戳，+08:00）
- 被确认原文：[`human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`](human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md)（29666 字节，sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`，git blob `0c72cb95d56fe0bb7e048057d4ccc8a441fb144e`；
  源文件 box `/workspace/kw001/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`，mtime 2026-10-02 23:48:02；`cmp` 一致）。同一回复同时确认 S6 findings 处置原文
  [`human-seen/2026-10-02-2348-S6-findings-disposition.md`](human-seen/2026-10-02-2348-S6-findings-disposition.md)（sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`）。
- Human 回复原话（编排方逐字转达）：「确认 S6 findings 处置 `2026-10-02-2348-S6-findings-disposition.md`，sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`，按默认处置 G-1 至 G-6。确认 E-1 合并修复 Decision 与 AUTH 原文 `2026-10-02-2348-E1-fix-Decision-AUTH.md`，sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`，按各节默认（放置 (a)；选项 L、P、A 纳入；第 3 节按默认）。开始 FIX-1；分支处理：FIX-1 PR 按 T1 用 git push origin --delete 删除 RES-16（核对 before=bc4481d），合并时保留 FIX-1 分支。」

## 决定（原文第 4 节）

1. 按 1615 E-1 (iii)，为 E-1 修复批签发 `AUTH-KOS-WORKSPACE-001-R2-E1-FIX`，范围按原文第 2 节（含选项 L、P、A）与第 5 节 scope。
2. 放置按原文第 1 节 (a)：新增 R2 子步骤 **FIX-1**，位于 S6 与 S7 之间，一个 PR，分支 `kos-workspace-001/r2-fix-1-e1-batch`；按 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 合并，§3.1 全部条件不变；
   行 `pr_ref.merge_authorization_ref` 写 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`。FIX-1 PR 按 T1 删除 RES-16；FIX-1 分支合并时保留，由 S7 按 T1 删除。S7 Entry 为“S6 与 FIX-1 已合并”。
3. R2S6-06 与起草时核对出的同类项按原文第 3 节裁定；FIX-2（`scripts/kos_workspace.py` 与 `scripts/kos_plan_check.py` 的修复）在 S7 登记表与 V-REG-1 完成后另行起草，于 S10 之前交 Human 确认。

## 对既有文本的效果（各文本都不改字节）

- 1615 E-1 (iii) 所说“执行载体和时机写在那份 AUTH 里”，即本 Decision 的原文；
- 1442 D-E、D-F 的代码部分，以及 1615 第 2 节列入修复批的各项，由本 AUTH 承接；
- phase doc §3.2 S6 行“由 S7 删除并写回”改由 FIX-1 执行；S7 行的 Entry 增加 FIX-1；
- S6 findings 处置原文中“carried，待 [E1]”各项按原文第 2、3 节落定。

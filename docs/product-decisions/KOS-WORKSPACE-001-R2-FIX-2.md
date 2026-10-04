# Decision: PD-KOS-WORKSPACE-001-R2-FIX-2 — KOS-WORKSPACE-001 R2 子步骤 FIX-2：carried 修复批（放置 (a)；第 2 节全部纳入；X-1 / X-2 / X-3 否）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-R2-FIX-2",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 R2 carried fix batch: new sub-step FIX-2 between S9 and S10 (placement (a), all section 2 items included, X-1 / X-2 / X-3 no); issue AUTH-KOS-WORKSPACE-001-R2-FIX-2",
  "status": "accepted",
  "updated_at": "2026-10-04T12:10:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, session confirmation 2026-10-04T12:10:00+08:00 of the text docs/product-decisions/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md (sha256 da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442) with X-1 no, X-2 no and X-3 no, placement (a), every section 2 item included and KOS3527 mapped to exit 2 with its code and token kept (default), as relayed verbatim to the Executor by the orchestrating agent",
    "scope": "KOS-WORKSPACE-001 phase R2: per the FIX-1 findings disposition G-3 (sha256 a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697), the S7 pre-merge rulings (a) and (b) (sha256 d8d948232023ddf8ac213b73fdd0045a1dea15beaf5951de038e19c4c77b7e1c), the S7 findings disposition G-1 (sha256 46c047e0048217cb0d1642a416709fb01053d6a92aff893e153957d21a6b8b19) and the S8 findings disposition section 1 G-1..G-4 (sha256 d0f5f914fa20f9c533b0cf75dda6c167dc3a16906ab464e1acf50b4d3922e28c, confirmed 2026-10-04 12:05 +08:00), issue AUTH-KOS-WORKSPACE-001-R2-FIX-2 with the scope of sections 2 and 5 of the confirmed text; insert the R2 sub-step FIX-2 between S9 and S10 (one PR, branch kos-workspace-001/r2-fix-2-carried-batch), merged under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 with every section 3.1 condition unchanged; the FIX-2 PR deletes RES-20 per T1 (replacing 'deleted by S10' in the S9 row of the phase doc section 3.2) and keeps the FIX-2 branch at merge for S10 to delete per T1; the S10 Entry becomes 'S9 and FIX-2 merged and the FIX-2 findings disposed'; section 3 items X-1 (Profile schema fields), X-2 (D-7 change of docs/project-adaptation.md) and X-3 (receipt schema fields) are answered no and stay known limitations or pending items; not covered: all schemas/, scripts/kos_validate.py and other frozen paths, docs/design/, docs/project-adaptation.md, .github/, core/, CHANGELOG.md, README.md, any revert, tag, Release, VERSION, adopter change or real environment operation; the E-1 (ii) kos_cleanup --apply ban on real paths and the real-adapter ban stay in force after the FIX-2 merge (section 6); this is a new Decision, not a supplement clause to PD-KOS-WORKSPACE-001-PHASE-R2, AUTH-KOS-WORKSPACE-001-R2, AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE, PD-KOS-WORKSPACE-001-R2-E1-FIX, the phase doc or any human-seen text, whose bytes are unchanged",
    "outcome": "accepted: placement (a), sub-step FIX-2, all section 2 items included, X-1 / X-2 / X-3 no, KOS3527 to exit 2 with code and token kept; issues AUTH-KOS-WORKSPACE-001-R2-FIX-2 (phase_execution, unconsumed, expires 2026-10-17T23:59:59+08:00); AUTH-KOS-WORKSPACE-001-R2, AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE, the phase doc and the earlier disposition texts are unchanged",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Decision state | 2026-10-04 12:10 Asia/Shanghai 决定（阶段状态不在此复述，见 Assignment envelope `current_phase`） |
| Material non-claims | 不授权 merge 与分支删除（分别由 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`（经本 Decision 声明 FIX-2 为 R2 子步骤）与 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 授权）；不覆盖全部 `schemas/`、`scripts/kos_validate.py` 与其他冻结路径、`docs/design/`、`docs/project-adaptation.md`、`CHANGELOG.md`、`README.md`；不解除 E-1 (ii) `--apply` 禁令与真实 adapter 禁令；不是 Architecture / Quality 结论 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

本记录状态为 `accepted`，是 [`AUTH-KOS-WORKSPACE-001-R2-FIX-2`](../authorizations/KOS-WORKSPACE-001-R2-FIX-2.md) 的 `decision_source`；它本身不是 Authorization。

## Human confirmation

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- 时间：2026-10-04 12:10 Asia/Shanghai（聊天时间戳，+08:00）
- 被确认原文：[`human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`](human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md)（42268 字节，sha256 `da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442`，git blob `adc159604de34f6643317f4b2b45f1f4973ac5bc`；
  源文件 box `/workspace/kw001/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`，mtime 2026-10-03 23:46:12；`cmp` 一致；文件名按起草写入时刻命名）。
- Human 回复原话（编排方逐字转达）：「确认 FIX-2 Decision 与 AUTH 原文 `2026-10-03-2341-FIX2-decision-auth-draft.md`，sha256 `da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442`。X-1 否，X-2 否，X-3 否；放置 (a)，第 2 节全部纳入，KOS3527 按默认改为 exit 2、保留码号。S9 合并后开始 FIX-2；分支处理：首推全绿且 open 为 0 后按 T1 删除 RES-20（核对 before = S9 最终 head），合并时保留 FIX-2 分支（RES-21）。」
- 第 3 节：X-1 否（Profile 的 base 设备与文件系统类型字段不加；R2S5-04、R2S6-01 的 Profile 部分保持已知限制，承接 R5）；X-2 否（`docs/project-adaptation.md` 的 D-7 最小澄清不在本 AUTH 内，保持 Residuals 待处理项）；
  X-3 否（receipt 不记录 task_root / triggers / closeout / host；绑定照做，fail-closed）。

## 决定（原文第 4 节）

1. 按 [F1D] G-3、[S7R] (a)(b)、[S7D] G-1 与 [S8D] 第 1 节 G-1..G-4，为 FIX-2 签发 `AUTH-KOS-WORKSPACE-001-R2-FIX-2`，范围按原文第 2 节与第 5 节 scope；第 3 节三项均为“否”。
2. 放置按原文第 1 节 (a)：新增 R2 子步骤 **FIX-2**，位于 S9 与 S10 之间，一个 PR，分支 `kos-workspace-001/r2-fix-2-carried-batch`；按 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 合并，§3.1 全部条件不变；
   行 `pr_ref.merge_authorization_ref` 写 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`。FIX-2 PR 按 T1 删除 RES-20；FIX-2 分支合并时保留，由 S10 按 T1 删除。S10 Entry 为“S9 与 FIX-2 已合并，且 FIX-2 的 finding 已处置”。

## 对既有文本的效果（各文本都不改字节）

- [F1D] G-3 所说“FIX-2 的 Decision + AUTH”即本 Decision 的原文；[S7R] (a)(b)、[S7D] G-1、[S8D] G-1..G-4 中“FIX-2 承接”的各项由本 AUTH 承接；
- phase doc §3.2 S9 行“由 S10 删除并写回”改由 FIX-2 执行；S10 行的 Entry 增加 FIX-2；
- 未纳入或停止的项保持已知限制，并在 FIX-2 证据与 `ops/workspace-resources.md` 第七节中如实列出。

# Decision: PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX — KOS-WORKSPACE-001 R2 S4 的 kos_ledger_check.py 修复范围（选项 A）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 R2 S4: option A, add scripts/kos_ledger_check.py and tests/test_kos_ledger_check.py to the S4 allowed files only to fix S3-Q-02 / R2S3-06 and R2S3-05; issue AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX",
  "status": "accepted",
  "updated_at": "2026-10-01T13:55:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, session confirmation 2026-10-01T13:55:00+08:00 of the text docs/product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md (sha256 807d3af87769caae504d5a79a8d4df5ec1a6f5a69025b393e967fab3035ff482), as relayed to the Executor by the orchestrating agent (the verbatim reply was not relayed)",
    "scope": "KOS-WORKSPACE-001 phase R2 sub-step S4 only (PR #22, branch kos-workspace-001/r2-s4-plan-check, RES-13): option A; only to fix S3-Q-02 / R2S3-06 and R2S3-05, scripts/kos_ledger_check.py and tests/test_kos_ledger_check.py are added to the S4 allowed files, within the scope of AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX; the S4 condition 'S3 deliverables zero diff' of the S3 findings disposition text (sha256 d7fe1d2ed51102fef015d0b8c305c2dc8cfafdb0087d47470a6ecb9f6a7b4288) is excepted only for the changes listed in section 2 of the confirmed text, all other conditions unchanged, and that text's bytes are not changed; not covered: the S3-Q-04 code part (prior_token preservation) and the S3-Q-06 script docstring correction stay carried for a separate decision; S3-Q-05 and the S7 carried items are unchanged; this is a new Decision, not a supplement clause to any existing Decision, AUTH or disposition text",
    "outcome": "accepted: option A as scoped above; issues AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX (phase_execution, unconsumed, expires 2026-10-03T23:59:59+08:00); AUTH-KOS-WORKSPACE-001-R2, AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE, the phase doc and the S1-S3 disposition texts are unchanged",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Decision state | 2026-10-01 13:55 Asia/Shanghai 决定（阶段状态不在此复述，见 Assignment envelope `current_phase`） |
| Material non-claims | 不授权 merge 与分支删除（分别由 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 与 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 授权）；不覆盖 S3-Q-04 代码部分与 S3-Q-06 docstring；不是 Architecture / Quality 结论 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

本记录状态为 `accepted`，是 [`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`](../authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md) 的 `decision_source`；它本身不是 Authorization。

## Human confirmation

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- 时间：2026-10-01 13:55 Asia/Shanghai（聊天时间戳，+08:00）
- 被确认原文：[`human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`](human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md)（6246 字节，sha256 `807d3af87769caae504d5a79a8d4df5ec1a6f5a69025b393e967fab3035ff482`，
  git blob `d29ef01cb2fe38da642f0a7bbdaa42f9a97ddac7`；源文件 box `/workspace/kw001/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`，mtime 2026-10-01 13:09:13；`cmp` 一致）。
- **披露：** Executor 收到的是编排方转述的“Human 已于 2026-10-01 13:55 +08:00 逐字确认”，Human 回复的逐字原文没有转给 Executor，故本记录不引用回复原文，只以被确认原文的 sha256 绑定。

## 决定（原文第 1 节）

- 选项 A。只为修掉 S3-Q-02 / R2S3-06 与 R2S3-05，把 `scripts/kos_ledger_check.py` 与 `tests/test_kos_ledger_check.py` 加入 S4（PR #22，分支 `kos-workspace-001/r2-s4-plan-check`，RES-13）的允许文件。
- 对 S3 处置文本（sha256 `d7fe1d2ed51102fef015d0b8c305c2dc8cfafdb0087d47470a6ecb9f6a7b4288`）：其 S4 条件中“S3 交付文件零 diff”只对原文第 2 节列出的改动例外，其余条件不变；该文本不改字节。
- 不覆盖：S3-Q-04 的代码部分（`prior_token` 保留）与 S3-Q-06 的脚本 docstring 更正，仍保持 carried，另行裁定；S3-Q-05 与 S7 承接项不变。

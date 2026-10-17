# Decision: PD-KOS-AUTHREF-CLOSED-001 — closed Assignment 保留 consumed AUTH 历史引用（Fast path：合并的 Approach + Plan Decision）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-AUTHREF-CLOSED-001",
  "record_type": "decision",
  "title": "KOS-AUTHREF-CLOSED-001 combined Approach + Plan Decision (F-01 fast path): closed Assignment may keep its consumed phase AUTH as historical reference",
  "status": "accepted",
  "updated_at": "2026-10-17T15:30:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings"],
  "parent_refs": ["KOS-AUTHREF-CLOSED-001"],
  "decision": {
    "authority_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "docs/product-decisions/human-seen/2026-10-17-1518-KAC001-Human-confirmation.md (sha256 d7e73959a020f12ae52378f1b93975b4b28e8ed65ef4740e1fb1a0cd7427dba4): explicit session confirmation (ops/planning-lifecycle.md section 9, D-9 (a)), observed received 2026-10-17T15:18:46+08:00 Asia/Shanghai, verbatim confirming docs/product-decisions/human-seen/2026-10-17-1507-KAC001-request-rev1.md (sha256 2e6cedd6b58084d412d9da0f510971224c9233f7c4fc5eb211b13aae7aa2a86e)",
    "scope": "F1 only, baseline main be0d373c49bdebcefeef6d73113cdb4da04e3303: F-01 section 6 fast path (single-phase, root-cause-clear fix branch, not docs-only); approach and inline plan = Rev 1 sections 4-6 (allowlist, truth table, acceptance); Executor Claude independent session, Quality Codex Desktop, Architecture Grok Build CLI with verifiable read-only sandbox",
    "outcome": "accepted: fast path adopted; Assignment KOS-AUTHREF-CLOSED-001 and AUTH-KOS-AUTHREF-CLOSED-001 are issued; only one Executor implementation call is authorized; Quality, Architecture and final record archiving are not dispatched and need later explicit instruction; no merge, branch deletion, tag or Release is authorized",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Material non-claims | 只批准 F1（单阶段）。不修改 A-01 解析器 `scripts/kos_workspace.py`、schema、registry、templates、CI、历史 AUTH、KTW001 / KW002 记录、PR #53 或采用项目。只授权 1 次 Executor 实施调用；审阅派发与记录归档另行指令。不授权 merge、分支删除、tag 或 Release |

---

本记录是 [`AUTH-KOS-AUTHREF-CLOSED-001`](../authorizations/KOS-AUTHREF-CLOSED-001.md) 的 `decision_source`。Assignment：
[`KOS-AUTHREF-CLOSED-001`](../assignments/KOS-AUTHREF-CLOSED-001.md)。按 `ops/planning-lifecycle.md` 第六节，本记录是 fast path 的**合并 Approach + Plan Decision**；inline plan 即 Rev 1 第 4–6 节，摘要见 Assignment「Inline plan」节。

## 确认

- 确认机制：`ops/planning-lifecycle.md` 第九节 D-9 (a) 的明示会话确认。Human 原话逐字见下文，也逐字引用在 Assignment History。
- 被确认文本：[`human-seen/2026-10-17-1507-KAC001-request-rev1.md`](human-seen/2026-10-17-1507-KAC001-request-rev1.md)，11836 B，sha256 `2e6cedd6b58084d412d9da0f510971224c9233f7c4fc5eb211b13aae7aa2a86e`；文件名时刻为起草写入时刻（+08:00）。
- 确认原文：[`human-seen/2026-10-17-1518-KAC001-Human-confirmation.md`](human-seen/2026-10-17-1518-KAC001-Human-confirmation.md)，2290 B，sha256 `d7e73959a020f12ae52378f1b93975b4b28e8ed65ef4740e1fb1a0cd7427dba4`；文件名时刻为 Coordinator 观测到的收到时刻（+08:00）。
- 确认中引用的 digest 与落库的 Rev 1 文件 digest 相同（D-9 (a) 建议的核对）；Executor 落库前后各核对一次，两次一致。
- 确认时刻：`2026-10-17T15:18:46+08:00`，口径为 Coordinator 观测到的收到时刻（Asia/Shanghai）。它不是平台发送时间；平台发送时间戳未被观测，本记录不声称二者相同。

## 根因（认定人：Coordinator，Claude 起草会话；证据均为 `@be0d373`）

- `scripts/kos_validate.py:911-919`：对 Assignment 的每个 `authorization_refs` 调用 `_valid_assignment_authorization`。
- `scripts/kos_validate.py:1180-1191`：要求被引用 AUTH 的 `status == active`，不区分 Assignment 的 lifecycle。
- `scripts/kos_validate.py:613-615`（KOS2235）与 `schemas/kos-record-v1.schema.json:54`（`minItems: 1`）：要求 `authorization_refs` 至少一项。
- `ops/planning-lifecycle.md` 第五节要求使用后标 `consumed`；第三节要求顶层 refs 只列 active AUTH。
- 后果：一个 Assignment 在消费其唯一 AUTH 并关闭后，无论怎样表示都无法通过 validator（报 KOS2437 或 KOS2235）。
- 复现（Coordinator scratch，模板 profile `mode: required`，`--as-of 2026-10-17T15:05:00+08:00`）：main 原样 146 条诊断；叠加 KTW001 closeout 草稿（Assignment `closed`、AUTH `consumed`）后 147 条，唯一新增为 `KOS2437 docs/assignments/KOS-TASK-WORKSPACE-001.md`。Executor 用固定输入集合的复核见 Assignment History。
- 实际授权解析器 `scripts/kos_workspace.py:1513-1559` 的 `resolve_authorization` 独立拒绝 `status != active`（`authorization_not_active`）与 `consumption_state != unconsumed`（`authorization_consumption_invalid`）；已有测试 `tests/test_kos_plan_check.py:1002-1004`、`tests/test_kos_workspace_schemas.py:286-287`、`tests/test_kos_cleanup.py:649`。**F1 不修改该解析器。**

## Fast path 资格（`ops/planning-lifecycle.md` 第六节，逐项勾选）

适用分支：「单阶段且根因清楚的修复」，**不是** docs-only 分支。第六节中 authority-bearing 路径「不属于 docs-only」的限制只作用于 docs-only 分支。

- [x] **单阶段**：只有一个阶段 F1（validator 规则、测试、合同一句话、记录）。
- [x] **根因证据**：见上文「根因」（行号、复现结果、认定人 Coordinator）。
- [x] **路径 allowlist**：Rev 1 第 4 节；AUTH `scope` 同。
- [x] **无环境需求**：不需要 host、设备或环境动作；只运行本地测试与 hosted CI。

执行中如出现第二阶段、环境需求或 allowlist 外路径，停止 fast path，写一条 substantive revision 并转完整路径。

**工具限制（Human 要求 B）：** `kos_plan_check --fast-path` 只实现 docs-only 分支（需要 Profile `docs_only_paths`）；本 Assignment 不带 `kos.*` extension，本仓库也没有 Project Profile，因此该检查对本修复不适用。Executor 实际运行一次，工具报 `skipped`（检查未执行，exit 0 不是通过），输出记录在 Assignment History，**不记为 Pass**。Fast path 资格以本次 Human 确认与本节逐项证据为准。

## 规则真值表（Rev 1 第 5 节；validator 是否报 KOS2437）

| Assignment lifecycle | AUTH status | consumption_state | action/target/issuer 一致 | 修复前 | 修复后 |
|---|---|---|---|---|---|
| closed | consumed | consumed | 是 | 报 | **不报**（唯一放宽） |
| closed | consumed | unconsumed | 是 | 报 | 报 |
| closed | superseded / revoked / expired | 任意 | 是 | 报 | 报 |
| closed | consumed | consumed | 任一不一致 | 报 | 报 |
| active / reviewed / completed / ready 等 | consumed | consumed | 是 | 报 | 报 |
| 任意 | active | 任意 | 是 | 不报 | 不报（既有行为不变） |

`closed` 加 `active` AUTH 仍然不报，是现行行为，本修复不收紧，记为观察项，不在范围内。

## Human 原话（逐字）

- 确认时刻：`2026-10-17T15:18:46+08:00`（Asia/Shanghai）。口径：Coordinator 观测到的收到时刻，不是平台发送时间。
- 被确认的 Rev 1：sha256 `2e6cedd6b58084d412d9da0f510971224c9233f7c4fc5eb211b13aae7aa2a86e`。
- 确认原文（2290 B）：sha256 `d7e73959a020f12ae52378f1b93975b4b28e8ed65ef4740e1fb1a0cd7427dba4`，原字节见 [`human-seen/2026-10-17-1518-KAC001-Human-confirmation.md`](human-seen/2026-10-17-1518-KAC001-Human-confirmation.md)。以下逐字引用其全文（仅加引用前缀 `> `）：

> 我作为 Human Product Lead，已阅读并核对
> KOS-AUTHREF-CLOSED-001 F1 授权请求包 Rev 1。
>
> 我逐字确认该 Rev 1 文件，SHA-256：
> 2e6cedd6b58084d412d9da0f510971224c9233f7c4fc5eb211b13aae7aa2a86e
>
> 正式确认：
>
> 1. 采用 F-01 第六节 Fast Path，
>    适用理由为“单阶段且根因明确的修复”，
>    不是 docs-only。
>
> 2. Executor：
>    Claude 新的独立执行会话。
>
> 3. Quality Reviewer：
>    Codex Desktop，Human 选择 GPT-6.1 Sol / Low。
>
> 4. Architecture Reviewer：
>    Grok Build CLI，
>    magpie/grok/grok-4.7，medium，
>    必须使用可验证的 read-only sandbox。
>
> 5. 接受 Rev 1 第 4–6 节的实施范围、
>    真值表、安全边界与验收要求。
>
> 据此批准签发本任务的 Assignment、
> Product Decision 和 AUTH。
>
> 本次仅授权启动 1 次 Executor 实施调用。
> Quality、Architecture 和最终记录归档
> 暂不立即派发，需后续明确指令。
>
> 实施时补充两项要求：
>
> A. 修复前后诊断对比应使用固定的输入集合。
>    KOS2437 必须在目标 closeout 场景消失。
>    其他既有诊断不得被错误消除。
>    F1 新增治理记录产生的诊断单独列出，
>    不机械要求全局诊断总数恒定为 146。
>
> B. 现有 kos_plan_check --fast-path
>    不支持该类修复时，如实记录工具限制。
>    不得将未执行或不适用的机器检查标记为 Pass。
>    Fast Path 资格以本次 Human 确认和
>    Decision 中的逐项证据为准。
>
> 开始执行前核对：
> - origin/main 必须等于 Rev 1 冻结基线。
> - 不得与 KW002 的冻结写入范围冲突。
> - 不得触碰 KTW001 暂存的 closeout 修改。
>
> 其他要求：
> - 保持实际授权解析器的 fail-closed 行为。
> - 不修改历史 P1a AUTH、Schema 或 registry。
> - 不修改 KW002、PR #53 或采用项目。
> - 不启动 Subagent 或额外审阅。
> - 不授权 merge、删除分支、tag 或 Release。
>
> 完成一次实现提交并打开 PR 后停止。
>
> 请报告：
> - PR URL 和 Head SHA
> - 修改路径与验证结果
> - 新增测试的正反例结果
> - 授权解析器未被修改的证据
> - 后续独立审阅所需的冻结 Packet
>
> 完成后等待我的 Reviewer 派发决定。
>
> KTW001 的 M-02 closeout 继续暂停，
> 现有本地资源与暂存修改全部保留。

## Human 的选择

| 事项 | 选择 |
|---|---|
| 路径 | F-01 第六节 Fast path，「单阶段且根因明确的修复」分支，不是 docs-only |
| Executor | Claude 新的独立执行会话 |
| Quality Reviewer | Codex Desktop，Human 选择 GPT-6.1 Sol / Low |
| Architecture Reviewer | Grok Build CLI，`magpie/grok/grok-4.7`，medium，必须使用可验证的 read-only sandbox |
| 范围 | 接受 Rev 1 第 4–6 节的实施范围、真值表、安全边界与验收要求 |
| 调用 | 本次仅授权 1 次 Executor 实施调用；Quality、Architecture 与最终记录归档暂不派发 |
| 补充要求 | A：修复前后诊断对比用固定输入集合，F1 新记录的诊断单独列出，不要求全局总数恒为 146；B：`kos_plan_check --fast-path` 不支持时如实记录工具限制，不标 Pass |

## 范围

- 实施范围、真值表与验收：Rev 1 第 4、5、6 节；审阅要求：Rev 1 第 7 节；调用预算：Rev 1 第 8 节。
- 本 Decision 不授权 merge。PR 是否合并、合并时是否删除 head 分支，由 Human 另行决定。

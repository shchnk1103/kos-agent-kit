# Decision: PD-KOS-TASK-WORKSPACE-001-P1A — Task Workspace V0 可选 ops 合同（P1a）授权

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-TASK-WORKSPACE-001-P1A",
  "record_type": "decision",
  "title": "KOS-TASK-WORKSPACE-001 P1a authorization: optional ops contract ops/task-workspace.md and two pointers",
  "status": "accepted",
  "updated_at": "2026-10-17T13:43:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings"],
  "parent_refs": ["KOS-TASK-WORKSPACE-001"],
  "decision": {
    "authority_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "docs/product-decisions/human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md (sha256 dd48f7db5a96ba92dfd69cb67d498a451b57c3cde3115b3fe6aa468bac0bbe32): explicit session confirmation (ops/planning-lifecycle.md section 9, D-9 (a)), observed received 2026-10-17T13:10:27+08:00 Asia/Shanghai, verbatim confirming docs/product-decisions/human-seen/2026-10-17-1305-KTW001-P1a-request-rev3.md (sha256 797f8a4f195f62ce538da791b09c16f9cf3e0c11ce7619a0e805cfd3ef092174)",
    "scope": "P1a only, baseline main 72c73790b72d1f6dd5cea2b485e9d96b280142b2: write the optional ops contract ops/task-workspace.md per Rev 3 section 7 and add one pointer each in README.md and CHANGELOG.md, within the Rev 3 section 4 path allowlist; review option Q+A as chosen by the Human (Quality by Codex, Architecture by Grok Build subject to the Rev 3 section 2 runtime prerequisites)",
    "outcome": "accepted: P1a is authorized via path B and AUTH-KOS-TASK-WORKSPACE-001-P1A is issued; P1b is not part of this Decision; no merge, branch deletion, KW002, PR #53, VERSION, tag or Release is authorized",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Material non-claims | 只批准 P1a。P1b（`docs/tasks/`、试点 Assignment、跨 provider 冷启动交接）需要单独的 Assignment、Decision 和 AUTH。不授权 merge、分支删除、KW002、PR #53、`VERSION`、tag 或 Release |

---

本记录是 [`AUTH-KOS-TASK-WORKSPACE-001-P1A`](../authorizations/KOS-TASK-WORKSPACE-001-P1A.md) 的 `decision_source`。Assignment：
[`KOS-TASK-WORKSPACE-001`](../assignments/KOS-TASK-WORKSPACE-001.md)。

## 确认

- 确认机制：`ops/planning-lifecycle.md` 第九节 D-9 (a) 的明示会话确认。Human 原话逐字见确认文件，也逐字引用在 Assignment History。
- 被确认文本：[`human-seen/2026-10-17-1305-KTW001-P1a-request-rev3.md`](human-seen/2026-10-17-1305-KTW001-P1a-request-rev3.md)，19389 B，sha256 `797f8a4f195f62ce538da791b09c16f9cf3e0c11ce7619a0e805cfd3ef092174`；文件名时刻为起草写入时刻（+08:00）。
- 确认原文：[`human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md`](human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md)，1499 B，sha256 `dd48f7db5a96ba92dfd69cb67d498a451b57c3cde3115b3fe6aa468bac0bbe32`；文件名时刻为 Coordinator 观测到的收到时刻（+08:00）。
- 确认中引用的 digest 与落库的 Rev 3 文件 digest 相同；不等即停止（D-9 (a) 建议）。
- 确认时刻：`2026-10-17T13:10:27+08:00`，口径为 Coordinator 观测到的收到时刻（Asia/Shanghai）。Human 写明以消息实际发送时间为准；平台发送时间戳未被观测，本记录不声称二者相同。

## Human 原话（逐字）

- 确认时刻：`2026-10-17T13:10:27+08:00`（Asia/Shanghai）。口径：Coordinator 在会话中观测到的收到时刻，不是平台发送时间；Human 写明以消息实际发送时间为准，平台发送时间戳未被观测。
- 被确认的 Rev 3：sha256 `797f8a4f195f62ce538da791b09c16f9cf3e0c11ce7619a0e805cfd3ef092174`。
- 确认原文（1499 B）：sha256 `dd48f7db5a96ba92dfd69cb67d498a451b57c3cde3115b3fe6aa468bac0bbe32`，原字节见 [`human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md`](human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md)。以下逐字引用其全文（仅加引用前缀 `> `）：

> 我已核对 KOS-TASK-WORKSPACE-001 P1a 授权请求包 Rev 3 的完整内容及 SHA-256。
>
> 我逐字确认该 Rev 3 文件，SHA-256：
> 797f8a4f195f62ce538da791b09c16f9cf3e0c11ce7619a0e805cfd3ef092174
>
> 正式确认以下选择：
>
> 1. 授权路径：B。
> 2. 审阅方案：Quality + Architecture（Q+A）。
> 3. Executor：Claude 独立执行会话，不使用当前起草会话。
> 4. Quality Reviewer：Codex。
> 5. Architecture Reviewer：Grok Build。
>
> 上述 Reviewer 必须满足 Rev 3 第 2 节的 runtime 与独立性要求。实际派发前记录必要的 provider、model、effort 和工具信息；前提不满足时停止，不得自行替换或减少审阅角色。
>
> 据此授权签发：
> - PD-KOS-TASK-WORKSPACE-001-P1A
> - AUTH-KOS-TASK-WORKSPACE-001-P1A
>
> 授权范围严格按照 Rev 3 第 3、4 节执行。
>
> 实施要求：
>
> - 按原字节分别保存 Rev 3 和本次 Human 确认，并核对 digest。
> - 以 main 72c73790b72d1f6dd5cea2b485e9d96b280142b2 为基线。
> - 只允许授权范围内的文件变更。
> - 角色调用预算上限为 Executor 1 次、Quality 1 次、Architecture 1 次。
> - 超出预算或需要扩大范围时停止并请求授权。
> - 完成必要验证及独立审阅后汇报结果。
>
> 不授权 merge、P1b、KW002、PR #53、删除分支或 Release。
>
> 确认时间以本消息实际发送时间为准，使用 Asia/Shanghai 时区记录。
>
> 请按 KOS 现有流程执行，不再重复方案评审。
> 完成 P1a 后停止，等待我的合并决定。

## Human 的选择

| 事项 | 选择 |
|---|---|
| 授权路径 | B：一份 Assignment、一份 Decision、一份 A-01 AUTH，与 P1a 内容同一个 PR 落库 |
| 审阅方案 | Q+A：Quality 1 轮（Codex）加 Architecture 1 轮（Grok Build），packet 范围不重叠 |
| Executor | Claude 独立执行会话，不使用起草会话 |
| Quality Reviewer | Codex |
| Architecture Reviewer | Grok Build；须满足 Rev 3 第 2 节的 runtime 与独立性前提，不满足时停止，不得自行替换或减少审阅角色 |
| 调用预算 | Executor 1、Quality 1、Architecture 1；超出或需扩大范围时停止并请求授权 |

## 范围

- 内容遵循 Rev 3 第 7 节；路径只限 Rev 3 第 4 节 allowlist。
- 验收边界见 Rev 3 第 5 节。第 4 项（合同第 7 节第 1、3、6、8 点与 R-07、A-01、`planning-lifecycle` 第七节、writer lease 一致）由 Architecture lane 判定；第 5 项由 Quality lane 判定。
- 本 Decision 不授权 merge。PR 是否合并、合并时是否删除 head 分支，都由 Human 另行决定。

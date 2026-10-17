# Assignment: KOS-TASK-WORKSPACE-001 — Task Workspace V0 可选 ops 合同（P1a）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "KOS-TASK-WORKSPACE-001",
  "record_type": "assignment",
  "title": "Task Workspace V0 optional ops contract (P1a)",
  "lifecycle": "active",
  "current_phase": "P1a: ops contract under AUTH-KOS-TASK-WORKSPACE-001-P1A",
  "authorization_action": "source_change",
  "updated_at": "2026-10-17T13:30:00+08:00",
  "revalidation_triggers": ["scope_changed", "baseline_changed", "authority_revoked", "independent_review_findings"],
  "authorization_refs": ["AUTH-KOS-TASK-WORKSPACE-001-P1A"],
  "responsibilities": {
    "domain_owner": "Architecture & Knowledge Steward",
    "executor": "Claude, independent execution session (not the Coordinator drafting session); single writer for the Rev 3 section 4 paths",
    "environment_executor": "Not Applicable: no host, device or environment action",
    "human_dependency": "Human Product Owner DoubleShy0N: this authorization, review finding disposition, budget increases, merge",
    "architecture_reviewer": "Grok Build, independent read-only runtime, logical lane KOS-TASK-WORKSPACE-001/architecture; dispatch conditional on the Rev 3 section 2 runtime prerequisites",
    "quality_reviewer": "Codex, independent read-only runtime, logical lane KOS-TASK-WORKSPACE-001/quality; does not edit the implementation",
    "product_approver": "Human Product Owner DoubleShy0N acting as Product Lead"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Lifecycle | active |
| Current Phase | P1a: ops contract under AUTH-KOS-TASK-WORKSPACE-001-P1A |
| Material non-claims | 只授权 P1a（Rev 3 第 4 节的路径）。不创建 `docs/tasks/`，不建试点 Assignment，不授权 P1b、merge、分支删除、`VERSION`、tag 或 Release；不触及 KW002 记录或 PR #53。两条 Reviewer lane 尚未派发，Reviewer runtime facts 为 `UNKNOWN` |
| Next handoff / decision | Coordinator 冻结 review packet，Human / Coordinator 派发 Quality（Codex）与 Architecture（Grok Build）；finding 按 M-03 处置后，Human 另行作出 merge 决定 |
| Residuals | None |

---

## Authority

- Assignment Authority: Human Product Owner DoubleShy0N acting as Product Lead
- Decision Source / Date: Human 对授权请求包 Rev 3 的逐字确认，`2026-10-17T13:10:27+08:00`（Asia/Shanghai）。时刻口径见下文「确认时刻」。
- Product Approver: Human Product Owner DoubleShy0N acting as Product Lead
- Product Decision: [`PD-KOS-TASK-WORKSPACE-001-P1A`](../product-decisions/KOS-TASK-WORKSPACE-001-P1A.md)
- Authorization: [`AUTH-KOS-TASK-WORKSPACE-001-P1A`](../authorizations/KOS-TASK-WORKSPACE-001-P1A.md)
- 授权路径：B（一份 Assignment、一份 Decision、一份 A-01 AUTH，与 P1a 内容同一个 PR 落库；先例 `KOS-AGENT-ORCH-001`）。根 Decision 的确认机制为 `ops/planning-lifecycle.md` 第九节 D-9 (a) 的明示会话确认。
- Repository Change Type: `Documentation`：可选 ops 合同，采用项目的 Upgrade Review 采用后才生效。

**human-seen 文件（原字节落库）：**

| 文件 | 字节 | sha256 | 文件名时刻口径 |
|---|---|---|---|
| [`2026-10-17-1305-KTW001-P1a-request-rev3.md`](../product-decisions/human-seen/2026-10-17-1305-KTW001-P1a-request-rev3.md) | 19389 | `797f8a4f195f62ce538da791b09c16f9cf3e0c11ce7619a0e805cfd3ef092174` | 起草写入时刻（+08:00） |
| [`2026-10-17-1310-KTW001-P1a-Human-confirmation.md`](../product-decisions/human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md) | 1499 | `dd48f7db5a96ba92dfd69cb67d498a451b57c3cde3115b3fe6aa468bac0bbe32` | Coordinator 观测到的收到时刻（+08:00） |

确认文本引用的 Rev 3 digest 与落库文件的 digest 相同（D-9 (a) 建议的核对）。Executor 落库前后各核对一次，两次一致。
host-local 源文件 mtime（Executor 观测）：request-rev3 `2026-10-17T13:11:03+08:00`，Human-confirmation `2026-10-17T13:10:51+08:00`；mtime 只是文件写入事实，不是确认时刻。

**确认时刻：** `issued_at` 记为 `2026-10-17T13:10:27+08:00`。口径：这是 Coordinator 在会话中**观测到的收到时刻**（Asia/Shanghai）。
Human 在确认中写明「确认时间以本消息实际发送时间为准」；平台的实际发送时间戳 Executor 没有看到，本记录**不声称**该时刻就是平台发送时间。如果之后取得平台发送时间且与之不同，按更正追加 History，不改写原值。

## Boundary

- Scope：新增 `ops/task-workspace.md`；在 `README.md` 和 `CHANGELOG.md` 各加一处指针；落库本 Assignment、Decision、AUTH、两份 human-seen 文件，以及（由 Reviewer 产出、不由 Executor 编写的）P1a 审阅记录 `docs/reviews/KOS-TASK-WORKSPACE-001-P1A-*.md`。
- Non-goals：不创建 `docs/tasks/`；不创建试点 Assignment；不改 `core/`、schemas、scripts、validator、templates、tests、CI、Profile；不改任何其他 `ops/` 文件；不触及 KW002 记录或 PR #53；不改 `VERSION`，不打 tag，不发 Release；不改动任何采用项目。
- Required Inputs：授权请求包 Rev 3；`templates/docs/kos/HANDOFF_SNAPSHOT.md`、`ops/agent-orchestration.md`、`ops/ai-budget-governance.md`、`ops/workspace-resources.md`、`ops/planning-lifecycle.md`（均为 `@72c7379`）。
- Governance baseline：`kit_release: v0.9.0`（`VERSION` 候选元数据）；`effective_from.commit: 72c73790b72d1f6dd5cea2b485e9d96b280142b2`；`adoption_mode: pinned`。
- `ai_budget`：`not_opted_in`（Kit 仓库没有 Upgrade Status）。预算直接写在本 Assignment（见「调用预算」）。

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: Claude，独立执行会话（不是 Coordinator 起草会话）
- Environment Executor: Not Applicable：没有 host、设备或环境动作
- Human Dependency: Human Product Owner：本授权、审阅 finding 的处置、预算追加、merge
- Architecture Reviewer: Grok Build（方案 Q+A），只读、独立 runtime；前提见「Runtime facts」
- Quality Reviewer: Codex，只读、独立 runtime，不编辑实现

Runtime provider、model 与 thread 标识是执行元数据，不是角色身份，也不产生 Assignment 权威。

## Runtime facts

**Executor（本会话自行观测，`2026-10-17T13:13+08:00`）：**

| 字段 | 观测值 |
|---|---|
| Provider | Anthropic |
| Client | Claude Code，运行在 Claude 桌面 app 的 Code 标签页（Claude Agent SDK） |
| Model id | `claude-opus-5-5`（Opus 5.5） |
| Effort | 会话上下文中观测到 `reasoning_effort` 值 `10`；没有观测到命名的 effort 档位 |
| 工具 | shell（git、gh、shasum、python3）、文件读写；没有派发 subagent |
| 工作位置 | host-local task root `~/.kos-work/kos-agent-kit/KOS-TASK-WORKSPACE-001/repo`（`ops/workspace-resources.md` 2.6） |

这是 runtime 自述，属于 provider-fact 输入，不批准自身的路由充分性（`ops/agent-orchestration.md` Provider Facts 节）。

**Reviewers（派发前必须补齐，此前一律 `UNKNOWN`）：**

| Lane | Runtime | Provider | Model | Effort | 工具 | 记录日期 | Human 对 runtime 的选择 |
|---|---|---|---|---|---|---|---|
| `KOS-TASK-WORKSPACE-001/quality` | Codex | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | Codex（2026-10-17 确认） |
| `KOS-TASK-WORKSPACE-001/architecture` | Grok Build | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | Grok Build（2026-10-17 确认） |

前提（Rev 3 第 2 节，已核实）：`ops/agent-orchestration.md:320–325` 规定 Grok Build 的 model/profile 映射为 `UNKNOWN`，映射确定前不得启动 lane；Codex 映射（约 292–318 行）是 2026-09-01 的历史示例，不构成当前路由批准。派发前在本节记录每个 Reviewer 的带日期 provider facts。Grok Build 做不到时，Architecture lane 不启动，任务按 Stop Conditions 停下交给 Human；不得自行替换或减少审阅角色（Human 确认原话）。

## Orchestration Plan

| Lane | 要求 | Runtime | 写入 |
|---|---|---|---|
| `KOS-TASK-WORKSPACE-001/executor` | 起草可选 ops 合同与治理记录 | Claude 独立执行会话 | 唯一 writer（writer lease 见下） |
| `KOS-TASK-WORKSPACE-001/quality` | 全文文字、链接、核对表能否执行、测试与 diff 范围 | Codex | 只读 |
| `KOS-TASK-WORKSPACE-001/architecture` | 只审合同第 1、3、6、8 点与 R-07、A-01、`planning-lifecycle` 第七节、writer lease 的一致性 | Grok Build（有前提） | 只读 |

- 两份 review packet 范围不重叠，由 Coordinator 在派发前冻结。Reviewer 由 Human / Coordinator 派发，Executor 不派发、不冒充 Reviewer、不写审阅记录。
- **Writer lease：** 路径 = Rev 3 第 4 节 allowlist；基线 `72c73790b72d1f6dd5cea2b485e9d96b280142b2`；writer = Executor lane；获取于 `2026-10-17T13:13+08:00`；释放点 = P1a PR 打开并报告之后，交回 Coordinator / Human；receiver 确认由 Coordinator 记录。

## 调用预算

| 方案 | Executor | Quality | Architecture | 合计 |
|---|---|---|---|---|
| Q+A（已选定） | 1 | 1 | 1 | 3 |

- 每产生一个修复后的新基线，就新开一轮审阅，延续同一条逻辑 lane；每次追加调用都需要 Human 书面批准。
- 预算耗尽时，结论记为 Partial / incomplete，Gate 不关闭，证据要求不降低；预算上限不能作为跳过已选定审阅的理由。
- 检查点：每 5 分钟或每 5 次工具调用记录一次，以先到者为准；每次调用记下时间、角色、目的、基线、停止原因和工具调用次数；token 如实写 `unavailable`。
- 已用：Executor 1/1（本会话）。Quality 0/1，Architecture 0/1。

## Gates

- Entry Criteria：本包已被逐字确认；方案和 runtime 已确定；执行开始时 `origin/main` 仍为 `72c7379`，否则停止并报告差异。（Executor 开始时核对：满足。）
- Exit Criteria：Rev 3 第 5 节 P1a 验收全部满足；所有已启用 lane 的结论为 Pass 或 Pass with conditions，残余按 M-03 处置；merge 由 Human 另行授权。
- Stop Conditions：需要改动 allowlist 以外的路径；基线变化；有 finding 指向授权范围；Reviewer 的独立性无法证明；预算到达上限且 Human 未追加；Reviewer runtime 的前提不满足。

## Authorization frontier

- 当前链：Assignment（`source_change`）→ [`AUTH-KOS-TASK-WORKSPACE-001-P1A`](../authorizations/KOS-TASK-WORKSPACE-001-P1A.md)（`active`，`unconsumed`，到期 `2026-12-31T23:59:59+08:00`）→ `decision_source` [`PD-KOS-TASK-WORKSPACE-001-P1A`](../product-decisions/KOS-TASK-WORKSPACE-001-P1A.md)（`accepted`）。
- 当前授权动作：P1a 的 `source_change`（scope 与 exclusions 见 AUTH）。不含 merge。
- 下一个 Human 决定：P1a PR 是否合并、合并时是否删除 head 分支；P1b 另行授权。

`Current Status` 和本节均为 derived presentation。任何链路缺失、冲突、过期、被替代、已消费或范围扩大时，写 `UNKNOWN` 并请求决定；不得推断授权。

## Handoff

- Handoff Target：Human Product Owner（merge 决定）；P1b 另行授权。
- Required Handoff Content：PR URL 与 head SHA、文件清单、验证结果、三份 digest、Executor runtime facts、仍为 `UNKNOWN` 的项。
- Revalidation Trigger：`scope_changed`、`baseline_changed`、`authority_revoked`、`independent_review_findings`。

## History

- `2026-10-17T13:10:27+08:00`（**P1a 授权**；时刻为 Coordinator 观测到的收到时刻，口径见 Authority 节）：Human Product Owner DoubleShy0N acting as Product Lead 逐字确认授权请求包 Rev 3（sha256 `797f8a4f195f62ce538da791b09c16f9cf3e0c11ce7619a0e805cfd3ef092174`）。确认原文按原字节落库为 [`human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md`](../product-decisions/human-seen/2026-10-17-1310-KTW001-P1a-Human-confirmation.md)（1499 B，sha256 `dd48f7db5a96ba92dfd69cb67d498a451b57c3cde3115b3fe6aa468bac0bbe32`），全文逐字引用如下：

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

  据此签发 `PD-KOS-TASK-WORKSPACE-001-P1A` 与 `AUTH-KOS-TASK-WORKSPACE-001-P1A`，Assignment 以 `active` 落库，与 P1a 内容同一个 PR（head `kos-task-workspace-001/p1a`，base `main` `72c73790b72d1f6dd5cea2b485e9d96b280142b2`）。

## Related records

- 授权请求包 Rev 3：[`human-seen/2026-10-17-1305-KTW001-P1a-request-rev3.md`](../product-decisions/human-seen/2026-10-17-1305-KTW001-P1a-request-rev3.md)
- 合同：[`ops/task-workspace.md`](../../ops/task-workspace.md)
- 先例：[`KOS-AGENT-ORCH-001`](KOS-AGENT-ORCH-001.md)（路径 B）、[`KOS-WORKSPACE-002`](KOS-WORKSPACE-002.md)（`kos-record` envelope 写法）

> Envelope 是 lifecycle/current phase 的 canonical owner；上表为 derived mirror。

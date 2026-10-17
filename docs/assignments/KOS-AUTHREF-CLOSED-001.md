# Assignment: KOS-AUTHREF-CLOSED-001 — closed Assignment 保留 consumed AUTH 历史引用的 validator 语义修复（F1）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "KOS-AUTHREF-CLOSED-001",
  "record_type": "assignment",
  "title": "Validator semantics fix: closed Assignment may keep its consumed phase AUTH as historical reference (F1, fast path)",
  "lifecycle": "active",
  "current_phase": "F1: fast-path fix under AUTH-KOS-AUTHREF-CLOSED-001",
  "authorization_action": "phase_execution",
  "updated_at": "2026-10-17T15:30:00+08:00",
  "revalidation_triggers": ["scope_changed", "baseline_changed", "authority_revoked", "independent_review_findings"],
  "authorization_refs": ["AUTH-KOS-AUTHREF-CLOSED-001"],
  "responsibilities": {
    "domain_owner": "Architecture & Knowledge Steward",
    "executor": "Claude, new independent execution session (not the Coordinator drafting session, not the KTW001 Executor session or its clone); single writer for the Rev 1 section 4 paths",
    "environment_executor": "Not Applicable: no host, device or environment action",
    "human_dependency": "Human Product Owner DoubleShy0N: this authorization, reviewer dispatch, review finding disposition, budget increases, merge",
    "architecture_reviewer": "Grok Build CLI, magpie/grok/grok-4.7, medium, verifiable read-only sandbox required; logical lane KOS-AUTHREF-CLOSED-001/architecture; not yet dispatched",
    "quality_reviewer": "Codex Desktop, Human-selected GPT-6.1 Sol / Low; logical lane KOS-AUTHREF-CLOSED-001/quality; does not edit the implementation; not yet dispatched",
    "product_approver": "Human Product Owner DoubleShy0N acting as Product Lead"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Lifecycle | active |
| Current Phase | F1: fast-path fix under AUTH-KOS-AUTHREF-CLOSED-001 |
| Material non-claims | 只授权 F1（Rev 1 第 4 节的路径）。A-01 解析器 `scripts/kos_workspace.py` 不改，仍拒绝已消费的 AUTH；validator 放宽只让 `closed` Assignment 保留历史指针，该引用不构成授权。`kos_plan_check --fast-path` 只实现 docs-only 分支，对本修复不适用，**不记为 Pass**。Quality 与 Architecture 尚未派发；不授权 merge、分支删除、tag 或 Release |
| Review state | 未开始：两条审阅 lane 等待 Human 派发决定 |
| Next handoff / decision | Human 的 Reviewer 派发决定（Quality 第 1 轮、Architecture 第 1 轮）；之后 merge 另行授权 |
| Residuals | 观察项：`closed` 加 `active` AUTH 仍不报 KOS2437（现行行为，不在范围内） |

---

## Authority

- Assignment Authority: Human Product Owner DoubleShy0N acting as Product Lead
- Decision Source / Date: Human 对授权请求包 Rev 1 的逐字确认，`2026-10-17T15:18:46+08:00`（Asia/Shanghai）。时刻口径见下文「确认时刻」。
- Product Approver: Human Product Owner DoubleShy0N acting as Product Lead
- Product Decision: [`PD-KOS-AUTHREF-CLOSED-001`](../product-decisions/KOS-AUTHREF-CLOSED-001.md)（合并的 Approach + Plan Decision，F-01 第六节 fast path）
- Authorization: [`AUTH-KOS-AUTHREF-CLOSED-001`](../authorizations/KOS-AUTHREF-CLOSED-001.md)
- 授权路径：F-01 第六节 Fast path，「单阶段且根因清楚的修复」分支，不是 docs-only。根 Decision 的确认机制为 `ops/planning-lifecycle.md` 第九节 D-9 (a) 的明示会话确认。
- Repository Change Type: `Implementation` + `Contract`（validator 规则与 F-01 第三节一句话）。

**human-seen 文件（原字节落库）：**

| 文件 | 字节 | sha256 | 文件名时刻口径 |
|---|---|---|---|
| [`2026-10-17-1507-KAC001-request-rev1.md`](../product-decisions/human-seen/2026-10-17-1507-KAC001-request-rev1.md) | 11836 | `2e6cedd6b58084d412d9da0f510971224c9233f7c4fc5eb211b13aae7aa2a86e` | 起草写入时刻（+08:00） |
| [`2026-10-17-1518-KAC001-Human-confirmation.md`](../product-decisions/human-seen/2026-10-17-1518-KAC001-Human-confirmation.md) | 2290 | `d7e73959a020f12ae52378f1b93975b4b28e8ed65ef4740e1fb1a0cd7427dba4` | Coordinator 观测到的收到时刻（+08:00） |

确认文本引用的 Rev 1 digest 与落库文件的 digest 相同（D-9 (a) 建议的核对）。Executor 落库前后各核对一次，两次一致。
host-local 源文件 mtime（Executor 观测）：request-rev1 `2026-10-17T15:07:57+08:00`，Human-confirmation `2026-10-17T15:18:42+08:00`；mtime 只是文件写入事实，不是确认时刻。

**确认时刻：** `issued_at` 记为 `2026-10-17T15:18:46+08:00`。口径：这是 Coordinator 在会话中**观测到的收到时刻**（Asia/Shanghai），**不是平台发送时间**；平台的实际发送时间戳 Executor 没有看到，本记录不声称二者相同。如果之后取得平台发送时间且与之不同，按更正追加 History，不改写原值。

## Boundary

- Scope：Rev 1 第 4 节 allowlist：`scripts/kos_validate.py`（只改 `_valid_assignment_authorization`）；`tests/test_kos_validate.py`（只新增测试）；`ops/planning-lifecycle.md` 第三节一句话；`CHANGELOG.md` 一条 Unreleased；本 Assignment、Decision、AUTH；两份 human-seen 文件；以及（由 Reviewer 产出、不由 Executor 编写的）审阅原始报告 `docs/reviews/KOS-AUTHREF-CLOSED-001-*.md`。
- Non-goals：不改 `scripts/kos_workspace.py`（授权解析器）、`schemas/`、其他 `ops/` 与 `core/`、registry、templates、CI；不改 KTW001 的任何记录（含 P1a AUTH 与 R-02 词汇残余）、KW002、PR #53、采用项目；不改 `VERSION`，不打 tag，不发 Release。
- Required Inputs：授权请求包 Rev 1；`ops/planning-lifecycle.md` 第三、五、六、九节，`ops/contract-registry.md` §3.1，`scripts/kos_validate.py`、`scripts/kos_workspace.py`（均为 `@be0d373`）。
- Governance baseline：`effective_from.commit: be0d373c49bdebcefeef6d73113cdb4da04e3303`；`adoption_mode: pinned`。
- 本 Assignment 不使用 `kos.planning` extension（Kit 仓库没有 Project Profile）；不启用 L-01 台账。
- `ai_budget`：`not_opted_in`。预算直接写在本 Assignment（见「调用预算」）。

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: Claude，新的独立执行会话（不是 Coordinator 起草会话，不复用 KTW001 Executor 会话及其 clone）
- Environment Executor: Not Applicable：没有 host、设备或环境动作
- Human Dependency: Human Product Owner：本授权、Reviewer 派发、审阅 finding 的处置、预算追加、merge
- Architecture Reviewer: Grok Build CLI，`magpie/grok/grok-4.7`，medium，必须使用可验证的 read-only sandbox
- Quality Reviewer: Codex Desktop，Human 选择 GPT-6.1 Sol / Low

Runtime provider、model 与 thread 标识是执行元数据，不是角色身份，也不产生 Assignment 权威。

## Runtime facts

**Executor（本会话自行观测，`2026-10-17T15:20+08:00`）：**

| 字段 | 观测值 |
|---|---|
| Provider | Anthropic |
| Client | Claude Code，运行在 Claude 桌面 app 的 Code 标签页（Claude Agent SDK）；由 Coordinator 会话启动的独立 side session |
| Model id | `claude-opus-5-5`（Opus 5.5） |
| Effort | 会话上下文中观测到 `reasoning_effort` 值 `10`；没有观测到命名的 effort 档位 |
| 工具 | shell（git、gh、shasum、python3）、文件读写；没有派发 subagent 或 Reviewer |
| 工作位置 | host-local task root `~/.kos-work/kos-agent-kit/KOS-AUTHREF-CLOSED-001/repo`，分支 `kos-authref-closed-001/f1`（自 `be0d373`）；未触碰 `~/.kos-work/kos-agent-kit/KOS-TASK-WORKSPACE-001/` |

这是 runtime 自述，属于 provider-fact 输入，不批准自身的路由充分性（`ops/agent-orchestration.md` Provider Facts 节）。

**Reviewers：** Human 陈述见「Assignment」节。尚未派发；派发前由 Coordinator 在本节补记带日期的 provider facts，Architecture lane 的 read-only sandbox 须可验证，做不到时按 Stop Conditions 停下交给 Human。

## Inline plan（F-01 第六节；即 phase doc）

本节是 fast path 的 inline plan。权威文本为被确认的 [Rev 1](../product-decisions/human-seen/2026-10-17-1507-KAC001-request-rev1.md)：

| 内容 | Rev 1 位置 |
|---|---|
| 根因与证据 | 第 1 节（亦见 PD「根因」节） |
| 路径与资格清单 | 第 2 节（PD 中逐项勾选） |
| 最小实施范围（allowlist） | 第 4 节 |
| 规则真值表 | 第 5 节 |
| 验收与验证 | 第 6 节 |
| 审阅要求 | 第 7 节 |
| 调用预算 | 第 8 节 |

唯一阶段 F1：`_valid_assignment_authorization` 新增一条分支：Assignment `lifecycle == closed`，**且** AUTH `status == consumed`，**且** `authorization.consumption_state == consumed` 时状态条件满足；action、target、issuer 检查不变且必须同时成立；其他情形不变。执行中出现第二阶段、环境需求或 allowlist 外路径时，停止 fast path，写一条 substantive revision 并转完整路径。

## Orchestration Plan

| Lane | 要求 | Runtime | 写入 |
|---|---|---|---|
| `KOS-AUTHREF-CLOSED-001/executor` | validator 修复、测试、合同一句话与治理记录 | Claude 独立执行会话 | 唯一 writer（writer lease 见下） |
| `KOS-AUTHREF-CLOSED-001/quality` | 真值表与测试覆盖、测试结果、范围与格式、修复前后对比 | Codex Desktop | 只读 |
| `KOS-AUTHREF-CLOSED-001/architecture` | 放宽是否只作用于 closed 历史引用；与 R-05、A-01 解析、第三节、第五节一致；已消费的 AUTH 未获得执行权威 | Grok Build CLI（可验证只读 sandbox） | 只读 |

- 两份 packet 范围不重叠（Rev 1 第 7 节），由 Coordinator 在派发前冻结。Reviewer 由 Human / Coordinator 派发，Executor 不派发、不冒充 Reviewer、不写审阅记录。R-06 不适用。
- **Writer lease：** 路径 = Rev 1 第 4 节 allowlist；基线 `be0d373c49bdebcefeef6d73113cdb4da04e3303`；writer = Executor lane；获取于 `2026-10-17T15:20+08:00`；释放点 = F1 PR 打开并报告之后，交回 Coordinator / Human；receiver 确认由 Coordinator 记录。

## 调用预算

| 调用 | 次数 |
|---|---|
| Executor 实施（一次提交、推送、开 PR） | 1 |
| Quality 第 1 轮 | 1 |
| Architecture 第 1 轮 | 1 |
| Executor 落库审阅原始报告（只改记录） | 1 |
| **F1 合计** | **4** |

- 每次修复轮次和复审都需要 Human 书面批准；预算耗尽时结论为 Partial，不关闭 Gate。merge 与合并时删除分支另行授权。
- Human 确认本次**只授权 1 次 Executor 实施调用**；Quality、Architecture 与最终记录归档需后续明确指令。
- 已用：Executor 1/1（本次实施）。Quality 0、Architecture 0、记录归档 0。token 如实写 `unavailable`。

## Gates

- Entry Criteria：本包已被逐字确认；runtime 已指定；执行开始时 `origin/main == be0d373`，否则停止并报告。（Executor 开始时核对：满足，`git ls-remote` 与 clone 后 `origin/main` 均为 `be0d373c49bdebcefeef6d73113cdb4da04e3303`。）
- Exit Criteria：Rev 1 第 6 节验收全部满足；两条审阅 lane 的结论为 Pass 或 Pass with conditions，残余已按 M-03 处置；merge 另行授权。
- Stop Conditions：需要 allowlist 外路径；需要修改 `kos_workspace.py` 或 schema；出现第二阶段；基线变化；finding 指向授权范围。

## Authorization frontier

- 当前链：Assignment（`phase_execution`）→ [`AUTH-KOS-AUTHREF-CLOSED-001`](../authorizations/KOS-AUTHREF-CLOSED-001.md)（`active`，`unconsumed`，到期 `2026-12-31T23:59:59+08:00`）→ `decision_source` [`PD-KOS-AUTHREF-CLOSED-001`](../product-decisions/KOS-AUTHREF-CLOSED-001.md)（`accepted`）。
- 当前授权动作：F1 的 `phase_execution`（scope 与 exclusions 见 AUTH）。不含 merge。
- 下一个 Human 决定：Reviewer 派发；之后 F1 PR 是否合并、合并时是否删除 head 分支。

`Current Status` 和本节均为 derived presentation。任何链路缺失、冲突、过期、被替代、已消费或范围扩大时，写 `UNKNOWN` 并请求决定；不得推断授权。

## Handoff

- Handoff Target：Human Product Owner（Reviewer 派发决定）；merge 另行授权。KTW001 的 M-02 closeout 继续暂停，其本地资源与暂存修改全部保留。
- Required Handoff Content：PR URL 与 head SHA、文件清单与 blob、验证结果（含四路对比与 fast-path 工具输出）、解析器未改的证据、Executor runtime facts、仍为 `UNKNOWN` 的项、后续独立审阅所需的冻结 packet 要点。
- Revalidation Trigger：`scope_changed`、`baseline_changed`、`authority_revoked`、`independent_review_findings`。

## History

- `2026-10-17T15:18:46+08:00`（**F1 授权**；时刻为 Coordinator 观测到的收到时刻，不是平台发送时间，口径见 Authority 节）：Human Product Owner DoubleShy0N acting as Product Lead 逐字确认授权请求包 Rev 1（sha256 `2e6cedd6b58084d412d9da0f510971224c9233f7c4fc5eb211b13aae7aa2a86e`）。确认原文按原字节落库为 [`human-seen/2026-10-17-1518-KAC001-Human-confirmation.md`](../product-decisions/human-seen/2026-10-17-1518-KAC001-Human-confirmation.md)（2290 B，sha256 `d7e73959a020f12ae52378f1b93975b4b28e8ed65ef4740e1fb1a0cd7427dba4`），全文逐字引用如下：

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

- `2026-10-17`（**F1 实施**，Executor 第 1 次调用）：
  - 前置核对：两份 human-seen 文件与三份固定对比输入的 sha256 均与派发简报一致；`origin/main == be0d373`；KW002 冻结范围复核（只读）结果见 PR 描述。
  - 实施：`scripts/kos_validate.py` 只改 `_valid_assignment_authorization`；`tests/test_kos_validate.py` 新增 11 个测试与 1 个测试 helper，既有测试未改；`ops/planning-lifecycle.md` 第三节加一句；`CHANGELOG.md` 加一条；落库本 Assignment、PD、AUTH 与两份 human-seen 文件。`scripts/kos_workspace.py` 不在 diff 中。
  - 修复前后对比（Human 要求 A；固定输入：`git archive be0d373`、scratch profile sha256 `d91551f54cd815718db2e2c3e4d8acfb047e6b2c0ff1ee02c0d08c81f1d4ee67`、KTW001 草稿 sha256 `5bc77239…c833` / `7a344199…07f8`、`--as-of 2026-10-17T15:05:00+08:00`）：(1) base / 旧 validator 146 条；(2) base+草稿 / 旧 validator 147 条，唯一新增 `KOS2437 docs/assignments/KOS-TASK-WORKSPACE-001.md`；(3) base / 新 validator 146 条，与 (1) 集合相同（JSON 输出逐字节相同）；(4) base+草稿 / 新 validator 146 条，不含该 KOS2437，与 (2) 的差异只有该条（与 (1) 逐字节相同）。F1 head 树自身诊断单独列在 PR 描述。
  - `kos_plan_check --fast-path`（Human 要求 B）：已运行一次（`--project-root . --records-root docs`，以 `--path` 列出 F1 的 9 个路径）。实际输出：`exit_code 0`、`diagnostics []`，但同时给出 `skipped`，理由 `no kos.* extension: L-01/L-02/F-01 not adopted; not migrated automatically; checks skipped`。也就是说**检查没有执行**；exit 0 不是通过。该工具只实现 docs-only 分支，即使执行也不适用于本修复（Rev 1 预期的 `docs_only_paths_unresolved` 没有出现：本 Assignment 不带 `kos.*` extension，工具按上述理由直接跳过）。记为工具限制，**不记为 Pass**；fast path 资格以 Human 确认与 PD 逐项证据为准。
  - AUTH 保持 `active` / `unconsumed`：消费属于之后由 Human 决定的 merge / closeout。

## Related records

- 授权请求包 Rev 1：[`human-seen/2026-10-17-1507-KAC001-request-rev1.md`](../product-decisions/human-seen/2026-10-17-1507-KAC001-request-rev1.md)
- 合同：[`ops/planning-lifecycle.md`](../../ops/planning-lifecycle.md) 第三、五、六节
- 触发本修复的场景：[`KOS-TASK-WORKSPACE-001`](KOS-TASK-WORKSPACE-001.md) 的 M-02 closeout（暂停中，本 Assignment 不改其记录）
- 先例：[`KOS-TASK-WORKSPACE-001`](KOS-TASK-WORKSPACE-001.md)（记录写法）

> Envelope 是 lifecycle/current phase 的 canonical owner；上表为 derived mirror。

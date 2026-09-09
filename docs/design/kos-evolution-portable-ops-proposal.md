# KOS Evolution 001：可移植运行卫生提案

> **Status:** Proposed; design-only, not implementation-authorized
>
> **Assignment:** [`KOS-EVOLUTION-001`](../assignments/KOS-EVOLUTION-001.md)
> **Baseline:** Kit `v0.7.0`, `f7f4dad6750b59dc827c1366fcd276447b2820b2`

## Boundary and ownership

本提案只设计可选 ops 与模板合同。它不改变 KOS 2.0 authority/lifecycle，不修改
schema/validator，不自动迁移 adopter，不启用 `required`，也不创建人类批准。

KOS 2.0 core 与当前适用的 Product Decision/Assignment 拥有 authority；KOS 2.2 envelope
只保存结构化引用或 derived mirror。模板、validator output、handoff 与 briefing 均不得创建授权。

| Contract | Kit contract owner | Adopter fact owner |
|---|---|---|
| E-01 evidence outcome | `ops/kos-2.1-operational-maturity.md` | adopter 的 Evidence Owner Source 拥有复制后的 observation 与 current outcome |
| A-01 authorization frontier | `ops/kos-2.1-operational-maturity.md` | adopter 的 Assignment / Decision / Authorization Owner Source 拥有当前授权；Current Status 仅作 derived mirror |
| P-01 delivery facts / D-01 docs validation | `templates/docs/HANDOFF.md`（字段骨架） | adopter 的 handoff、CI 与 checker Owner Source 拥有当前事实 |
| W-01 proposed work header | future `templates/docs/PROPOSED_WORK_PACKAGE.md`（字段骨架） | adopter 的明确 Owner Source 拥有复制后的包；包从不拥有 lifecycle、authority 或 current truth |
| H-02 observation extension | `ops/human-operated-evidence-gate.md` | adopter 的 manifest / privacy Owner Source 拥有字段、接口与实际 run |
| B-01 approval briefing | `ops/agent-execution.md` | adopter 的权威记录拥有授权；briefing 只可增加说明，不可弱化 authority |

此文件只是本 review round 的冻结输入。W-01 只能有 `status: proposed`、触发证据、
冻结事实/UNKNOWN、考虑的 alternatives、seam、验证矩阵、停止条件、所需 reviewer 与
future-executor entrypoint；future executor 必须先获得独立 Assignment。

## Proposed optional contracts

### E-01: Evidence observation statement

每个观察行使用 `observation_id`、`claim_ref`、`observation_outcome`
(`pass`/`fail`/`inconclusive`/`not-run`)、`observed_at`、`evidence_ref`、
`environment_ref`、`artifact_or_input_ref`、`coverage_ref`、`comparison_basis` 与 `freshness`。
`not-run` 的 `evidence_ref` 可为 `UNKNOWN`，但其他 outcome 必须有可访问的 evidence ref。

`claim_ref` 未知时不得支持 Gate。只有 claim、environment、artifact/input、coverage 与
freshness 可比较时才构成冲突。可比较且未由有权 owner 处置的 current pass/fail 冲突必须使
claim 为 `inconclusive`，相关 Gate 不得通过。旧 evidence 保留为历史；本合同不进入 v1
schema/validator。

### A-01: Authorization frontier and B-01: approval briefing

M-01 的既有 Current Status 字段不变；其 `Next handoff / decision` 可用简短条目呈现当前
已授权片段、下一项决定与外部依赖，且不是 lifecycle state。

展示或请求前必须按记录类型解析完整授权链。Assignment 的 envelope `lifecycle`、
`authorization_action`、`authorization_refs` 与 `responsibilities.product_approver`，及正文 Boundary
scope/non-goals、Authority decision source/date，只能界定工作；要称为“已授权”必须解析每个适用
`authorization_refs` 指向的 current Authorization。Decision 必须核对 envelope `status` 及
`decision.authority_role`、`decision_source`、`scope`、`outcome`、`expires_at`；只有 `status: accepted`
才是可作为授权来源的 current Decision。Authorization 必须核对
envelope `status` 及 `authorization.action`、`target`、`scope`、`exclusions`、`issuer_role`、
`decision_source`、`issued_at`、`expires_at`、`supersedes_ref` 与 `consumption_state`。

仅当 Authorization 的 `decision_source` 解析到一份 current `accepted` Decision，关联 Authorization
未过期、未被 supersede、issuer/authority 与该 Decision 匹配，且 action/target/scope/exclusions 精确
覆盖当前动作时，才可说“已授权”。缺少或不能解析 Decision、`proposed`/`recorded`/`superseded`/`rejected`
Decision、receipt 缺失、字段缺失、不能结构化匹配、来源冲突、未来阶段、过期、撤销、已消费、supersession
无法判定或范围扩大时一律为 `UNKNOWN`，只能请求 Human decision，禁止执行或推断“已授权”。legacy 或
非 envelope 记录只有在 owner 明确给出同等字段映射时才可使用。B-01 只在确实需要 Human decision 时说明
精确动作、范围、即时影响、适用记录与排除项；它不创建 Gate、不替代记录、不泄露敏感数据、不重复仍有效授权。

### P-01: Candidate-delivery facts

handoff 可记录 `observed_at`、`local_head`、`published_head`、`hosted_ci_run_id/url`、
`hosted_ci_head/result`、`pr_state` 与 `comparison_basis`。CI result 只描述 immutable
`hosted_ci_head`。分类按以下互斥顺序：缺少 head、不能解析 ref 或不能确定所需 ancestry 时为 `unknown`；
否则 `local_head == published_head == hosted_ci_head` 为 `same-head`，才可表述本地候选的 CI 结果；否则仅当
`hosted_ci_head == published_head` 且 `local_head` 是 `published_head` 的严格 descendant 时为 `ahead`；
其余全部可解析组合为 `divergent`。`ahead`、`divergent` 与 `unknown` 均必须保留“不覆盖 local candidate”
的 non-claim。

### H-02: Observation readiness and minimum disclosure

H-02 是 H-01 frozen manifest 的可选 observation 字段扩展，不是 Gate、state、读取权限或
raw-data authorization。每个 trace claim 可列有限字段、可见位置和可读性；字段不可得只使该 trace
claim `inconclusive`。

observation contract 必须作为 manifest payload，或以 immutable ID/digest 被引用；变化作废 run，
要求新 manifest/run。默认仅内容无关字段，禁止用户输入、候选/宿主文本、凭据、敏感路径、非必要身份
信息与无界目录。时间窗有明确起止、对象范围精确；artifact 继续受 H-01 最小采集、脱敏、访问角色、
保留、删除和 receipt 边界约束。事件名、目录与权限由 adopter 参数化。

### D-01: Final documentation validation

最终 Markdown/KOS 编辑后记录最终 commit/tree digest、命令与 checker 版本、范围、比较基线、时间、
exit code、结果、输出 artifact 指针/摘要。最终内容变化后必须重跑；checker 缺失或失败时不得形成通过
证据。Kit 只提供字段，不规定 checker 或链接语法。

## Compatibility and migration

这是兼容 minor optional-ops 候选，实际版本由 Human Product 决定。`core/`、schema、validator 和
`required` 不变。

| Adopter state | Required disposition | Effect |
|---|---|---|
| No new upstream version difference | No new upgrade record is triggered | Existing records unchanged |
| Does not adopt after a version difference | `Not applicable` with reason | Existing records unchanged |
| Defers | `Deferred` with reason, expiry and next reviewer | Existing records unchanged until re-review |
| Adopts for new work | `Adopted` in project Upgrade Status/record | Only new Assignment may opt in |
| Migrates Active Assignment | Separate migration Decision | Freeze old/new baseline, scope, `effective_from`, revalidated fields and next action; UNKNOWN stops; new review round; no automatic Evidence reuse |

These follow `core/upgrade-governance.md`; no disposition changes a Gate by itself.

## Validation matrix

| ID | Fixed input | Expected result | Failure condition | Planned evidence |
|---|---|---|---|---|
| V-E01-1 | Comparable current pass/fail, same claim | claim inconclusive; Gate blocked | one silently wins | template fixture + Quality review |
| V-E01-2 | Different/stale environment or artifact | non-comparable | compared as equal | template fixture |
| V-A01-1 | exact current Assignment + unconsumed receipt + matching issuer/source/action/target/scope/exclusions | authorized, no repeat request | asks again | scenario table |
| V-A01-2 | missing receipt/Decision, non-accepted Decision, expired/superseded/consumed receipt, wrong target/issuer/source, revoked/future/expanded/external | `UNKNOWN`; needs decision, no execution | says authorized | negative scenario |
| V-P01-1 | same-head CI run | candidate CI result allowed | run/head mismatch | handoff fixture |
| V-P01-2 | ahead/divergent/unknown | explicit non-claim | green covers local head | handoff fixture |
| V-H02-1 | matching digest, unavailable field | trace inconclusive; functional unaffected | trace absence fails function | H-01 fixture |
| V-H02-2 | content field/wide window/directory | rejected before human run | raw scope accepted | negative H-01 fixture |
| V-D01-1 | final tree plus command/output | complete receipt | missing field/change accepted | handoff fixture |
| V-D01-2 | broken local link | passing receipt blocked | green without output | checker example |
| V-MIG-1 | legacy/new/Active/required cases | dispositions/stops apply | automatic migration | adoption tabletop |

Implementation must turn rows into concrete fixtures/tests with commands, expected output and evidence grade.
This matrix is not a passing test run.

## Alternatives not selected

Schema/validator outcomes are **Deferred for separate decision**; frontier lifecycle states, mandatory UUID/log
exposure, CI-as-merge-permission, and approval-before-every-action are **Not selected**. These are proposal
positions, not Product or Architecture rejections.

## Stop and next decision

Stop if review requires core/schema/validator/KOS 2.0 lifecycle change or mandates project-specific logs/privacy/CI.
After re-review, Human Product chooses subset implementation, deferral, or a separate implementation slice.
Version, merge, tag and Release remain separate decisions.

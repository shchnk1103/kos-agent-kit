# Assignment: KOS-RELEASE-EVIDENCE-PORTABILITY-002 — 可选发布证据契约实施

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Completed |
| Current Phase | Bounded implementation and exact-candidate reviews completed; Kit-side optional adoption is recorded in the linked Product Decision; the contract is included in the published KOS Agent Kit `v0.9.0` release |
| Material non-claims | 不修改 KOS 2.0 core、现有 KOS record schema、既有 `scripts/kos_validate.py` enforcement 或 `required`；不修改 Universe Keyboard；实现结果不是 Product/Quality/Release 结论；不授权 merge、tag 或 Release |
| Next handoff / decision | Kit-side implementation and release are complete; each adopter retains its own Upgrade Review and adoption decision |
| Residuals | adopter adoption/migration 仍由各 adopter 单独决定；本实现 Assignment 不产生 adopter 采用或迁移 |

---

## Authority

- Assignment Authority: Human Product Owner acting as Product Lead
- Decision Source / Date: current Codex session, `2026-09-14 Asia/Shanghai`; Human Product Owner explicitly approved starting implementation after the design-only Assignment
- Product Approver: Human Product Owner acting as Product Lead
- Parent Assignment: [`KOS-RELEASE-EVIDENCE-PORTABILITY-001`](KOS-RELEASE-EVIDENCE-PORTABILITY-001.md)
- Product Decision: 本 Assignment 记录当前用户对 bounded implementation 的明确授权；它不授权 KOS 版本升级、adopter adoption、merge、tag、GitHub Release 或任何 Product/Quality/Release Gate 结论。

## Boundary

- Scope: 将父 Assignment 的通用边界实现为一个 optional-ops release-evidence contract、adopter-facing template、标准库 reference evaluator、machine-readable standalone schema、positive/negative fixtures 和 focused tests。实现必须保持 KOS contract 与 adopter facts 分离，并将 evaluator 输出定义为可解释的 derived classification。
- Authorized implementation surfaces:
  - `ops/release-evidence.md`：contract Source of Truth，定义字段 owner、identity/context、evidence reuse、promotion profile、UNKNOWN 和非授权语义；
  - `schemas/release-evidence-v1.schema.json`：独立 schema artifact，不接入既有 `schemas/kos-record-v1.schema.json`；
  - `scripts/validate_release_evidence.py`：只读、标准库、确定性的语法/绑定/新鲜度/可比性 evaluator，不修改状态、不联网、不关闭 Gate；
  - `templates/docs/RELEASE_EVIDENCE_PROFILE.md`：adopter 参数化模板，不写入 Universe 或其他产品事实；
  - `tests/fixtures/release_evidence_cases.json` 与 `tests/test_release_evidence.py`：覆盖正向、负向和边界状态；
  - README/adoption routing：仅增加可发现性和采用边界，不改变现有 KOS obligation。
- Required Inputs: parent Assignment；当前 KOS baseline `2c9907565bf6b6fcd00e698cc539d9e2db573bc5`；`core/assignment-policy.md`；`core/documentation-governance.md`；`core/upgrade-governance.md`；[KOS Evolution portable-ops proposal](../design/kos-evolution-portable-ops-proposal.md)；[KOS 2.2 operational reliability](../../ops/kos-2.2-operational-reliability.md)；[human-operated evidence gate](../../ops/human-operated-evidence-gate.md)；以及 Universe Keyboard 当前 reviewed implementation/ADR/review records 作为 adopter non-authoritative input。

### Contract invariants

- Evidence reuse requires exact candidate identity, artifact/input identity, environment/context identity, contract version, required claim coverage and freshness. Mismatch is non-comparable or `none`; it must never silently become current proof。
- A source observation may be reused as `current-proof` only when its outcome is `pass`, its binding dimensions match, and its freshness policy is satisfied. `fail`/`inconclusive`/`not-run` cannot support a current pass。
- A promotion profile may require a verified baseline for the first target-stage candidate and a previous target-stage receipt for subsequent candidates. Missing history is fail-closed。
- A target-stage request without a bound target candidate is `pending`, not current proof. A derived status never authorizes promotion or closes a human Gate。
- Receipt/provenance records are indexes and pointers to evidence; the contract must not require raw logs, user content, credentials or sensitive local paths。

### Non-goals

- 不修改冻结的 KOS 2.0 authority、lifecycle、Assignment 或 stop-condition 规则。
- 不修改既有 KOS record schema、Project Profile schema、`scripts/kos_validate.py` 或 `required` enforcement；不把该 contract 接入现有 record validator。
- 不把 Swift、App Group、RIME、Keyboard Extension、Xcode、设备型号、TestFlight、App Store Connect 或任何 adopter-specific command/field 变成 KOS Kit obligation。
- 不定义或自动执行 Product Gate、Architecture acceptance、Quality Pass、Release Pass、external promotion 或权限授予。
- 不修改 Universe Keyboard 或其他 adopter repository，不自动迁移 Active Assignment，不自动复用历史 evidence。
- 不执行 commit、push、merge、tag、Kit version bump、GitHub Release 或 adopter adoption。

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: current Codex executor, sole implementation writer in isolated feature branch/worktree for this Assignment
- Environment Executor: current Codex executor — local documentation, schema, standard-library evaluator and fixture/test execution only；no device/account/hosted-release operation
- Human Dependency: Human Product Owner — independent-review disposition, contract adoption, versioning, merge, tag, Release and adopter upgrade decisions
- Architecture Reviewer: independent logical lane `KOS-RELEASE-EVIDENCE-PORTABILITY-002/architecture`; reviewer runtime must be bound before final review and must not edit implementation
- Quality Reviewer: independent logical lane `KOS-RELEASE-EVIDENCE-PORTABILITY-002/quality`; reviewer runtime must independently run the focused and repository checks and must not edit implementation

Reviewer lane identity is not a review conclusion. The executor cannot self-attest Architecture or Quality acceptance, and no green evaluator output can substitute for either lane。

## Entry and Exit Gates

- Entry Criteria:
  - this successor Assignment is recorded and linked from the parent design Assignment;
  - implementation surfaces, invariants, non-goals, roles and handoff content are explicit;
  - parent design inputs and current KOS baseline are frozen;
  - implementation remains additive optional ops and does not require existing schema/enforcement changes;
  - focused positive/negative acceptance rows are mapped to concrete fixtures/tests before implementation is declared complete。
- Exit Criteria:
  - contract and schema have one canonical owner per portable field and a clear adopter fact boundary;
  - evaluator is deterministic, read-only, standard-library-only and emits derived status plus reasons without authority language;
  - exact identity/context/candidate/contract/freshness/coverage mismatches fail closed;
  - first-target baseline, subsequent-target history, pending target and stale evidence cases are covered by negative tests;
  - adopter template is usable without copying product-specific facts into KOS;
  - README/adoption guidance explains optional pinning and no mandatory runtime/network dependency;
  - `tests/run.sh`, focused tests, schema structure checks, documentation/link checks and independent Architecture/Quality reviews pass;
  - exact reviewed tree, residuals, non-claims and unconsumed decisions are recorded。

## Remediation Matrix

This matrix is the only authorized remediation slice after the first independent review.
Every row is bounded to the listed surfaces; it does not authorize core, `required`, adopter,
commit, push, merge, tag or Release changes.

| Finding | Disposition | Bounded remediation | Verification |
|---|---|---|---|
| AR-REP-002-P1-01 / Q-REP-002-F02 | `fix` | `UNKNOWN`/`TODO`/`TBD` fail-closed for candidate, target, baseline, previous receipt and proof provenance; add exact negative fixtures | evaluator tests + fixture matrix |
| AR-REP-002-P1-02 / Q-REP-002-F03 / Q-REP-002-F04 | `fix` | add exact candidate refs, claim coverage bindings, target binding, baseline/history stage/profile/context/contract identity; reject unrelated free-text bindings | evaluator/schema parity tests + promotion fixtures |
| AR-REP-002-P1-03 / Q-REP-002-F05 | `fix` | align primitive JSON types and semantic evaluator boundaries; reject bool-as-int and duplicate semantic IDs; document schema structural vs evaluator semantic ownership | schema structure checks + evaluator tests |
| AR-REP-002-P1-04 | `fix` | compose generic P-01 delivery and D-01 final-validation receipts into current-proof; bind candidate head, heads, CI result, checker, scope and final tree digest to candidate | delivery/final-validation positive and negative fixtures |
| AR-REP-002-P1-05 / Q-REP-002-F06 / Q-REP-002-F07 | `fix` | duplicate-key rejection, bounded descriptor read, regular-file check, parent/final symlink boundary and FIFO non-blocking rejection | CLI safety tests |
| AR-REP-002-P2-01 | `fix` | pending target reports target, baseline and history blockers together | pending blocker test |
| AR-REP-002-P2-02 / Q-REP-002-F09 | `fix` | adopter template records Kit pin, schema/evaluator digest, disposition and record/observation/provenance owner map | template/link checks |
| AR-REP-002-P2-03 | `fix` | publish a complete canonical field-owner matrix in contract/template | documentation review |
| Q-REP-002-F01 / Q-REP-002-F08 | `fix` | future pass/fail/inconclusive/not-run mixed cases and expanded resource/path/UNKNOWN fixtures | focused suite and repository suite |
| Q-REP-002-F10 | `fix` | add canonical `candidate_head` and require all P-01 heads to match it | delivery-head negative fixture |
| Q-REP-002-F11 | `fix` | type-check all enum fields before membership checks so malformed input always exits `2` | malformed-enum CLI test |
| AR-REP-002-P1-01 / AR-REP-002-P1-02 | `fix` | require promotion source/target stages to be resolved before history/baseline can support current proof | first/subsequent UNKNOWN-stage fixtures |
| AR-REP-002-P2-04 | `fix` | apply the 64-character identity-key limit consistently to policy, schema and evaluator | boundary schema/evaluator test |

The remediation is complete only when both independent lanes review the refreshed exact
candidate and close these IDs. Executor tests cannot close a reviewer finding by themselves。

- Stop Conditions:
  - implementation requires modifying core, existing schema enforcement, existing validator or `required`;
  - a field or status is owned by both Kit and adopter without an explicit canonical owner;
  - evaluator output is treated as authorization, Gate closure or release approval;
  - a mismatch, stale observation, missing history or unknown input can produce current proof;
  - raw user content, credentials, sensitive paths or unbounded artifacts are required;
  - adopter-specific implementation or migration enters the KOS tree;
  - reviewer independence, baseline provenance or required input cannot be established;
  - scope expands to commit, push, merge, tag, Release, versioning or external account/device action without separate authorization。

## Handoff

- Handoff Target: independent Architecture lane, then independent Quality lane, then Human Product Owner for adoption/version/Release disposition.
- Required Handoff Content:
  - exact baseline and implementation tree digest;
  - contract/schema/evaluator/template owner map;
  - input/output field map and derived-status state table;
  - positive/negative fixture matrix and commands/results;
  - compatibility and optional adoption note, including no runtime/network dependency;
  - reviewer findings/dispositions, residuals, non-claims and unconsumed decisions。
- Revalidation Trigger: contract field/state/policy semantics, schema boundary, evaluator exit behavior, adopter mapping, privacy/input scope, KOS version, reviewer lane, or intended publication/adoption scope changes。

## Planned Slices

1. Freeze the portable field-owner map and derived-status semantics。
2. Implement the optional contract document, standalone schema and adopter template。
3. Implement the read-only standard-library evaluator with deterministic JSON output。
4. Add focused positive/negative fixtures and tests for exact binding, freshness, promotion history and pending states。
5. Run repository checks, documentation/link checks and freeze the exact candidate。
6. Obtain independent Architecture and Quality review; stop before any version, merge, tag, Release or adopter adoption decision。
7. After reviewer findings, apply only the Remediation Matrix, refresh the exact candidate and return to the same logical review lanes。

## History

- `2026-09-14 Asia/Shanghai`: Human Product Owner authorized this successor implementation Assignment. Lifecycle entered `Active`; no implementation candidate, review, commit or publication result existed at creation。
- `2026-09-14 Asia/Shanghai`: Executor completed the bounded optional contract, standalone schema, read-only reference evaluator, adopter template, fixtures and focused tests. Repository checks passed; see [executor evidence](../evidence/KOS-RELEASE-EVIDENCE-PORTABILITY-002-implementation.md). The exact candidate remains uncommitted and awaits independent Architecture / Quality review。
- `2026-09-14 Asia/Shanghai`: Independent Architecture returned `Changes Requested` (P0=0, P1=5, P2=3) and independent Quality returned `Hold` (P1=6, P2=3) on the same uncommitted candidate. Human Product Owner authorized the bounded Remediation Matrix; no new external or publication authority was consumed。
- `2026-09-14 Asia/Shanghai`: Same-lane remediation re-review found and closed `Q-REP-002-F10`/`Q-REP-002-F11` plus `AR-REP-002-P1-01`/`AR-REP-002-P2-04`; focused tests reached 20/20 and repository tests 72/72. Architecture and Quality both returned `Pass` with P0/P1/P2=0 on exact candidate digest `c1253559919883d7274f1dc338052ce078967d914f9e43a1f5318f5c9577a3af`。
- `2026-09-14 Asia/Shanghai`: Executor recorded the implementation and review evidence. Lifecycle is `Completed`, not `Closed`; Human Product adoption/version/commit/push/merge/tag/Release decisions remain unconsumed。
- `2026-09-14 Asia/Shanghai`: After review-record metadata refresh, the same Architecture and Quality lanes independently confirmed the final exact candidate digest `08a681c2d63ea427102b5e1e504c197310a8935a2a55f1bfcb21dd40bbe16a79`; both returned `Pass`, P0/P1/P2=0, with no new finding。

- `2026-09-24 Asia/Shanghai`: The Human Product Owner recorded the Kit-side optional adoption decision in the linked Product Decision. The Current Status mirror above now reflects that decision; release-candidate integration and verification are handled by successor Assignment `KOS-KIT-RELEASE-PREP-001`. This does not authorize a `VERSION` change, commit, push, PR, merge, tag or Release。
- `2026-09-25 Asia/Shanghai`: The implemented optional contract was included in KOS Agent Kit `v0.9.0`, published from PR #8 merge commit `c98b2813240e22b2ac7fec44b2445321b03f73e0`; see [release closeout evidence](../evidence/KOS-KIT-RELEASE-001-v0.9.0-release-closeout.md). This does not adopt the contract for any adopter.

## Review Records

- Round 1: Architecture `Changes Requested` (P0=0, P1=5, P2=3) and Quality `Hold` (P0=0, P1=6, P2=3); findings are recorded in the Remediation Matrix above。
- Round 2: Same logical Architecture lane `Pass with follow-ups` with no P0/P1/P2 retained; Quality lane `Pass with follow-ups` with only the then-open P2 boundary-test follow-up。
- Final exact-candidate re-review: Architecture `Pass`, Quality `Pass`, both P0/P1/P2=0, exact candidate digest `c1253559919883d7274f1dc338052ce078967d914f9e43a1f5318f5c9577a3af`; focused 20/20 and repository 72/72 were independently rechecked。The conclusions remain separate from executor evidence and do not authorize Product/Release/commit/push/merge/tag。
- Final metadata-only exact-candidate confirmation: Architecture `Pass`, Quality `Pass`, both P0/P1/P2=0, exact candidate digest `08a681c2d63ea427102b5e1e504c197310a8935a2a55f1bfcb21dd40bbe16a79`; metadata did not change the reviewed implementation or reopen any finding。

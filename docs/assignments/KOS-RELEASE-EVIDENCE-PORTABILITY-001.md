# Assignment: KOS-RELEASE-EVIDENCE-PORTABILITY-001 — 发布证据契约可移植化设计

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Proposed — historical design slice; implementation handed to successor |
| Current Phase | 本设计 Assignment 未进行独立复审；后续实现与 Kit-side adoption 已由 successor 和独立 Product Decision 承接 |
| Material non-claims | 不修改 KOS 2.0 core、schema、validator 或 `required`；不修改 Universe Keyboard；不创建 Product/Quality/Release 结论；不授权 commit、push、merge、tag 或发布 |
| Next handoff / decision | 本历史设计 slice 无待执行 handoff；实现与 Kit-side 状态见 [successor Assignment](KOS-RELEASE-EVIDENCE-PORTABILITY-002.md) 和 [Kit-side Product Decision](../product-decisions/KOS-RELEASE-EVIDENCE-PORTABILITY-002-adoption.md) |
| Residuals | 本 parent design 未获独立 Architecture / Quality review；此状态不表示 successor 实现或 Kit-side adoption 尚未决定，也不表示任何 adopter 已采用 |

---

> **历史范围说明：** 本文件记录 2026-09-14 创建的设计 slice。它本身没有完成独立 Architecture / Quality 复审；实现工作由 successor Assignment 承接，Kit-side optional adoption 由链接的 Product Decision 记录。下文的 `Not started` 仅指本 parent design 的 review records，不代表 Kit 当前 contract/adoption 状态，也不代表 adopter adoption。

---

## Authority

- Assignment Authority: Human Product Owner acting as Product Lead
- Decision Source / Date: current Codex session, `2026-09-14 Asia/Shanghai`; Human Product Owner explicitly authorized creating this Assignment
- Product Approver: Human Product Owner acting as Product Lead
- Product Decision: 本 Assignment 记录的是建立独立设计任务的授权；任何 contract 实施、KOS 版本变化、adopter adoption、commit、push、merge、tag 或 Release 都需要单独的 Product Decision / Authorization

## Boundary

- Scope: 设计一个可选、可移植的 KOS ops contract，用于描述发布候选的证据观察、证据可比性、日常 Beta 证据复用、external promotion 前置事实，以及交付和最终文档验证的 provenance。设计必须把通用规则与 adopter 的事实采集、产品策略和人类 Gate 分开。
- The design must explicitly assess:
  - E-01/R-04 风格的证据 Envelope：claim、outcome、时间、环境、artifact/input、coverage、comparison basis 与 freshness；
  - 证据复用状态：`current-proof`、`comparator`、`pending`、`none`，以及 artifact、版本、候选 ID、上下文、contract version 和 freshness 的 fail-closed 匹配；
  - 日常 Beta 到 external candidate 的可复用边界：何时可以复用，何时只能比较，何时必须重新验证；
  - P-01/D-01 风格的 local/published/hosted provenance、最终 tree/content digest 和验证 receipt；
  - 与 H-01/H-02、Human Test Packet / Handoff Snapshot 的接口，而不把设备或产品事件写进 KOS；
  - KOS contract、reference evaluator、adopter adapter/profile、主 App 诊断展示之间的单一事实来源和责任边界；
  - optional-ops 的兼容、版本、采用、延期、Active Assignment migration 和 revalidation 语义。
- Required Inputs: KOS 当前 main 基线 `2c9907565bf6b6fcd00e698cc539d9e2db573bc5`；`core/assignment-policy.md`；`core/documentation-governance.md`；`core/upgrade-governance.md`；[KOS Evolution portable-ops proposal](../design/kos-evolution-portable-ops-proposal.md)；[KOS 2.2 operational reliability](../../ops/kos-2.2-operational-reliability.md)；[human-operated evidence gate](../../ops/human-operated-evidence-gate.md)；以及 Universe Keyboard 提供的当前发布证据实现、ADR、Assignment 和 Architecture / Quality re-review 记录，后者仅作为 adopter 的 non-authoritative input。

### Non-goals

- 不改变冻结的 KOS 2.0 authority、lifecycle、Assignment 或 stop-condition 规则。
- 不修改 `schemas/`、`scripts/` validator 或任何现有 schema enforcement；不把新 contract 设为 `required`。
- 不把 Swift `ReleaseEvidenceStore`、App Group 路径、主 App 诊断 UI、RIME、Keyboard Extension、Xcode scheme、TestFlight 或 App Store Connect 细节复制到 KOS。
- 不定义或自动执行 Product Gate、Architecture acceptance、Quality Pass、Release Pass 或 external promotion。
- 不修改 Universe Keyboard 或其他 adopter repository，不迁移 Active Assignment，不自动复用历史 evidence。
- 本 Assignment 只授权设计和设计证据；不授权 contract implementation、validator implementation、commit、push、merge、tag、Kit version、GitHub Release 或 adopter adoption。

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: current Codex executor, sole writer for this design slice; any implementation work requires a new explicit Assignment
- Environment Executor: Not Applicable — this slice authorizes KOS documentation/design analysis only; no device, account, hosted CI, release or external environment operation
- Human Dependency: Human Product Owner — design disposition, any later implementation authorization, KOS versioning and adopter adoption
- Architecture Reviewer: independent logical lane `KOS-RELEASE-EVIDENCE-PORTABILITY-001/architecture`; reviewer runtime must be bound before Ready and must not edit the Assignment or design
- Quality Reviewer: independent logical lane `KOS-RELEASE-EVIDENCE-PORTABILITY-001/quality`; reviewer runtime must be bound before Ready and must independently inspect the design and acceptance matrix

Reviewer lane identity is a governance boundary, not a Product or Quality conclusion. A missing reviewer runtime blocks Ready/Active; it must not be silently replaced by the executor's self-review.

## Entry and Exit Gates

- Entry Criteria:
  - this Assignment is recorded with scope, non-goals, required inputs, owners, handoff and stop conditions;
  - the current KOS baseline and the adopter input boundary are frozen;
  - the design remains optional ops and does not require a schema, validator or core change;
  - Architecture and Quality logical lanes are named and independent runtime binding is planned;
  - the field-owner map identifies KOS contract fields, adopter facts and Human authority records。
- Exit Criteria:
  - a decision-ready design names one canonical owner for every portable field and does not turn receipts or validator output into authority;
  - evidence identity, context, candidate binding, coverage, freshness, mismatch and UNKNOWN semantics are explicit;
  - daily Beta evidence reuse and external promotion boundaries have positive and negative examples, including stale, divergent, pending and missing-history cases;
  - delivery/provenance and documentation-validation receipts cannot claim coverage for a different final candidate;
  - adopter-specific facts remain parameterized and the Main App can remain the local evidence presentation surface without a mandatory KOS-repository lookup;
  - compatibility, optional adoption, Active Assignment migration, expiry and revalidation rules are explicit;
  - Architecture and Quality review findings have stable IDs and explicit dispositions;
  - documentation/link validation and any design fixtures pass, with the exact reviewed tree and residual non-claims recorded.
- Stop Conditions:
  - scope requires changing KOS 2.0, schema, validator or `required`;
  - design embeds Universe Keyboard, RIME, Xcode, device, TestFlight, App Store or another adopter's product facts as Kit obligations;
  - any evaluator, receipt, status mirror or evidence reuse result is treated as Product/Architecture/Quality/Release authority;
  - evidence reuse weakens identity, context, freshness, coverage or fail-closed UNKNOWN handling;
  - an Active Assignment or adopter is silently migrated;
  - reviewer independence, baseline provenance or required input cannot be established;
  - implementation, external account/device action, commit, push, merge, tag or Release is requested without a new explicit boundary.

## Handoff

- Handoff Target: Historical handoff to the successor implementation Assignment and Human Product Owner. There is no active executor handoff from this design slice; current implementation and Kit-side adoption records are linked above.
- Required Handoff Content:
  - exact KOS baseline and final design tree digest;
  - portable contract and field-owner map;
  - adopter adapter/profile boundary, especially the Universe daily-Beta-to-external example;
  - state/comparability table and fail-closed negative matrix;
  - compatibility, adoption and Active Assignment migration note;
  - design validation commands and outputs;
  - review findings/dispositions, residuals, non-claims and unconsumed decisions。
- Revalidation Trigger: contract field or state semantics, owner/source boundary, schema/validator impact, KOS version, adopter migration policy, evidence freshness/comparability, reviewer lane, or intended implementation/release scope changes。

## Planned Slices

1. Freeze the KOS baseline, adopter-input boundary and portable-versus-project-specific owner map.
2. Define the optional evidence Envelope, receipt and comparability/reuse semantics.
3. Define candidate-delivery/final-validation provenance and the daily Beta to external promotion profile boundary.
4. Define compatibility, adoption, migration, expiry and revalidation behavior, plus a positive/negative design matrix.
5. Obtain independent Architecture and Quality review of the exact design candidate.
6. Human Product decides whether to defer, implement as a separate slice, or adopt a versioned optional KOS contract. No implementation is implied by this Assignment。

## History

- `2026-09-14 Asia/Shanghai`: Human Product Owner authorized creating this independent KOS Assignment after identifying reusable release-evidence, provenance and evidence-reuse semantics in Universe Keyboard. Assignment entered `Proposed`; no implementation or publication action was authorized。
- `2026-09-14 Asia/Shanghai`: Human Product Owner separately authorized implementation. The design-only boundary remains unchanged; implementation is handed to successor Assignment [`KOS-RELEASE-EVIDENCE-PORTABILITY-002`](KOS-RELEASE-EVIDENCE-PORTABILITY-002.md)。
- `2026-09-14 Asia/Shanghai`: Successor executor completed its local implementation slice. This parent Assignment still has no independent Architecture / Quality conclusion and does not imply KOS adoption or Release。
- `2026-09-24 Asia/Shanghai`: Release-preparation reconciliation clarified this file as the historical design slice. The successor Assignment and linked Product Decision are the current records for implementation and Kit-side optional adoption; this parent design remains unreviewed, and no adopter adoption is implied。

## Review Records

- Not started for this parent design candidate. This record makes no Architecture / Quality claim about the successor implementation candidate; see the successor Assignment's linked review records. Parent design review status does not reverse the Kit-side Product Decision or imply adopter adoption。

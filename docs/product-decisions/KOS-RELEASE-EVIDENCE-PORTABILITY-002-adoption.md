# Product Decision: KOS-RELEASE-EVIDENCE-PORTABILITY-002 — 采用可选发布证据契约

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Adopted — optional contract；Kit 的 `v0.9.0` 发行执行由独立 Release Product Decision 授权 |
| Current phase | KOS Kit 侧已采用；adopter 项目仍须完成自己的 Upgrade Review；当前发行状态见 [v0.9.0 Release Decision](KOS-KIT-RELEASE-001-v0.9.0.md) |
| Material non-claims | 不改变 KOS 2.0 core、既有 record schema、validator 或 `required`；不自动迁移 adopter 或 Active Assignment |
| Next | 需要使用该能力的 adopter 在自己的 Upgrade Review 中 pin 本记录所述 Kit/contract，并决定是否采用 |

---

## Authority

- Product Approver: Human Product Owner acting as Product Lead
- Decision source / date: current Codex session, `2026-09-14 Asia/Shanghai`
- Implementation Assignment: [`KOS-RELEASE-EVIDENCE-PORTABILITY-002`](../assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-002.md)
- Adoption disposition: `Adopted`
- Effective from: `2026-09-14 Asia/Shanghai`，仅对明确采用后的新工作生效

## Pinned implementation

| Item | Pinned value |
|---|---|
| Contract | `kos.release-evidence` v1.0 |
| KOS Kit implementation commit | `8e55551a3b56b57e7fc5ab5544d653f9c6854df9` |
| Reviewed candidate tree digest | `fec6889e81ea0807b284de45027e0270a70938e220041a8c367fd41a081a88c9` |
| Contract source digest | `f7ec8d9363cc37e53201e8bf990af80ba77fc9f88b7f78371d2c39f453a78673` |
| Standalone schema digest | `4e48bcf127edb87e67c4d390a3baec93af26ef72aa251e8172cb1044dca893ce` |
| Reference evaluator digest | `a45145681306c2da581f1054f002b7becd909d1bb4a8329ad14892f17839b9d9` |
| Kit tag / GitHub Release | `v0.9.0` target由独立 [KOS-KIT-RELEASE-001-v0.9.0 Product Decision](KOS-KIT-RELEASE-001-v0.9.0.md) 管理；本 adoption decision 本身不创建 tag 或 Release |

上述 commit 是包含合同实现的精确 Kit pin；本 adoption record 位于 reviewed
implementation candidate 之外，不改变已复核的 candidate tree digest。

## Decision

KOS Kit 采用 `kos.release-evidence` 作为可选、前瞻性的发布证据积累与候选复用
contract。它把 candidate identity/context、claim coverage、freshness、delivery
和 final-validation 绑定，以及 fail-closed 的 derived classification，提供给
需要它的项目；它不把 evaluator 输出变成 Product、Quality、Gate 或 Release
权威。

采用范围限于：

- KOS Kit 文档、独立 schema、标准库 reference evaluator、fixtures 和 adopter
  profile template 已成为可复用的 Kit 能力；
- adopter 可以在自己的 Upgrade Review 中选择 `Adopted`，固定 Kit commit、
  contract/schema/evaluator pin、owner map 和 `effective_from`；
- 采用后的新 Assignment 可以按 adopter 自己的 profile 使用该 contract，日常
  Beta、external candidate 和正式候选是否可复用仍由 adopter 的证据策略决定。

## Compatibility and migration boundary

- 这是 additive optional ops contract，不接入现有 `schemas/kos-record-v1.schema.json`
  或 `scripts/kos_validate.py` 的强制 enforcement。
- 既有 adopter、既有 Active Assignment、既有证据和既有 Product/Quality/Release
  结论不会因本决定自动迁移、重算或改写。
- Universe Keyboard 是否采用、采用哪个 Kit pin、是否迁移其 Active Assignment，
  必须在 Universe Keyboard 自己的 Upgrade Assignment / Upgrade Review 中单独决定；
  本记录不代替该决定。
- `required`、schema minor/major、merge、tag、GitHub Release 和任何外部发布动作
  均未由本决定自动授权。

## Supporting evidence

- Implementation candidate: [`KOS-RELEASE-EVIDENCE-PORTABILITY-002` evidence](../evidence/KOS-RELEASE-EVIDENCE-PORTABILITY-002-implementation.md)
- Final exact-candidate Architecture / Quality re-review: both `Pass`, P0/P1/P2 = 0;
  exact candidate digest is the pinned value above。
- Local validation: H-01 plus repository 72/72 tests, focused release-evidence 20/20,
  schema/fixture JSON checks, evaluator compile, documentation links and diff checks all
  passed before the implementation commit。

## Residual human decisions

This decision records Kit-side adoption only. Adopter Upgrade Review, adopter-specific
profile facts and Active Assignment migration remain separate. Kit version naming and
the `v0.9.0` PR/merge/tag/GitHub Release are governed by the separate
[KOS-KIT-RELEASE-001-v0.9.0 Product Decision](KOS-KIT-RELEASE-001-v0.9.0.md); this
adoption decision does not authorize or claim those release actions itself。

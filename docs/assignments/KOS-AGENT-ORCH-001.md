# Assignment: KOS-AGENT-ORCH-001 — Provider-Neutral Agent Orchestration Design

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Reviewed |
| Current Phase | Released as Kit `v0.6.0` (tag `v0.6.0`; publish commit `a16c932`); adopting-project upgrade is a separate governed decision |
| Material non-claims | No KOS 2.0 / core change; no schema or validator change; no adopting-project migration (PR #4 merged; `v0.6.0` released by Human Product authorization) |
| Next handoff / decision | Human Product decides any adopting-project upgrade; no open Kit-side Gate remains for this feature |
| Residuals | No open Architecture or Quality finding on the design, addendum or implementation; tabletop/fixtures, current provider fact-sheet refresh, two-source maintenance pointer and stable-vocabulary normalization remain non-blocking implementation follow-ups |

---

## Authority

- Assignment Authority: Human Product Owner acting as Product Lead
- Decision Source / Date: active Codex task, `2026-09-01 Asia/Shanghai`
- Product Approver: Human Product Owner
- Product Decision:
  [`PD-KOS-AGENT-ORCH-001`](../product-decisions/KOS-AGENT-ORCH-001-authorization.md)

## Boundary

- Scope: produce the reviewed design proposal for capability-based model
  routing, logical lane continuity, cross-provider handoff and token/cost-aware
  multi-agent orchestration, including explicit governance baselines and safe
  opt-in migration of Active Assignments, that remains usable by Codex, Grok
  Build and other capable AI systems; then implement the portable operations
  contract (optional ops Source of Truth + optional per-project Orchestration
  Plan / cross-provider handoff template) and provider facts/routing guidance
  per the Staged Upgrade Path and the `2026-09-02` Implementation
  Authorization, without schema enforcement.
- Non-goals: change the frozen KOS 2.0 kernel or `core/`; change schemas,
  validators or strict-enforcement behavior; edit an adopting project; merge;
  tag; publish a Kit Release; infer current provider capabilities beyond dated,
  sourced provider facts.
- Repository Change Type: `Documentation`; the optional ops contract becomes
  binding on an adopting project only when that project adopts it through its
  own Upgrade Review.
- Required Inputs: KOS 2.0 core, KOS 2.1 operational maturity, KOS 2.2
  reliability/adoption boundaries, Assignment Policy, project adaptation,
  upgrade governance, existing repeated re-review history, and current official
  provider documentation where model-specific facts are used.

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: executor lane runtime in isolated worktree
  `codex/kos-agent-orchestration-001`. The original Codex executor runtime
  exhausted its usage limit at design close; execution continues through a
  replacement runtime (Claude Code) in the same lane, inheriting all baselines,
  findings and non-claims. Runtime identity is execution metadata, not
  Assignment authority.
- Environment Executor: executor lane runtime in isolated worktree — local
  documentation, link and test-suite validation only; performed by the
  replacement runtime (Claude Code) during the implementation slice
- Human Dependency: Human Product Owner — implementation, merge, version, tag,
  Release and adopting-project upgrade decisions
- Architecture Reviewer: independent read-only reviewer assigned to logical
  lane `KOS-AGENT-ORCH-001/architecture`; no implementation edits
- Quality Reviewer: independent read-only reviewer assigned to logical lane
  `KOS-AGENT-ORCH-001/quality`; no implementation edits
- Replacement Decision Authority: Domain Owner for runtime unavailability,
  corruption, lost independence, insufficient capability or an already-approved
  provider migration, and for bounded scope or ADR change when replacement is
  chosen instead of continue/split/retire; Human Product Owner for Product
  contract, authority or owning-domain changes
- Sibling Lane Creation Authority: Human Product Owner
- Reconciliation Owner: Human Product Owner, consuming both frozen sibling
  conclusions without rewriting either one
- Lane Split / Retire Authority: Domain Owner for bounded scope-only changes;
  Human Product Owner for Product, authority or owning-domain changes

Runtime provider, model and thread identifiers are execution metadata, not
permanent role identities or Assignment authority.

## Current Orchestration Plan

| Lane | Requirement | Current runtime | Continuity / fallback |
|---|---|---|---|
| Executor | `C1 + E1` for optional ops contract authoring | Executor lane; replacement runtime (Claude Code) after the Codex runtime exhausted usage; isolated single writer | No parallel writer; freeze commit before review |
| Architecture | `C2 + E2` | Existing reviewer lane (previously Sol/high) | Continue same logical lane for implementation re-review |
| Quality | `C2 + E2` | Existing reviewer lane (previously Terra/high) | Continue same logical lane for implementation re-review |

The target routing policy would normally start a bounded follow-up re-review at
medium and escalate on new ambiguity. Continuity takes precedence over
replacement solely to reduce cost; a future adapter must record whether effort
is mutable within a runtime.

This table is design-time observed metadata for the current Assignment; the
provider/model/effort columns are runtime provenance, not an adopted provider
fact sheet or routing policy. Governance baseline of this implementation slice:
this existing Active Assignment is re-recorded as `pinned` to the design-close
baseline `a9998f5` (`effective_from` = design close; implementation authorized
`2026-09-02 Asia/Shanghai`). `current_project_default` is a creation-time
shorthand for new Assignments only and is not applied to this existing Active
Assignment.

## Gates

- Entry Criteria: Product Decision recorded; isolated worktree created from
  current `origin/main`; design scope, authority and non-goals are explicit.
- Exit Criteria:
  - portable capability classes and escalation rules are defined;
  - exact provider/model names are isolated to adapters;
  - continuation, review-round and replacement semantics preserve reviewer
    independence and finding history;
  - cross-provider handoff works without conversation history;
  - unsupported capabilities have a deterministic independent-runtime,
    approved-provider or Human fallback;
  - concurrency and economy rules do not weaken evidence or Gates;
  - a project upgrade cannot silently or retroactively change an Active
    Assignment, and any opt-in migration has a frozen effective boundary;
  - concurrent work in another checkout remains isolated during adoption;
  - upstream implementation/adoption/version stages and stop conditions are
    explicit;
  - documentation and link checks pass.
- Stop Conditions: the design grants authority from model capability, cost,
  budget, validator output or thread identity; requires KOS 2.0 changes;
  hard-codes unverified provider facts; silently migrates adopters; or expands
  into implementation, merge or Release.

## Handoff

- Handoff Target: logical lane `KOS-AGENT-ORCH-001/architecture`, followed by
  `KOS-AGENT-ORCH-001/quality`, then Human Product Owner.
- Required Handoff Content: Product Decision, this Assignment, design proposal,
  source/field ownership map, provider-neutral invariants, adapter examples,
  compatibility choices, validation plan, open alternatives and non-claims.
- Revalidation Trigger: capability taxonomy, authority/lifecycle semantics,
  provider mapping rules, lane independence, schema/Profile impact, migration
  strategy, Active-Assignment governance-baseline semantics or intended Release
  changes.

## Planned Slices

1. Product Decision, Assignment and design proposal.
2. Independent Architecture review of authority, ownership and compatibility.
3. Independent Quality review of executable acceptance and false-efficiency
   risks.
4. Bounded remediation and successive same-lane re-review rounds.
5. Governance-baseline and Active-Assignment migration addendum, followed by
   incremental review in the same Architecture and Quality lanes.
6. Human Product disposition selecting implementation scope and Kit versioning
   (`2026-09-02` — selected optional ops contract + provider guidance; merge and
   Release excluded from this slice).
7. Implement the portable operations contract: optional ops Source of Truth,
   optional per-project Orchestration Plan / cross-provider handoff template,
   provider facts/routing guidance, and the executor evidence record.
8. Independent Architecture and Quality re-review of the exact implementation
   commit in the same lanes.
9. Human Product Gate for merge and Kit Release.

## History

- `2026-09-01 Asia/Shanghai`: Human Product Owner accepted the provider-neutral
  approach and authorized continuing with the recommended isolated upstream
  design work. Assignment entered `Active` for documentation/design only.
- `2026-09-01 Asia/Shanghai`: Architecture and Quality Round 1 independently
  returned `Changes requested` for commit `fbc5afd`; review records preserve the
  findings and non-claims.
- `2026-09-01 Asia/Shanghai`: Human Product Owner authorized bounded remediation
  including model-specific effort support and continuation of the same review
  lanes.
- `2026-09-02 Asia/Shanghai`: Quality Round 2 returned `Pass with follow-ups`.
  Architecture Round 2 closed four P1 findings and requested a bounded follow-up
  for decision-authority fields, routing ownership wording and Current Plan
  precision.
- `2026-09-02 Asia/Shanghai`: Quality Round 3 closed its prior follow-up and
  returned `Pass with follow-ups`; Architecture Round 3 closed routing ownership
  and Current Plan precision, retaining one bounded authority-coverage residual.
- `2026-09-02 Asia/Shanghai`: On commit `2cb2896`, Quality returned `Pass` with
  no new finding; Architecture returned `Pass with follow-ups`, closed all P1
  findings and retained only status-mirror finding `AR-KAO-P2-008`.
- `2026-09-02 Asia/Shanghai`: The same Architecture lane reviewed exact commit
  `8bc805c`, returned `Pass` and closed `AR-KAO-P2-008`. The design now awaits
  Human Product disposition; no implementation or publication is authorized.
- `2026-09-02 Asia/Shanghai`: Human Product Owner authorized a bounded addendum
  defining project adoption versus Active-Assignment opt-in migration and safe
  coexistence with work continuing in another checkout. The existing reviewer
  lanes will perform incremental review; no implementation, merge or adoption
  is authorized.
- `2026-09-02 Asia/Shanghai`: The Architecture and Quality lanes reviewed the
  addendum at exact commit `6498b64` (replacement runtimes continued the same
  logical lanes after the original Codex runtimes exhausted usage) and returned
  `Pass with follow-ups` with five non-blocking P2 findings
  (`AR-KAO-P2-009`, `AR-KAO-P2-010`, `Q-KOS-AGENT-ORCH-P2-03`,
  `Q-KOS-AGENT-ORCH-P2-04`, `Q-KOS-AGENT-ORCH-P2-05`).
- `2026-09-02 Asia/Shanghai`: The executor applied a bounded remediation at exact
  commit `e1b5f78`. Both lanes re-reviewed the same commit read-only and returned
  `Pass`; all five addendum P2 findings are closed and no new finding was
  introduced. The design and addendum now await Human Product disposition; no
  implementation, merge or adoption is authorized.
- `2026-09-02 Asia/Shanghai`: Human Product Owner approved implementation,
  selecting Staged Upgrade Path step 2 (portable operations contract) and step 3
  (provider facts/routing guidance), and authorizing push plus an upstream PR
  after independent review. Merge, tag, Release, VERSION change and any
  adopting-project migration remain separate Human Gates. The original Codex
  executor runtime had exhausted its usage limit; execution continues through a
  replacement runtime in the same executor lane.
- `2026-09-02 Asia/Shanghai`: Executor delivered the optional ops contract at
  implementation commit `b595b7f` (ops Source of Truth, adopting-project
  template, registry notes) and recorded executor evidence at `fde2004`.
- `2026-09-02 Asia/Shanghai`: The Architecture and Quality lanes reviewed the
  exact implementation range `a9998f5..fde2004` and returned `Pass with
  follow-ups` with two P2 findings (`AR-KAO-P2-011`,
  `Q-KOS-AGENT-ORCH-P2-06`).
- `2026-09-02 Asia/Shanghai`: The executor applied a bounded remediation at exact
  commit `f4a77b7`; both lanes re-reviewed the same commit read-only and returned
  `Pass`, closing both implementation P2 findings with no new finding. The
  implementation now awaits the Human Product Gate for merge and Release.
- `2026-09-02 Asia/Shanghai`: Human Product Owner authorized the merge; PR #4
  merged to `main` at merge commit `3849b26`. Release/version/tag publication
  and any adopting-project upgrade remain separate Human Gates.
- `2026-09-02 Asia/Shanghai`: Human Product Owner authorized Kit `v0.6.0`;
  publish commit `a16c932`, annotated tag `v0.6.0` and GitHub Release created.
  Adopting-project upgrade remains a separate governed decision per project.

## Review records

- [Architecture Round 1](../reviews/KOS-AGENT-ORCH-001-architecture-review.md)
- [Quality Round 1](../reviews/KOS-AGENT-ORCH-001-quality-review.md)

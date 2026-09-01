# Assignment: KOS-AGENT-ORCH-001 — Provider-Neutral Agent Orchestration Design

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Active |
| Current Phase | Design-only portable orchestration contract |
| Material non-claims | No implementation, schema/profile change, adopting-project migration, merge, tag or Release |
| Next handoff / decision | Independent Architecture lane, then independent Quality lane, then Human Product review |
| Residuals | None recorded; design review has not started |

---

## Authority

- Assignment Authority: Human Product Owner acting as Product Lead
- Decision Source / Date: active Codex task, `2026-09-01 Asia/Shanghai`
- Product Approver: Human Product Owner
- Product Decision:
  [`PD-KOS-AGENT-ORCH-001`](../product-decisions/KOS-AGENT-ORCH-001-authorization.md)

## Boundary

- Scope: produce a design proposal for capability-based model routing, logical
  lane continuity, cross-provider handoff and token/cost-aware multi-agent
  orchestration that remains usable by Codex, Grok Build and other capable AI
  systems.
- Non-goals: change the frozen KOS 2.0 kernel; implement ops/templates/schemas/
  validators/provider configs; edit an adopting project; merge; publish a Kit
  Release; infer current provider capabilities.
- Repository Change Type: `Documentation` + proposed `Contract`; no operational
  contract becomes binding during this Assignment.
- Required Inputs: KOS 2.0 core, KOS 2.1 operational maturity, KOS 2.2
  reliability/adoption boundaries, Assignment Policy, project adaptation,
  upgrade governance, existing repeated re-review history, and current official
  provider documentation where model-specific facts are used.

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: current Codex root agent in isolated worktree
  `codex/kos-agent-orchestration-001`
- Environment Executor: current Codex root agent — local documentation and link
  validation only
- Human Dependency: Human Product Owner — implementation, merge, version, tag,
  Release and adopting-project upgrade decisions
- Architecture Reviewer: independent read-only reviewer assigned to logical
  lane `KOS-AGENT-ORCH-001/architecture`; no implementation edits
- Quality Reviewer: independent read-only reviewer assigned to logical lane
  `KOS-AGENT-ORCH-001/quality`; no implementation edits

Runtime provider, model and thread identifiers are execution metadata, not
permanent role identities or Assignment authority.

## Gates

- Entry Criteria: Product Decision recorded; isolated worktree created from
  current `origin/main`; design scope, authority and non-goals are explicit.
- Exit Criteria:
  - portable capability classes and escalation rules are defined;
  - exact provider/model names are isolated to adapters;
  - continuation, review-round and replacement semantics preserve reviewer
    independence and finding history;
  - cross-provider handoff works without conversation history;
  - unsupported capabilities have a deterministic sequential or Human fallback;
  - concurrency and economy rules do not weaken evidence or Gates;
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
  strategy or intended Release changes.

## Planned Slices

1. Product Decision, Assignment and design proposal.
2. Independent Architecture review of authority, ownership and compatibility.
3. Independent Quality review of executable acceptance and false-efficiency
   risks.
4. Human Product disposition selecting implementation scope and Kit versioning.

## History

- `2026-09-01 Asia/Shanghai`: Human Product Owner accepted the provider-neutral
  approach and authorized continuing with the recommended isolated upstream
  design work. Assignment entered `Active` for documentation/design only.

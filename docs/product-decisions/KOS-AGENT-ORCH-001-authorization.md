# Product Decision: KOS-AGENT-ORCH-001 — Provider-Neutral Agent Orchestration

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Authorized — implementation in progress |
| Current phase | Optional ops contract implementation (portable orchestration policy + provider guidance) |
| Material non-claims | No KOS 2.0 / core rewrite; no schema or validator change; no adopting-project change; no merge, tag or Release |
| Next | Executor delivers the optional ops contract, then independent Architecture and Quality lanes review the exact implementation commit; merge/Release remain separate Human Gates |

---

## Authority

- Product Approver: Human Product Owner acting as Product Lead
- Decision source: active Codex task, `2026-09-01 Asia/Shanghai`
- Accepted input: observed repeated reviewer-thread creation, cross-provider
  Codex/Grok handoff history, and the need to route bounded subagent work to a
  task-appropriate model without coupling KOS to one AI vendor
- Assignment: [`KOS-AGENT-ORCH-001`](../assignments/KOS-AGENT-ORCH-001.md)

## Decision

Authorize a design-only proposal for portable agent orchestration above the
frozen KOS 2.0 kernel. The proposal must separate durable KOS concepts from
provider runtime details:

- KOS defines capability classes, logical work/review lanes, independence,
  continuation, replacement triggers, concurrency boundaries, evidence and
  handoff requirements.
- Provider fact sheets describe currently available models, reasoning controls,
  subagent/thread capabilities and configuration formats; separately approved
  routing policies map KOS requirements to those facts.
- KOS reasoning demand is portable, while each provider/model fact sheet owns
  its supported effort values, defaults and runtime mutability. Same-named
  efforts across models are not presumed equivalent.
- An adopting project may choose different providers for different lanes, but
  model choice, thread creation and successful validation never grant Product,
  Architecture, Quality, merge or Release authority.

The design must include the current Codex routing intent as an adapter example:

- Luna for bounded repository exploration, searching, file reading, mechanical
  checks or edits, log analysis and other repeatable tasks with cheap
  verification;
- Terra for normal implementation, refactoring, testing and routine review;
- Sol for architecture, ambiguous or difficult debugging, consequential
  decisions and high-risk final review.

These model names are not portable KOS core vocabulary. A Grok Build or other
provider adapter must discover and record its own current mapping rather than
guessing equivalent model names.

## Boundaries

### In scope

- a provider-neutral capability and risk classification;
- stable logical lanes and review rounds distinct from runtime agent threads;
- same-lane continuation as the default and explicit replacement triggers;
- cross-provider handoff and safe degradation when subagents, continuation or
  per-agent model selection are unavailable;
- token/cost-aware orchestration rules that do not weaken evidence or Gates;
- owner-approved provider routing, `UNKNOWN` stop behavior and model-specific
  effort support distinct from dated provider facts;
- cross-provider data, permission, secret/tool and external-side-effect
  admission boundaries;
- explicit governance baselines and opt-in migration boundaries for Active
  Assignments while a project adopts a newer Kit Release;
- proposed ownership across KOS operations, Assignment, templates, provider
  adapters and optional future machine validation;
- a staged upstream Release and adopting-project upgrade path.

### Out of scope

- changing KOS 2.0 authority, lifecycle or migration principles;
- declaring a new KOS or Kit version before impact review;
- implementing schemas, validators, templates, provider configuration or an
  adopting-project migration in this design Assignment;
- automatically changing or retroactively reinterpreting an Active Assignment
  because an upstream branch, project default or Kit Release changed;
- assuming current Grok Build model names or orchestration features without
  provider evidence;
- automatic agent spawning, automatic reviewer replacement, automatic risk
  acceptance, merge or Release;
- modifying Universe Keyboard or any other adopting repository.

## Product Gate

The design may proceed to independent Architecture and Quality review. Any
implementation, merge, Kit version, Git tag, GitHub Release or adopting-project
upgrade requires a separate Human Product decision after the reviewed design
identifies compatibility and migration impact.

## Implementation Authorization — 2026-09-02

The reviewed design is accepted as the input to the implementation phase.

- Decision source: Human Product Owner, active task handoff,
  `2026-09-02 Asia/Shanghai`
- Scope: proceed with Staged Upgrade Path step 2 (portable operations contract)
  and step 3 (provider facts/routing guidance) inside the `kos-agent-kit` repo
  on branch `codex/kos-agent-orchestration-001`:
  - a new optional, human-readable ops Source of Truth for portable agent
    orchestration (the reviewed design's obligations contract, optional and
    prospective; adopted by projects only through their own Upgrade Review);
  - an optional per-project Orchestration Plan / cross-provider handoff template
    under `templates/docs/`;
  - provider fact-sheet vs routing-policy guidance, with the Codex mapping dated
    and sourced and Grok Build kept `UNKNOWN` pending current provider evidence.
- This narrows the earlier design-phase "Out of scope" exclusion of templates
  and provider configuration only to the optional orchestration content listed
  above. It does not narrow any boundary below.
- Still excluded, requiring separate Human Product Gates (unchanged): editing
  frozen `core/`; schema/validator changes; enabling `required`; adopting-project
  migration; VERSION bump; Git tag; GitHub Release; merge to `main`.
- Product Gate for this phase: after the executor delivers and the independent
  Architecture and Quality lanes pass the exact implementation commit, merge and
  Release remain open and require a further Human Product decision.

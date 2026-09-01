# Provider-Neutral Agent Orchestration — Design Proposal

## Status

Proposed under
[`KOS-AGENT-ORCH-001`](../assignments/KOS-AGENT-ORCH-001.md).
KOS 2.0 remains the frozen kernel. This document is design input only and does
not make a new operational contract, schema, version or Release binding.

## Problem

KOS defines role authority, Assignment, evidence and Gates, but its portable
workflow does not yet define how an orchestrator should:

- choose the smallest model capability that can safely complete a lane;
- keep one logical Architecture or Quality lane continuous across re-review;
- distinguish reviewer independence from repeatedly creating fresh threads;
- preserve findings when implementation moves between Codex, Grok Build or
  another provider;
- degrade safely when a provider lacks subagents, thread continuation,
  per-agent model selection or comparable usage accounting;
- reduce repeated startup/context/tool work without weakening the result.

Without those rules, a completed runtime thread can be mistaken for a completed
logical responsibility. Re-review may create many agents with duplicated
context and fragmented findings, while exact provider model names leak into
governance that should remain portable.

## First-Principles Invariants

1. **Authority is not capability.** A stronger model cannot acquire Product,
   Architecture, Quality, merge or Release authority.
2. **A lane is not a thread.** The durable unit is the bounded responsibility;
   a provider thread is one runtime instance serving that lane.
3. **Independence is relative to execution.** A reviewer remains independent
   while read-only and separate from the implementation owner. Continuing its
   own review does not break independence.
4. **A review conclusion is frozen-input evidence.** Any new baseline requires
   a new review round even when the same runtime reviewer continues.
5. **Economy is subordinate to sufficiency.** Use the least expensive adequate
   capability, but escalate when uncertainty, scope or consequence increases.
6. **Unavailable capability fails predictably.** A provider limitation causes
   sequential fallback, explicit replacement/handoff or a Human stop; it never
   permits a silent omission.
7. **Conversation is not the handoff source.** Cross-provider continuation must
   be reconstructable from repository records and frozen inputs.

## Portable Terms

| Term | Meaning |
|---|---|
| Lane | Stable logical responsibility inside a Work Item, such as executor, architecture or quality |
| Review round | One conclusion over one frozen baseline/input set |
| Runtime instance | A provider-specific agent/thread currently serving a lane |
| Provider adapter | Current mapping from KOS capability/effort to provider models and controls |
| Continuation | More work by the same runtime instance in the same lane |
| Replacement | A new runtime instance taking over an existing lane with explicit handoff |
| Orchestration Plan | Assignment-owned lane, capability, concurrency, continuity and fallback contract |

Runtime IDs, model slugs and display names may be recorded for provenance, but
they do not become durable role or authority identifiers.

## Capability Classes

| Class | Work shape | Typical uses | Required behavior |
|---|---|---|---|
| `C0 bounded` | Clear, repeatable and cheaply checked | Search, inventory, file reading, log filtering, mechanical checks/edits | Stay inside an explicit target set; return concise evidence; stop on ambiguity |
| `C1 standard` | Normal multi-step engineering | Implementation, refactoring, testing, routine diagnosis/review | Plan, execute, validate, report residuals and hand off |
| `C2 critical` | Ambiguous, cross-layer or consequential | Architecture, difficult debugging, security/safety, high-risk final review | Trace authority and alternatives, challenge assumptions, verify deeply and preserve non-claims |
| `H human` | Irreducible human authority or physical judgment | Product/Release Gate, risk acceptance, account/device action | Stop with the exact dependency; no model substitution |

Capability classes describe required outcomes, not intelligence marketing
tiers. An adopting project may add narrower domain requirements but may not
weaken `H human` boundaries.

## Effort And Routing

Each lane declares a capability class and, where supported, an effort class:
`low`, `balanced`, `high` or `deep`. Provider adapters map these to current
runtime controls.

Routing rules:

1. Start with the lowest capability that satisfies the lane's risk and output.
2. Escalate when a bounded task becomes ambiguous, crosses owners, changes a
   contract, reveals unsafe side effects or cannot be verified cheaply.
3. Do not lower a review lane merely because the implementation used a cheaper
   model; select review capability from the claim consequence.
4. Changing model/provider does not reset the lane or findings.
5. A model catalog or provider-feature change invalidates only the adapter
   mapping, not the portable KOS contract.

## Review-Lane Continuity

An Architecture or Quality responsibility has one stable `lane_id` within a
Work Item. Each baseline produces a monotonically increasing review round.

Default rule: continue the existing runtime reviewer for follow-up against its
own findings when the provider supports continuation and independence remains
intact. This preserves the original claim, failure reason and residual ledger.

A replacement is justified only when at least one trigger is recorded:

- the previous reviewer edited implementation or otherwise lost independence;
- scope, Product contract, ADR, authority or owning domain materially changed;
- the Assignment explicitly requires a blind second opinion or fresh final
  reviewer;
- the runtime instance is unavailable, corrupted or too context-polluted to
  continue reliably;
- the required capability class is no longer satisfied;
- a provider migration requires a new runtime instance.

Replacement does not create a new lane. It records `replacement_reason` and
inherits all open findings, dispositions, baseline pointers, non-claims and
next legal actions. A fresh runtime instance may disagree, but it may not erase
the prior round.

## Orchestration Economy And Concurrency

- Prefer one agent when work is short, sequential or shares mutable state.
- Delegate only independent, bounded lanes whose separate context materially
  improves speed, coverage or context hygiene.
- A runtime state of `done` is not a reason to create another agent; use
  continuation when the logical lane remains active.
- Parallel read-only investigation is preferred over parallel write-heavy work.
- One mutable responsibility area has one writer at a time. File ownership and
  handoff must be explicit before parallel implementation.
- An adopting project sets a concurrency ceiling appropriate to its tools and
  budget. The ceiling permits concurrency but never requires filling every
  slot.
- Token, price and latency observations are provider-specific evidence. When
  exact usage is unavailable, use transparent proxies such as new runtime
  instances, repeated startup reads, duplicated handoff size, tool calls,
  elapsed time and reopened findings.

Budget exhaustion cannot close a Gate, downgrade required evidence or grant
risk acceptance.

## Assignment-Owned Orchestration Plan

Multi-agent or multi-provider work should add a compact plan to its Assignment:

| Field | Contract |
|---|---|
| Work Item | Stable Assignment/Program identity |
| Lane ID | Stable logical responsibility |
| Role and authority | Executor/reviewer/owner boundary; no runtime-derived authority |
| Capability / effort | Portable minimum requirement |
| Provider mapping | Current adapter reference and observed model/runtime, or `UNKNOWN` |
| Frozen baseline | Commit, artifact, evidence or input set |
| Read/write ownership | Exact mutable boundary and prohibited overlaps |
| Parallelizable | Yes/no plus dependency reason |
| Continuity policy | Continue by default or a reviewed exception |
| Replacement triggers | Conditions requiring handoff to a new runtime instance |
| Open findings/residuals | Stable IDs and dispositions |
| Fallback / stop | Sequential, stronger provider/model, replacement or Human dependency |

A single-agent task may state `Not Applicable — one lane, no delegation` rather
than carrying the full table. Existing historical Assignments are not bulk
migrated; adopting projects apply this requirement prospectively or when a
workflow is materially touched under their own Upgrade Decision.

## Cross-Provider Handoff Packet

When a lane changes provider or runtime instance, the repository handoff must
contain:

```text
work_item_id
lane_id
review_round (if applicable)
role_and_authority
capability_and_effort_required
previous_provider_model_runtime (provenance only)
replacement_reason
frozen_baseline
scope_and_non_goals
read_write_boundary
completed_outputs
open_findings_and_residuals
evidence_and_exact_validation
unknowns_and_stop_conditions
next_legal_action_and_handoff_target
```

The receiving AI revalidates volatile facts against the frozen baseline. It
does not treat the prior provider's summary, model strength or claimed pass as
authority.

## Provider Adapters

Every adapter records:

- provider/tool name and `verified_at`;
- currently available model or execution profiles;
- mapping to `C0/C1/C2` and effort classes;
- subagent, concurrency, continuation, steering and per-agent model-selection
  support;
- permission/sandbox inheritance;
- usage/cost observability;
- fallback when a capability is unavailable;
- revalidation triggers.

### Codex Adapter Example

Provider facts verified: `2026-09-01 Asia/Shanghai` against the official Codex
subagent configuration documentation. Revalidate when the provider model
catalog, supported reasoning efforts or subagent configuration contract
changes. Source:
<https://learn.chatgpt.com/docs/agent-configuration/subagents>.

The current intended mapping is:

| KOS class | Codex mapping |
|---|---|
| `C0 bounded` | GPT-5.6 Luna, usually low/medium effort; repository exploration, searching, file reading, mechanical edits/checks, log analysis and well-bounded work |
| `C1 standard` | GPT-5.6 Terra, usually medium/high effort; normal implementation, refactoring, testing and routine review |
| `C2 critical` | GPT-5.6 Sol, usually high/xhigh or deeper when justified; architecture, difficult debugging, consequential decisions and high-risk final review |
| `H human` | No model mapping; stop for the owning human Gate |

The adapter may choose a stronger model when the lower mapping cannot satisfy
the lane. It should not create subagents merely because cheaper models exist.

### Grok Build Adapter Boundary

Current model/profile mapping: `UNKNOWN` pending verification against current
official provider evidence. The portable design does not guess Grok Build model
names or feature parity. The adapter must discover and date-stamp the available
profiles, then map them to the same capability classes. If it cannot prove
subagent continuation or per-agent model selection, it keeps the logical lanes
but executes them sequentially or replaces runtime instances using the handoff
packet.

### Generic Adapter

Any capable AI may operate KOS by reading the repository entrypoints,
declaring its supported capability class and following Assignment, lane,
evidence and handoff rules. Multi-agent support is optional. A provider with
one model and one thread can still execute the same workflow sequentially.

## Source Ownership And Compatibility

Recommended ownership for a later implementation:

| Concern | Proposed owner |
|---|---|
| Frozen authority/lifecycle | Existing KOS 2.0 core; unchanged |
| Portable orchestration obligations | New optional KOS operations document |
| Assignment fields/template | Assignment Policy and templates |
| Runtime workflow/handoff | Generic playbooks/templates |
| Provider/model mappings | Provider adapters with freshness metadata |
| Machine validation | Optional later KOS 2.2 schema-minor proposal only after value is proven |
| Project-specific concurrency/budget | Adopting project Profile or namespaced extension |

The first implementation should remain human-readable and optional. It should
not add core envelope fields or strict validator failures until pilots prove
that the vocabulary is stable. If machine enforcement is later justified, it
requires schema-minor impact review, parity fixtures and a separate Upgrade
Decision for adopting projects.

## Safe Degradation Matrix

| Missing provider capability | Required behavior |
|---|---|
| No subagents | Execute lanes sequentially; preserve role/authority separation in records |
| No continuation | Replace runtime instance in the same lane with explicit handoff |
| No per-agent model selection | Use one model satisfying the highest active lane requirement or run lanes separately |
| No usage telemetry | Record transparent operational proxies; do not invent token savings |
| No read-only reviewer mode | Enforce no-edit scope through Assignment/evidence; replace reviewer if it writes |
| Required capability unavailable | Stop or hand off to another provider/Human dependency |

## Staged Upgrade Path

1. **Design:** review this proposal for authority, portability, continuity and
   false-efficiency risks.
2. **Portable operations contract:** add the optional orchestration policy,
   Assignment section and generic handoff template without schema enforcement.
3. **Provider adapters:** publish generic and currently verified Codex mapping;
   add Grok Build only from current provider evidence.
4. **Fixtures/tabletop:** replay repeated review and cross-provider scenarios,
   proving findings survive continuation/replacement and unsupported features
   degrade safely.
5. **Kit integration:** independently review the exact implementation commit;
   Human Product Owner decides merge and semantic version.
6. **Release:** publish an auditable Kit Release only after authorization.
7. **Adoption:** each project uses a separate Upgrade Assignment, pins the
   Release, selects provider adapters and pilots prospectively. No automatic or
   bulk migration.
8. **Optional enforcement:** consider schema-minor validation only after pilot
   evidence shows stable vocabulary and useful failure detection.

## Acceptance Scenarios For A Later Implementation

1. A zero-context AI can classify a lane and find the required authority,
   capability, baseline, evidence and next action without model-specific KOS
   core text.
2. Codex routes bounded support work to Luna, standard engineering to Terra and
   critical reasoning to Sol while keeping authority unchanged.
3. A Grok Build executor hands a failed finding back to the same logical Codex
   Quality lane; the next review round preserves the finding ID and residual.
4. A completed reviewer thread receives follow-up work when supported instead
   of causing an unnecessary new runtime instance.
5. Reviewer implementation edits trigger replacement before the next pass.
6. A provider without subagents completes the workflow sequentially without
   skipping Architecture, Quality or Human Gates.
7. A missing model mapping remains `UNKNOWN` or escalates; it is never guessed
   merely to keep automation moving.
8. Economy reporting distinguishes exact provider usage from proxies and never
   claims savings without evidence.

## Open Design Questions

1. Should provider adapters be Kit documents, generated project files or both?
2. Should the initial optional policy use one reusable orchestration-plan
   template or only an Assignment section?
3. Which provider facts have sufficiently stable discovery mechanisms to be
   automatically refreshed without turning runtime state into authority?
4. After pilots, should any fields move into KOS 2.2 schema minor, or should
   they remain human-reviewed Markdown?
5. What fixture set best measures context duplication and finding continuity
   without relying on provider-specific token accounting?

## Non-Goals

- prescribing one provider or one permanent root-agent model;
- treating model price, context size or reasoning effort as an authority rank;
- requiring multi-agent execution where sequential work is safer;
- replacing independent review with executor self-review;
- changing KOS 2.0 or automatically upgrading adopters;
- claiming that a design document, test suite or validator grants merge or
  Release approval.

# Provider-Neutral Agent Orchestration — Design Proposal

## Status

Proposed under
[`KOS-AGENT-ORCH-001`](../assignments/KOS-AGENT-ORCH-001.md).
KOS 2.0 remains the frozen kernel. This document is design input only and does
not make a new operational contract, schema, version or Release binding. Round
1 Architecture and Quality review requested changes; this revision addresses
those stable findings for Round 2 re-review.

## Round 1 Finding Disposition

All dispositions below are executor-proposed fixes. Findings remain open until
the owning reviewer lane evaluates the frozen Round 2 commit.

| Finding | Proposed fix location |
|---|---|
| `AR-KAO-P1-001` | Review-Lane Continuity and Assignment replacement authority |
| `AR-KAO-P1-002` | First-Principles Invariants and separated handoff Review/Evidence fields |
| `AR-KAO-P1-003` | Provider Facts And Routing Policy |
| `AR-KAO-P1-004` | Cross-Provider Handoff Packet and Safe Degradation Matrix |
| `AR-KAO-P1-005` | Source Ownership And Compatibility |
| `AR-KAO-P1-006` | Staged Upgrade Path |
| `Q-KOS-AGENT-ORCH-P1-01` | Generic Adapter and no-subagent degradation |
| `Q-KOS-AGENT-ORCH-P1-02` | Acceptance Scenarios For A Later Implementation |
| `Q-KOS-AGENT-ORCH-P1-03` | Routing `UNKNOWN` block and owner approval |
| `Q-KOS-AGENT-ORCH-P1-04` | Dated Codex facts separated from routing intent |
| `Q-KOS-AGENT-ORCH-P2-01` | Writer lease and overlap acceptance scenario |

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
4. **A review conclusion is baseline-bound.** It is a Review record that cites
   Evidence; it never substitutes for an independent Evidence requirement. Any
   new baseline requires a new review round even when the same runtime reviewer
   continues.
5. **Economy is subordinate to sufficiency.** Use the least expensive adequate
   capability, but escalate when uncertainty, scope or consequence increases.
6. **Unavailable capability fails predictably.** A provider limitation causes
   sequential non-review work, explicit independent-runtime handoff/replacement
   or a Human stop; it never permits a silent omission.
7. **Conversation is not the handoff source.** Cross-provider continuation must
   be reconstructable from repository records and frozen inputs.

## Portable Terms

| Term | Meaning |
|---|---|
| Lane | Stable logical responsibility inside a Work Item, such as executor, architecture or quality |
| Review round | One conclusion over one frozen baseline/input set |
| Runtime instance | A provider-specific agent/thread currently serving a lane |
| Provider fact sheet | Dated, sourced description of available models, efforts, runtime features, permissions and observability |
| Routing policy | Owner-approved mapping from portable requirements to one current provider fact sheet |
| Reasoning demand | Portable task requirement; not a provider effort label or an authority rank |
| Continuation | More work by the same runtime instance in the same lane |
| Replacement | A new runtime instance taking over an existing lane with explicit handoff |
| Sibling review lane | Independent blind review that remains isolated until an explicit reconciliation stage |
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

## Model-Aware Reasoning Demand And Routing

KOS records a portable reasoning demand. It does not assume that all providers
or models expose the same effort names, defaults, ordering or behavior.

| Demand | Work shape | Typical routing intent |
|---|---|---|
| `E0 routine` | Direct, bounded and cheaply verified | Lowest supported effort that completes the task |
| `E1 standard` | Normal planning or multi-step execution | Balanced/default effort for the selected model |
| `E2 intensive` | Multiple sources, complex edges or meaningful tradeoffs | Higher effort after explicit escalation trigger |
| `E3 exceptional` | Hardest ambiguity, irreversible consequence or unresolved conflicting evidence | Highest justified supported effort or Human stop |

A provider fact sheet records `supported_efforts`, `default_effort`, ordering,
and whether effort may change inside an existing runtime instance for each
model. The routing policy selects one exact `model + effort` pair. Identically
named efforts on two models or providers are not assumed equivalent.

Routing rules:

1. The routing policy selects the lowest effort it approves as sufficient for
   the reasoning demand from efforts the current fact sheet proves the selected
   model supports. The fact sheet never decides routing sufficiency.
2. Escalate when a bounded task becomes ambiguous, crosses owners, changes a
   contract, reveals unsafe side effects or cannot be verified cheaply.
3. Do not lower a review lane merely because the implementation used a cheaper
   model; select review capability from the claim consequence.
4. Changing model/provider does not reset the lane or findings.
5. A model catalog or provider-feature change invalidates only the adapter
   mapping, not the portable KOS contract.
6. If the requested effort is unsupported, choose a recorded stronger supported
   effort or another verified model/provider; never silently lower effort.
7. An absent, stale or unapproved fact sheet or routing policy is `UNKNOWN` and
   blocks starting a `C0/C1/C2` lane until the designated owner resolves it or
   hands off to a verified provider/Human dependency.
8. Provider modes that also change orchestration behavior, such as automatic
   delegation, are separate capabilities and are not treated as effort alone.

## Review-Lane Continuity

An Architecture or Quality responsibility has one stable `lane_id` within a
Work Item. Each baseline produces a monotonically increasing review round.

Default rule: continue the existing runtime reviewer for follow-up against its
own findings when the provider supports continuation and independence remains
intact. This preserves the original claim, failure reason and residual ledger.

A replacement is justified only when the Assignment's
`replacement_decision_authority` records at least one trigger:

- the previous reviewer edited implementation or otherwise lost independence;
- scope, Product contract, ADR, authority or owning domain materially changed;
- the runtime instance is unavailable, corrupted or too context-polluted to
  continue reliably;
- the required capability class is no longer satisfied;
- a provider migration requires a new runtime instance.

Replacement does not create a new lane. It records `replacement_reason` and
inherits all open findings, dispositions, baseline pointers, non-claims and
next legal actions. A fresh runtime instance may disagree, but it may not erase
the prior round.

A blind second opinion is not replacement. It uses a sibling review lane whose
reviewer cannot see the first lane's findings until both conclusions are frozen.
The Assignment names the authority that may create the sibling lane and the
later reconciliation owner. Reconciliation preserves both conclusions and
records disagreements; it cannot rewrite either historical review.

If material scope, owning domain or authority changes, the named lane owner
decides whether to continue, split or retire a lane. Lane lifecycle transitions
are recorded as `created`, `split`, `retired` or `reconciled`; runtime agents do
not decide them by themselves.

## Orchestration Economy And Concurrency

- Prefer one agent when work is short, sequential or shares mutable state.
- Delegate only independent, bounded lanes whose separate context materially
  improves speed, coverage or context hygiene.
- A runtime state of `done` is not a reason to create another agent; use
  continuation when the logical lane remains active.
- Parallel read-only investigation is preferred over parallel write-heavy work.
- One mutable responsibility area has one writer at a time. A writer lease
  records the exact paths/records, frozen baseline, writer, acquisition time,
  release point and receiver acknowledgement. An overlapping request is
  serialized or stopped; it never creates a second concurrent writer.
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
| Capability / reasoning demand | Portable minimum `C* + E*` requirement |
| Provider fact sheet | Dated source for current models, efforts and runtime features |
| Routing policy | Approved mapping and owner; `UNKNOWN` blocks lane start |
| Runtime selection | Exact observed provider/model/effort/runtime provenance |
| Governance baseline | Exact adopted Kit release/policy baseline and migration mode |
| Frozen baseline | Commit, artifact, evidence or input set |
| Writer lease | Exact mutable boundary, baseline, writer, release and receiver acknowledgement |
| Parallelizable | Yes/no plus dependency reason |
| Continuity policy | Continue by default or a reviewed exception |
| Replacement triggers | Conditions requiring handoff to a new runtime instance |
| Replacement decision authority | Role allowed to approve replacement or lane split |
| Data/provider policy | Data class, approved provider/environment, redaction and secret/tool policy |
| Open findings/residuals | Stable IDs and dispositions |
| Fallback / stop | Sequential, stronger provider/model, replacement or Human dependency |

A single-agent task may state `Not Applicable — one lane, no delegation` rather
than carrying the full table. Existing historical Assignments are not bulk
migrated; adopting projects apply this requirement prospectively or when a
workflow is materially touched under their own Upgrade Decision.

## Governance Baseline And Active-Assignment Migration

An upstream merge or Kit Release is availability, not adoption. Project
adoption is a governed decision, and project adoption does not by itself alter
an Assignment that is already Active. Each governed Assignment therefore pins
the policy baseline under which its next legal action is interpreted.

A later optional Orchestration Plan should carry this conceptual record in
human-readable form before any schema enforcement is considered:

```yaml
governance_baseline:
  kit_release: vX.Y.Z
  adoption_mode: pinned | current_project_default | opt_in_migration
  effective_from:
    commit: <exact commit or UNKNOWN>
    review_round: <exact round or not-applicable>
  previous_baseline: <release/policy pointer or not-applicable>
  upgrade_decision: <canonical decision pointer or not-applicable>
```

`current_project_default` is a creation-time shorthand: it resolves once to the
concrete `kit_release` and `effective_from` in effect when the Assignment is
created, and it never follows a later adoption. An Assignment still Active when
the project adopts a newer Release must be re-recorded as `pinned` (or moved
only through checkpointed `opt_in_migration`) before its next legal action.
`pinned` keeps an existing Assignment on its recorded baseline.
`opt_in_migration` is the only mode that moves an Active Assignment across an
explicit boundary. These are proposed operations fields, not new KOS 2.0 core
or schema requirements.

Active-Assignment migration obeys all of the following:

1. Updating or merging the upstream Kit does not edit an adopter, change a
   runtime thread or move an Active Assignment. The adopter first completes its
   existing Upgrade Review and records its project-level decision.
2. There is no automatic, bulk or retroactive migration. Completed review
   rounds, findings and Evidence remain interpreted under their recorded
   baseline and are never rewritten to appear produced under the new policy.
3. Before opt-in, the executor freezes a checkpoint containing the exact
   commit/artifacts, dirty paths, Assignment and lane IDs, current review round,
   open findings/residuals, Evidence, provider/runtime provenance and next legal
   action.
4. An explicit assignment-migration decision (pointed to by `upgrade_decision`)
   names the old and new baselines, owner, scope/exclusions, fields to
   revalidate and the `effective_from` commit and review round. A project-level
   `Adopted` disposition authorizes only new Assignments to use the adopted
   default and never by itself migrates an Active Assignment. A required value
   left `UNKNOWN` stops migration.
5. New rules apply prospectively from that boundary. Earlier Evidence may be
   reused only after its freshness and compatibility are explicitly
   revalidated; a new frozen baseline still requires a new review round.
6. The same logical lanes and runtime instances continue where supported. If
   continuation is unavailable or no longer sufficient, an authorized
   replacement inherits the lane, findings and handoff packet rather than
   creating a duplicate responsibility.
7. Mixed baselines are valid only when every Active Assignment explicitly pins
   its own baseline. A pre-existing Active Assignment's initial baseline is the
   project's last recorded adopted Kit baseline at its creation or its most
   recent frozen review round, derived from `UPGRADE_STATUS` and review records
   — never the newly adopted default. An Assignment with no traceable historical
   baseline is `UNKNOWN` and stops. A project default cannot be used to guess
   which rules bind an older Assignment.
8. If another Active writer holds the same checkout, adoption or migration uses
   an isolated worktree. If the writer's lease covers mutable governance records
   that a worktree cannot separate — such as the Assignment or `UPGRADE_STATUS`
   files — or no isolated worktree is available, it stops until the writer
   checkpoint is frozen, its lease is released and the receiver acknowledges
   transfer.

This permits a newly created Assignment to use the adopted project default
while an older, still-running Assignment safely finishes on its pinned
baseline. Moving the older Assignment is a separate, explicit Product/Upgrade
decision, not a side effect of merge.

## Cross-Provider Handoff Packet

When a lane changes provider or runtime instance, the repository handoff must
contain:

```text
work_item_id
lane_id
review_round (if applicable)
role_and_authority
capability_and_reasoning_demand
provider_fact_sheet_and_routing_policy
governance_baseline_and_effective_boundary
previous_provider_model_runtime (provenance only)
replacement_reason
replacement_decision_authority
frozen_baseline
scope_and_non_goals
read_write_boundary
completed_outputs
open_findings_and_residuals
review_conclusion
evidence_references_and_exact_validation
data_classification_and_redaction
approved_provider_and_environment
permission_and_sandbox_delta
secret_and_tool_policy
pending_external_side_effects
unknowns_and_stop_conditions
next_legal_action_and_handoff_target
packet_version_generated_at_digest
canonical_record_pointer
```

The receiving AI revalidates volatile facts against the frozen baseline. It
does not treat the prior provider's summary, model strength or claimed pass as
authority.

## Provider Facts And Routing Policy

Provider facts and routing sufficiency are different records.

A provider fact sheet records:

- provider, tool/client, account/environment scope, source and `verified_at`;
- currently available models and execution profiles;
- per-model supported efforts, default/ordering and runtime effort mutability;
- subagent, concurrency, continuation, steering and per-agent model-selection;
- permission/sandbox inheritance, data/tool boundaries and usage observability;
- revalidation triggers.

A routing policy records:

- owning Architecture/Domain authority and independent review reference;
- the fact-sheet version and validity period it consumes;
- mappings from `C0/C1/C2 + E0/E1/E2/E3` to exact supported model/effort pairs;
- escalation, fallback and `UNKNOWN` stop behavior.

Runtime self-description may be provider-fact input, but it cannot approve its
own routing sufficiency.

### Codex Adapter Example

Provider facts verified: `2026-09-01 Asia/Shanghai` against the official Codex
models and subagent documentation. The sources establish the current Sol,
Terra and Luna positioning, configurable subagent model/effort, and the rule to
use the lowest sufficient effort. They do not establish one universal effort
set for every model/client/account. Exact per-model support remains a fact-sheet
field discovered in the target runtime. Revalidate on catalog, client, account,
effort or subagent-contract change. Sources:
<https://learn.chatgpt.com/docs/models> and
<https://learn.chatgpt.com/docs/agent-configuration/subagents>.

The current intended mapping is:

| Portable requirement | Codex routing-policy intent |
|---|---|
| `C0 + E0/E1` | Luna for clear, repeatable work; low/medium only when the target-runtime fact sheet supports it |
| `C1 + E1` | Terra medium/default for normal implementation, testing or bounded re-review when supported |
| `C1/C2 + E2` | Terra high or Sol medium/high according to consequence and current support |
| `C2 + E3` | Sol at the lowest fact-sheet-supported exceptional effort that is justified; otherwise another verified provider or Human stop |
| `H human` | No model/effort mapping; stop for the owning human Gate |

The adapter may choose a stronger model when the lower mapping cannot satisfy
the lane. It should not create subagents merely because cheaper models exist.

### Grok Build Adapter Boundary

Current model/profile mapping: `UNKNOWN` pending verification against current
official provider evidence. The portable design does not guess Grok Build model
names or feature parity. The adapter must discover and date-stamp the available
profiles and per-model efforts, then an authorized routing owner maps them to
portable requirements. No `C0/C1/C2` lane may start from this adapter while the
mapping remains `UNKNOWN`.

### Generic Adapter

Any capable AI may operate KOS by reading the repository entrypoints and using
an auditable, dated provider fact sheet plus an owner-approved routing policy.
Multi-agent support is optional for execution lanes. Independent review still
requires a distinct runtime that did not edit the implementation; a single
runtime cannot obtain independence by changing role labels in a record.

## Source Ownership And Compatibility

Recommended ownership for a later implementation:

| Concern | Proposed owner |
|---|---|
| Frozen authority/lifecycle | Existing KOS 2.0 core; unchanged |
| Portable orchestration obligations | New optional KOS operations document |
| Optional Orchestration Plan | New optional ops Source of Truth; adopter templates link to it only after opt-in |
| Runtime workflow/handoff | Generic playbooks/templates |
| Provider facts | Adapter maintainer with dated primary sources |
| Routing sufficiency | Named Architecture/Domain owner plus independent review |
| Machine validation | Optional later KOS 2.2 schema-minor proposal only after value is proven |
| Project-specific concurrency/budget | Adopting project Profile or namespaced extension |

The first implementation Source of Truth is a new human-readable, optional ops
document. `core/assignment-policy.md` remains unchanged. Adopter templates may
link an optional section only after opt-in. If a proposal requires new core
fields or changes existing duties, this Assignment stops for a major/core
Product Decision. Strict validator failures remain out of scope until pilots
prove stable vocabulary and a later schema-minor impact review authorizes them.

## Safe Degradation Matrix

| Missing provider capability | Required behavior |
|---|---|
| No subagents | Execute non-review lanes sequentially; independent review must hand off to a distinct runtime/provider or Human stop |
| No continuation | Replace runtime instance in the same lane with explicit handoff |
| No per-agent model selection | Use a model satisfying the highest active requirement or run lanes separately; do not reduce reviewer capability or independence |
| No in-runtime effort change | Continue at the existing sufficient effort, or use authorized replacement; do not replace only to save cost when continuity is more important |
| No usage telemetry | Record transparent operational proxies; do not invent token savings |
| No read-only reviewer mode | Use a distinct runtime constrained by Assignment; if no-edit independence cannot be shown, hand off or Human stop |
| Mapping missing/stale/unapproved | Keep `UNKNOWN`; owner refreshes and approves it before lane start |
| Provider/environment not approved for the data | Redact within policy or Human stop; never use ordinary fallback |
| Required capability unavailable | Stop or hand off to an approved verified provider/Human dependency |
| Active-Assignment migration unsupported or undecided | Keep the recorded baseline pinned or stop; never silently apply the new project default |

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
5. **Kit integration:** independently review the exact implementation commit.
   If core is unchanged and the feature is optional, prospective and not
   strict, it is a compatible `minor` candidate. A core/lifecycle/existing-duty
   change is `major` and requires a new authorization.
6. **Release:** publish an auditable Kit Release only after authorization.
7. **Adoption:** each project uses the existing Upgrade Review to choose
   `Adopted`, `Deferred` or `Not applicable`. An Upgrade Assignment is required
   only for actual migration, required enforcement, project governance change
   or a project-specific policy that requires it. New Assignments may use the
   adopted default; every existing Active Assignment remains pinned unless its
   own checkpointed opt-in migration is authorized. Concurrent mutable work
   uses an isolated worktree. No automatic bulk migration.
8. **Optional enforcement:** consider schema-minor validation only after pilot
   evidence shows stable vocabulary and useful failure detection.

## Acceptance Scenarios For A Later Implementation

1. A zero-context AI can classify a lane and find the required authority,
   capability, baseline, evidence and next action without model-specific KOS
   core text.
2. Codex selects a verified model and the lowest supported effort satisfying
   `C* + E*`; same-named efforts on different models are not assumed equal.
3. A Grok Build executor hands a failed finding back to the same logical Codex
   Quality lane; the next review round preserves the finding ID and residual.
4. A completed reviewer thread receives follow-up work when supported instead
   of causing an unnecessary new runtime instance.
5. Reviewer implementation edits trigger replacement before the next pass.
6. A provider without subagents executes non-review work sequentially, but
   stops or hands off when it cannot create an independent reviewer runtime.
7. A same-lane baseline change increments the review round; no-continuation
   replacement inherits every open finding and cannot create a duplicate lane.
8. A missing, stale or unapproved model/effort mapping remains `UNKNOWN` and
   blocks lane start until its named owner resolves it.
9. A provider without per-agent model selection never lowers the active review
   requirement; it uses a sufficient shared model or separates the runs.
10. Without usage telemetry, reports identify sourced proxies and never claim
    token/cost savings as exact measurements.
11. A reviewer edit triggers replacement; a blind second opinion uses an
    isolated sibling lane followed by explicit reconciliation.
12. Two writers requesting overlapping ownership are serialized or stopped;
    release and receiver acknowledgement precede ownership transfer.
13. A cross-provider handoff with unapproved data/provider, elevated sandbox,
    exposed secret/tool or unresolved external side effect stops before transfer.
14. A pass Review without required Evidence references cannot close a Gate.
15. Budget exhaustion, a cheaper mapping or unsupported effort cannot downgrade
    required evidence, independence or Human authority.
16. Publishing or merging a newer upstream Kit Release has no effect on an
    adopter or its running threads until the adopter records an Upgrade Review
    decision of `Adopted` (or a decision expressly authorizing the new
    baseline); a `Deferred` or `Not applicable` record leaves running threads
    and Active Assignments untouched.
17. After project adoption, a new Assignment uses the new default while an
    existing Active Assignment continues under its explicitly pinned baseline.
18. An Active Assignment opts in only after a frozen checkpoint and authorized
    effective boundary; its historical findings and Evidence are preserved and
    any changed baseline receives a new review round.
19. Adoption or migration never mutates a checkout with an overlapping active
    writer; it uses an isolated worktree for checkout-level overlap and stops
    for checkpoint and lease transfer when the overlap is on mutable governance
    records a worktree cannot separate.
20. An absent migration decision, baseline, effective commit or required
    revalidation remains `UNKNOWN` and cannot be inferred from the project
    default, branch merge or provider runtime state.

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

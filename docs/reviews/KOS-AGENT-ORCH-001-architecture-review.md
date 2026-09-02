# Architecture Review: KOS-AGENT-ORCH-001

## Review identity

- Lane: `KOS-AGENT-ORCH-001/architecture`
- Reviewer: independent Codex subagent, GPT-5.6 Sol / high
- Review round: 1
- Reviewed commit: `fbc5afda5395891f4bac35345ae9dcd67022bd99`
- Review date: `2026-09-01 Asia/Shanghai`
- Independence: read-only; no design, implementation, commit or push edits

## Verdict

**Changes requested.** The frozen input preserved explicit KOS 2.0 authority
and lifecycle, but six P1 design gaps block implementation or Human Product
disposition. The Assignment remains `Active / design-only`. Round 2 must
continue this lane against a new frozen baseline and preserve these finding IDs.

## Findings

| ID | Finding | Required disposition |
|---|---|---|
| `AR-KAO-P1-001` | Blind second opinion conflicts with ordinary replacement inheritance, and replacement decision authority is absent | Use an isolated sibling review lane plus reconciliation; name replacement/lane decision authority |
| `AR-KAO-P1-002` | Review conclusion was described as Evidence | Define a baseline-bound Review record that cites but never substitutes for required Evidence |
| `AR-KAO-P1-003` | Adapter mixes provider facts with approval of routing sufficiency | Separate dated provider fact sheets from owner-approved, independently reviewed routing policy; stale/missing mapping remains `UNKNOWN` |
| `AR-KAO-P1-004` | Cross-provider handoff lacks data, environment, permission, secret/tool and external-side-effect admission | Add those fields and Human stop when transfer is not already approved |
| `AR-KAO-P1-005` | Proposed Assignment ownership could modify frozen core policy | Make a new optional ops document the first Source of Truth; keep `core/assignment-policy.md` unchanged |
| `AR-KAO-P1-006` | Version and adopter path do not match existing upgrade governance | Classify optional prospective contract as minor candidate; reserve major/new Assignment for core or project-governance change |

## Non-blocking follow-ups

- Define lane `created`, `split`, `retired` and `reconciled` transitions.
- Version and digest handoff packets and point to their canonical records.
- Cover stale adapters, blind-review isolation, privacy denial, sandbox deltas,
  pending external side effects and hostile/expired handoffs in tabletop tests.

## Non-claims

This review is not Quality, Product, implementation, merge, tag, Release or
adopter-acceptance authority. It does not prove any provider model's quality,
cost or task sufficiency and is not itself KOS Evidence.

## Independent re-review of `66f1422` — Round 2

**Verdict: Changes requested.** The same reviewer lane evaluated exact commit
`66f14226f554bba50a9fc3cda731e3e673852951` read-only.

- Closed: `AR-KAO-P1-002`, `AR-KAO-P1-004`, `AR-KAO-P1-005` and
  `AR-KAO-P1-006`.
- Open, bounded follow-up: `AR-KAO-P1-001` because replacement, sibling-lane
  creation, reconciliation and split/retire authority were not fully separated
  or assigned for every trigger.
- Open, bounded follow-up: `AR-KAO-P1-003` because one routing rule still let a
  fact sheet appear to judge whether an effort satisfied reasoning demand.
- New P2 `AR-KAO-P2-007`: the current Quality requirement used `C1/C2 + E2`
  rather than one minimum capability and did not label its provider provenance
  as design-time observed metadata.

No new P0/P1 was found. This verdict remains historical authority until the
same Architecture lane evaluates the exact bounded follow-up commit.

## Independent re-review of `32f3fd1` — Round 3

**Verdict: Changes requested.** The same reviewer lane evaluated exact commit
`32f3fd1b3b0dc5a683449add641aabe21ac246e6` read-only.

- Closed: `AR-KAO-P1-003` and `AR-KAO-P2-007`.
- Open: `AR-KAO-P1-001` only because replacement authority did not yet cover an
  ADR change or a bounded scope change when replacement is chosen.
- New non-blocking `AR-KAO-P2-008`: Current Status still named Round 2 while the
  Assignment had advanced to Round 3.

No new P0/P1 was found. Product, implementation, merge, version, Release and
adoption authority remain outside this review.

## Independent re-review of `2cb2896` — Round 4

**Verdict: Pass with follow-ups.** The same reviewer lane evaluated exact commit
`2cb28965c33df24fbefa3203f4465888ffb493e4` read-only.

- `AR-KAO-P1-001` is closed. Replacement authority now covers all triggers and
  remains separate from sibling creation, reconciliation and split/retire.
- No Architecture P1 blocker remains and no new finding was introduced.
- `AR-KAO-P2-008` remains a non-blocking status-only follow-up because the
  Assignment Residuals mirror still described Round 2 state.

This conclusion grants no Product, implementation, merge, version, Release or
adoption authority.

## Status-only confirmation of `8bc805c`

**Verdict: Pass.** The same reviewer lane evaluated exact commit
`8bc805cba5ed97bf62a515825a74475fd7d82d4d` read-only.
`AR-KAO-P2-008` is closed, no Architecture P1/P2 finding remains, and no new
finding was introduced. This Pass confirms only the status synchronization and
does not grant Product, implementation, merge, version, Release or adoption
authority.

## Independent re-review of the `6498b64` addendum

**Verdict: Pass with follow-ups.** The governance-baseline and Active-Assignment
migration addendum was reviewed read-only at exact commit
`6498b64da0ac1ee6495c150a77569005440786ed` by a replacement runtime in the same
logical lane (the original Codex runtime exhausted its usage limit mid-review).
Two new non-blocking precision findings were recorded; no P0/P1 blocker was
found, no previously closed finding regressed and no frozen core file was
modified.

- `AR-KAO-P2-009` — `current_project_default` is a time-relative label with no
  rule resolving it to a frozen baseline or transitioning it to `pinned` when a
  project later adopts a newer Release while the Assignment remains Active;
  read literally it could track the live default and reintroduce the silent
  drift the addendum forbids.
- `AR-KAO-P2-010` — migration rule 4's "authorized Upgrade Decision" overloads
  the `Adopted` / `Deferred` / `Not applicable` three-way disposition that
  `upgrade-governance` reserves for per-release records, risking a reader
  conflating "records `Adopted`" with "authorizes migration of Active
  Assignments".

## Independent re-review of the `e1b5f78` remediation — Pass

**Verdict: Pass.** The same reviewer lane evaluated exact commit
`e1b5f78644dc6ca243308913fb739533e25a6f4b` read-only.

- `AR-KAO-P2-009` is closed: the mode is now a creation-time shorthand resolved
  once to a concrete `kit_release` + `effective_from` that never follows later
  adoption; an Assignment still Active across a newer Release adoption must be
  re-recorded as `pinned` or moved only through checkpointed `opt_in_migration`.
- `AR-KAO-P2-010` is closed: rule 4 now names an explicit assignment-migration
  decision (pointed to by `upgrade_decision`) and states that a project-level
  `Adopted` disposition authorizes only new Assignments and never by itself
  migrates an Active Assignment.
- No new finding was introduced. The remediation changes only the design
  document; no `core/` file was modified.

A non-blocking wording observation (no ID) remains: rule 7 derives a
pre-existing Active Assignment's initial baseline from "its creation" or "its
most recent frozen review round" without stating precedence if the two ever
diverge; divergence would in practice require a prior opt-in migration that
already produced an explicit pin, so this is polish only and not a drift hazard.

This Pass grants no Product, implementation, merge, version, Release or adoption
authority.

## Independent re-review of the implementation — `fde2004`

**Verdict: Pass with follow-ups.** The same reviewer lane evaluated the exact
implementation range `a9998f5..fde2004` (optional ops contract, adopting-project
template, executor evidence, Assignment/PD sync and registry notes) read-only.
The ops document, template and evidence are plain human-readable Markdown with
no `kos-record` envelope; frozen `core/`, schema and validator paths are
untouched; VERSION stays `0.5.0`; and the load-bearing design semantics
(capability/reasoning vocabulary, routing rules, review-lane continuity,
replacement/blind-review authority, single-writer lease, governance-baseline and
migration rules 1–8, degradation matrix, handoff packet fields, staged adoption,
dated/sourced provider facts with Grok Build `UNKNOWN`) are transcribed
faithfully.

- `AR-KAO-P2-011` — the Assignment's own governance-baseline note labelled this
  existing Active Assignment's mode `current_project_default`; under the now-
  codified semantics that is a creation-time shorthand for new Assignments only,
  so an existing Active Assignment must be re-recorded as `pinned`.

Non-blocking follow-ups: the Assignment `Environment Executor` attribution still
named the original Codex runtime (resolved in the remediation below); and
because the ops document is now the live Source of Truth while the design
document is near-duplicate English prose, treat the design as the frozen
authorization/baseline record and route future changes through the ops document
plus one review lane to prevent two-source drift.

## Independent re-review of the `f4a77b7` remediation — Pass

**Verdict: Pass.** The same reviewer lane evaluated exact commit
`f4a77b7960eb62b456e1aec5d0a6a304d0560baf` read-only.

- `AR-KAO-P2-011` is closed: the Assignment re-records the existing Active
  Assignment as `pinned` to design-close baseline `a9998f5` and states
  `current_project_default` is a creation-time shorthand for new Assignments
  only.
- The stale `Environment Executor` attribution and the missing ops-to-template
  pointer were also resolved; the evidence wording now presents independent
  review of the implementation commit as an open Gate rather than already
  recorded.
- No new finding was introduced. The diff touches only the Assignment, evidence
  and ops documents; no `core/`, schema, validator or test path changed.

This Pass grants no Product, merge, version, Release or adoption authority.

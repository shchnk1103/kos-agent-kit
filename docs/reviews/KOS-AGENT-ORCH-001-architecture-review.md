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

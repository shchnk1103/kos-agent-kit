# Product Decision: KOS-PORTABLE-OPS-001 — 首批可移植运行合同

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Accepted — implementation Assignment authorized; merge and Release remain separate |
| Current phase | Implement the bounded optional contracts and obtain independent reviews |
| Material non-claims | 不改 KOS 2.0 core、schema、validator 或 `required`；不迁移 adopter |
| Next | Executor implements the named contracts in `KOS-PORTABLE-OPS-001` |

---

## Authority

- Product Approver: Human Product Owner acting as Product Lead
- Decision source: current Codex session, `2026-09-09 Asia/Shanghai`
- Accepted input: [`KOS-EVOLUTION-001`](../assignments/KOS-EVOLUTION-001.md)
  and its final independent Architecture / Quality reviews.
- Assignment: [`KOS-PORTABLE-OPS-001`](../assignments/KOS-PORTABLE-OPS-001.md)

## Decision

Authorize one bounded implementation Assignment for these additive, optional
Kit contracts: E-01 evidence observation statement; A-01 authorization frontier;
B-01 concise approval briefing; P-01 candidate-delivery facts; and D-01 final
documentation validation.

The executor may modify the contracts' documented owners, their human-readable
templates, and focused fixtures/checks required to prove the documented rules.
The implementation must preserve the final design's fail-closed behavior and
must complete independent Architecture and Quality review before any merge
request.

## Boundaries

### In scope

- E-01, A-01, B-01, P-01 and D-01 exactly as frozen in the reviewed proposal;
- their named `ops/` documents and documentation templates;
- positive/negative fixtures or focused checks for the approved validation rows;
- adoption and compatibility wording for new Assignments only.

### Out of scope

- H-02 observation-readiness/privacy extension and W-01 Proposed Work Package;
- KOS 2.0 authority/lifecycle changes, schema, validator or `required` changes;
- automatic authorization, lifecycle transition, Gate closure or adopter migration;
- adopter repository edits, merge, tag, publish or Release.

## Product Gate

This decision authorizes only the bounded implementation and its independent
review. A merge request, merge, version selection, tag and Release each require
separate authority.

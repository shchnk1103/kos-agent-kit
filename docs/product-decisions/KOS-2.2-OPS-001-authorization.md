# Product Decision: KOS-2.2-OPS-001 — Operational Reliability

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Accepted — merge authorized |
| Current phase | Integrate merged H-01 changes, revalidate the combined commit, then merge PR #3 |
| Material non-claims | KOS 2.0 remains frozen; no adopting project is upgraded automatically; no tag or Release is authorized |
| Next | Independent integration review, then the already-authorized merge |

---

## Authority

- Product Approver: Human Product Owner acting as Product Lead
- Decision source: active Codex task, `2026-08-25 Asia/Shanghai`
- Accepted input: the preceding KOS retrospective and its prioritized general
  and Universe Keyboard-specific recommendations
- Assignment: [`KOS-2.2-OPS-001`](../assignments/KOS-2.2-OPS-001.md)

## Decision

Authorize a compatible operational-reliability package above the frozen KOS 2.0
kernel. The package may add machine-readable record envelopes, explicit Gate,
Evidence and Authorization receipts, Work Item types, consistency validation,
review-finding and human-test templates, and project-profile extension points.

The implementation must remain Git-native and human-readable. Automation may
detect defects and generate non-authoritative summaries, but it may not select
assignees, approve Gates, consume ambiguous authority or rewrite adopting
projects without their own Upgrade Decision.

## Boundaries

### In scope

- additive KOS 2.2 operational contract;
- versioned, machine-readable record-envelope schema;
- read-only validator and fixtures/tests;
- templates for Assignment, Gate, Evidence, Authorization, Review Finding,
  Human Test Packet and Handoff Snapshot;
- project-profile parameters for evidence environments and project-specific
  claims;
- upgrade/adoption documentation and a Universe Keyboard project-profile
  follow-up handoff.

### Out of scope

- rewriting KOS 2.0 frozen principles or authority boundaries;
- automatic lifecycle transitions, approvals, merges or releases;
- a hosted database, dashboard service or mandatory external dependency;
- bulk migration of adopting repositories;
- silently changing an existing project's Product, Architecture or Quality
  conclusions;
- merging Universe Keyboard PR #83.

## Product Gate

Implementation and independent review may produce a reviewable PR. Merge and
release of a new Kit version remain separate Human Product decisions.

`2026-08-26`：Human Product Owner accepted the reviewed PR and authorized its
merge. This decision does not authorize a Git tag, GitHub Release or automatic
adopting-project migration.

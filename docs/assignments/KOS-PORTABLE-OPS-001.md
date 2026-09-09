# Assignment: KOS-PORTABLE-OPS-001 — 首批可移植运行合同实施

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Reviewed |
| Current Phase | Final frozen implementation passed independent Architecture and Quality review |
| Material non-claims | 不实施 H-02/W-01；不改 core、schema、validator、`required`、adopter 或发布状态；审阅通过不授权发布 |
| Next handoff / decision | Human Product decides whether to authorize a local commit, then separately considers merge/version/tag/Release |
| Residuals | Version, merge, tag, Release and adopter adoption remain separate decisions |

---

## Authority

- Assignment Authority: Human Product Owner acting as Product Lead
- Decision Source / Date: current Codex session, `2026-09-09 Asia/Shanghai`; see
  [`PD-KOS-PORTABLE-OPS-001`](../product-decisions/KOS-PORTABLE-OPS-001-authorization.md).
- Product Approver: Human Product Owner acting as Product Lead

## Boundary

- Scope: implement E-01, A-01, B-01, P-01 and D-01 exactly as defined by the
  final reviewed [`KOS-EVOLUTION-001 proposal`](../design/kos-evolution-portable-ops-proposal.md).
  Update only their named `ops/` owners, relevant documentation templates and
  focused positive/negative validation fixtures or checks.
- Non-goals: H-02; W-01; KOS 2.0 core/lifecycle changes; schema/validator or
  `required` changes; new Gate or automatic authority; Active Assignment or
  adopter migration; adopter repository edits; merge, tag, publish or Release.
- Required Inputs: Kit baseline `v0.7.0`
  (`f7f4dad6750b59dc827c1366fcd276447b2820b2`); the accepted Product Decision;
  `KOS-EVOLUTION-001`; `core/assignment-policy.md`; `core/upgrade-governance.md`;
  `ops/kos-2.1-operational-maturity.md`; `ops/agent-execution.md`;
  `templates/docs/HANDOFF.md`; and the proposal validation matrix.

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: current Codex root agent, sole writer in isolated worktree
  `codex/kos-evolution-001`
- Environment Executor: current Codex root agent — local documentation and
  fixture/check execution only
- Human Dependency: Human Product Owner — independent-review disposition,
  merge, version, tag and Release decisions
- Architecture Reviewer: independent runtime `/root/kos_portable_ops_architecture_review`,
  logical lane `KOS-PORTABLE-OPS-001/architecture`, read-only and not an implementation writer
- Quality Reviewer: independent runtime `/root/kos_portable_ops_quality_review`, logical lane
  `KOS-PORTABLE-OPS-001/quality`, read-only and not an implementation writer

## Gates and Handoff

- Entry Criteria: accepted Product Decision; fixed v0.7.0 baseline; complete
  file-level plan; isolated worktree; E-01/A-01/B-01/P-01/D-01 validation rows
  mapped to concrete checks; no required role or input `UNKNOWN`.
- Exit Criteria: each approved contract has exactly one Kit owner and a clear
  adopter fact boundary; templates remain human-readable; positive and negative
  checks cover every approved matrix row; `tests/run.sh`, documentation checks,
  and independent Architecture/Quality reviews pass; residuals are explicit.
- Stop Conditions: scope touches H-02/W-01, KOS 2.0, schema/validator/`required`,
  project-specific privacy/CI policy, automatic authority/migration, or any
  merge/tag/Release/adopter action; required reviewer independence is absent.
- Handoff Target: Architecture Reviewer, then Quality Reviewer, then Human
  Product Owner.
- Required Handoff Content: frozen commit or complete tree digest; owner/file map; contract-to-template
  map; concrete validation evidence; reviewer findings/dispositions; compatibility
  note; residuals and unconsumed decisions.
- Revalidation Trigger: approved contract scope, authority/lifecycle semantics,
  file ownership, validation semantics, reviewer independence, baseline or
  intended release scope changes.

## Planned slices

1. Freeze the file-level owner/template/check map and enter Ready.
2. Implement E-01 and A-01/B-01 contracts plus their positive/negative checks.
3. Implement P-01/D-01 handoff contract plus its positive/negative checks.
4. Run focused and repository checks; enter Completed only after executor evidence.
5. Independent Architecture and Quality review; Product decides any merge/version
   path separately.

## Frozen implementation map

| Contract | Kit owner | Template / implementation surface | Focused validation |
|---|---|---|---|
| E-01 | `ops/kos-2.1-operational-maturity.md` | `templates/docs/evidence/_template.md` | comparable conflict and `not-run` example |
| A-01 | `ops/kos-2.1-operational-maturity.md` | `templates/docs/assignments/_template.md`, `templates/docs/authorizations/_template.md` | complete receipt chain and fail-closed negatives |
| B-01 | `ops/agent-execution.md` | Assignment approval-briefing section | exact action/scope/effect/source/exclusions example |
| P-01 | `templates/docs/HANDOFF.md` | candidate/CI facts section | same-head and non-covering examples |
| D-01 | `templates/docs/HANDOFF.md` | documentation-validation receipt section | final-content receipt and broken-link negative |

## History

- `2026-09-09 Asia/Shanghai`: Human Product Owner approved the first bounded
  implementation Assignment with E-01, A-01/B-01, P-01 and D-01. This created
  the Assignment only; Entry/Ready, implementation review, merge, tag and
  Release remain separate lifecycle steps.
- `2026-09-09 Asia/Shanghai`: Executor completed the file-level map and Entry
  check with no required input or role `UNKNOWN`. Assignment entered `Ready`;
  implementation remains limited to the frozen map and has not yet started.
- `2026-09-09 Asia/Shanghai`: Executor entered `Active` and began the bounded
  documentation/template implementation. No schema, validator, adopter or
  release surface is in scope.
- `2026-09-09 Asia/Shanghai`: Implementation reviewers are bound to the named,
  read-only independent runtimes above. A complete tree digest may freeze this
  local candidate; it does not authorize commit, merge or Release.
- `2026-09-09 Asia/Shanghai`: Final frozen candidate
  `316069ac31e8f8fe10647d74576903d3841885c84685a944dde714cc30772861`
  passed independent Architecture and Quality review with P0=0/P1=0/P2=0.
  Assignment entered `Reviewed`; see the linked review records. Commit, merge,
  version, tag, Release and adopter adoption remain separate decisions.

## Review records

- [Architecture review](../reviews/KOS-PORTABLE-OPS-001-architecture-review.md)
- [Quality review](../reviews/KOS-PORTABLE-OPS-001-quality-review.md)

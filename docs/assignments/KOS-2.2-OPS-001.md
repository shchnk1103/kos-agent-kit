# Assignment: KOS-2.2-OPS-001 — Operational Reliability

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Reviewed |
| Current Phase | PR #3 merged; Human Product Owner authorized Kit `v0.5.0` tag and GitHub Release |
| Material non-claims | No KOS 2.0 rewrite; no adopting-project migration; no automatic authority or Gate closure |
| Next handoff / decision | Publish `v0.5.0`; project adoption remains a separate Upgrade Assignment |
| Residuals | No P0/P1 at reviewed integration commit `841d3ae`; status-only closure commit does not change reviewed semantics |

---

## Authority

- Assignment Authority: Product Lead
- Decision Source / Date: active Codex task, `2026-08-25 Asia/Shanghai`
- Product Approver: Human Product Owner acting as Product Lead
- Product Decision:
  [`PD-KOS-2.2-OPS-001`](../product-decisions/KOS-2.2-OPS-001-authorization.md)

## Boundary

- Scope: design, implement, validate and independently review the additive KOS
  2.2 operational-reliability package described by the Product Decision.
- Non-goals: frozen-kernel changes; automatic decisions or lifecycle mutation;
  adopting-project migration; hosted services; Universe Keyboard product code;
  merge or release.
- Required Inputs: KOS 2.0 core, KOS 2.1 operations, Assignment Policy,
  Upgrade Governance, Project Profile schema, existing validator/templates and
  the accepted retrospective.

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: current Codex root agent
- Environment Executor: current Codex root agent — local schema, fixture and
  shell-validator execution only
- Human Dependency: Human Product Owner — Product Gate, merge and release
- Architecture Reviewer: independent existing subagent `architecture_review`
  (Hilbert), design/read-only review; no implementation edits
- Quality Reviewer: independent existing subagent `quality_review` (Galileo),
  implementation/schema/validator review and independent test execution; no
  implementation edits

## Gates

- Entry Criteria: Product Decision recorded; scope and roles complete; design
  identifies single sources, compatibility boundary and false-authority risks.
- Exit Criteria:
  - additive 2.2 contract and schemas are internally consistent;
  - validator catches lifecycle/UNKNOWN/reference/evidence/gate drift without
    claiming semantic approval;
  - positive and negative fixtures exercise every enforced rule;
  - templates remain readable without tooling;
  - upgrade guidance requires per-project review rather than auto-adoption;
  - Architecture and Quality findings have explicit dispositions;
  - documentation, shell and fixture tests pass.
- Stop Conditions: any design weakens Product/Architecture/Quality authority;
  a validator writes project state; compatibility requires changing frozen 2.0;
  a required reviewer loses independence; or implementation expands into an
  adopting project without a separate project Assignment.

## Handoff

- Handoff Target: Architecture Reviewer, then Quality Reviewer, then Human
  Product Owner for Product Gate.
- Required Handoff Content: reviewed commit, schema/contract map, validator
  rules, fixture results, compatibility notes, residual ledger and adoption
  impact.
- Revalidation Trigger: scope, schema version, lifecycle/authority semantics,
  validator write behavior, reviewer independence or release target changes.

## Planned slices

1. Contract and record model.
2. Read-only validator with fixtures.
3. Templates and project-profile extension.
4. Independent implementation review and adoption handoff.

## History

- `2026-08-25`: Product Lead accepted the retrospective recommendations and
  authorized optimization of the independent KOS system. Assignment entered
  `Ready`; implementation remains behind Architecture review.
- `2026-08-25`: independent Architecture review returned `Pass with
  conditions`. P0 findings require one canonical field owner, non-authorizing
  receipts, closed Gate authority transitions and an executable fail-closed
  validator/Profile contract before implementation.
- `2026-08-25`: Architecture re-review closed `AR-KOS22-P0-01…04` at the
  design-contract layer and authorized Slices 1–3. Lifecycle entered `Active`;
  implementation, Quality, Product, merge and release Gates remain open.
- `2026-08-25`: Executor completed the additive ops contract, schemas,
  validator, fixtures, templates and adoption guidance. Thirteen local tests,
  shell syntax, Python compile and diff checks pass. Lifecycle entered
  `Completed`; this is not independent Quality or Product acceptance.
- `2026-08-25`: independent Quality review of `7f63a5b` returned `Fail` despite
  13/13 existing tests passing. Three P0 false-green classes and typed/schema
  P1 gaps reopened lifecycle to `Active` for bounded remediation.
- `2026-08-25`: bounded remediation added typed payload checks, resource/symlink
  defenses, Gate/Evidence/Decision/finding relationship enforcement and nine
  attack-oriented regressions. Executor suite is 22/22 green; lifecycle remains
  `Active` pending exact-commit independent Quality re-review.
- `2026-08-25`: independent re-review of `b86c8b1` remained `Fail`: three Gate
  composition attacks and multiple authority/parity P1 paths were still false
  green. Second bounded remediation adds aggregate Evidence satisfaction,
  contradiction checks, non-empty terminal Gate inputs, typed Profile failure,
  future-time rejection, semantic substitution/finding/debt/supersession
  bindings and record-type Schema conditions. Executor suite reached 33/33
  before re-review.
- `2026-08-25`: re-review of `973d33e` found that duplicate finding IDs and an
  arbitrary `fix_commit` could still support a Gate, plus unbounded Profile
  extension depth. The bounded fix requires unique IDs, binds `fix_commit` to a
  Review commit frozen input and applies Profile depth limits. Executor suite is
  38/38 green after independent re-review references, iterative depth handling,
  Assignment-declared authorization actions and supersession-cycle checks; a
  new frozen-commit re-review is required.
- `2026-08-25`: independent re-review of `b36f326` kept Quality at `Fail`
  because two or more Reviews could cyclically attest each other; empty
  supersession and open-ended disposition vocabulary also drifted from Schema.
  The fourth remediation rejects two/three-node re-review cycles, stabilizes
  malformed supersession diagnostics and closes the M-03 vocabulary. Executor
  suite is 41/41 green; a new exact-commit re-review is required.
- `2026-08-25`: independent re-review of `5b8497d` found no new P0 but kept
  Quality at `Fail`: legal 1100-node parent/re-review chains exhausted recursive
  DFS and broke JSON output below configured limits. Both graphs now share an
  iterative explicit-stack detector; 1100-node acyclic and closed-cycle cases
  pass with stable results. Executor suite is 43/43 green; exact-commit review
  remains required.
- `2026-08-25`: independent Quality re-review of exact commit `5e65812` returned
  `Pass`: 43/43 repository tests, 1100-node parent/re-review chains, branch and
  multi-cycle graphs, and all historical negative cases were independently
  verified. Lifecycle entered `Reviewed`; Product, merge, release and adopting-
  project Gates remain open.
- `2026-08-26`: Human Product Owner accepted the reviewed PR and explicitly
  authorized merge. After PR #2 merged, Executor integrated its H-01 validator,
  templates and adoption boundaries into PR #3 without authorizing a tag,
  Release or adopting-project migration. The combined commit requires exact-
  commit Architecture and Quality re-review before merge.
- `2026-08-26`: Architecture passed combined commit `159e207`, but independent
  Quality found a wrapper false-negative: v2 `legacy_yaml_policy: ignored`
  still triggered the legacy YAML placeholder scan. The bounded integration
  fix limits legacy content checks to legacy-only routing, adds an executable
  ignored-YAML wrapper regression and labels the older evidence Open Gates as
  a historical handoff snapshot. Exact-commit re-review remains required.
- `2026-08-26`: independent Architecture and Quality reviewers both returned
  `Pass` for exact integration commit
  `841d3aeff442caeaada9e741c65004b289206092`, with P0=0 and P1=0. The
  remaining action is the already-authorized PR #3 merge only.
- `2026-08-26`: PR #3 merged as `82d964e`. Tag, GitHub Release and adopting-
  project migration remained unauthorized.
- `2026-08-27`: Human Product Owner authorized publishing Kit `v0.5.0`.
  Executor suite `tests/run.sh` passed (H-01 fixtures + 44 Python tests).
  Adopting-project migration remains a separate Assignment.

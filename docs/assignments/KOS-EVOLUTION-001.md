# Assignment: KOS-EVOLUTION-001 — 将复盘建议评审为可移植 KOS Kit 升级候选

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Reviewed |
| Current Phase | Human Product selected the first bounded implementation scope; design handoff complete |
| Material non-claims | 设计审阅不替代实施审阅；H-02/W-01、KOS 2.0 core、schema、validator、版本、tag、Release 与 adopter 均未采纳 |
| Next handoff / decision | [`KOS-PORTABLE-OPS-001`](KOS-PORTABLE-OPS-001.md) performs the separately authorized implementation |
| Residuals | Universe Keyboard-specific observability, RIME privacy and CI implementation remain outside this upstream Assignment |

---

## Authority

- Assignment Authority / Product Approver: Human Product Owner acting as Product Lead.
- Decision Source / Date: current Codex session, `2026-09-09 Asia/Shanghai`; Human Product Owner explicitly approved establishing a new upstream KOS Kit Upgrade Assignment.

## Boundary

- Scope: assess the portable portions of `KOS-SUG-01` through `KOS-SUG-10` against Kit `v0.7.0`; produce a decision-ready, optional-ops upgrade design that separates generic contracts from adopter-specific extensions and specifies compatibility, migration, validation and release implications.
- Candidate portable topics: evidence result/outcome presentation; authorization-frontier presentation; candidate-delivery publication facts; Proposed work-package handoff; the generic portion of minimal diagnostic-data requests; final documentation/link validation in the handoff lifecycle; and a concise approval-request briefing that identifies the exact action currently awaiting Human decision.
- Non-goals: adopt any proposal; create a new approval Gate, duplicate an approval already granted, or use a briefing as authority by itself; change frozen KOS 2.0 authority/lifecycle rules; modify schemas or validators; prescribe RIME event names, project privacy fields, project CI implementations or device UX; migrate active adopter Assignments; enable `required`; merge, tag, publish or release the Kit; edit any adopter repository.
- Repository Change Types: design/Contract proposal and Documentation only until a later explicit implementation authorization.
- Required Inputs: Kit `v0.7.0` (`f7f4dad6750b59dc827c1366fcd276447b2820b2`); `core/kos-2.0-spec.md`; `core/assignment-policy.md`; `core/documentation-governance.md`; `core/upgrade-governance.md`; `ops/kos-2.1-operational-maturity.md`; `ops/human-operated-evidence-gate.md`; `ops/kos-2.2-operational-reliability.md`; relevant templates; and the originating Universe Keyboard proposal as non-authoritative input.

### KOS-SUG-10 candidate: concise approval-request briefing

Design work must assess a portable, presentation-only contract for requests that
actually need a Human decision. The prompt should briefly name: the exact action
being approved, its bounded target/scope, any immediate external or irreversible
effect, the governing Assignment/Decision, and what remains excluded. It must
not create a new Gate, substitute for the governing record, disclose sensitive
data, or re-request an authorization that remains valid.

## Assignment

- Domain Owner: Architecture & Knowledge Steward.
- Executor: current Codex executor, working only in isolated worktree `codex/kos-evolution-001`.
- Environment Executor: Not Applicable — this Assigned slice creates a repository governance record only; no device, account, release or external environment operation is authorized.
- Human Dependency: Human Product Owner — design-only authorization issued; any later implementation, merge, tag or Release requires separate explicit authority.
- Architecture Reviewer: independent logical lane `KOS-EVOLUTION-001/architecture`, served by subagent `/root/kos_evolution_architecture_review`; read-only and not involved in design edits.
- Quality Reviewer: independent logical lane `KOS-EVOLUTION-001/quality`, served by subagent `/root/kos_evolution_quality_review`; read-only and not involved in design edits.

### Review-lane execution metadata

The optional orchestration contract is used only to preserve review independence
for this Assignment; it does not create a project routing policy or authority.

| Lane | Requirement | Runtime provenance | Boundary / fallback |
|---|---|---|---|
| Executor | `C1 + E1` | current Codex executor; provider/model/effort are not asserted as project facts | Single writer in this isolated worktree |
| Architecture | `C2 + E2` | `/root/kos_evolution_architecture_review`; provider/model/effort unavailable to this record | Read-only; if unavailable, preserve the review gap or bind a new independent runtime |
| Quality | `C2 + E2` | `/root/kos_evolution_quality_review`; provider/model/effort unavailable to this record | Read-only; if unavailable, preserve the review gap or bind a new independent runtime |

Capability requirements and runtime provenance do not grant Product, Architecture,
Quality, merge or Release authority.

## Gates and Handoff

- Entry: this Assignment exists; Kit `v0.7.0` baseline is fixed; the executor uses an isolated worktree; no adopter repository is modified.
- Exit: a Source-of-Truth and field-ownership map; explicit generic/project split; compatibility and migration rules; non-goals; validation matrix; independent Architecture and Quality conclusions; and a Human Product disposition selecting whether any bounded implementation may start.
- Stop: a proposal requires KOS 2.0 core or lifecycle changes; treats a project-specific data policy as portable; introduces automatic authority, adopter migration or `required`; lacks independent review; or expands into implementation, merge, tag or Release without separate authority.
- Handoff Target: assigned Architecture Reviewer, then assigned Quality Reviewer, then Human Product Owner.
- Required Handoff Content: frozen baseline, source map, proposed contracts, rejected/unknown alternatives, compatibility/migration impact, validation plan, review findings and unconsumed decisions.
- Revalidation Trigger: upstream baseline changes; a proposal changes authority/lifecycle/schema/validator semantics; adopter evidence changes the generic/project split; or the intended release scope changes.

## Planned slices

1. Human Product Owner authorized design-only work and independent reviewer bindings on `2026-09-09 Asia/Shanghai`.
2. Executor writes a decision-ready portable design; no Kit contract is changed.
3. Independent Architecture review checks authority, Source-of-Truth ownership and adopter compatibility.
4. Independent Quality review checks verifiability, false-positive risk and migration safety.
5. Human Product Owner selects a bounded implementation scope and versioning path, or defers/rejects candidates.
6. Only after a separate implementation authorization: implement, validate, re-review, then request a separate merge/tag/Release decision.

## History

- `2026-09-09 Asia/Shanghai`: Established by explicit Human Product Owner approval. No design, implementation, reviewer conclusion, merge, tag or Release authority was granted by establishment alone.
- `2026-09-09 Asia/Shanghai`: Human Product Owner authorized the design-only slice and independent reviewer bindings. The executor may author the proposal; the two named reviewer lanes remain read-only and independent. Implementation, merge, tag and Release remain unauthorized.
- `2026-09-09 Asia/Shanghai`: Both independent lanes reviewed the frozen proposal input and returned `Changes requested` with no P0. The executor may perform bounded design remediation only; see the review records before any re-review.
- `2026-09-09 Asia/Shanghai`: Both same-lane re-reviews closed the first remediation set but returned `Changes requested` for upgrade-governance disposition and authorization-record compatibility. The executor may perform only the documented final design remediation before another same-lane re-review.
- `2026-09-09 Asia/Shanghai`: Architecture re-review passed. Quality re-review returned one P1 requiring complete Assignment-to-Authorization receipt resolution. The executor may add only the specified fail-closed mapping and validation negatives before re-review; all implementation remains unauthorized.
- `2026-09-09 Asia/Shanghai`: Quality final re-review passed. Architecture final re-review returned a Decision-validity P1 and CI-classification P2. The executor may add only the specified fail-closed status set, source resolution and total classifier before an Architecture re-review; all implementation remains unauthorized.
- `2026-09-09 Asia/Shanghai`: Both independent lanes passed the same final frozen design input: Assignment SHA-256 `47fcebaa90725bd1ccc702c4cee4cf8a98deb0dca5e42fe219d9a2f441c7f035`; Proposal SHA-256 `83ab57d20840948520a5dadc99af6f649a7fcd761609b4cf19801273a2d664de`. The Assignment is decision-ready only. Human Product must separately select implementation scope or record deferral/non-adoption.
- `2026-09-09 Asia/Shanghai`: Human Product Owner selected E-01, A-01/B-01,
  P-01 and D-01 for the first bounded implementation Assignment. This design
  Assignment entered `Reviewed`; implementation authority is owned only by
  [`KOS-PORTABLE-OPS-001`](KOS-PORTABLE-OPS-001.md).

## Review records

- [Architecture review](../reviews/KOS-EVOLUTION-001-architecture-review.md)
- [Quality review](../reviews/KOS-EVOLUTION-001-quality-review.md)

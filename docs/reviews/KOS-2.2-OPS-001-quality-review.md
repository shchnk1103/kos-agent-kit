# Quality Review: KOS-2.2-OPS-001

## Review identity

- Reviewer: independent `quality_review` subagent (Galileo)
- Reviewed commit: `7f63a5b5c82f375eac2bd386c7a0306a8b85a0c6`
- Review date: `2026-08-25 Asia/Shanghai`
- Independence: read-only review and independent negative-case execution

## Verdict

**Fail.** Existing tests were 13/13 green, but additional negative cases found
three P0 false-green paths. No Product Gate, merge or release is authorized.

## P0 findings

| ID | Finding | Disposition |
|---|---|---|
| Q-KOS22-P0-01 | A symlinked Markdown record can resolve outside project root and be trusted | `fix` — resolve containment and reject symlink records before read |
| Q-KOS22-P0-02 | Invalidated Evidence plus a rejected Decision can close a Gate | `fix` — typed state/outcome/scope/authority and frozen input/artifact/environment/claim matching |
| Q-KOS22-P0-03 | P0/P1 finding accept can use missing evidence or an unauthorized/self-owned Decision | `fix` — resolve evidence/risk authority/status/scope and prohibit owner self-acceptance |

## P1 implementation findings

- Require same-record status mirror for every non-Assignment record.
- Replace shallow nested schemas/parity with typed payload validation and
  executable negative fixtures.
- Turn malformed typed JSON into stable diagnostics, never an uncaught error.
- Apply file/document/envelope resource limits before expensive reads/parsing.
- Type Evidence artifact bindings and align them with Gate/Review frozen input.
- Bind Review status/conclusion, finding identity/evidence/fix/risk scope.
- Make legacy Profile `ignored` semantics explicit and non-merging.
- Add `docs/authorizations` to the v2 template roots.

## Independent execution

- `PYTHONDONTWRITEBYTECODE=1 bash tests/run.sh`: 13 passed / 0 failed.
- `bash -n scripts/validate-kos.sh tests/run.sh`: pass.
- `git diff --check 7f63a5b^ 7f63a5b`: pass.
- Additional P0 probes: reproduced all three false-green paths.

The existing green suite was insufficient; remediation requires new regression
tests and a frozen-commit independent re-review.

## Remediation handoff status

- Executor remediation is present in the working tree and passes 22/22 local
  tests plus shell syntax, Python compile, JSON parse and diff checks.
- The original **Fail** verdict remains authoritative until an independent
  reviewer evaluates the exact remediation commit.
- This record must not be rewritten to Pass by the Executor. A re-review result
  is appended only from the independent Quality reviewer.

## Independent re-review of `b86c8b1`

**Verdict: Fail.** The reviewer independently confirmed that the original
symlink and finding-risk attacks were closed, but `Q-KOS22-P0-02` remained open
through three composition attacks:

- Evidence could both permit and prohibit a required claim;
- a closed Gate could have empty artifact and frozen-input requirements;
- a pass Review could be the sole support and bypass environment, artifact and
  claim requirements.

The reviewer also reproduced non-object Profile crashes, boolean schema-version
drift, future Evidence, unbounded substitution Authorization, unrelated finding
Evidence, non-open tech debt and unresolved supersession references. The exact
reviewed commit passed 22/22 existing tests, proving that the suite still lacked
the relevant composition cases. Product, merge, release and adoption Gates
remain open.

The Executor is performing a second bounded remediation. Only a later exact-
commit independent re-review may change this Fail verdict.

## Independent re-review of `973d33e`

**Verdict: Fail.** All attacks from the `b86c8b1` review were correctly rejected,
but a new M-03 composition attack remained: duplicate P1 `fix` findings could
claim an arbitrary unreviewed `fix_commit` with only a self-asserted
`rereview_status=closed`, then support a closed Gate. Deep Profile/record
extensions could also bypass the configured depth limit or trigger recursive
failure after a diagnostic.

The bounded follow-up requires unique finding IDs, makes `fix` resolve a
separate pass Review over the same Assignment and fix commit, uses iterative
UNKNOWN traversal, applies depth limits to the Profile, and checks Authorization
supersession cycles. The `973d33e` Fail remains historical authority until the
next exact commit is independently reviewed.

## Independent re-review of `b36f326`

**Verdict: Fail.** Direct self/missing/wrong-input re-review attacks were closed,
and legal independent re-review plus 500-level depth cases behaved correctly.
However, two pass Reviews could still reference each other as re-reviews and
form an A→B→A proof cycle. Runtime also accepted an empty `supersedes_ref`, a
malformed empty-ID Authorization could crash cycle diagnostics, and the portable
Schema accepted finding dispositions outside M-03.

The next bounded remediation rejects cycles across the entire re-review graph,
validates nullable/non-empty supersession references before graph construction,
guards malformed record IDs and closes the Schema disposition vocabulary. The
`b36f326` Fail remains authoritative until that exact follow-up is independently
reviewed.

## Independent re-review of `5b8497d`

**Verdict: Fail.** Two/three-node re-review cycles, malformed supersession and
the M-03 Schema vocabulary were closed. No new P0 was found. However, both
parent and re-review graph detectors still used recursive DFS: legal acyclic
chains of 1100 records, below configured limits, crashed with `RecursionError`
and emitted no JSON diagnostics.

The next remediation uses one explicit-stack graph traversal for both graph
types and tests 1100-node acyclic pass followed by a stable closed-cycle
diagnostic. The `5b8497d` Fail remains historical authority until the exact
follow-up commit is independently reviewed.

## Independent re-review of `5e65812`

**Verdict: Pass.** The reviewer evaluated exact commit
`5e658128f94990466deef0665c5f357cbed3595e` in an isolated export. P0 and P1 are
empty; no new actionable P2 was identified.

Independent evidence included:

- 43/43 repository tests;
- 1100-node acyclic parent and re-review chains returning zero diagnostics;
- the same chains closed into cycles returning parseable JSON with `KOS2410`
  and `KOS2441`;
- branch/merge DAGs and multiple disjoint/shared-root cycles with stable,
  repeatable diagnostic order;
- replay of the earlier Gate, claim, Review, Authorization, time, Profile,
  depth, symlink, resource and Schema/runtime cases.

This Pass closes only the independent Quality re-review for the frozen code
commit. It does not authorize Product acceptance, merge, Kit release or an
adopting-project migration.

# Evidence: KOS-PORTABLE-OPS-001 — implementation candidate

## Current Status

| Field | Value |
|---|---|
| Status | current executor-recorded candidate evidence |
| Candidate baseline | `v0.7.0` / `f7f4dad6750b59dc827c1366fcd276447b2820b2` |
| Candidate tree digest | `316069ac31e8f8fe10647d74576903d3841885c84685a944dde714cc30772861` |
| Scope | E-01, A-01/B-01, P-01/D-01 owners, templates, Assignment/Decision and focused tests |

---

## Frozen candidate

The digest is SHA-256 of the ordered raw-byte concatenation of these files,
excluding this receipt: `ops/kos-2.1-operational-maturity.md`,
`ops/agent-execution.md`, `templates/docs/evidence/_template.md`,
`templates/docs/assignments/_template.md`, `templates/docs/authorizations/_template.md`,
`templates/docs/HANDOFF.md`, `tests/test_portable_ops_contracts.py`,
`tests/fixtures/portable_ops_contract_cases.json`,
`docs/assignments/KOS-PORTABLE-OPS-001.md`,
`docs/product-decisions/KOS-PORTABLE-OPS-001-authorization.md`,
`docs/assignments/KOS-EVOLUTION-001.md`,
`docs/design/kos-evolution-portable-ops-proposal.md`,
`docs/reviews/KOS-EVOLUTION-001-architecture-review.md`, and
`docs/reviews/KOS-EVOLUTION-001-quality-review.md`.

Reproduce it from the Kit root with:

```bash
cat ops/kos-2.1-operational-maturity.md ops/agent-execution.md templates/docs/evidence/_template.md templates/docs/assignments/_template.md templates/docs/authorizations/_template.md templates/docs/HANDOFF.md tests/test_portable_ops_contracts.py tests/fixtures/portable_ops_contract_cases.json docs/assignments/KOS-PORTABLE-OPS-001.md docs/product-decisions/KOS-PORTABLE-OPS-001-authorization.md docs/assignments/KOS-EVOLUTION-001.md docs/design/kos-evolution-portable-ops-proposal.md docs/reviews/KOS-EVOLUTION-001-architecture-review.md docs/reviews/KOS-EVOLUTION-001-quality-review.md | shasum -a 256
```

It freezes the uncommitted local candidate without claiming a commit, merge or Release.

## Validation receipt

- Observed at: `2026-09-09 Asia/Shanghai`
- Command: `PYTHONDONTWRITEBYTECODE=1 bash tests/run.sh`
- Result: exit `0`; H-01 checks and 52 Python tests passed.
- Documentation checks: `git diff --check` passed; local Markdown link targets passed.
- Evidence grade: Executor-recorded.

## Non-claims

This receipt does not replace an independent re-review, does not prove adopter
adoption, and does not authorize commit, merge, tag or Release. A change to any
listed candidate file invalidates this receipt and requires a new digest and run.

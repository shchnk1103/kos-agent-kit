# Evidence: KOS-RELEASE-EVIDENCE-PORTABILITY-002 — implementation candidate

## Current Status

| Field | Value |
|---|---|
| Status | historical executor-recorded evidence for the original pre-integration candidate |
| Candidate baseline | `2c9907565bf6b6fcd00e698cc539d9e2db573bc5` |
| Candidate branch | `codex/kos-release-evidence-portability-002` |
| Candidate tree digest | `fec6889e81ea0807b284de45027e0270a70938e220041a8c367fd41a081a88c9` |
| Scope | KOS-RELEASE-EVIDENCE-PORTABILITY-002 optional contract, standalone schema, reference evaluator, adopter template, fixtures and documentation routing |

## Frozen candidate

The digest is SHA-256 of the ordered raw-byte concatenation of the following files,
excluding this evidence receipt:

```text
README.md
docs/adoption-guide.md
docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-001.md
docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-002.md
ops/release-evidence.md
schemas/release-evidence-v1.schema.json
scripts/validate_release_evidence.py
templates/docs/RELEASE_EVIDENCE_PROFILE.md
tests/fixtures/release_evidence_cases.json
tests/test_release_evidence.py
```

Reproduce it from the Kit root with:

```bash
cat README.md docs/adoption-guide.md docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-001.md docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-002.md ops/release-evidence.md schemas/release-evidence-v1.schema.json scripts/validate_release_evidence.py templates/docs/RELEASE_EVIDENCE_PROFILE.md tests/fixtures/release_evidence_cases.json tests/test_release_evidence.py | shasum -a 256
```

The candidate is uncommitted. Any change to a listed file invalidates this receipt
and requires a new digest and validation run.

## Validation receipt

- Observed at: `2026-09-14 Asia/Shanghai`
- `PYTHONDONTWRITEBYTECODE=1 bash tests/run.sh`: exit `0`; H-01 checks and 72 Python tests passed。
- Focused release-evidence tests: 20/20 passed。
- Python compile: `PYTHONPYCACHEPREFIX=/private/tmp/kos-release-evidence-pycache python3 -m py_compile scripts/validate_release_evidence.py` passed。
- JSON syntax: `python3 -m json.tool schemas/release-evidence-v1.schema.json` and the fixture JSON both passed。
- Documentation: 28 local Markdown link targets passed; trailing-whitespace check passed; `git diff --check` passed。
- The standalone evaluator reads one bounded regular JSON file, rejects duplicate keys and unsafe paths, emits deterministic derived JSON, and does not write state, access a network, execute project commands or upload artifacts。

## Implemented contract coverage

- Exact candidate, artifact and context binding with fail-closed mismatch behavior。
- Exact candidate refs, profile, claim-to-coverage binding, P-01 delivery and D-01 final-validation receipt binding。
- Canonical `candidate_head` binding for all P-01 delivery heads。
- Freshness window including future-observation blocking, explicit `target_sequence`, first-target baseline and subsequent-target history requirements。
- `current-proof`, `comparator`, `pending` and `none` derived classifications。
- Comparable fresh pass/fail conflict blocking, mixed future outcomes, `not-run` handling and UNKNOWN/TODO/TBD boundaries。
- Duplicate JSON-key rejection, bool-as-int rejection, bounded descriptor reads, regular-file checks, system-alias-aware parent symlink checks and FIFO rejection。
- Promotion stage resolution, uniform 64-character identity-key bounds and malformed-enum exit-code handling。
- Exact `MAX_CLAIMS + 1`, ordinary-string `MAX_STRING_LENGTH + 1` and invalid identity-key pattern boundaries。
- Standalone schema and reference evaluator remain outside the existing KOS record schema and `scripts/kos_validate.py` enforcement。
- Adopter profile keeps project-specific stages, fields, privacy rules and human Gates in the adopter repository。

## Remediation receipt

The first independent review returned Architecture `Changes Requested` (P0=0, P1=5,
P2=3) and Quality `Hold` (P1=6, P2=3). Human Product Owner authorized the bounded
Remediation Matrix in the successor Assignment. Same-lane re-review of the implementation
candidate returned Architecture `Pass` and Quality `Pass`, both with P0/P1/P2=0, on the
prior implementation digest `c1253559919883d7274f1dc338052ce078967d914f9e43a1f5318f5c9577a3af`.
The Assignment review-record metadata was then refreshed; the same lanes confirmed the
metadata-only final candidate digest `08a681c2d63ea427102b5e1e504c197310a8935a2a55f1bfcb21dd40bbe16a79`
with Architecture `Pass` and Quality `Pass`, P0/P1/P2=0. The final candidate digest is
recorded above and is frozen pending no further digest-input changes. A final exact-digest
confirmation independently rechecked the resulting `fec6889e81ea0807b284de45027e0270a70938e220041a8c367fd41a081a88c9`
candidate and again returned Architecture `Pass` and Quality `Pass`, P0/P1/P2=0.

## Non-claims

This receipt does not replace independent Architecture or Quality review. It does
not prove KOS Kit adoption, Product/Quality/Release acceptance, device or hosted
CI validation, commit, push, merge, tag or GitHub Release. It does not authorize
Universe Keyboard or any other adopter to migrate or reuse evidence automatically。

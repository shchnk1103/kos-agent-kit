# Release Closeout Evidence: KOS-KIT-RELEASE-001 — KOS Agent Kit v0.9.0

## Release identity

| Field | Value |
|---|---|
| Closeout Assignment | [KOS-KIT-RELEASE-CLOSEOUT-001](../assignments/KOS-KIT-RELEASE-CLOSEOUT-001.md) |
| Release Assignment | [KOS-KIT-RELEASE-001](../assignments/KOS-KIT-RELEASE-001.md) |
| Preparation Assignment | [KOS-KIT-RELEASE-PREP-001](../assignments/KOS-KIT-RELEASE-PREP-001.md) |
| Implementation Assignment | [KOS-RELEASE-EVIDENCE-PORTABILITY-002](../assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-002.md) |
| Version | `v0.9.0` (`VERSION` = `0.9.0`) |
| Candidate baseline | `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8` |
| Candidate Git tree | `b84cfd76d7ca7cd0064da1de528c01135fe57566` |
| Ordered 13-file payload SHA-256 | `2c7663ed1b150863206e0617f90ea493a68a092ac3c8e69669681bf3c023088c` |
| PR | [#8 — Release KOS Agent Kit v0.9.0](https://github.com/shchnk1103/kos-agent-kit/pull/8) |
| PR head commit | `59eca2d0e9db9fbbeb27f32a1a284661e58a6f3b` |
| Merge commit / `main` at verification | `c98b2813240e22b2ac7fec44b2445321b03f73e0`; its tree is the candidate tree above |
| Annotated tag | `v0.9.0`; tag object `4a386cdc07cc52a3da4d7cf77b429b874169becb`, peeled commit `c98b2813240e22b2ac7fec44b2445321b03f73e0` |
| GitHub Release | [KOS Agent Kit v0.9.0](https://github.com/shchnk1103/kos-agent-kit/releases/tag/v0.9.0), published `2026-09-24T15:42:53Z`; not draft or prerelease; no uploaded assets |
| PR merged | `2026-09-24T15:39:36Z` |
| Closeout recorded | `2026-09-25 Asia/Shanghai` |

## Reviews and local validation

- Final independent Architecture review: **Pass**, P0/P1/P2=0, bound to the candidate tree and payload digest above; see [Architecture receipt](../reviews/KOS-KIT-RELEASE-001-v0.9.0-architecture-review.md).
- Final independent Quality review: **Pass**, P0/P1/P2=0, independently bound to the same tree and payload digest; see [Quality receipt](../reviews/KOS-KIT-RELEASE-001-v0.9.0-quality-review.md).
- The three earlier Architecture P2 findings were closed by the exact-candidate re-review; its evidence and receipts are in [P2 remediation evidence](KOS-KIT-RELEASE-PREP-001-p2-remediation.md).
- `PYTHONDONTWRITEBYTECODE=1 bash tests/run.sh`: **72/72 passed**.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_release_evidence.py -v`: **20/20 passed**.
- Schema/fixture JSON parsing, evaluator compilation, 95 relative Markdown links and whitespace checks passed.

## Hosted checks and limitations

- The repository exposed zero GitHub Actions workflows. PR #8 reported no hosted checks (`gh pr checks`: “no checks reported”).
- The branch-protection and repository-ruleset read APIs returned HTTP 403 with the message that this private repository requires GitHub Pro or public visibility for that feature. This is recorded as an API/plan limitation, not as a passing hosted check.
- PR #8 was reported mergeable and was merged by the Human Product Owner's explicit authorization after the local gates and independent reviews passed.

## Scope boundary

This closeout records the Kit release only. It does not adopt `kos.release-evidence` for any adopter, migrate existing Active Assignments, enable `required`, or change the frozen KOS 2.0 core, existing record schema or validator. Each adopter must decide adoption in its own Upgrade Review.

## Superseded candidate history

The initial local `0.7.0` candidate was superseded by the P2 remediation candidate; its tree and payload digest are recorded in the [P2 remediation evidence](KOS-KIT-RELEASE-PREP-001-p2-remediation.md). That evidence preserves the three initial Architecture findings, their remediation, and the exact replacement-candidate Architecture / Quality receipts. The initial candidate is not the released `v0.9.0` candidate and its review outcome is not reused for the release. The byte-exact pre-remediation executor evidence and initial Architecture / Quality receipts are preserved in the [historical archive manifest](KOS-KIT-RELEASE-PREP-001-initial-v0.7.0-candidate-archive.md) and its linked archive; these records are not current `v0.9.0` release proof.

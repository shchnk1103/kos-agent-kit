# Historical Archive: KOS-KIT-RELEASE-PREP-001 pre-remediation candidate

## Disposition

This archive preserves the original executor evidence and independent Architecture / Quality receipts for the pre-remediation local `0.7.0` candidate. That candidate was superseded before publication. These files are historical audit material; they do not establish the state or review conclusion of the released `v0.9.0` candidate.

The original Architecture receipt has a blank line at end of file. The source receipt is preserved byte-for-byte inside the archive instead of being normalized. The tracked [P2 remediation evidence](KOS-KIT-RELEASE-PREP-001-p2-remediation.md) records the three findings, their remediation, and the later exact-candidate review outcome.

## Candidate identity

| Field | Value |
|---|---|
| Assignment | [KOS-KIT-RELEASE-PREP-001](../assignments/KOS-KIT-RELEASE-PREP-001.md) |
| Version in candidate | `0.7.0` |
| Baseline commit | `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8` |
| Integrated source commit | `f5c88d57f599d7ef352322ea7664f637fb288d60` |
| Frozen candidate tree | `566cc39685838c89011fb9ac68a8f3db3a6f15cf` |
| Ordered 13-file payload SHA-256 | `9fd2a17f9e75be01996a458ac178205f82317a27bc07cc205e7de8e656d7ef40` |
| Archive | [KOS-KIT-RELEASE-PREP-001-initial-v0.7.0-candidate.tar](archives/KOS-KIT-RELEASE-PREP-001-initial-v0.7.0-candidate.tar) |
| Archive SHA-256 | `3ba3b16e2fce5409854d0e21436218c2d8c29d5459b8cfd42996312106592be9` |
| Archive format | USTAR; member payload bytes preserved exactly |

## Archived files

The archive contains these repository-relative paths. Each listed SHA-256 was computed from the original file bytes before packaging.

| Archive member | SHA-256 | Historical result |
|---|---|---|
| `docs/evidence/KOS-KIT-RELEASE-PREP-001.md` | `73f13148d1f1df7e38b847de24446cbd0c3f30c261059099f8df9ba4fcb82ffa` | Executor evidence for the local `0.7.0` candidate; not a publication record |
| `docs/reviews/KOS-KIT-RELEASE-PREP-001-architecture-review.md` | `00ffb80bc2c25ce970dccfd0dc4611b86517047d5d05ceceb8644f69b77ee3a7` | Pass with follow-ups; three P2 documentation-governance findings |
| `docs/reviews/KOS-KIT-RELEASE-PREP-001-quality-review.md` | `cea0f1abd983c969bfcf58a91f9721f0a9d846313bddfdce73ab1cadf9223484` | Pass; no P0, P1, or P2 findings for that exact historical candidate |

## Integrity check

Extract the tar archive into a temporary directory and compare each member against the SHA-256 table above. The archive is separate from the reviewed release payload and is not an input to the `v0.9.0` candidate digest. No receipt has been edited or replaced.

# KOS-KIT-RELEASE-PREP-001 — P2 Remediation Evidence

> **Historical snapshot:** This record documents P2 remediation and its exact reviews before the subsequent `v0.9.0` version and publication authorization. The release authorization is recorded in [PD-KOS-KIT-RELEASE-001-v0.9.0](../product-decisions/KOS-KIT-RELEASE-001-v0.9.0.md).

## Frozen candidate

| Field | Value |
|---|---|
| Baseline | `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8` |
| Candidate tree | `37bf06efcdab87077a25348c0d4b9b844951a2de` |
| Candidate payload digest | `7412da546eadbd741ff3cc91bde7b85e73668fa98c89a1f3e59ee46148c191f3` |
| Previous reviewed tree | `566cc39685838c89011fb9ac68a8f3db3a6f15cf` |
| Previous payload digest | `9fd2a17f9e75be01996a458ac178205f82317a27bc07cc205e7de8e656d7ef40` |
| Publication state | Local staged candidate only; no commit, push, PR, merge, tag or Release |

The digest is SHA-256 over the ordered raw-byte concatenation of the same 13 payload files used by the initial candidate evidence. It was recomputed from the frozen candidate tree's blobs.

## Remediated findings

- **P2-ARCH-001:** The parent design Assignment now explicitly identifies itself as a historical design slice. It links the successor implementation Assignment and Kit-side Product Decision, scopes its `Not started` review status to that parent design, and retains the non-claim that adopters have not thereby adopted the contract.
- **P2-ARCH-002:** README and adoption guide now serve as navigation and adoption entry points. They direct readers to `ops/release-evidence.md` as the sole source for the contract's substantive rules rather than repeating evaluable semantics.
- **P2-ARCH-003:** README now describes `schemas/` as containing Project Profile and standalone optional schemas, links the release-evidence schema, and states that it is not connected to the existing KOS record schema or validator.

No contract, schema, evaluator, KOS 2.0 core, existing validator, `VERSION`, or adopter file was changed by this remediation.

## Local checks

- Relative Markdown links in the three changed payload documents: 25 checked, none missing.
- `git diff --cached --check`: passed.
- `git diff --check`: passed.
- Independent Architecture re-review of this exact tree: **Pass**; P2-ARCH-001/002/003 closed, no new P0/P1/P2 findings. See [Architecture remediation review receipt](../reviews/KOS-KIT-RELEASE-PREP-001-p2-remediation-architecture-review.md).
- Independent Quality review of this exact tree: **Pass**, P0/P1/P2=0. The reviewer independently ran the full suite (72/72), focused suite (20/20), JSON checks, evaluator compile, relative Markdown links, and whitespace checks. See [Quality remediation review receipt](../reviews/KOS-KIT-RELEASE-PREP-001-p2-remediation-quality-review.md).
- Hosted CI: not run because the candidate remains local and unpushed.

These checks do not constitute Architecture or Quality acceptance, hosted CI, Product acceptance, or Release authorization. The initial review receipts remain historical evidence for the previous tree and digest.

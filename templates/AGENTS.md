# Project AI Collaboration Rules

> Recover concrete configuration from `project.yaml` and authoritative project docs; do not treat this template as project fact.

## Before Starting

1. Read this file.
2. Read `docs/KNOWLEDGE_INDEX.md` and `docs/ACTIVE_WORK.md`.
3. Choose the closest task path from `docs/READING_MAPS.md`.
4. Verify the Assignment before formal work; if any required field is `UNKNOWN`, stop and hand back to the Product Lead.

## Non-Negotiable Boundaries

- Confirm inputs, owned state, side effects, outputs, and verification method before proposing changes.
- Authoritative sources govern recorded project facts; current user goals, corrections, and explicit authorizations remain in effect, and templates cannot expand authority.
- When an authorized user changes a prior decision, record the source and complete applicable contract updates; do not treat an instruction as evidence that an older gate passed.
- Never fabricate test, device, performance, release, or human-approval evidence.
- Never let an agent automatically issue Product, Architecture, or Quality acceptance verdicts.
- When changing long-lived facts, update the single Source of Truth and update indexes only when routing changes.

## Optional Execution Hygiene

Adopting projects may apply the Kit's `ops/agent-execution.md` after an Upgrade Review to define stage dependencies, verification-evidence reuse, and instruction review. Before adoption, existing Assignments remain unchanged; any required `UNKNOWN` still blocks `Ready`.

## Optional Flow-Back Verification (F01/F04/F05)

Adopting projects may enable the Kit's flow-back verification scripts to machine-check navigation routes, frozen inputs, and report assertions before delivery:

- **F01 Navigation Check** (`scripts/kos_navigation_check.py`): verifies that `nav_profile.json` entry points, reading maps, and routes exist under the trusted root with no cycles; read-only, zero writes.
- **F04 Input Verification & Freezing** (`scripts/kos_verify_inputs.py`, `scripts/kos_packet_freeze.py`): verifies SHA-256 hashes and git HEAD for every manifest entry under the trusted root; freezes via exclusive temp file + atomic hardlink without overwriting existing files.
- **F05 Report & Identity Check** (`scripts/kos_report_check.py`, `scripts/kos_identity_check.py`): checks report literals, SHA-256 hashes, counts, and git HEAD against an assertion profile; independently verifies committer/author identity. Mark facts that cannot be machine-verified as `UNKNOWN` rather than claiming verified.

All tools above share the path-safety primitives (`scripts/kos_path_safety.py`): reject symlinks, reject `..` traversal, accept regular files only, and publish writes atomically via `O_CREAT|O_EXCL|O_NOFOLLOW` + `linkat`.

## Project Adaptation

After adopting this template, replace language, code readability, privacy, security, testing, and release rules with your project's actual rules.

# Product-contract adapter and golden fixtures (KOS-KIT-MIGRATION-531)

Status: kit-only, **default OFF**, isolated P1 verification only. No live
adoption, no entry switching, no cleanup or cleanup authorization.

## Why

The frozen 531 assessment found that the kit copies of the board, CURRENT
lifecycle, seat preflight, report lint, block renderer and handoff renderer
are not drop-in replacements for the product scripts (F1 contract loss,
F2 board semantics, F3 missing seat guard/roles, F4 missing lint rules,
F5 state-home drift, F6 unadopted candidates). This adapter lets a worker
compare the two surfaces without touching either live tree.

## Tool: `scripts/kos_product_contract.py`

All commands take explicit absolute paths. Relative paths, missing roots and
live development/state roots are refused with `wrong_root` (exit 12); there is
no implicit home or fallback root.

Opt-in gate: `capture` and `shadow` require the exact environment value
`KOS_KIT_PRODUCT_CONTRACT=1`. Unset or any other value returns
`adapter_disabled` (exit 2) before any filesystem access. `check` is
read-only and always available; `--help` always works.

### `capture`

```
KOS_KIT_PRODUCT_CONTRACT=1 python3 -B scripts/kos_product_contract.py capture \
  --product-scripts ABS/pinned/product/scripts/kos \
  --out ABS/private/fixtures --work-dir ABS/private/capture-work
```

Runs the real product entrypoints against a synthetic roster/board/task tree
(no real names, `SYN-001`) and writes one normalized JSON fixture per
surface: `board`, `current`, `seat`, `report_lint`, `block`, `handoff`.
Each surface gets its own fresh isolated tree. Normalized raw stdout/stderr
bytes are written under `raw/<surface>/<label>.{stdout,stderr}` next to the
JSON, and `manifest.json` pins each command receipt, raw-file digest and
post-run state digest. Committed copies live in
`tests/fixtures/migration_531/`.

### `shadow`

```
KOS_KIT_PRODUCT_CONTRACT=1 python3 -B scripts/kos_product_contract.py shadow \
  --product-scripts ABS/pinned/product/scripts/kos \
  --kit-scripts ABS/kit/scripts \
  --work-dir ABS/private/shadow-work
```

Runs the product scenario and the kit-native scenario in two independent
trees, normalizes documented volatile fields, and compares command results
and post-run state snapshots (including missing/extra files and protected
sentinels). Exit 0 only when every surface is equal; exit 1 when any surface
diverges and lists the diverging surfaces. It never dual-writes and never
silently falls back to the other side. A surface missing from a kit build is
still reported as `missing_kit_surface`; with the batch-1 kit scripts all six
surfaces are captured on both sides.

### `check`

Read-only validation of a fixture directory (strict JSON with duplicate-key
rejection, exact document/result/command/raw field sets, raw-file existence
and content hashes, raw argv/exit metadata agreement, manifest receipts and
post-run state digest). An extra result field, a missing raw file or forged
raw metadata stays invalid even if `manifest.json` is rebuilt. Exit 0 when
valid, exit 1 otherwise.

### Seat comparison and evidence rules

- Seat semantics compare the allow/refusal decision, sorted eligible free
  identities, busy identities and internal consistency. The required policy
  keys (`require_free`, `pending_identities`) must be observable on *both*
  sides. A policy key missing on either side is classified `unknown_policy`
  and listed in `policy_unobservable`; it is never equal, never
  formatting-only, and never filled in by an assumed default. A changed
  threshold is a `semantic_gap` (`policy_mismatch`) even when the observed
  allow decision is unchanged. Refusal wording stays wire-only.
- `_validate_record` is the single strict validator shared by the public
  comparator, CLI and deep fixture check. It requires normalized
  stdout/stderr hashes, exact raw metadata (argv/exit/flags/raw_files), the
  expected exit codes for product evidence and the block harness, and binds
  every record to a physical source directory: argv executable/surface
  provenance, raw files on disk, raw bytes and hashes must all agree. Public
  `compare_surfaces` requires both the product and kit physical sources
  (explicit `product_source`/`kit_source` directories, or the capture root
  embedded by `run_surfaces`); `evaluate_surface` and `_validate_record` fail
  closed when no source root is available. Unanchored in-memory records are
  `invalid` (`equal=false`), never `equal`. A missing or swapped raw file,
  forged proof with self-consistent hashes, an extra command, or a duplicate
  JSON key stays invalid, never equal. Missing, forged, duplicate-key,
  malformed, unexecuted or empty-state evidence is invalid, never equal.
  Guarded mode restore (`helpers/restore_owned_modes.py`) verifies the
  recorded SHA-256 content digest in addition to type and size before any
  `chmod`; same-size content drift exits nonzero with zero mode changes.
- `_surface_block` always passes `--role` and `--build-intent` for kit when
  `--task-dir` is used; kit `kos_block.sh` validates the role against the
  roster vocabulary and rejects unknown roles (exit 2, no artifact/CURRENT).
  Real product-vs-kit block wording/line differences remain visible gaps.

### One-command offline replay

```
scripts/replay_migration_531.sh --product-scripts ABS/product/scripts/kos \
  --kit-scripts ABS/kit/scripts --fixture ABS/kit/tests/fixtures/migration_531 \
  --work-dir ABS/private/replay-work
```

Runs `check`, `capture` (compared byte-for-byte against the committed
fixtures; `CAPTURE_REPLAY_OK`), then `shadow` in a fresh private work dir and
prints `SHADOW_STATUS=... DIVERGENCES=...`. Exit 0 when fixture replay is
reproducible; `--require-equal` additionally requires product/kit equality.

## Confinement

Every child process runs under macOS `sandbox-exec` with network denied and
file writes allowed only inside that surface's own private tree (plus
`/dev/null` and standard streams). If `sandbox-exec` is unavailable the
adapter refuses with `confinement_unavailable` rather than running
unconfined. Child `HOME`, `TMPDIR`, `KOS_HOME`, `KOS_STATE_HOME`,
`KOS_WORK_DIR`, `KOS_ROSTER` point inside the private tree.
`KOS_ALLOW_LIVE_WRITE=1` is passed only to the confined synthetic fixture,
because the product CURRENT writer fails closed without it; confinement is
what limits the write to the fixture.

## Normalization (only these are replaced)

- work-root absolute paths → `<WORK>`
- script-directory absolute paths → `<SCRIPTS>`
- ISO-8601 timestamps → `<ISO>`
- minute timestamps `YYYY-MM-DD HH:MM` → `<MIN>`
- 32-hex claim ids → `<CLAIM_ID>`

Everything else (exit codes, wording, casing, ordering, warnings) is kept
verbatim, so a divergence cannot be hidden by normalization.

## N1–N12 guards

The module exposes pure guard functions used by the adapter and tests. Each
raises `Refusal(reason, code)` before any state change:

| Case | Refusal | Exit | Behavior |
|---|---|---|---|
| N1 wrong root | `wrong_root` | 12 | relative, missing, `..` or live dev/state root refused; no fallback |
| N2 missing kit | `missing_kit` | 13 | missing kit script refused; no partial state |
| N3 stale revision | `stale_revision` | 3 | revision mismatch refused before write |
| N4 forged identity | `forged_identity` | 4 | mismatched claimant/badge refused; schema2 without claimant refused fail-closed |
| N5 mismatched digest | `digest_mismatch` | 8 | expected/actual digest must be nonempty and equal |
| N6 legacy schema | `legacy_schema` | 14 | schema2 readable read-only, no privilege escalation; schema3 missing fields refused |
| N7 duplicate claim | `duplicate_claim` | 10 | one winner; active claim preserved |
| N8 missing frozen inputs | `missing_frozen_inputs` | 15 | refused before dispatch/complete |
| N9 same-dir reuse | `same_dir_reuse_denied` (or allowed) | 16 | continuation needs terminal state and new revision; stale report flagged |
| N10 interrupted handoff | `interrupted_handoff` | 5 | CLAIMED never auto-finished or auto-released |
| N11 unsafe preview JSON | `unsafe_preview_json` | 16 | exit 0 with refusal reasons, unknowns, nonzero deleted bytes/count, or `cleanup_eligible` not false is still refused |
| N12 review misuse | `review_misuse` | 17 | review output never authorizes delete/move/cleanup/execute/apply |

## Boundaries preserved

- `no_independent_authority` remains the product provider's standing refusal;
  nothing here grants authority.
- Shift Left blocker reporting is unchanged: truthful blockers are allowed
  data, not a state transition this adapter performs.
- Retained checkpoints and the 528 read-only boundaries are untouched: no
  real task directory is moved or deleted, no cleanup flag is enabled.
- The adapter writes only inside `--work-dir`; `check` writes nothing.

## Verified divergences (product vs kit pins)

After the batch-2 seat alignment in `mock-r14`, `shadow` on `a7572041`
reports no semantic gaps, no unknown surfaces and no invalid surfaces:
`board`, `current`, `seat`, `report_lint`, `block` and `handoff` are
semantically equal (formatted wire text may differ). The kit seat preflight
now emits the explicit policy (`require_free` threshold with `--require-free`,
default 1, and `pending_identities` for badge 待转达 seats) and applies the
same free/pending/busy identity rules as the product contract; missing or
malformed kit policy still fails closed as `unknown_policy` or invalid. On
`main` reference the older CURRENT report-binding format difference remains
an honest `semantic_gap`. Earlier gaps (kit board extra `CLAIM_ID` line and
release `AUDIT-WARNING`, kit report lint missing badge-release rule, kit
3-line block, missing kit handoff renderer) are closed by batch-1 scripts;
legacy kit callers can opt in to the old board extras with
`--emit-claim-id` / `--audit-warning`. These surfaces document behavior, not
cutover approval.

## Revision notes (mock-r8)

- Obsolete assertion changed: a baseline seat comparison used to expect
  `equal` while the kit exposed no policy. With the stricter rule that is
  now `unknown_policy`; matching-policy controls are used for positive
  equality. The same change applies to the reordered/mutation test.
- Rollback fidelity: `git apply` records only the executable bit, so a
  faithful `tar -xpf` extraction of `scripts/kos_block.sh` at archive mode
  `0775` becomes `0755` after apply and stays `0755` after reverse. This is
  disclosed as a raw Git mode mismatch; `helpers/restore_owned_modes.py`
  (shipped inside the patch) restores the recorded initial mode only on the
  patch's own changed paths after content SHA-256 and inventory equality,
  and rejects same-size byte drift. The bare focused test command locates
  it without external environment variables.

## Revision notes (mock-r12, batch 1)

- Kit `kos_board.py`: default `claim` prints only the `CLAIMED:` line and
  default unverified `release` prints no stderr warning, matching the pinned
  product contract; the unverified release record is still written and
  `audit` still reports it. Legacy output is opt-in via `--emit-claim-id` and
  `--audit-warning`.
- Kit `kos_report_lint.py`: adds the badge-release completion rule
  (`R4_BADGE_RELEASE_LINE_MISSING`, exit 1) matching the product lint.
- Kit `kos_block.sh`: task dispatch (`--task-id`) renders the 7-line product
  block (task, role, package, measured SHA-256, authorization, claim footer,
  release footer); callers without `--task-id` keep the legacy 3-line block.
- Kit `kos_handoff.py`: new read-only `dispatch` renderer for the handoff
  surface, printing the same 7-line block contract.
- `helpers/restore_owned_modes.py` is now part of the patched tree; focused
  tests run cleanly without `R10_RESTORE_HELPER`.

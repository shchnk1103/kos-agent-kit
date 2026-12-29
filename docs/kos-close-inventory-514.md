# Read-only closeout inventory (514 usage notes)

`scripts/kos_close_preview.py` (`kos.close_preview.v2`) is a standalone,
strictly read-only inventory command for a task's own scratch tree. It has no
execute switch, no deletion path, and no wrapper dependency. It never opens a
file under the measured tree, never follows a link, never scans the workspace,
and never claims cleanup authority.

## Exact daily command

One command, one JSON receipt. Replace `<KIT>` with the directory holding this
file's parent (`scripts/`), `<TASK_DIR>` with the task directory, and write the
receipt outside the measured tree:

```sh
python3 -B <KIT>/scripts/kos_close_preview.py \
  --task-id KOS-KIT-PREVIEW-FIX-514 \
  --workspace-root <TASK_DIR> \
  --scratch-root <TASK_DIR>/scratch/kit-work \
  --protected-path <TASK_DIR>/instructions \
  --protected-path <TASK_DIR>/reports \
  --registered-name scripts --registered-name tests --registered-name docs \
  --expected-seat Cole \
  --expected-claim-id 1daf8ffefae34771bdad782ec44e2bc9 \
  > <TASK_DIR>/scratch/deliverables/daily-inventory-514.json
```

The command exits `0` even for a refused inventory. Always read `safe_inventory`,
`cleanup_eligible`, `refusal_reasons`, `inventory`, `reported`, `unknowns`, and
`input_metadata` from the JSON. Never infer approval from the exit code.

## What the fields mean

- `safe_inventory`: the bounded `lstat`-only traversal completed without
  truncation, unreadable entries, or a mid-run input swap. It describes the
  inventory's completeness only.
- `cleanup_eligible`: always `false`; `deleted_bytes` and `deleted_count` are
  always `0`. Eligibility is separate from inventory, and
  `no_independent_authority` is always present in `refusal_reasons`.
- `inventory`: logical byte totals, `st_blocks` allocation, file/dir/symlink/
  hardlink counts, entries seen, depth reached, truncation flag.
- `reported`: explicit buckets for `protected`, `active`, `unknown`,
  `unregistered`, and `evidence_referenced` paths.
- `input_metadata`: before/after (`dev`, `ino`, `mode`, `size`, `mtime_ns`,
  symlink bit) snapshots of the workspace, scratch root, `CURRENT.json`, and
  `BOARD.md`, plus `stable`.
- `identity`: canonical `CURRENT.json` / `BOARD.md` paths and verification flags.

Path arguments are optional except `--task-id`, `--workspace-root`, and
`--scratch-root`. Additional flags: `--current-path`, `--board-path`,
`--expected-seat`, `--expected-claim-id`, `--expected-session-id`,
`--protected-path`, `--registered-name`, `--active-name`,
`--evidence-reference`, `--stale-claim`, `--session-absent`,
`--evidence-referenced`, `--max-entries`, `--max-depth`.

## Boundaries and refusals

Traversal is limited to the declared own scratch root: `scratch` (or a subtree)
or a directory whose first component equals the task id. Sibling directories
inside the workspace are refused with `scratch_not_own_root` and are never
traversed. Outside-workspace scratch is refused with `scratch_outside_workspace`.
Symlinks and hardlinks inside the tree, symlinked ancestors in the declared path,
swap of any snapshotted input, cross-device entries, and truncated scans produce
explicit refusal reasons and `unknowns` entries.

Identity checks read only the canonical `CURRENT.json` and `BOARD.md` under the
workspace root. Alternate paths, outside-workspace paths, mismatched task/seat/
claim/session/badge, stale or absent session, missing or corrupt inputs, and
evidence references produce explicit refusals. Mutually consistent canonical
files never unlock execution: `kos_self_close.py --execute-cleanup` still exits
`2` with `no_independent_authority`.

## Non-destructive legacy execution tests

`tests/kos_intercept_514/` is a test-only interception harness. Through
`PYTHONPATH`, `sitecustomize.py` rewrites launches of `kos_self_close.py` to
`shim.py`, records every `Path.unlink` / `Path.rmdir` call in JSONL, refuses any
deletion outside the synthetic fixture, and bypasses only
`no_independent_authority`. It never touches a live path and stops with exit
`90` when the fixture or log cannot be established.

```sh
PYTHONPATH=<KIT>/tests/kos_intercept_514 python3 -B -m unittest discover \
  -s tests -p test_kos_self_close.py -v
```

Run the three legacy files with exact `-p` patterns
(`test_kos_self_close.py`, `test_kos_self_close_fix_488.py`,
`test_kos_self_close_guard_505.py`) for the 27-case baseline: 13 + 5 + 9.
Avoid `test_kos_self_close*.py`: that wildcard also matches
`test_kos_self_close_interception_514.py`, whose own harness would spawn nested
discoveries.

`tests/test_kos_self_close_interception_514.py` records the 17 frozen 509
failures: 16 intentional tightenings that stop at the fail-closed identity
refusal, and 1 genuine regression (`test_current_symlink_ancestor_refused`)
where the canonical-name check masked `current_symlink_ancestor` as
`current_alternate_path_refused`. The fix in `kos_self_close.py` runs
`check_no_symlink_components` first inside the canonical-path loop. The file
also proves the exact stronger refusal for obsolete success expectations, shows
the guard-off copy is red, and shows the 27 intercepted cases stay green.

## Consumer replay

The cumulative patch is exported relative to kit base
`b9fa03214c257bcff9d52bcfef709d5ea29d1f4b` and includes the 488, 505, and 509
layers plus the 514 fix, preview rewrite, tests, and this document:

```sh
patch -p1 --batch -F0 < kos-kit-preview-fix-514-cumulative.patch
python3 -B -m unittest discover -s tests -p test_kos_close_inventory_514.py -v
python3 -B -m unittest discover -s tests -p test_kos_self_close_interception_514.py -v
```

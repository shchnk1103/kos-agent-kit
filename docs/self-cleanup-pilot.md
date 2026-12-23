# Restricted Self-Cleanup Pilot (`scripts/kos_self_cleanup.py`)

`scripts/kos_self_cleanup.py` provides employee self-service cleanup **only** for regenerable files inside the registered task/batch's own `scratch` root.

## Safety Guarantees

- Default mode is **dry-run** (`plan`, or `run` without `--execute`).
- Restricted execute requires a registered `task_id`, `batch_id`, and owned `scratch_root`.
- Forbidden roots (`PM-LOG`, `PM-SELF`, `worktree`, `worktrees`, `reports`, `instructions`, `packets`, `release`, `evidence`, `fixtures`, `sources`, `patches`, `.git`) and `..` traversal are rejected.
- Optional `--plan-manifest` + `--plan-manifest-sha256` binds execute runs to a verified `plan` manifest and records `plan_manifest_path` / `plan_manifest_sha256` in the execute manifest.
- Every manifest writes a `.sha256` sidecar.
- Repeated execution is idempotent; `pause`, `resume`, and `abort` control active runs; high load or low free space yields (exit `3`).

## Usage

```bash
python3 scripts/kos_self_cleanup.py register --task-id <TASK> --batch-id <BATCH> --scratch-root <SCRATCH_DIR>
python3 scripts/kos_self_cleanup.py plan --scratch-root <SCRATCH_DIR> --json
python3 scripts/kos_self_cleanup.py run --scratch-root <SCRATCH_DIR> --execute --plan-manifest <PLAN.json> --plan-manifest-sha256 <SHA256>
python3 scripts/kos_self_cleanup.py pause|resume|abort|status --scratch-root <SCRATCH_DIR>
```

## Exit Codes

- `0`: ok / planned
- `1`: nothing to do
- `2`: usage / IO / identity / hash mismatch / forbidden path error
- `3`: yielded (load or disk space)
- `4`: paused by control
- `5`: aborted by control

# CAS & Build-Cache Acceleration (`kos_cas_entry.py`)

A single discoverable entrypoint for local Xcode, SwiftPM, and GitHub CI builds.
Zero hardcoded developer paths; per-worktree `DerivedData` isolation is preserved.

## Quick Start

### 1. Prepare Local Build Environment (Xcode / SwiftPM)
```sh
python3 scripts/kos_cas_entry.py prepare --worktree "$(pwd)"
```
Environment variables (optional):
- `KOS_CAS_ROOT`: shared trusted CAS root (default: `$XDG_CACHE_HOME/kos-cas` or `~/.cache/kos-cas`).
- `KOS_DERIVED_DATA_ROOT`: base directory for per-worktree `DerivedData` (default: `~/.cache/kos-dd`).

Guarantees:
- **Per-worktree `DerivedData` isolation**: `<derived_data_root>/<worktree-slug>`.
- **Stable prefix mapping**: `-ffile-prefix-map=<worktree>=/workspace` and `-fdebug-prefix-map=<worktree>=/workspace`.
- **Resource gate**: checks free disk space (`>= 4 GiB` default) and `load1 / ncpu` (`<= 1.5` default) before starting.
- **Safe fallback**: when the cache root is unwritable/unavailable, emits `fallback_mode: "direct_unaccelerated"` without crashing.

### 2. GitHub CI Configuration
```sh
python3 scripts/kos_cas_entry.py ci-config
```
Emits a portable `actions/cache@v4` configuration using `${{ runner.temp }}` with no developer-specific paths.

### 3. Minimal Synthetic Benchmark
```sh
python3 scripts/kos_cas_entry.py benchmark
```
Runs a tiny synthetic `cold_a` / `warm_a` / `cross_worktree_b` benchmark recording `cache_key`, `hit`, `compiler_time_ms`, and `bytes_written`.

> **Note**: Synthetic benchmark numbers verify cache mechanics only. Real Xcode/SwiftPM percentage savings (do not assume 90%) must be measured in a dedicated real-build experiment.

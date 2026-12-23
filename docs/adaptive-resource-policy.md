# Adaptive Compile Resource Policy (`scripts/kos_resource_policy.py`)

This policy replaces fixed single-sample load rejection with a three-level budgeted decision:

1. **`admit`** — normal build proceeds within the soft budget.
2. **`reduce`** — load is elevated, falling from a peak, or disk is in the soft-warning zone;
   the build proceeds with reduced `-j` and `batch_size`.
3. **`pause`** — the machine is genuinely unsafe: free disk space is below the hard floor
   (default `16 GiB`, **never overridable**), sustained severe overload (`load1 >= 2.5 * ncpu`
   with non-falling trend), or active task limit reached under elevated non-falling load.

## Why CPU 90–100% Alone Is Not a Failure

A single high CPU or instantaneous `load1` reading is normal during active compilation. For
example, in `KOS-KIT-CAS-REAL-BENCH-RETRY-144` (`ncpu=8`, `load 8.78 / 18.01 / 16.01`,
`free=64 GiB`), the 1-minute load average was **falling** sharply relative to the 5-minute load
average. Under this policy, that state evaluates to `reduce` (`safe_to_proceed: true`,
`suggested_j: 1`) rather than pausing development.

## Usage

```bash
python3 scripts/kos_resource_policy.py --path . --requested-j 2 --active-tasks 0
```

Exit code is `0` for `admit`/`reduce` and `3` for `pause`.

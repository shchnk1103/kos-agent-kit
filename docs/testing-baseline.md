# Testing baseline

Recorded on 2026-12-11 against the test baseline branch based on `origin/main` at `6d70de8`. Run commands from the repository root unless stated otherwise.

## Suites

- `bash tests/run.sh` runs the H-01 shell fixture tests and Python `unittest` discovery (`test_*.py` under `tests/`). It requires Python 3 and `rg` (ripgrep). GitHub Actions runs this suite on Ubuntu 24.04 with Python 3.10 and 3.12.
- `cd apps/KOSBar && swift test` runs the KOSBar Swift package tests on macOS. This suite is not currently run by the repository's CI.

## Observed results

On macOS, before the fixes, H-01 passed and the Python suite passed on Python 3.10.22, 3.12.4 and 3.13.18 (667 tests, two skips each). Python 3.9.6 ran 667 tests with three errors: two test annotations used syntax unsupported at runtime, and archive extraction passed a keyword unavailable in that Python patch release. Python 3.9 is outside the project's documented minimum of 3.10, but is included here because KOSBar defaults to the macOS system Python path.

After the fixes, H-01 passed and Python 3.9.6, 3.10.22, 3.12.4 and 3.13.18 each ran 669 tests successfully with two skips. KOSBar's Swift suite ran 58 tests successfully. These counts describe this branch and may change as tests are added.

The two macOS skips require Linux `/proc`: `test_fix2_qr8_child_identity_checked_after_open` needs `/proc/self/fd`, and `test_real_proc_probe_is_stable` needs `/proc/self/stat`. They are expected to run when those facilities exist on Linux. There are no known failing tests in the environments above.

For a later run, compare the command, interpreter version, OS, failures and skip reasons with this record. A different test count alone is not a regression; investigate unexpected failures or skips, and check CI for the Linux results.

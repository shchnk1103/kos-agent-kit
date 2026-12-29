"""Shim process for intercepted legacy wrapper tests (KOS-KIT-PREVIEW-FIX-514).

Isolation contract:
- KOS_INTERCEPT_ALLOW=1, KOS_INTERCEPT_FIXTURE=<synthetic fixture root>,
  KOS_INTERCEPT_LOG=<jsonl outside measured tree> must all be present.
- Destructive path operations are confined to the fixture root and recorded.
- Only the exact no_independent_authority refusal is bypassed, inside this shim,
  so downstream guards remain observable. No live authority is created.
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

allow = os.environ.get("KOS_INTERCEPT_ALLOW")
fixture_raw = os.environ.get("KOS_INTERCEPT_FIXTURE")
log_path = os.environ.get("KOS_INTERCEPT_LOG")
if allow != "1" or not fixture_raw or not log_path:
    sys.stderr.write("INTERCEPT_ISOLATION_UNAVAILABLE\n")
    raise SystemExit(90)

fixture = Path(os.path.realpath(fixture_raw))
if not fixture.is_dir():
    sys.stderr.write("INTERCEPT_FIXTURE_MISSING\n")
    raise SystemExit(90)

script = sys.argv[1]
spec = importlib.util.spec_from_file_location("kos_self_close_intercepted", script)
if spec is None or spec.loader is None:
    raise SystemExit(91)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

_orig_unlink = Path.unlink
_orig_rmdir = Path.rmdir


def _record(op: str, path: Path) -> None:
    real = Path(os.path.realpath(path))
    if real != fixture and fixture not in real.parents:
        raise RuntimeError(f"INTERCEPT_REFUSED_OUTSIDE_FIXTURE:{op}:{path}")
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps({"op": op, "path": str(path)}, sort_keys=True) + "\n")


def _unlink(self, missing_ok: bool = False):
    _record("unlink", Path(self))
    return _orig_unlink(self, missing_ok=missing_ok)


def _rmdir(self):
    _record("rmdir", Path(self))
    return _orig_rmdir(self)


Path.unlink = _unlink
Path.rmdir = _rmdir

_orig_verify = mod.verify_identity_binding


def _verify(*args, **kwargs):
    ok, err = _orig_verify(*args, **kwargs)
    if err == "no_independent_authority":
        return True, None
    return ok, err


mod.verify_identity_binding = _verify
raise SystemExit(mod.main(sys.argv[2:]))

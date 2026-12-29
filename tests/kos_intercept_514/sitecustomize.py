"""Test-only interception harness for KOS-KIT-PREVIEW-FIX-514 legacy wrapper runs.

Loaded through PYTHONPATH=sitecustomize. It rewrites subprocess launches of
kos_self_close.py into a shim process that (a) confines every destructive call
to the synthetic fixture root and (b) replaces only the no_independent_authority
refusal inside that shim, so downstream guards can be exercised without real
cleanup. Nothing here is shipped in the product kit.
"""

from __future__ import annotations

import os
import subprocess
import tempfile

_DIR = os.path.dirname(os.path.abspath(__file__))
_SHIM = os.path.join(_DIR, "shim.py")
_ORIG_RUN = subprocess.run
_ORIG_MKDTEMP = tempfile.mkdtemp
_ORIG_TD_INIT = tempfile.TemporaryDirectory.__init__


def _fixture_root(path: str) -> None:
    os.environ["KOS_INTERCEPT_FIXTURE"] = str(path)
    os.environ["KOS_INTERCEPT_DIR"] = _DIR
    os.environ.setdefault("KOS_INTERCEPT_ALLOW", "1")


def _mkdtemp(*args, **kwargs):
    path = _ORIG_MKDTEMP(*args, **kwargs)
    _fixture_root(path)
    return path


def _td_init(self, *args, **kwargs):
    _ORIG_TD_INIT(self, *args, **kwargs)
    _fixture_root(str(self.name))


def _rewrite(args):
    try:
        cmd = list(args)
    except TypeError:
        return None
    for idx, item in enumerate(cmd):
        if isinstance(item, str) and os.path.basename(item) == "kos_self_close.py":
            if idx == 0 or not os.path.basename(str(cmd[0])).startswith("python"):
                return None
            head = cmd[:1]
            rest = [x for x in cmd[1:idx] if x != "-B"] + cmd[idx + 1:]
            return head + ["-B", _SHIM, cmd[idx]] + rest
    return None


def _patched_run(args, *a, **kw):
    rewritten = _rewrite(args)
    if rewritten is None:
        return _ORIG_RUN(args, *a, **kw)
    env = dict(kw.get("env") or os.environ)
    env["KOS_INTERCEPT_DIR"] = _DIR
    env.setdefault("KOS_INTERCEPT_ALLOW", "1")
    env.setdefault(
        "KOS_INTERCEPT_LOG",
        os.path.join(tempfile.gettempdir(), "kos_intercept_514_destructive_calls.jsonl"),
    )
    kw["env"] = env
    return _ORIG_RUN(rewritten, *a, **kw)


subprocess.run = _patched_run
tempfile.mkdtemp = _mkdtemp
tempfile.TemporaryDirectory.__init__ = _td_init

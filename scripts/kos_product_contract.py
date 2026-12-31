#!/usr/bin/env python3
"""KOS-KIT-MIGRATION-531 product-contract adapter (kit-only, default OFF).

Read-only contract checks between the pinned product KOS scripts and the kit
native scripts.  Used ONLY with explicit isolated copies; nothing here writes
to a live state home, task directory or repository.  N1: wrong root fails
closed before any side effect.  See docs/product-contract-adapter-531.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

SCHEMA_FIXTURE = "kos.product_contract_fixture.v2"
SCHEMA_MANIFEST = "kos.product_contract_fixture_manifest.v1"
SCHEMA_SHADOW = "kos.product_contract_shadow.v2"
OPT_IN_ENV = "KOS_KIT_PRODUCT_CONTRACT"
OPT_IN_VALUE = "1"
SURFACES = ("board", "current", "seat", "report_lint", "block", "handoff")
REQUIRED_COMMANDS = {
    "board": ("show_initial", "claim", "show_claimed", "release", "show_released"),
    "current": ("dispatch_initial", "verify_ready", "claim", "complete",
                "verify_completed", "dispatch_continuation"),
    "seat": ("seat_json",),
    "report_lint": ("good", "missing_badge_release"),
    "block": ("block", "invalid_role_refused"),
    "handoff": ("handoff_dispatch",),
}
EXPECTED_EXITS = {
    ("report_lint", "missing_badge_release"): 1,
    ("current", "verify_completed"): 5,
    ("block", "block"): 0,
    ("block", "invalid_role_refused"): 2,
}
FIXTURE_FILES = tuple(s + ".json" for s in SURFACES)
MANIFEST_FILE = "manifest.json"
PINNED_PRODUCT_ARCHIVE_SHA256 = \
    "d8cd169dfe77777eb23dfb5c0c31857c72bfbb06fc081a5f756e3db7186dc296"
PINNED_PRODUCT_SCRIPTS_DIGEST = \
    "c5fa23148dbe29ef30e5a76990109478f4100c570d0c3ed4de35effe02244af0"
PINNED_FIXTURE_MANIFEST_SHA256 = "6eb14f5d1422c5ae2587a6aca22a5505d06e26d7fee599f267409fa1b6ddc758"
PROVENANCE = {"product_archive_sha256": PINNED_PRODUCT_ARCHIVE_SHA256,
              "product_scripts_digest": PINNED_PRODUCT_SCRIPTS_DIGEST}
FORBIDDEN_LIVE_ROOTS = (
    "/Users/doubleshy0n/Dev/Universe Keyboard",
    "/Users/doubleshy0n/Dev/kos-agent-kit",
    "/Users/doubleshy0n/.kos-work/Universe-Keyboard",
)
DEFAULT_FORBIDDEN_LIVE_ROOTS = FORBIDDEN_LIVE_ROOTS
NORMALIZATIONS = (
    "work-root absolute paths -> <WORK>",
    "script-directory absolute paths -> <SCRIPTS>",
    "ISO-8601 timestamps -> <ISO>",
    "minute timestamps YYYY-MM-DD HH:MM -> <MIN>",
    "32-hex claim ids -> <CLAIM_ID>",
    "generated block params digest -> <PARAMS_SHA> (path-derived)",
)
_ISO_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}")
_MIN_RE = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}")
_CLAIM_ID_RE = re.compile(r"\b[0-9a-f]{32}\b")
_SHA_RE = re.compile(r"^[0-9a-f]{64}$")

_PM_NEXT_FIXTURE = '''#!/usr/bin/env python3
import re, sys
from pathlib import Path
def load_department_pools(path):
    path = Path(path)
    if not path.is_file():
        raise SystemExit(2)
    pools = {}
    in_table = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            if in_table and pools:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        if cells[0] == "部门池":
            in_table = True
            continue
        if not in_table or set(cells[0]) <= set("-: "):
            continue
        member_cell = re.sub(r"[（(][^）)]*[）)]", "", cells[1])
        members = [p.strip() for p in re.split(r"[、,，]", member_cell) if p.strip()]
        if not members:
            raise SystemExit(2)
        pools[cells[0]] = members
    if len(pools) != 6:
        raise SystemExit(2)
    return pools
'''

_ROSTER = """# Roster (synthetic migration fixture)
| 名字 | 角色 | 当前担任者 | 角色卡 |
|---|---|---|---|
| Pax | PM | Fixture | Pax.md |
| Pat | Preflight | Fixture | Pat.md |
| Pip | Preflight | Fixture | Pip.md |
| Ada | Executor（代码） | Fixture | Ada.md |
| Bea | Executor（代码） | Fixture | Bea.md |
| Cy | Executor（代码） | Fixture | Cy.md |
| Dee | Executor（记录/文档） | Fixture | Dee.md |
| Eve | Executor（记录/文档） | Fixture | Eve.md |
| Qui | Quality | Fixture | Qui.md |
| May | Quality | Fixture | May.md |
| Ari | 架构 / 设计 | Fixture | Ari.md |
| Al | 架构 / 设计 | Fixture | Al.md |

| 部门池 | 全员名单 | 对应单卡 |
|---|---|---|
| Preflight 部门 | Pat、Pip | Pat.md、Pip.md |
| Executor（代码）部门 | Ada、Bea、Cy | Ada.md、Bea.md、Cy.md |
| Executor（文档）部门 | Dee、Eve | Dee.md、Eve.md |
| Quality 部门 | Qui、May | Qui.md、May.md |
| Publish 部门 | Eve、Dee | Eve.md、Dee.md |
| 架构 / 设计 部门 | Ari、Al | Ari.md、Al.md |
"""

_BOARD_NAMES = ("Pax", "Pat", "Pip", "Ada", "Bea", "Cy", "Dee", "Eve", "Qui", "May", "Ari", "Al")

_GOOD_REPORT = """PASS
Ada (Executor); runtime identity: Claude Code
# SYN-001 report
- task: `SYN-001`; step: `mock-r1`; role: Executor (code)
- full_status: PASS_COMPLETE; blockers: 0; skips: 0

## Deliverables
- private fixture only

## Observations & Suggestions
- none

## Handoff to Jack
Handoff to Jack (PM). No live action occurred.

看板角色：Ada 已交卸

NEXT-HANDOFF: next_role=PM ; packet_type=none ; input=/tmp/syn-summary.json+""" + "0" * 64 + "\n"

_BAD_REPORT = _GOOD_REPORT.replace("看板角色：Ada 已交卸\n", "")


class Refusal(Exception):
    def __init__(self, reason: str, detail: str = "", code: int = 2):
        super().__init__(detail or reason)
        self.reason = reason
        self.detail = detail
        self.code = code


def guard_opt_in(env=None) -> None:
    value = (env if env is not None else os.environ).get(OPT_IN_ENV)
    if value != OPT_IN_VALUE:
        raise Refusal("adapter_disabled", f"{OPT_IN_ENV} must equal {OPT_IN_VALUE!r}")


def _under(path: str, root: str) -> bool:
    return path == root or path.startswith(root + os.sep)


def _approved_roots():
    roots = []
    for item in os.environ.get("KOS_MIGRATION_APPROVED_ROOTS", "").split(os.pathsep):
        if item and os.path.isabs(item):
            roots.append(os.path.realpath(item))
    here = os.path.realpath(os.path.abspath(__file__))
    parts = here.split(os.sep)
    if "scratch" in parts:
        idx = len(parts) - 1 - parts[::-1].index("scratch")
        roots.append(os.sep.join(parts[:idx + 1]) or os.sep)
    return tuple(roots)


def guard_explicit_root(path: str, label: str, *, must_exist: bool = True,
                        forbidden_roots=None, approved_roots=None) -> str:
    """N1: explicit absolute existing root, never forbidden root or descendant."""
    if not path or not isinstance(path, str) or not os.path.isabs(path):
        raise Refusal("wrong_root", f"{label} must be an explicit absolute path", 12)
    if any(part == ".." for part in path.split(os.sep)):
        raise Refusal("wrong_root", f"{label} contains dot traversal", 12)
    real = os.path.realpath(path)
    forbidden = FORBIDDEN_LIVE_ROOTS if forbidden_roots is None else tuple(forbidden_roots)
    approved = tuple(os.path.realpath(a) for a in
                     (_approved_roots() if approved_roots is None else approved_roots))
    defaults = {os.path.realpath(x) for x in DEFAULT_FORBIDDEN_LIVE_ROOTS}
    for live in forbidden:
        live_real = os.path.realpath(live)
        if _under(real, live_real):
            bypass = live_real not in defaults
            if bypass or not any(_under(real, a) for a in approved):
                raise Refusal("wrong_root", f"{label} points at forbidden root {live_real}", 12)
    if must_exist and not os.path.isdir(real):
        raise Refusal("wrong_root", f"{label} does not exist or is not a directory: {path}", 12)
    return real


def guard_fresh_destination(path: str, label: str, *, forbidden_roots=None) -> str:
    real = guard_explicit_root(path, label, must_exist=False, forbidden_roots=forbidden_roots)
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isdir(real):
            raise Refusal("wrong_root", f"{label} exists and is not a fresh directory", 12)
        if os.listdir(real):
            raise Refusal("wrong_root", f"{label} is non-empty", 12)
        return real
    parent = os.path.dirname(real)
    if not os.path.isdir(parent):
        raise Refusal("wrong_root", f"{label} parent does not exist", 12)
    return real


def guard_isolated_layout(roots: dict) -> dict:
    resolved = {}
    for label, path in roots.items():
        if path:
            resolved[label] = os.path.realpath(path)
    labels = sorted(resolved)
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            ra, rb = resolved[a], resolved[b]
            if _under(ra, rb) or _under(rb, ra):
                raise Refusal("wrong_root", f"overlapping roots {a} and {b}", 12)
    return resolved


def _assert_within(path: str, allowed_roots, label: str) -> str:
    real = os.path.realpath(path)
    for root in allowed_roots:
        if _under(real, os.path.realpath(root)):
            return real
    raise Refusal("wrong_root", f"{label} escaped approved roots: {path}", 12)


def guard_missing_kit(kit_scripts: str, needed: tuple = ()) -> None:
    for name in needed:
        if not os.path.isfile(os.path.join(kit_scripts, name)):
            raise Refusal("missing_kit", f"kit script missing: {name}", 13)


def guard_stale_revision(current: dict, expect_rev: int) -> None:
    if int(current.get("revision", -1)) != int(expect_rev):
        raise Refusal("stale_revision", f"revision={current.get('revision')} != expect_rev={expect_rev}", 3)


def guard_identity(current: dict, claimed_by: str, badge_name=None) -> None:
    stored = current.get("claimed_by")
    badge = current.get("badge_claimed_by")
    if stored and claimed_by and stored != claimed_by:
        raise Refusal("forged_identity", f"claimed_by {claimed_by!r} != stored {stored!r}", 4)
    if badge_name and badge and badge != badge_name:
        raise Refusal("forged_identity", f"badge_name {badge_name!r} != stored {badge!r}", 4)
    if current.get("schema") == 2 and current.get("state") == "CLAIMED" and not stored:
        raise Refusal("forged_identity", "schema2 CLAIMED record has no claimant", 4)


def guard_digest(expected: str, actual: str, label: str = "report") -> None:
    if not expected or not actual or expected != actual:
        raise Refusal("digest_mismatch", f"{label} digest mismatch", 8)


def guard_legacy_schema(current: dict) -> str:
    schema = current.get("schema")
    if schema == 2:
        return "legacy_schema_read_only"
    if schema != 3:
        raise Refusal("legacy_schema", f"unsupported schema {schema!r}", 14)
    if current.get("state") == "CLAIMED":
        for key in ("claimed_by", "claim_id"):
            if not current.get(key):
                raise Refusal("legacy_schema", f"schema3 CLAIMED missing {key}", 14)
    if current.get("state") == "COMPLETED":
        for key in ("report_path", "report_sha256", "updated_by"):
            if not current.get(key):
                raise Refusal("legacy_schema", f"schema3 COMPLETED missing {key}", 14)
    return "schema3"


def guard_duplicate_claim(board_rows: list, task_id: str, claimant: str = "") -> None:
    active = [r[0] for r in board_rows
              if len(r) > 2 and r[1] == "工作中" and r[2] == task_id and r[0] != claimant]
    if active:
        raise Refusal("duplicate_claim", f"task {task_id} already active by {active[0]}", 10)


def guard_frozen_inputs(paths: dict) -> None:
    missing = sorted(k for k, p in paths.items() if not p or not os.path.isfile(p))
    if missing:
        raise Refusal("missing_frozen_inputs", "missing: " + ",".join(missing), 15)


def guard_same_dir_reuse(current: dict, new_step: str, report_sha256: str = "") -> dict:
    state = current.get("state")
    if state not in ("COMPLETED", "UPGRADED_TO_PM", "READY_TO_DISPATCH"):
        raise Refusal("same_dir_reuse_denied", f"cannot continue from state {state}", 16)
    new_rev = int(current.get("revision", 0)) + 1
    stale = bool(report_sha256) and report_sha256 == current.get("report_sha256")
    return {"allowed": True, "next_revision": new_rev, "active_step": new_step,
            "stale_report_rejected": stale}


def guard_interrupted_handoff(current: dict) -> None:
    if current.get("state") == "CLAIMED":
        raise Refusal("interrupted_handoff",
                      "CLAIMED; no auto-finish/auto-release; PM recover or truthful blocker report", 5)


def guard_preview_json(doc: dict, exit_code: int = 0) -> None:
    if not isinstance(doc, dict) or doc.get("schema") != "kos.close_preview.v2":
        raise Refusal("unsafe_preview_json", "unexpected preview schema", 16)
    if exit_code != 0:
        raise Refusal("unsafe_preview_json", f"provider exit {exit_code}", 16)
    if doc.get("refusal_reasons") or doc.get("unknowns"):
        raise Refusal("unsafe_preview_json", "nonempty refusal_reasons/unknowns despite exit 0", 16)
    if doc.get("cleanup_eligible") is not False:
        raise Refusal("unsafe_preview_json", "cleanup_eligible is not false", 16)
    if doc.get("deleted_bytes") or doc.get("deleted_count"):
        raise Refusal("unsafe_preview_json", "deleted bytes/count nonzero", 16)


def guard_review_misuse(request: str, doc: dict | None = None) -> None:
    action = (request or "").strip().lower()
    if action in ("delete", "move", "cleanup", "execute", "apply", "run"):
        raise Refusal("review_misuse", "review never authorizes cleanup/execution", 17)
    if isinstance(doc, dict) and (doc.get("deletion_authorized") or doc.get("application_candidates")):
        raise Refusal("review_misuse", "review output claims an actionable cleanup list", 17)


def _real_roots(paths) -> list:
    out = []
    for p in paths:
        r = os.path.realpath(p)
        if r not in out:
            out.append(r)
    return out


def _sandbox_profile(write_roots) -> str:
    allow = list(_real_roots(write_roots)) + ["/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty"]
    sub = " ".join('(subpath "%s")' % p.replace('"', '\\"') for p in allow)
    return ("(version 1)\n(allow default)\n(deny network*)\n"
            "(deny file-write* (require-not (require-any %s)))\n" % sub)


def run_confined(cmd, *, cwd, env, write_roots, timeout=60):
    sandbox = shutil.which("sandbox-exec") or "/usr/bin/sandbox-exec"
    if not os.path.exists(sandbox):
        raise Refusal("confinement_unavailable", "sandbox-exec missing; refusing unconfined child")
    full = [sandbox, "-p", _sandbox_profile(write_roots)] + list(cmd)
    try:
        proc = subprocess.run(full, cwd=cwd, env=env, capture_output=True,
                              text=True, timeout=timeout, umask=0o022)
        return {"cmd": list(cmd), "exit_code": proc.returncode,
                "stdout": proc.stdout, "stderr": proc.stderr, "timed_out": False}
    except subprocess.TimeoutExpired as exc:
        return {"cmd": list(cmd), "exit_code": 124,
                "stdout": exc.stdout or "", "stderr": exc.stderr or "", "timed_out": True}


def _safe_write(base: str, target: str, data: bytes, mode: int = 0o644) -> None:
    real = _assert_within(target, [base], "fixture write")
    parent = os.path.dirname(real)
    _assert_within(parent, [base], "fixture write parent")
    os.makedirs(parent, mode=0o755, exist_ok=True)
    if os.path.islink(real):
        raise Refusal("wrong_root", f"refusing to write through symlink: {target}", 12)
    with open(real, "wb") as fh:
        fh.write(data)
    os.chmod(real, mode)


def _write_board(base: str, state_dir: str, is_product: bool) -> None:
    roles_dir = os.path.join(state_dir, "kanban", "KOS-ROLES-001") if is_product \
        else os.path.join(state_dir, "KOS-ROLES-001")
    os.makedirs(os.path.join(roles_dir, "roles"), mode=0o755, exist_ok=True)
    _safe_write(base, os.path.join(roles_dir, "roles", "ROSTER.md"), _ROSTER.encode("utf-8"))
    lines = ["# 岗位牌子（synthetic fixture）", "| 名字 | 牌子 | 任务 | 更新时间 | 备注 |",
             "|---|---|---|---|---|"]
    for name in _BOARD_NAMES:
        lines.append(f"| {name} | 空闲 |  |  |  |")
    _safe_write(base, os.path.join(roles_dir, "BOARD.md"),
                ("\n".join(lines) + "\n").encode("utf-8"))


def build_tree(root: str, side: str, scripts_dir: str, work_root: str) -> dict:
    _assert_within(root, [work_root], "surface tree root")
    shutil.rmtree(root, ignore_errors=True)
    home = os.path.join(root, "home")
    tmp = os.path.join(root, "tmp")
    state = os.path.join(root, "state")
    ws = os.path.join(root, "ws")
    tools = os.path.join(root, "tools")
    bin_dir = os.path.join(tools, "bin")
    raw = os.path.join(root, "raw")
    for d in (home, tmp, state, ws, tools, bin_dir, raw):
        os.makedirs(d, mode=0o755, exist_ok=True)
        os.chmod(d, 0o755)
    os.symlink(sys.executable, os.path.join(bin_dir, "python3"))
    is_product = side == "product"
    _write_board(root, state, is_product)
    board_root = os.path.join(state, "kanban") if is_product else state
    task_dir = os.path.join(ws, "SYN-001")
    for sub in ("instructions", "reports"):
        os.makedirs(os.path.join(task_dir, sub), mode=0o755, exist_ok=True)
        os.chmod(os.path.join(task_dir, sub), 0o755)
    for name, body in (("mock-r1.md", "# SYN pkg mock-r1\n"), ("params.txt", "p=1\n"),
                       ("authority.md", "private synthetic authorization\n")):
        _safe_write(root, os.path.join(task_dir, "instructions", name), body.encode("utf-8"))
    _safe_write(root, os.path.join(task_dir, "reports", "mock-r1.md"), _GOOD_REPORT.encode("utf-8"))
    rep_sha = hashlib.sha256(_GOOD_REPORT.encode("utf-8")).hexdigest()
    _safe_write(root, os.path.join(root, "report-sha.txt"), rep_sha.encode("utf-8"))
    pm_tool = os.path.join(tools, "kos-pm-next.py")
    _safe_write(root, pm_tool, _PM_NEXT_FIXTURE.encode("utf-8"))
    if is_product:
        ktools = os.path.join(board_root, "tools")
        os.makedirs(ktools, mode=0o755, exist_ok=True)
        os.chmod(ktools, 0o755)
        for name in ("kos-board.py", "kos_roles.py", "kos_state_home.py"):
            src = os.path.join(scripts_dir, name)
            if os.path.isfile(src):
                dest = os.path.join(ktools, name)
                shutil.copyfile(src, dest)
                os.chmod(dest, 0o755)
    roster = os.path.join(board_root, "KOS-ROLES-001", "roles", "ROSTER.md")
    return {"root": root, "side": side, "home": home, "tmp": tmp, "state": state,
            "board_root": board_root, "ws": ws, "tools": tools, "bin_dir": bin_dir,
            "raw": raw, "task_dir": task_dir, "pm_tool": pm_tool, "roster": roster,
            "report_sha": rep_sha, "scripts": scripts_dir, "work_root": work_root}


def _child_env(t: dict, extra=None) -> dict:
    path = t["bin_dir"] + ":/usr/bin:/bin:/usr/sbin:/sbin"
    env = {"PATH": path, "HOME": t["home"], "TMPDIR": t["tmp"],
           "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1", "PYTHONHASHSEED": "0",
           "KOS_ALLOW_LIVE_WRITE": "1",
           "KOS_HOME": t["board_root"] if t["side"] == "product" else t["state"],
           "KOS_STATE_HOME": t["state"], "KOS_WORK_DIR": t["state"],
           "KOS_WORK_ROOT": t["ws"], "KOS_ROSTER": t["roster"],
           "KOS_PM_NEXT_TOOL": t["pm_tool"]}
    if extra:
        env.update(extra)
    return env


def _py(script: str, args=None) -> list:
    return [sys.executable, "-B", script] + list(args or [])


def _run_one(t: dict, argv: list, timeout=60):
    _assert_within(t["root"], [t["work_root"]], "surface root revalidation")
    _assert_within(t["state"], [t["work_root"]], "surface state revalidation")
    return run_confined(argv, cwd=t["root"], env=_child_env(t),
                        write_roots=[t["root"]], timeout=timeout)


def _script(t: dict, candidates) -> str:
    for name in candidates:
        p = os.path.join(t["scripts"], name)
        if os.path.isfile(p):
            return p
    raise Refusal("missing_kit", f"no script among {candidates} in {t['scripts']}", 13)


def _root_map(t: dict) -> dict:
    work = t["root"]
    return {"<WORK>": [os.path.realpath(work), work],
            "<SCRIPTS>": [os.path.realpath(t["scripts"]), t["scripts"]]}


def _save_raw(t: dict, label: str, res: dict) -> dict:
    roots = _root_map(t)
    surface = t.get("surface", "surface")
    norm_out = normalize_text(res["stdout"], roots)
    norm_err = normalize_text(res["stderr"], roots)
    rel_out = f"raw/{surface}/{label}.stdout"
    rel_err = f"raw/{surface}/{label}.stderr"
    _safe_write(t["root"], os.path.join(t["root"], rel_out), norm_out.encode("utf-8"))
    _safe_write(t["root"], os.path.join(t["root"], rel_err), norm_err.encode("utf-8"))
    argv = [os.path.basename(a) if os.path.isabs(a) else _CLAIM_ID_RE.sub("<CLAIM_ID>", a)
            for a in res["cmd"]][1:]
    return {"argv": argv, "exit_code": res["exit_code"], "timed_out": res["timed_out"],
            "executed": True,
            "normalized_stdout_sha256": hashlib.sha256(norm_out.encode("utf-8")).hexdigest(),
            "normalized_stderr_sha256": hashlib.sha256(norm_err.encode("utf-8")).hexdigest(),
            "raw_files": [rel_out, rel_err]}


def normalize_text(text: str, roots: dict) -> str:
    out = text
    for key, vals in roots.items():
        for v in vals:
            if v:
                out = out.replace(v, key)
    out = _ISO_RE.sub("<ISO>", out)
    out = _MIN_RE.sub("<MIN>", out)
    out = _CLAIM_ID_RE.sub("<CLAIM_ID>", out)
    out = re.sub(r'("params_sha256"\s*:\s*)"[0-9a-f]{64}"', r'\1"<PARAMS_SHA>"', out)
    return out


def _tree_snapshot(t: dict) -> dict:
    snap = {}
    roots = _root_map(t)
    for base in (t["state"], t["ws"]):
        for r, _d, files in os.walk(base):
            for f in files:
                p = os.path.join(r, f)
                rel = os.path.relpath(p, t["root"])
                try:
                    raw = Path(p).read_bytes()
                except OSError:
                    continue
                norm = normalize_text(raw.decode("utf-8", "replace"), roots).encode("utf-8")
                snap[rel] = {"mode": oct(os.stat(p).st_mode & 0o777),
                             "sha256_normalized": hashlib.sha256(norm).hexdigest()}
    return snap


def _command_record(t: dict, label: str, r: dict, artifacts=None) -> dict:
    roots = _root_map(t)
    rec = {"label": label, "exit_code": r["exit_code"], "timed_out": r["timed_out"],
           "executed": True,
           "normalized_stdout": normalize_text(r["stdout"], roots),
           "normalized_stderr": normalize_text(r["stderr"], roots),
           "raw": _save_raw(t, label, r)}
    rec["argv"] = rec["raw"]["argv"]
    rec["raw_files"] = rec["raw"]["raw_files"]
    rec.update({"normalized_stdout_sha256":
                hashlib.sha256(rec["normalized_stdout"].encode("utf-8")).hexdigest(),
                "normalized_stderr_sha256":
                hashlib.sha256(rec["normalized_stderr"].encode("utf-8")).hexdigest()})
    if artifacts is not None:
        rec["artifacts"] = artifacts
    return rec


def _surface_board(t: dict, product: bool):
    recs = []

    def run(label, argv):
        r = _run_one(t, argv)
        recs.append(_command_record(t, label, r))
        return r

    wd = [] if product else ["--work-dir", t["state"]]
    script = _script(t, ["kos-board.py", "kos_board.py"])
    run("show_initial", _py(script, ["show"] + wd))
    r = run("claim", _py(script, ["claim", "--role", "Executor（代码）", "--task", "SYN-001"] + wd))
    m = re.search(r"CLAIMED:\s*(\S+?)(?:（| \| )", r["stdout"])
    chosen = m.group(1) if m else "Ada"
    run("show_claimed", _py(script, ["show"] + wd))
    run("release", _py(script, ["set", chosen, "idle", "SYN-001"] + wd))
    run("show_released", _py(script, ["show"] + wd))
    return recs


def _surface_current(t: dict, product: bool):
    recs = []

    def run(label, argv):
        r = _run_one(t, argv)
        recs.append(_command_record(t, label, r))
        return r

    cur = _script(t, ["kos_current.py"])
    td = t["task_dir"]
    ins = os.path.join(td, "instructions")
    base = ["--task-dir", td]
    run("dispatch_initial", _py(cur, ["dispatch"] + base + [
        "--task-id", "SYN-001", "--active-step", "mock-r1", "--role", "Executor（代码）",
        "--package-path", os.path.join(ins, "mock-r1.md"),
        "--params-path", os.path.join(ins, "params.txt"),
        "--authorization-path", os.path.join(ins, "authority.md"),
        "--updated-by", "Pax", "--expect-rev", "0"]))
    run("verify_ready", _py(cur, ["verify"] + base + ["--role", "Executor（代码）"]))
    r = run("claim", _py(cur, ["claim"] + base + [
        "--role", "Executor（代码）", "--claimed-by", "Ada", "--expect-rev", "1"]))
    claim_id = None
    try:
        claim_id = json.loads(r["stdout"]).get("claim_id")
    except ValueError:
        m = re.search(r"claim_id[^0-9a-f]{1,16}([0-9a-f]{32})", r["stdout"])
        claim_id = m.group(1) if m else None
    report = os.path.join(td, "reports", "mock-r1.md")
    run("complete", _py(cur, ["complete"] + base + [
        "--expect-rev", "2", "--claim-id", claim_id or "missing",
        "--updated-by", "Ada", "--report-path", report,
        "--report-sha256", t["report_sha"]]))
    run("verify_completed", _py(cur, ["verify"] + base + ["--role", "Executor（代码）"]))
    run("dispatch_continuation", _py(cur, ["dispatch"] + base + [
        "--task-id", "SYN-001", "--active-step", "mock-r2", "--role", "Executor（代码）",
        "--package-path", os.path.join(ins, "mock-r1.md"),
        "--params-path", os.path.join(ins, "params.txt"),
        "--authorization-path", os.path.join(ins, "authority.md"),
        "--updated-by", "Pax", "--expect-rev", "3"]))
    return recs


def _surface_seat(t: dict, product: bool):
    if product:
        argv = _py(_script(t, ["kos-seat-preflight.py"]), ["--department", "code", "--json"])
    else:
        argv = _py(_script(t, ["kos_dispatch_preflight.py"]),
                   ["--task-id", "SYN-002", "--role", "Executor（代码）",
                    "--work-dir", t["state"], "--json"])
    r = _run_one(t, argv)
    return [_command_record(t, "seat_json", r)]


def _surface_report_lint(t: dict, product: bool):
    recs = []
    lint = _script(t, ["kos-report-lint.py", "kos_report_lint.py"])
    for label, body in (("good", _GOOD_REPORT), ("missing_badge_release", _BAD_REPORT)):
        p = os.path.join(t["tmp"], f"report-{label}.md")
        _safe_write(t["root"], p, body.encode("utf-8"))
        r = _run_one(t, _py(lint, [p]))
        recs.append(_command_record(t, label, r))
    return recs


def _surface_block(t: dict, product: bool):
    recs = []
    pkg = os.path.join(t["task_dir"], "instructions", "mock-r1.md")
    script = _script(t, ["kos-block.sh", "kos_block.sh"])
    for label, role, tag in (("block", "Executor（代码）", "block"),
                             ("invalid_role_refused", "NoSuchRole", "block-bad")):
        params = os.path.join(t["tmp"], f"{tag}-params.txt")
        block = os.path.join(t["tmp"], f"{tag}.txt")
        auth = os.path.join(t["task_dir"], "instructions", "authority.md")
        extra = ["--task-id", "SYN-001", "--task-dir", t["task_dir"],
                 "--active-step", "mock-r1", "--auth-path", auth, "--updated-by", "Pax"]
        if product:
            argv = ["/bin/bash", script, "Ada", "setup", pkg, params, block,
                    "--role", role] + extra
        else:
            who = "NoSuchRole" if label == "invalid_role_refused" else "Ada"
            argv = ["/bin/bash", script, who, "setup", pkg, params, block,
                    "--role", role, "--build-intent", "none"] + extra
        r = _run_one(t, argv)
        artifacts = {}
        if os.path.isfile(block):
            artifacts["block.txt"] = normalize_text(Path(block).read_text(encoding="utf-8"),
                                                    _root_map(t))
        recs.append(_command_record(t, label, r, artifacts=artifacts))
    return recs


def _surface_handoff(t: dict, product: bool):
    pkg = os.path.join(t["task_dir"], "instructions", "mock-r1.md")
    r = _run_one(t, _py(_script(t, ["kos_handoff.py"]), [
        "dispatch", "--packet", pkg, "--role", "Executor（代码）",
        "--task-name", "SYN-001"]))
    return [_command_record(t, "handoff_dispatch", r)]


_SURFACE_FUNCS = {"board": _surface_board, "current": _surface_current,
                  "seat": _surface_seat, "report_lint": _surface_report_lint,
                  "block": _surface_block, "handoff": _surface_handoff}


def run_surfaces(side: str, scripts_dir: str, work_dir: str, surfaces, work_root: str) -> dict:
    out = {}
    for name in surfaces:
        tree = build_tree(os.path.join(work_dir, side, name), side, scripts_dir, work_root)
        tree["surface"] = name
        try:
            out[name] = {"commands": _SURFACE_FUNCS[name](tree, side == "product"),
                         "state_after": _tree_snapshot(tree),
                         "_source_root": tree["root"]}
        except Refusal as exc:
            out[name] = {"error": exc.reason, "detail": exc.detail, "code": exc.code}
    return out


RAW_METADATA_FIELDS = ("argv", "exit_code", "timed_out", "executed", "raw_files",
                       "normalized_stdout_sha256", "normalized_stderr_sha256")
SIDE_SCRIPT_NAMES = {
    "product": {
        "board": ("kos-board.py",),
        "current": ("kos_current.py",),
        "seat": ("kos-seat-preflight.py", "kos_dispatch_preflight.py"),
        "report_lint": ("kos-report-lint.py", "kos_report_lint.py"),
        "block": ("kos-block.sh", "kos_block.sh"),
        "handoff": ("kos_handoff.py",),
    },
    "kit": {
        "board": ("kos-board.py", "kos_board.py"),
        "current": ("kos_current.py",),
        "seat": ("kos-seat-preflight.py", "kos_dispatch_preflight.py"),
        "report_lint": ("kos-report-lint.py", "kos_report_lint.py"),
        "block": ("kos-block.sh", "kos_block.sh"),
        "handoff": ("kos_handoff.py",),
    },
}
_COMMAND_SUBCOMMAND = {
    "board": {"show_initial": "show", "claim": "claim", "show_claimed": "show",
              "release": "set", "show_released": "show"},
    "current": {"dispatch_initial": "dispatch", "verify_ready": "verify",
                "claim": "claim", "complete": "complete",
                "verify_completed": "verify", "dispatch_continuation": "dispatch"},
    "report_lint": {"good": "report-good.md",
                    "missing_badge_release": "report-missing_badge_release.md"},
}
_MODE_RE = re.compile(r"^0o[0-7]{3}$")
_RESULT_KEYS = {"commands", "state_after", "_source_root"}
_COMMAND_KEYS_REQUIRED = {"label", "exit_code", "timed_out", "executed",
                          "normalized_stdout", "normalized_stderr", "raw",
                          "raw_files", "normalized_stdout_sha256",
                          "normalized_stderr_sha256"}
_COMMAND_KEYS_OPTIONAL = {"artifacts"}


def _expected_raw_files(surface: str, label: str) -> list:
    return [f"raw/{surface}/{label}.stdout", f"raw/{surface}/{label}.stderr"]


def _raw_files_valid(files, label: str, surface: str = "surface") -> bool:
    return isinstance(files, list) and files == _expected_raw_files(surface, label)


def _flag_value(argv: list, flag: str):
    try:
        i = argv.index(flag)
    except ValueError:
        return None
    return argv[i + 1] if i + 1 < len(argv) else None


def _argv_problems(surface: str, label: str, argv, side: str,
                   source_root=None) -> list:
    problems = []
    if not isinstance(argv, list) or not argv or any(not isinstance(x, str) for x in argv):
        return [f"{label}: argv invalid"]
    names = SIDE_SCRIPT_NAMES.get(side, {}).get(surface, ())
    if argv[0] == "-B":
        if len(argv) < 2:
            return [f"{label}: argv missing script"]
        script, tail = argv[1], argv[2:]
    else:
        script, tail = argv[0], argv[1:]
    if script not in names:
        problems.append(f"{label}: executable not allowed for {surface}: {script}")
    if surface in ("board", "current", "seat", "report_lint", "handoff") and argv[0] != "-B":
        problems.append(f"{label}: python surface argv missing -B")
    if surface == "block":
        if argv[0] == "-B":
            problems.append(f"{label}: block argv must invoke shell script directly")
        if len(tail) < 6 or tail[1] != "setup":
            problems.append(f"{label}: block argv missing setup arguments")
        role = _flag_value(tail, "--role")
        if label == "invalid_role_refused":
            if role != "NoSuchRole":
                problems.append(f"{label}: invalid-role argv must carry --role NoSuchRole")
        elif role in (None, "", "NoSuchRole"):
            problems.append(f"{label}: valid block argv lacks a valid --role")
        if side == "kit" and source_root is not None:
            if _flag_value(tail, "--build-intent") != "none":
                problems.append(f"{label}: kit block argv missing --build-intent none")
    elif surface == "board":
        expected = _COMMAND_SUBCOMMAND["board"].get(label)
        if not tail or tail[0] != expected:
            problems.append(f"{label}: board subcommand mismatch")
    elif surface == "current":
        expected = _COMMAND_SUBCOMMAND["current"].get(label)
        if not tail or tail[0] != expected:
            problems.append(f"{label}: current subcommand mismatch")
    elif surface == "seat":
        if "--json" not in tail:
            problems.append(f"{label}: seat argv missing --json")
    elif surface == "report_lint":
        expected = _COMMAND_SUBCOMMAND["report_lint"].get(label)
        if not tail or tail[0] != expected:
            problems.append(f"{label}: report-lint target mismatch")
    elif surface == "handoff":
        if not tail or tail[0] != "dispatch":
            problems.append(f"{label}: handoff subcommand mismatch")
    return problems


def _json_duplicate_problems(label: str, key: str, value: str) -> list:
    stripped = value.lstrip()
    if not stripped.startswith(("{", "[")):
        return []
    try:
        _strict_json(value)
    except ValueError as exc:
        return [f"{label}: {key} malformed/duplicate JSON: {exc}"]
    return []


def _source_raw_problems(surface: str, by_label: dict, source_root: str | None) -> list:
    problems = []
    if not isinstance(source_root, str) or not source_root:
        return [f"{surface}: physical source root required; unanchored records are invalid"]
    if not os.path.isdir(source_root) or os.path.islink(source_root):
        return [f"{surface}: physical source root missing {source_root!r}"]
    root_abs = os.path.realpath(source_root)
    expected_names = set()
    for label, c in by_label.items():
        for key, ext, sha_key in (
                ("normalized_stdout", "stdout", "normalized_stdout_sha256"),
                ("normalized_stderr", "stderr", "normalized_stderr_sha256")):
            rel = f"raw/{surface}/{label}.{ext}"
            expected_names.add(f"{label}.{ext}")
            p = os.path.join(source_root, rel)
            if os.path.islink(p) or not os.path.isfile(p):
                problems.append(f"{label}: raw file missing {rel}")
                continue
            real = os.path.realpath(p)
            try:
                inside = os.path.commonpath([root_abs, real]) == root_abs
            except ValueError:
                inside = False
            if not inside:
                problems.append(f"{label}: raw file escapes source {rel}")
                continue
            try:
                data = Path(p).read_bytes()
            except OSError as exc:
                problems.append(f"{label}: raw file unreadable {rel}: {exc}")
                continue
            try:
                decoded = data.decode("utf-8")
            except UnicodeDecodeError as exc:
                problems.append(f"{label}: raw file not UTF-8 {rel}: {exc}")
                continue
            if decoded != c.get(key):
                problems.append(f"{label}: raw file content mismatch {rel}")
            if hashlib.sha256(data).hexdigest() != c.get(sha_key):
                problems.append(f"{label}: raw file hash mismatch {rel}")
    rdir = os.path.join(source_root, "raw", surface)
    if os.path.islink(rdir) or not os.path.isdir(rdir):
        problems.append(f"{surface}: raw directory missing raw/{surface}")
    else:
        try:
            actual = set(os.listdir(rdir))
        except OSError as exc:
            actual = set()
            problems.append(f"{surface}: raw directory unreadable: {exc}")
        if actual != expected_names:
            problems.append(f"{surface}: raw file set mismatch {sorted(actual ^ expected_names)}")
    return problems


def _validate_record(surface: str, rec, side: str | None = None,
                     source_root: str | None = None) -> dict:
    problems = []
    if not isinstance(rec, dict):
        return {"valid": False, "problems": ["record absent"]}
    if "error" in rec:
        return {"valid": False, "problems": [f"error: {rec.get('error')}"],
                "error": rec.get("error")}
    if set(rec) - _RESULT_KEYS:
        problems.append(f"unexpected result keys {sorted(set(rec) - _RESULT_KEYS)}")
    cmds = rec.get("commands")
    state = rec.get("state_after")
    if not isinstance(cmds, list) or not cmds:
        problems.append("commands absent or empty")
    if not isinstance(state, dict) or not state:
        problems.append("state_after absent or empty")
    elif isinstance(state, dict):
        for rel, meta in state.items():
            if not isinstance(rel, str) or not rel or os.path.isabs(rel)                     or ".." in rel.split("/") or rel.startswith("/"):
                problems.append(f"unsafe state path {rel!r}")
                continue
            if not isinstance(meta, dict) or set(meta) != {"mode", "sha256_normalized"} \
                    or not isinstance(meta.get("mode"), str) \
                    or not _MODE_RE.match(meta["mode"]) \
                    or not isinstance(meta.get("sha256_normalized"), str) \
                    or not _SHA_RE.match(meta["sha256_normalized"]):
                problems.append(f"malformed state entry {rel}")
    by_label = {}
    if isinstance(cmds, list):
        for c in cmds:
            if not isinstance(c, dict):
                problems.append("command record not an object")
                continue
            label = c.get("label")
            if not isinstance(label, str) or not label:
                problems.append("command label missing")
                continue
            if label in by_label:
                problems.append(f"duplicate command label {label}")
                continue
            by_label[label] = c
            if set(c) - (_COMMAND_KEYS_REQUIRED | _COMMAND_KEYS_OPTIONAL | {"argv"}):
                problems.append(f"{label}: unexpected command keys {sorted(set(c) - (_COMMAND_KEYS_REQUIRED | _COMMAND_KEYS_OPTIONAL | {'argv'}))}")
            required_now = _COMMAND_KEYS_REQUIRED | {"argv"}
            if required_now - set(c):
                problems.append(f"{label}: missing command keys {sorted(required_now - set(c))}")
            if c.get("executed") is not True:
                problems.append(f"{label}: not executed")
            if c.get("timed_out") is not False:
                problems.append(f"{label}: timed_out")
            if type(c.get("exit_code")) is not int:
                problems.append(f"{label}: exit_code not int")
            else:
                expected_exit = EXPECTED_EXITS.get((surface, label))
                enforce_exit = side == "product" or (side == "kit" and surface == "block")
                if enforce_exit and expected_exit is not None and c["exit_code"] != expected_exit:
                    problems.append(f"{label}: harness/unexpected exit {c['exit_code']}")
            outs = {}
            for key, sha_key in (("normalized_stdout", "normalized_stdout_sha256"),
                                 ("normalized_stderr", "normalized_stderr_sha256")):
                value = c.get(key)
                if not isinstance(value, str):
                    problems.append(f"{label}: {key} missing")
                    continue
                digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
                outs[key] = digest
                if c.get(sha_key) != digest:
                    problems.append(f"{label}: {key} hash mismatch")
                problems.extend(_json_duplicate_problems(label, key, value))
            raw_files = c.get("raw_files")
            if not _raw_files_valid(raw_files, label, surface):
                problems.append(f"{label}: raw_files invalid")
            argv = c.get("argv")
            if argv is None and isinstance(c.get("raw"), dict):
                argv = c["raw"].get("argv")
            problems.extend(_argv_problems(surface, label, argv, side or "product", source_root))
            raw = c.get("raw")
            if not isinstance(raw, dict):
                problems.append(f"{label}: raw metadata missing")
                continue
            if set(raw) != set(RAW_METADATA_FIELDS):
                problems.append(f"{label}: raw metadata fields invalid {sorted(raw)}")
            if raw.get("executed") is not True or raw.get("timed_out") is not False:
                problems.append(f"{label}: raw execution flags invalid")
            if type(raw.get("exit_code")) is not int or raw.get("exit_code") != c.get("exit_code"):
                problems.append(f"{label}: raw.exit_code mismatch")
            raw_argv = raw.get("argv")
            if not isinstance(raw_argv, list) or not raw_argv or any(not isinstance(x, str) for x in raw_argv):
                problems.append(f"{label}: raw.argv invalid")
            elif argv is not None and raw_argv != argv:
                problems.append(f"{label}: raw.argv mismatch")
            if raw.get("raw_files") != raw_files:
                problems.append(f"{label}: raw.raw_files mismatch")
            for key, sha_key in (("normalized_stdout", "normalized_stdout_sha256"),
                                 ("normalized_stderr", "normalized_stderr_sha256")):
                if key in outs and raw.get(sha_key) != outs[key]:
                    problems.append(f"{label}: raw {key} hash mismatch")
            if "artifacts" in c:
                art = c["artifacts"]
                if not isinstance(art, dict) or any(not isinstance(k, str) or not isinstance(v, str)
                                                    for k, v in art.items()):
                    problems.append(f"{label}: artifacts malformed")
    expected_labels = sorted(REQUIRED_COMMANDS[surface])
    if sorted(by_label) != expected_labels:
        problems.append(f"command set mismatch {sorted(by_label)} expected {expected_labels}")
    if by_label:
        problems.extend(_source_raw_problems(surface, by_label, source_root))
    return {"valid": not problems, "problems": problems, "commands": by_label}


SEAT_POLICY_KEYS = ("require_free", "pending_identities")


class SeatCanonical(dict):
    """Canonical seat observation with explicit policy observability.

    Shared observable fields (decision, eligible free/busy identity sets and
    internal consistency) compare directly.  Policy fields (threshold and
    pending identities) compare only when BOTH sides expose every required
    policy key; a missing key is an explicit unknown, never inferred and never
    equal.  Refusal/reason wording is not part of the canonical value.
    """

    def __init__(self, shared: dict, policy: dict):
        super().__init__(shared)
        self.policy = {k: policy[k] for k in SEAT_POLICY_KEYS if k in policy}
        self.policy_missing = [k for k in SEAT_POLICY_KEYS if k not in self.policy]
        self["policy"] = dict(self.policy)
        self["policy_missing"] = list(self.policy_missing)

    def _shared(self) -> dict:
        return {k: v for k, v in self.items() if k not in ("policy", "policy_missing")}

    def __eq__(self, other):
        if not isinstance(other, SeatCanonical):
            return False
        if self._shared() != other._shared():
            return False
        if self.policy_missing or other.policy_missing:
            return False
        return all(self.policy.get(k) == other.policy.get(k) for k in SEAT_POLICY_KEYS)


def seat_policy_observation(product: SeatCanonical, kit: SeatCanonical) -> dict:
    p_keys = set(product.policy)
    k_keys = set(kit.policy)
    conflicts = sorted(k for k in p_keys & k_keys if product.policy[k] != kit.policy[k])
    return {
        "required_policy": list(SEAT_POLICY_KEYS),
        "product_missing": sorted(set(SEAT_POLICY_KEYS) - p_keys),
        "kit_missing": sorted(set(SEAT_POLICY_KEYS) - k_keys),
        "product_only": sorted(p_keys - k_keys),
        "kit_only": sorted(k_keys - p_keys),
        "observed_conflicts": conflicts,
        "product_policy": dict(product.policy),
        "kit_policy": dict(kit.policy),
    }


def canonical_seat_product(doc: dict, exit_code: int) -> SeatCanonical:
    if not isinstance(doc, dict) or not isinstance(doc.get("workers"), list):
        raise ValueError("product seat JSON missing workers")
    for key in ("free", "total", "require_free"):
        if type(doc.get(key)) is not int:
            raise ValueError(f"product seat JSON missing {key}")
    workers = doc["workers"]
    if any(not isinstance(w, dict) or not isinstance(w.get("name"), str) for w in workers):
        raise ValueError("product seat JSON has malformed worker entry")
    free_ids = sorted(w["name"] for w in workers
                      if w.get("free") is True and w.get("pending") is False
                      and w.get("badge") == "空闲" and not w.get("task")
                      and not w.get("queue_task"))
    pending_ids = sorted(w["name"] for w in workers if w.get("pending") is True)
    busy_ids = sorted(w["name"] for w in workers
                      if w["name"] not in free_ids and w["name"] not in pending_ids
                      and (w.get("badge") == "工作中" or bool(w.get("task"))
                           or bool(w.get("queue_task"))))
    counts_consistent = (doc["free"] == len(free_ids) and doc["total"] == len(workers))
    flags_consistent = all(not (w.get("pending") is True and w.get("free") is True)
                           for w in workers)
    consistent = counts_consistent and flags_consistent
    decision = "allow" if (exit_code == 0 and consistent
                           and doc["free"] >= doc["require_free"]) else "refuse"
    policy = {"require_free": doc["require_free"],
              "pending_identities": pending_ids}
    return SeatCanonical({"decision": decision, "free_identities": free_ids,
                          "busy_identities": busy_ids,
                          "internally_consistent": consistent}, policy)


def canonical_seat_kit(doc: dict, exit_code: int) -> SeatCanonical:
    if not isinstance(doc, dict) or not isinstance(doc.get("checks"), dict):
        raise ValueError("kit seat JSON missing checks")
    checks = doc["checks"]
    if not isinstance(checks.get("free_seats"), list) or not isinstance(doc.get("ok"), bool) \
            or not isinstance(doc.get("reasons"), list):
        raise ValueError("kit seat JSON missing free_seats/ok/reasons")
    if any(not isinstance(x, str) for x in checks["free_seats"]):
        raise ValueError("kit free_seats has non-string identity")
    free_ids = sorted(checks["free_seats"])
    board_claimants = checks.get("board_claimants", [])
    if not isinstance(board_claimants, list) or any(
            not isinstance(x, str) for x in board_claimants):
        raise ValueError("kit board_claimants malformed")
    busy_ids = sorted(x for x in board_claimants if x not in free_ids)
    decision = "allow" if (doc["ok"] is True and not doc["reasons"]
                           and exit_code == 0) else "refuse"
    consistent = (doc["ok"] is True) == (decision == "allow")
    policy = {}
    threshold = checks.get("require_free", doc.get("require_free"))
    if threshold is not None:
        if type(threshold) is not int:
            raise ValueError("kit require_free not int")
        policy["require_free"] = threshold
    if "pending_identities" in checks:
        pending = checks["pending_identities"]
        if not isinstance(pending, list) or any(not isinstance(x, str) for x in pending):
            raise ValueError("kit pending_identities malformed")
        policy["pending_identities"] = sorted(pending)
    return SeatCanonical({"decision": decision, "free_identities": free_ids,
                          "busy_identities": busy_ids,
                          "internally_consistent": consistent}, policy)


def _canonical_board(by_label: dict) -> dict:
    claim_out = by_label["claim"]["normalized_stdout"]
    m = re.search(r"CLAIMED:\s*(\S+?)(?:（| \| )", claim_out)
    claimant = m.group(1) if m else None
    show_claimed = by_label["show_claimed"]["normalized_stdout"]
    show_released = by_label["show_released"]["normalized_stdout"]
    claimed_row = any(line.strip().startswith(claimant or "\0") and "工作中" in line
                      and "SYN-001" in line for line in show_claimed.splitlines())
    released_row = any(line.strip().startswith(claimant or "\0") and "空闲" in line
                       and "SYN-001" in line and "工作中" not in line
                       for line in show_released.splitlines())
    return {"claimant": claimant, "claim_exit_ok": by_label["claim"]["exit_code"] == 0,
            "claimed_transition": claimed_row,
            "release_exit_ok": by_label["release"]["exit_code"] == 0,
            "released_transition": released_row,
            "extra_claim_id_line": "CLAIM_ID:" in claim_out,
            "release_audit_warning": "AUDIT-WARNING" in by_label["release"]["normalized_stderr"],
            "show_ok": [by_label[k]["exit_code"] == 0
                        for k in ("show_initial", "show_claimed", "show_released")]}


def _canonical_current(by_label: dict) -> dict:
    rows = []
    for label in REQUIRED_COMMANDS["current"]:
        cmd = by_label[label]
        entry = {"label": label, "exit_code": cmd["exit_code"], "state": None,
                 "revision": None, "report_bound": False, "active_step": None}
        try:
            doc = _strict_json(cmd["normalized_stdout"])
            if isinstance(doc, dict):
                entry["state"] = doc.get("state")
                entry["revision"] = doc.get("revision")
                entry["report_bound"] = bool(doc.get("report_path")
                                             and _SHA_RE.match(str(doc.get("report_sha256") or "")))
                entry["active_step"] = doc.get("active_step")
        except ValueError:
            pass
        rows.append(entry)
    return {"steps": rows}


def _canonical_report_lint(by_label: dict) -> dict:
    out = {}
    for label in REQUIRED_COMMANDS["report_lint"]:
        cmd = by_label[label]
        codes = sorted(set(re.findall(r"\bR\d+_[A-Z0-9_]+\b",
                                      cmd["normalized_stdout"] + cmd["normalized_stderr"])))
        out[label] = {"exit_code": cmd["exit_code"], "finding_codes": codes}
    return out


def _block_features(text) -> dict:
    lines = text.splitlines() if isinstance(text, str) else []
    return {"rendered": isinstance(text, str), "empty": not bool(text and text.strip()),
            "line_count": len(lines),
            "task_line": bool(lines and lines[0].startswith("任务：SYN-001")),
            "role_line": any(l.startswith("角色：") for l in lines),
            "package_line": any(l.startswith("包路径：<WORK>/ws/SYN-001/instructions/mock-r1.md")
                                for l in lines),
            "sha_line": any(re.match(r"^SHA-256：[0-9a-f]{64}$", l) for l in lines),
            "authorization_line": "授权，直接执行" in lines,
            "claim_footer": any("claim" in l and "禁止代领" in l for l in lines),
            "release_footer": any("set " in l and "idle" in l and "PM 不代收" in l for l in lines)}


def _canonical_block(by_label: dict) -> dict:
    out = {}
    for label in REQUIRED_COMMANDS["block"]:
        cmd = by_label[label]
        text = (cmd.get("artifacts") or {}).get("block.txt")
        feat = _block_features(text)
        feat["exit_code"] = cmd["exit_code"]
        out[label] = feat
    return out


def _canonical_handoff(by_label: dict) -> dict:
    cmd = by_label["handoff_dispatch"]
    feat = _block_features(cmd["normalized_stdout"])
    feat["exit_code"] = cmd["exit_code"]
    return feat


_CANONICAL = {"board": _canonical_board, "current": _canonical_current,
              "report_lint": _canonical_report_lint, "block": _canonical_block,
              "handoff": _canonical_handoff}


def evaluate_surface(surface: str, side: str, rec, source_root: str | None = None) -> dict:
    if source_root is None and isinstance(rec, dict):
        source_root = rec.get("_source_root")
    if not isinstance(source_root, str) or not source_root:
        return {"valid": False,
                "problems": [f"{surface}: physical source root required; "
                             "unanchored records never validate or compare equal"]}
    v = _validate_record(surface, rec, side, source_root)
    if not v["valid"]:
        return {"valid": False, "problems": v["problems"]}
    by_label = v["commands"]
    try:
        if surface == "seat":
            doc = _strict_json(by_label["seat_json"]["normalized_stdout"])
            canon = (canonical_seat_product if side == "product" else canonical_seat_kit)(
                doc, by_label["seat_json"]["exit_code"])
        else:
            canon = _CANONICAL[surface](by_label)
    except (ValueError, KeyError, TypeError) as exc:
        return {"valid": False, "problems": [f"malformed canonical input: {exc}"]}
    return {"valid": True, "canonical": canon, "problems": []}


def _diff_paths(a, b, prefix="") -> list:
    out = []
    if type(a) is not type(b):
        return [prefix or "$"]
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{prefix}.{k}" if prefix else k)
            else:
                out.extend(_diff_paths(a[k], b[k], f"{prefix}.{k}" if prefix else k))
    elif isinstance(a, list):
        if len(a) != len(b):
            return [prefix or "$"]
        for i, (x, y) in enumerate(zip(a, b)):
            out.extend(_diff_paths(x, y, f"{prefix}[{i}]"))
    elif a != b:
        return [prefix or "$"]
    return out


def _fixture_source_errors(source, manifest_sha256=None):
    if not isinstance(source, str) or not source:
        return ["physical source directory required for compare_surfaces"]
    if not os.path.isdir(source) or os.path.islink(source):
        return [f"physical source directory missing: {source}"]
    if not os.path.isfile(os.path.join(source, MANIFEST_FILE)):
        return None
    report = validate_fixture_dir(source, manifest_sha256=manifest_sha256)
    if report.get("status") != "ok":
        return report.get("errors") or ["fixture source invalid"]
    return None


def _invalid_compare(detail_by_surface=None, source_errors=None) -> dict:
    surfaces = {}
    for name in SURFACES:
        surfaces[name] = {
            "classification": "invalid", "semantic_equal": False, "wire_equal": False,
            "detail": (detail_by_surface or {}).get(name, "invalid evidence"),
            "product": "invalid", "kit": "invalid",
        }
    out = {"schema": SCHEMA_SHADOW, "status": "invalid", "equal": False,
           "semantic_equal": False, "divergences": list(SURFACES),
           "semantic_divergences": list(SURFACES), "semantic_gaps": [],
           "format_differences": [], "unavailable": [], "invalid": list(SURFACES),
           "unknown": [], "surfaces": surfaces}
    if source_errors:
        out["source_errors"] = source_errors
    return out


def _has_record_source(records) -> bool:
    """True when records carry the physical capture root embedded by run_surfaces."""
    if not isinstance(records, dict):
        return False
    return any(isinstance(v, dict) and isinstance(v.get("_source_root"), str)
               and bool(v.get("_source_root")) for v in records.values())


def compare_surfaces(product: dict, kit: dict, product_source=None, kit_source=None,
                     product_manifest_sha256=None, kit_manifest_sha256=None) -> dict:
    p_root_in = product_source if isinstance(product_source, str) and product_source else None
    k_root_in = kit_source if isinstance(kit_source, str) and kit_source else None
    source_errors = {}
    if p_root_in is None:
        if not _has_record_source(product):
            source_errors["product"] = [
                "physical source directory required for compare_surfaces"]
    else:
        p_src_err = _fixture_source_errors(p_root_in, product_manifest_sha256)
        if p_src_err:
            source_errors["product"] = p_src_err
    if k_root_in is None:
        if not _has_record_source(kit):
            source_errors["kit"] = [
                "physical source directory required for compare_surfaces"]
    else:
        k_src_err = _fixture_source_errors(k_root_in, kit_manifest_sha256)
        if k_src_err:
            source_errors["kit"] = k_src_err
    if source_errors:
        return _invalid_compare(source_errors=source_errors)
    if not isinstance(product, dict) or not isinstance(kit, dict):
        return _invalid_compare()
    surfaces = {}
    semantic_gaps, format_differences, unavailable = [], [], []
    invalid, unknown = [], []
    for name in SURFACES:
        p = product.get(name)
        k = kit.get(name)
        if isinstance(k, dict) and k.get("error") == "missing_kit_surface" and \
                isinstance(p, dict) and "error" not in p:
            surfaces[name] = {"classification": "unavailable", "semantic_equal": False,
                              "wire_equal": False, "detail": "missing_kit_surface",
                              "product": "captured", "kit": "missing_kit_surface"}
            unavailable.append(name)
            continue
        pv = evaluate_surface(name, "product", p, p_root_in)
        kv = evaluate_surface(name, "kit", k, k_root_in)
        if not pv["valid"] or not kv["valid"]:
            surfaces[name] = {"classification": "invalid", "semantic_equal": False,
                              "wire_equal": False,
                              "detail": {"product": pv["problems"], "kit": kv["problems"]}}
            invalid.append(name)
            continue
        wire_equal = (isinstance(p, dict) and isinstance(k, dict)
                      and p.get("commands") == k.get("commands")
                      and p.get("state_after") == k.get("state_after"))
        if name == "seat":
            pcanon, kcanon = pv["canonical"], kv["canonical"]
            policy_info = seat_policy_observation(pcanon, kcanon)
            shared_equal = pcanon._shared() == kcanon._shared()
            if not shared_equal:
                surfaces[name] = {
                    "classification": "semantic_gap", "semantic_equal": False,
                    "wire_equal": wire_equal,
                    "detail": {"canonical_diff": _diff_paths(pcanon, kcanon),
                               "policy": policy_info},
                    "product": "captured", "kit": "captured"}
                semantic_gaps.append(name)
                continue
            if policy_info["observed_conflicts"]:
                surfaces[name] = {
                    "classification": "semantic_gap", "semantic_equal": False,
                    "wire_equal": wire_equal,
                    "detail": {"reason": "policy_mismatch", "policy": policy_info},
                    "product": "captured", "kit": "captured"}
                semantic_gaps.append(name)
                continue
            if policy_info["product_missing"] or policy_info["kit_missing"]:
                surfaces[name] = {
                    "classification": "unknown_policy", "semantic_equal": False,
                    "wire_equal": False,
                    "detail": {"reason": "policy_unobservable", "policy": policy_info},
                    "policy_unobservable": policy_info,
                    "product": "captured", "kit": "captured"}
                unknown.append(name)
                continue
            semantic_equal = True
        else:
            semantic_equal = pv["canonical"] == kv["canonical"]
        if not semantic_equal:
            surfaces[name] = {"classification": "semantic_gap", "semantic_equal": False,
                              "wire_equal": wire_equal,
                              "detail": {"canonical_diff": _diff_paths(pv["canonical"], kv["canonical"])},
                              "product": "captured", "kit": "captured"}
            semantic_gaps.append(name)
        elif not wire_equal:
            surfaces[name] = {"classification": "format_difference", "semantic_equal": True,
                              "wire_equal": False,
                              "detail": "same canonical semantics, different wire format/diagnostics",
                              "product": "captured", "kit": "captured"}
            format_differences.append(name)
        else:
            surfaces[name] = {"classification": "equivalent", "semantic_equal": True,
                              "wire_equal": True, "detail": "equal semantics and wire",
                              "product": "captured", "kit": "captured"}
    divergences = semantic_gaps + unavailable + invalid + unknown
    if invalid:
        status = "invalid"
    elif semantic_gaps or unavailable:
        status = "diverged"
    elif unknown:
        status = "unknown"
    else:
        status = "equal"
    semantic_equal = status == "equal"
    return {"schema": SCHEMA_SHADOW, "status": status, "equal": semantic_equal,
            "semantic_equal": semantic_equal, "divergences": divergences,
            "semantic_divergences": divergences, "semantic_gaps": semantic_gaps,
            "format_differences": format_differences, "unavailable": unavailable,
            "invalid": invalid, "unknown": unknown, "surfaces": surfaces}


def _scripts_digest(scripts_dir: str) -> str:
    entries = []
    for r, _d, files in os.walk(scripts_dir):
        for f in files:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, scripts_dir)
            entries.append((rel, hashlib.sha256(Path(p).read_bytes()).hexdigest()))
    entries.sort()
    return hashlib.sha256(json.dumps(entries).encode("utf-8")).hexdigest()


def _command_receipt(c: dict) -> dict:
    artifacts = c.get("artifacts")
    artifact_hashes = None
    if isinstance(artifacts, dict):
        artifact_hashes = {k: hashlib.sha256(str(v).encode("utf-8")).hexdigest()
                           for k, v in sorted(artifacts.items())}
    raw = c.get("raw")
    return {"label": c.get("label"), "exit_code": c.get("exit_code"),
            "timed_out": c.get("timed_out"), "executed": c.get("executed"),
            "argv": c.get("argv"), "raw_files": c.get("raw_files"),
            "raw": dict(raw) if isinstance(raw, dict) else raw,
            "normalized_stdout_sha256": c.get("normalized_stdout_sha256"),
            "normalized_stderr_sha256": c.get("normalized_stderr_sha256"),
            "artifacts_sha256": artifact_hashes}


def _manifest_entry(doc: dict, data: bytes, fixture_dir=None) -> dict:
    result = doc.get("result") if isinstance(doc, dict) else {}
    commands = []
    if isinstance(result, dict) and isinstance(result.get("commands"), list):
        for c in result["commands"]:
            if isinstance(c, dict):
                commands.append(_command_receipt(c))
    raw_files_sha256 = {}
    if fixture_dir is not None:
        for c in commands:
            files = c.get("raw_files")
            if not isinstance(files, list):
                continue
            for rel in files:
                if not isinstance(rel, str):
                    continue
                p = os.path.join(fixture_dir, rel)
                try:
                    if not os.path.islink(p) and os.path.isfile(p):
                        raw_files_sha256[rel] = hashlib.sha256(Path(p).read_bytes()).hexdigest()
                    else:
                        raw_files_sha256[rel] = None
                except OSError:
                    raw_files_sha256[rel] = None
    state = result.get("state_after") if isinstance(result, dict) else {}
    if not isinstance(state, dict):
        state = {}
    return {"file": doc.get("surface", "") + ".json" if isinstance(doc, dict) else "",
            "surface": doc.get("surface") if isinstance(doc, dict) else None,
            "sha256": hashlib.sha256(data).hexdigest(),
            "provenance": doc.get("provenance") if isinstance(doc, dict) else None,
            "commands": commands,
            "raw_files_sha256": raw_files_sha256,
            "state_sha256": hashlib.sha256(
                json.dumps(state, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest(),
            "state_files": len(state)}


def build_manifest(fixture_dir: str) -> dict:
    fixtures = {}
    for name in FIXTURE_FILES:
        p = os.path.join(fixture_dir, name)
        data = Path(p).read_bytes()
        doc = _strict_json(data.decode("utf-8"))
        fixtures[name] = _manifest_entry(doc, data, fixture_dir)
    return {"schema": SCHEMA_MANIFEST, "fixtures": fixtures,
            "fixture_files": list(FIXTURE_FILES), "provenance": dict(PROVENANCE),
            "normalizations": list(NORMALIZATIONS)}


def _strict_json(text: str):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError(f"duplicate key: {k}")
            out[k] = v
        return out
    return json.loads(text, object_pairs_hook=pairs)


FIXTURE_DOC_KEYS = {"schema", "surface", "producer", "provenance", "normalization", "result"}
FIXTURE_RESULT_KEYS = {"commands", "state_after"}
FIXTURE_COMMAND_REQUIRED = {
    "label", "exit_code", "timed_out", "executed", "normalized_stdout",
    "normalized_stderr", "raw", "argv", "raw_files", "normalized_stdout_sha256",
    "normalized_stderr_sha256"}
FIXTURE_STATE_KEYS = {"mode", "sha256_normalized"}


def _validate_fixture_doc(name: str, doc, manifest_entry, fixture_dir=None) -> list:
    errors = []
    surface = name[:-5]
    if not isinstance(doc, dict):
        return [f"{name}: not an object"]
    if set(doc) != FIXTURE_DOC_KEYS:
        errors.append(f"{name}: document keys mismatch {sorted(doc)}")
    if doc.get("schema") != SCHEMA_FIXTURE:
        errors.append(f"{name}: bad schema {doc.get('schema')!r}")
    if doc.get("surface") != surface:
        errors.append(f"{name}: surface mismatch")
    if doc.get("producer") != "product":
        errors.append(f"{name}: producer must be product")
    if doc.get("normalization") != list(NORMALIZATIONS):
        errors.append(f"{name}: normalization list mismatch")
    prov = doc.get("provenance")
    if not isinstance(prov, dict) or prov.get("product_archive_sha256") != PINNED_PRODUCT_ARCHIVE_SHA256 \
            or prov.get("product_scripts_digest") != PINNED_PRODUCT_SCRIPTS_DIGEST:
        errors.append(f"{name}: provenance mismatch")
    result = doc.get("result")
    if not isinstance(result, dict) or "error" in result:
        errors.append(f"{name}: result missing or error")
        return errors
    if set(result) != FIXTURE_RESULT_KEYS:
        errors.append(f"{name}: result keys mismatch {sorted(result)}")
    record_report = _validate_record(surface, result, "product", fixture_dir)
    errors.extend(f"{name}: {p}" for p in record_report["problems"])
    commands = result.get("commands") if isinstance(result.get("commands"), list) else []
    if isinstance(manifest_entry, dict):
        expected_cmds = manifest_entry.get("commands", [])
        actual_cmds = [_command_receipt(c) for c in commands if isinstance(c, dict)]
        if expected_cmds != actual_cmds:
            errors.append(f"{name}: command receipts do not match manifest")
        mraw = manifest_entry.get("raw_files_sha256")
        if isinstance(mraw, dict):
            expected_raw = set()
            for c in commands:
                if isinstance(c, dict) and isinstance(c.get("raw_files"), list):
                    expected_raw.update(x for x in c["raw_files"] if isinstance(x, str))
            if set(mraw) != expected_raw:
                errors.append(f"{name}: manifest raw_files_sha256 key set mismatch")
            for c in commands:
                if not isinstance(c, dict):
                    continue
                label = c.get("label")
                rf = c.get("raw_files")
                if not isinstance(rf, list):
                    continue
                for rel, sha_key in ((rf[0] if len(rf) > 0 else None, "normalized_stdout_sha256"),
                                     (rf[1] if len(rf) > 1 else None, "normalized_stderr_sha256")):
                    if isinstance(rel, str) and mraw.get(rel) != c.get(sha_key):
                        errors.append(f"{name}:{label}: manifest raw hash mismatch {rel}")
        if manifest_entry.get("surface") != surface:
            errors.append(f"{name}: manifest surface mismatch")
        state = result.get("state_after") if isinstance(result, dict) else {}
        if isinstance(state, dict) and manifest_entry.get("state_sha256") != hashlib.sha256(
                json.dumps(state, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest():
            errors.append(f"{name}: state digest mismatch")
        if manifest_entry.get("provenance") != prov:
            errors.append(f"{name}: manifest provenance mismatch")
    return errors


def validate_fixture_dir(fixture_dir: str, manifest_sha256=None) -> dict:
    expected = PINNED_FIXTURE_MANIFEST_SHA256 if manifest_sha256 is None else manifest_sha256
    errors = []
    mpath = os.path.join(fixture_dir, MANIFEST_FILE)
    if os.path.islink(mpath) or not os.path.isfile(mpath):
        return {"status": "invalid", "errors": ["manifest missing"], "surfaces": []}
    mdata = Path(mpath).read_bytes()
    actual_sha = hashlib.sha256(mdata).hexdigest()
    if expected == "TO_COMPUTE" or actual_sha != expected:
        errors.append("manifest digest does not match pinned value")
    try:
        manifest = _strict_json(mdata.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        return {"status": "invalid", "errors": errors + [f"manifest invalid JSON: {exc}"],
                "surfaces": []}
    if manifest.get("schema") != SCHEMA_MANIFEST:
        errors.append("manifest schema mismatch")
    if manifest.get("provenance") != dict(PROVENANCE):
        errors.append("manifest provenance mismatch")
    if manifest.get("fixture_files") != list(FIXTURE_FILES):
        errors.append("manifest fixture_files mismatch")
    if manifest.get("normalizations") != list(NORMALIZATIONS):
        errors.append("manifest normalizations mismatch")
    if set(manifest) != {"schema", "fixtures", "fixture_files", "provenance", "normalizations"}:
        errors.append("manifest keys mismatch")
    entries = manifest.get("fixtures")
    if not isinstance(entries, dict) or sorted(entries) != sorted(FIXTURE_FILES):
        errors.append("manifest fixture set mismatch")
        entries = entries if isinstance(entries, dict) else {}
    present = sorted(f for f in os.listdir(fixture_dir)
                     if f.endswith(".json") and f != MANIFEST_FILE)
    if present != sorted(FIXTURE_FILES):
        errors.append(f"fixture directory file set mismatch: {present}")
    for name in FIXTURE_FILES:
        if name not in entries:
            errors.append(f"{name}: missing from manifest")
            continue
        p = os.path.join(fixture_dir, name)
        if os.path.islink(p) or not os.path.isfile(p):
            errors.append(f"{name}: fixture missing or symlink")
            continue
        data = Path(p).read_bytes()
        if hashlib.sha256(data).hexdigest() != entries[name].get("sha256"):
            errors.append(f"{name}: fixture digest mismatch")
        try:
            doc = _strict_json(data.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            errors.append(f"{name}: invalid JSON: {exc}")
            continue
        errors.extend(_validate_fixture_doc(name, doc, entries[name], fixture_dir))
    return {"status": "ok" if not errors else "invalid", "errors": errors,
            "surfaces": list(SURFACES) if not errors else [], "manifest_sha256": actual_sha}


def cmd_capture(args) -> int:
    guard_opt_in()
    product = guard_explicit_root(args.product_scripts, "product-scripts")
    digest = _scripts_digest(product)
    if PINNED_PRODUCT_SCRIPTS_DIGEST != "TO_COMPUTE" and digest != PINNED_PRODUCT_SCRIPTS_DIGEST:
        raise Refusal("wrong_root", "product-scripts do not match pinned provenance", 12)
    work = guard_fresh_destination(args.work_dir, "work-dir")
    out = guard_fresh_destination(args.out, "out")
    guard_isolated_layout({"product-scripts": product, "work-dir": args.work_dir,
                           "out": args.out})
    os.makedirs(work, mode=0o755, exist_ok=True)
    os.makedirs(out, mode=0o755, exist_ok=True)
    result = run_surfaces("product", product, work, SURFACES, args.work_dir)
    written = []
    for name in SURFACES:
        surface_res = result[name]
        for c in surface_res.get("commands", []) if isinstance(surface_res, dict) else []:
            for rel in c.get("raw_files", []):
                src = os.path.join(work, "product", name, rel)
                if os.path.isfile(src) and not os.path.islink(src):
                    _safe_write(out, os.path.join(out, rel), Path(src).read_bytes())
        doc_result = ({k: v for k, v in surface_res.items() if k != "_source_root"}
                      if isinstance(surface_res, dict) else surface_res)
        doc = {"schema": SCHEMA_FIXTURE, "surface": name, "producer": "product",
               "provenance": dict(PROVENANCE), "normalization": list(NORMALIZATIONS),
               "result": doc_result}
        data = (json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
        p = os.path.join(out, name + ".json")
        _safe_write(out, p, data)
        written.append({"surface": name, "sha256": hashlib.sha256(data).hexdigest()})
    manifest = build_manifest(out)
    mdata = (json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    _safe_write(out, os.path.join(out, MANIFEST_FILE), mdata)
    print(json.dumps({"status": "captured", "fixtures": written,
                      "manifest_sha256": hashlib.sha256(mdata).hexdigest()},
                     ensure_ascii=False, indent=2))
    return 0


def cmd_shadow(args) -> int:
    guard_opt_in()
    product = guard_explicit_root(args.product_scripts, "product-scripts")
    kit = guard_explicit_root(args.kit_scripts, "kit-scripts")
    work = guard_fresh_destination(args.work_dir, "work-dir")
    guard_isolated_layout({"product-scripts": product, "kit-scripts": kit,
                           "work-dir": args.work_dir})
    os.makedirs(work, mode=0o755, exist_ok=True)
    prod_res = run_surfaces("product", product, os.path.join(work, "product-root"),
                            SURFACES, args.work_dir)
    kit_res = run_surfaces("kit", kit, os.path.join(work, "kit-root"),
                           SURFACES, args.work_dir)
    cmp = compare_surfaces(prod_res, kit_res)
    print(json.dumps(cmp, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if cmp["status"] == "equal" else 1


def cmd_check(args) -> int:
    fixture = guard_explicit_root(args.fixture, "fixture")
    if os.path.islink(fixture):
        raise Refusal("wrong_root", "fixture must not be a symlink", 12)
    report = validate_fixture_dir(fixture)
    if report["status"] != "ok":
        print(json.dumps({"status": "invalid", "errors": report["errors"], "surfaces": []},
                         ensure_ascii=False, indent=2))
        return 1
    print(json.dumps({"status": "ok", "surfaces": report["surfaces"],
                      "manifest_sha256": report["manifest_sha256"]},
                     ensure_ascii=False, indent=2))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="kos_product_contract.py")
    sub = parser.add_subparsers(dest="command")
    p_cap = sub.add_parser("capture")
    p_cap.add_argument("--product-scripts", required=True)
    p_cap.add_argument("--out", required=True)
    p_cap.add_argument("--work-dir", required=True)
    p_sh = sub.add_parser("shadow")
    p_sh.add_argument("--product-scripts", required=True)
    p_sh.add_argument("--kit-scripts", required=True)
    p_sh.add_argument("--work-dir", required=True)
    p_ch = sub.add_parser("check")
    p_ch.add_argument("--fixture", required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        return 2
    if not args.command:
        print(json.dumps({"status": "refused", "reason": "adapter_disabled",
                          "detail": "no subcommand"}, ensure_ascii=False))
        return 2
    try:
        if args.command == "capture":
            return cmd_capture(args)
        if args.command == "shadow":
            return cmd_shadow(args)
        if args.command == "check":
            return cmd_check(args)
    except Refusal as exc:
        print(json.dumps({"status": "refused", "reason": exc.reason, "detail": exc.detail,
                          "exit_code": exc.code}, ensure_ascii=False))
        return exc.code
    return 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""kos-plan-check: read-only F-01 planning-lifecycle checks (phase doc KOS-WORKSPACE-001-PHASE-R2, S4).

Modes (exactly one per run):

* ``--lifecycle``        the Assignment's planning authority: before Plan Approval only ``plan_only`` and every AUTH
                         excludes ``source_change`` (V-F01-1); plan / phase doc / AUTH bindings agree with the file
                         bytes and the approving Decision (V-F01-2); an unconfirmed revision is substantive (V-F01-3);
                         no cross-action ``supersedes_ref`` (V-F01-4); every top-level AUTH resolves through A-01,
                         including ``decision_source`` and every ``kos.*`` extension (V-F01-5, V-X-1)
* ``--fast-path``        every changed path is inside the Profile's ``kos.planning.docs_only_paths`` and none is
                         authority-bearing (V-F01-6)
* ``--assignment-diff``  ``--step <S-id> --allowlist <json>`` plus ``--base`` / ``--head``: changed paths inside the
                         step's allowlist and W, Assignment changes limited to the allowed envelope fields and
                         sections, append-only parts appended only, ``updated_at`` not later than the head commit
                         (V-F01-7)

Exit codes (section 3.3): 0 pass (info tokens allowed), 1 at least one blocking token, 2 UNKNOWN (authorization or
input cannot be resolved; fail-closed, including any git read that fails), 64 usage. Output is deterministic JSON
(sorted keys) with a ``tool_result`` (schema ``kos-workspace-reports-v1``). ``"1.0-proposed"`` extensions are read
only with ``--accept-proposed`` and the output is then ``non_authoritative``. The tool reads records and git objects;
it never writes, and it never contacts a hosting service. Standard library only; Python >= 3.10.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

sys.path.insert(0, str(Path(__file__).resolve().parent))

import kos_workspace as kw  # noqa: E402

TOOL = "kos-plan-check"
MODES = ("lifecycle", "fast_path", "assignment_diff")
PLANNING = "kos.planning"

# B18: authorization_history state compatibility rules.
# A declared state of "consumed" is satisfied by record status "consumed" or "superseded" — a consumed AUTH may
# legitimately be superseded after the successor was issued (planning spec §5 R2S5-08).
# A declared state of "superseded" requires record status "superseded" exactly.
COMPATIBLE_STATUS: dict[str, set[str]] = {
    "consumed": {"consumed", "superseded"},
    "superseded": {"superseded"},
}
# Expected consumption_state for each declared history state.
EXPECTED_CONSUMPTION: dict[str, str] = {
    "consumed": "consumed",
    "superseded": "unconsumed",
}


class UsageError(Exception):
    pass


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------
def run(command: list[str], cwd: Path | None = None) -> tuple[int, str]:
    try:
        completed = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, str(error)
    return completed.returncode, completed.stdout


def read_json(path: str, token: str) -> tuple[Any, list[kw.Diagnostic]]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8")), []
    except (OSError, ValueError) as error:
        return None, [kw.diag(token, str(path), message=f"cannot read JSON input: {error}")]


def load_profile(project_root: Path, profile: str | None) -> tuple[dict[str, Any] | None, list[kw.Diagnostic]]:
    path = Path(profile) if profile else project_root / ".kos" / "project.json"
    if not path.exists():
        return None, ([kw.diag("observation_input_invalid", str(path), message="profile not found")] if profile else [])
    data, found = read_json(str(path), "observation_input_invalid")
    if found or not isinstance(data, dict):
        return None, found or [kw.diag("observation_input_invalid", str(path), message="profile must be a JSON object")]
    return data, []


def profile_checks(profile: Mapping[str, Any] | None) -> list[kw.Diagnostic]:
    """V-MIG-1 row 5: a ``required`` Profile not enabled by an adopter Upgrade Assignment is a configuration error."""
    envelopes = profile.get("record_envelopes") if profile and isinstance(profile.get("record_envelopes"), Mapping) else {}
    if envelopes.get("mode") == "required":
        return [kw.diag("profile_mode_unsupported", "$profile.record_envelopes.mode",
                        message="required mode is not enabled by an adopter Upgrade Assignment; R2 tools stop")]
    return []


def record_roots(args: argparse.Namespace, profile: Mapping[str, Any] | None) -> list[str]:
    if args.records_root:
        return list(args.records_root)
    envelopes = profile.get("record_envelopes") if profile and isinstance(profile.get("record_envelopes"), Mapping) else {}
    roots = envelopes.get("record_roots")
    if isinstance(roots, list) and roots and all(isinstance(item, str) for item in roots):
        return roots
    raise UsageError("no --records-root given and no Profile record_roots found")


def record_files(project_root: Path, roots: Iterable[str], limits: Mapping[str, int] | None = None) -> dict[str, Path]:
    """record_id -> file, walking the records roots without following symlinks (symlinks are reported by
    ``kw.load_records_checked``)."""
    found: dict[str, Path] = {}
    for root in roots:
        base = project_root / root
        if not base.is_dir() or base.is_symlink():
            continue
        for current, dirnames, filenames in os.walk(base, followlinks=False):
            dirnames[:] = sorted(name for name in dirnames if not (Path(current) / name).is_symlink())
            for name in sorted(filenames):
                path = Path(current) / name
                if not name.endswith(".md") or path.is_symlink():
                    continue
                envelope = kw.record_envelope_text(path.read_text(encoding="utf-8", errors="replace"), limits=limits)
                if isinstance(envelope, dict) and isinstance(envelope.get("record_id"), str):
                    found.setdefault(envelope["record_id"], path)
    return found


class Git:
    """Read-only git access; every failure is reported by the caller as UNKNOWN (record_unreadable, exit 2)."""

    def __init__(self, git_dir: Path) -> None:
        self.git_dir = git_dir

    def __call__(self, *args: str) -> tuple[int, str]:
        return run(["git", "-C", str(self.git_dir), *args])

    def show(self, rev: str, path: str) -> str | None:
        code, out = self("show", f"{rev}:{path}")
        return out if code == 0 else None

    def exists(self, rev: str, path: str) -> bool | None:
        """True / False when git can tell, None when git itself fails."""
        code, _out = self("rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}")
        if code != 0:
            return None
        code, _out = self("cat-file", "-e", f"{rev}:{path}")
        return code == 0

    def changes(self, base: str, head: str) -> list[tuple[str, str]] | None:
        code, out = self("diff", "--name-status", "--no-renames", base, head)
        if code != 0:
            return None
        changes = []
        for line in out.splitlines():
            status, _tab, path = line.partition("\t")
            if path:
                changes.append((status[:1], path))
        return changes

    def commit_time(self, rev: str) -> datetime | None:
        code, out = self("show", "-s", "--format=%cI", rev)
        if code != 0:
            return None
        try:
            return kw.parse_datetime(out.strip())
        except ValueError:
            return None


class Context:
    """Records, the Assignment and its interpreted extensions for one run."""

    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.project_root = Path(args.project_root).resolve()
        self.git = Git(Path(args.git_dir).resolve() if args.git_dir else self.project_root)
        self.diagnostics: list[kw.Diagnostic] = []
        self.profile, found = load_profile(self.project_root, args.profile)
        self.diagnostics.extend(found)
        self.diagnostics.extend(profile_checks(self.profile))
        self.roots = record_roots(args, self.profile)
        self.limits = kw.profile_limits(self.profile)
        self.records, found = kw.load_records_checked(self.project_root, self.roots, limits=self.limits)
        self.diagnostics.extend(found)
        self.index = {item["record_id"]: item for item in reversed(self.records) if isinstance(item.get("record_id"), str)}
        self.files = record_files(self.project_root, self.roots, limits=self.limits)
        self.assignment = next((item for item in self.records if item.get("record_id") == args.assignment_id
                                and item.get("record_type") == "assignment"), None)
        self.skipped: dict[str, str] | None = None
        self.non_authoritative = False
        self.values: dict[str, Any] = {}
        if self.assignment is None:
            self.diagnostics.append(kw.diag("record_unreadable", f"$.{args.assignment_id}", message="assignment not found under the records roots"))
            return
        extensions = self.assignment.get("extensions") if isinstance(self.assignment.get("extensions"), Mapping) else {}
        if not any(str(name).startswith("kos.") for name in extensions):
            # V-MIG-1 rows 1 and 4: not adopted / not migrated -> skipped and noted, no new diagnostics.
            self.skipped = {"record_id": args.assignment_id,
                            "reason": "no kos.* extension: L-01/L-02/F-01 not adopted; not migrated automatically; checks skipped"}
            return
        view = kw.interpret_extensions(self.assignment, "$assignment", accept_proposed=args.accept_proposed, record_type="assignment")
        self.diagnostics.extend(view.diagnostics)
        self.non_authoritative = view.non_authoritative
        self.values = view.values

    @property
    def fatal(self) -> bool:
        return kw.exit_code_for(self.diagnostics) == kw.EXIT_UNKNOWN

    def add(self, token: str, path: str, message: str = "", res_id: str | None = None) -> None:
        item = kw.diag(token, path, res_id, message)
        if item not in self.diagnostics:
            self.diagnostics.append(item)

    def file_bytes(self, relative: str) -> bytes | None:
        path = (self.project_root / relative)
        try:
            path.resolve().relative_to(self.project_root)
        except ValueError:
            return None
        if path.is_symlink() or not path.is_file():
            return None
        return path.read_bytes()

    def record_text(self, record_id: str) -> str:
        path = self.files.get(record_id)
        return path.read_text(encoding="utf-8", errors="replace") if path else ""


def parse_as_of(text: str | None) -> datetime:
    if text is None:
        return datetime.now(timezone.utc)
    try:
        return kw.parse_datetime(text)
    except ValueError as error:
        raise UsageError(str(error)) from error


# --------------------------------------------------------------------------
# --lifecycle (V-F01-1..5, V-X-1, V-MIG-1)
# --------------------------------------------------------------------------
def decision_scope(decision: Mapping[str, Any]) -> str:
    body = decision.get("decision") if isinstance(decision.get("decision"), Mapping) else {}
    scope = body.get("scope")
    return scope if isinstance(scope, str) else ""


def check_file_binding(ctx: Context, *, path: str, sha256: str, blob: str | None, decision_id: str, where: str,
                       require_scope: bool = True) -> dict[str, Any]:
    """Compare a bound file (path + SHA-256 [+ git blob]) with its bytes and with the approving Decision.

    The Decision's ``scope`` must name the bound path and digests (V-F01-2). When the file bytes differ, the revision
    counts as editorial only if the Decision document already contains the new path + SHA-256 (+ blob) appended as the
    confirmation (design Rev 3 "Revision rules"); otherwise it is treated as substantive and the binding is UNKNOWN
    (V-F01-3), whatever the revision is labelled."""
    entry: dict[str, Any] = {"path": path, "bound_sha256": sha256, "bound_git_blob": blob, "decision_ref": decision_id, "where": where}
    decision = ctx.index.get(decision_id)
    if require_scope:
        scope = decision_scope(decision) if decision else ""
        missing = [value for value in (path, sha256, blob) if value and value not in scope]
        if missing:
            ctx.add("artifact_binding_mismatch", where, f"{decision_id} scope does not name {missing}")
            entry["scope_binds"] = False
        else:
            entry["scope_binds"] = True
    data = ctx.file_bytes(path)
    if data is None:
        ctx.add("artifact_binding_mismatch", where, f"bound file {path} is missing, a symlink or outside the project root")
        entry["actual_sha256"] = None
        return entry
    actual, actual_blob = kw.sha256_hex(data), kw.git_blob_sha(data)
    entry.update(actual_sha256=actual, actual_git_blob=actual_blob)
    if actual == sha256 and (blob is None or actual_blob == blob):
        entry["classification"] = "bound"
        return entry
    if actual == sha256 or (blob is not None and actual_blob == blob):
        ctx.add("artifact_binding_mismatch", where, f"{path}: SHA-256 and git blob disagree with each other")
        entry["classification"] = "inconsistent"
        return entry
    text = ctx.record_text(decision_id)
    confirmed = path in text and actual in text and (blob is None or actual_blob in text)
    if confirmed:
        entry["classification"] = "editorial_confirmed"
    else:
        entry["classification"] = "substantive"
        ctx.add("revision_treated_substantive", where,
                f"{path} bytes ({actual}) differ from the binding and no confirmation of a new digest is recorded in {decision_id}")
    return entry


def plan_approval(ctx: Context, planning: Mapping[str, Any] | None, report: dict[str, Any]) -> bool:
    if planning is None:
        report["plan_approval"] = {"approved": False, "reason": "no interpretable kos.planning extension"}
        return False
    ref = planning.get("plan_ref")
    decision = ctx.index.get(ref) if isinstance(ref, str) else None
    if decision is None or decision.get("record_type") != "decision" or decision.get("status") != "accepted":
        report["plan_approval"] = {"approved": False, "plan_ref": ref, "reason": "plan_ref does not resolve to an accepted Decision"}
        return False
    binding = check_file_binding(ctx, path=planning["plan_path"], sha256=planning["plan_sha256"], blob=planning["plan_git_blob"],
                                 decision_id=ref, where=f"$assignment.extensions[{PLANNING!r}].plan_ref")
    report["plan_approval"] = {"approved": True, "plan_ref": ref, "binding": binding}
    return True


def check_phase_authority(ctx: Context, planning: Mapping[str, Any] | None, auth: Mapping[str, Any], report: dict[str, Any]) -> None:
    """The phase AUTH's ``decision_source`` approves a phase doc listed in ``kos.planning.phase_docs`` and the AUTH binds
    that phase doc's SHA-256 (design Rev 3 F-01 "Phase Doc"); every other path binding of the AUTH matches its bytes."""
    body = auth["authorization"]
    auth_id = auth["record_id"]
    where = f"$.{auth_id}.authorization"
    source = body.get("decision_source")
    bindings = [item for item in body.get("artifact_bindings") or [] if isinstance(item, Mapping)]
    phases = [item for item in (planning or {}).get("phase_docs", []) if item.get("decision_ref") == source]
    checked: list[dict[str, Any]] = []
    if not phases:
        ctx.add("artifact_binding_mismatch", where + ".decision_source",
                f"{source!r} is not the approval Decision of any kos.planning.phase_docs entry")
    for phase in phases:
        state = phase.get("approval_state")
        if state is not None and state != "accepted":
            ctx.add("artifact_binding_mismatch", where, f"phase doc {phase['path']} approval_state {state!r}")
        checked.append(check_file_binding(ctx, path=phase["path"], sha256=phase["sha256"], blob=phase["git_blob"], decision_id=source,
                                          where=f"$assignment.extensions[{PLANNING!r}].phase_docs[{phase['phase']}]"))
        if not any(item.get("kind") == "sha256" and item.get("identity") == phase["path"] and item.get("sha256") == phase["sha256"] for item in bindings):
            ctx.add("artifact_binding_mismatch", where + ".artifact_bindings", f"no sha256 binding of {phase['path']} at {phase['sha256']}")
    phase_paths = {phase["path"] for phase in phases}
    for item in bindings:
        identity = item.get("identity")
        if item.get("kind") != "sha256" or not isinstance(identity, str) or identity in phase_paths:
            continue
        if "/" not in identity and ctx.file_bytes(identity) is None:
            continue  # not a repository path (for example the ledger "rows" snapshot binding)
        checked.append(check_file_binding(ctx, path=identity, sha256=item.get("sha256", ""), blob=None, decision_id=source,
                                          where=where + ".artifact_bindings", require_scope=False))
    report.setdefault("bindings", []).extend(checked)


def envelope_auth_refs(ctx: Context, planning: Mapping[str, Any] | None) -> set[str]:
    """Every AUTH reference the Assignment envelope declares, in every slot.

    The reachability question of B18: an AUTH that appears in none of these slots is not reachable from the envelope
    at all — it can only be found by scanning the records directory."""
    assignment = ctx.assignment
    refs: set[str] = {ref for ref in (assignment.get("authorization_refs") or []) if isinstance(ref, str)}
    extensions = assignment.get("extensions") if isinstance(assignment.get("extensions"), Mapping) else {}
    ledger = extensions.get("kos.resource-ledger") if isinstance(extensions, Mapping) else None
    if isinstance(ledger, Mapping):
        refs.update(ref for ref in (ledger.get("authorization_refs") or []) if isinstance(ref, str))
    for entry in (planning or {}).get("authorization_history") or []:
        ref = entry.get("auth_ref") if isinstance(entry, Mapping) else None
        if isinstance(ref, str):
            refs.add(ref)
    return refs


def check_authorization_history(ctx: Context, planning: Mapping[str, Any] | None, all_auths: list[Mapping[str, Any]]) -> dict[str, Any]:
    """B18 / R2S4-08: make the phased AUTHs of ``authorization_history`` machine-reachable.

    The lifecycle report resolved only the top-level ``authorization_refs`` (the A-01 slot). The phased AUTHs of
    ``authorization_history`` had no machine path: they were visible in the History prose only. This traversal walks
    every declared history entry and states, per AUTH, whether the record was found and what its status is.

    Rules (deliberately narrow, so the A-01 semantics stay untouched):
    - Only entries that are *not* the Assignment's live top-level ``authorization_refs`` are verified here. The live
      slot belongs to the A-01 resolver (reported under ``authorizations``), so it is not verified twice.
    - The declared ``state`` is the AUTH record's own ``status`` at the time the successor was issued (planning spec
      §5 R2S5-08: a signed AUTH becomes ``consumed`` once used, ``superseded`` once replaced). A ``consumed`` AUTH may
      since have been superseded by its successor, so ``consumed`` is satisfied by ``consumed`` or ``superseded``;
      ``consumption_state`` must match the declared state exactly.
    - Fail-closed: a missing record, or any disagreement, is reported as ``authorization_history_unverifiable``
      (exit 2). An unverifiable entry is never reported as verified, nor as absent-and-fine.
    - AUTHs that target the Assignment but are declared in no envelope slot are listed under ``unregistered_auths``
      with ``reachable_via: "record_scan_only"`` — reachable by scanning the records, not through the envelope."""
    history_entries = [entry for entry in (planning or {}).get("authorization_history") or [] if isinstance(entry, Mapping)]
    live_refs = {ref for ref in (ctx.assignment.get("authorization_refs") or []) if isinstance(ref, str)}
    declared_refs = envelope_auth_refs(ctx, planning)
    result: dict[str, Any] = {"declared_entries": [], "unregistered_auths": []}
    tally = {"verified": 0, "unverifiable": 0, "live_slot": 0}

    for entry in history_entries:
        auth_ref = entry.get("auth_ref")
        declared_action = entry.get("action")
        declared_state = entry.get("state")
        where = f"$assignment.extensions[{PLANNING!r}].authorization_history[{auth_ref}]"
        item: dict[str, Any] = {
            "auth_ref": auth_ref, "declared_action": declared_action, "declared_state": declared_state,
            "decision_ref": entry.get("decision_ref"), "replaced_by": entry.get("replaced_by"),
            "found": False, "coverage": "unverifiable", "checked_by": "authorization_history",
        }
        auth = ctx.index.get(auth_ref) if isinstance(auth_ref, str) else None
        if auth is None or auth.get("record_type") != "authorization":
            if auth_ref in live_refs:
                # The live slot is the A-01 resolver's business; it already reports a missing live AUTH.
                item.update(coverage="live_slot", checked_by="a01_resolver", failure=None)
                result["declared_entries"].append(item)
                tally["live_slot"] += 1
                continue
            ctx.add("authorization_history_unverifiable", where,
                    f"{auth_ref} record is missing or is not an authorization record")
            item["failure"] = "record_missing"
            result["declared_entries"].append(item)
            tally["unverifiable"] += 1
            continue
        body = auth.get("authorization") if isinstance(auth.get("authorization"), Mapping) else {}
        item.update(found=True, actual_action=body.get("action"), actual_status=auth.get("status"),
                    actual_consumption_state=body.get("consumption_state"))
        if auth_ref in live_refs:
            # Still the live authorization: the A-01 resolver governs it, the history snapshot may lag behind it.
            item.update(coverage="live_slot", checked_by="a01_resolver", failure=None)
            if auth.get("status") != declared_state:
                item["note"] = (f"declared state {declared_state!r} differs from the live record status "
                                f"{auth.get('status')!r}; the live slot governs")
            result["declared_entries"].append(item)
            tally["live_slot"] += 1
            continue
        # The declared state is the record's status at replacement time; consumption_state must match it exactly.
        compatible = COMPATIBLE_STATUS.get(declared_state, {declared_state})
        expected_consumption = EXPECTED_CONSUMPTION.get(declared_state)
        if body.get("action") != declared_action:
            ctx.add("authorization_history_unverifiable", where,
                    f"{auth_ref} action {body.get('action')!r} != declared {declared_action!r}")
            item["failure"] = "action_mismatch"
        elif auth.get("status") not in compatible:
            ctx.add("authorization_history_unverifiable", where,
                    f"{auth_ref} status {auth.get('status')!r} is not compatible with the declared state {declared_state!r}")
            item["failure"] = "status_mismatch"
        elif expected_consumption is not None and body.get("consumption_state") != expected_consumption:
            ctx.add("authorization_history_unverifiable", where,
                    f"{auth_ref} consumption_state {body.get('consumption_state')!r} != expected "
                    f"{expected_consumption!r} (declared state {declared_state!r})")
            item["failure"] = "consumption_mismatch"
        else:
            item.update(coverage="verified", failure=None)
            tally["verified"] += 1
            result["declared_entries"].append(item)
            continue
        tally["unverifiable"] += 1
        result["declared_entries"].append(item)

    # AUTHs that target this Assignment but are declared in no envelope slot: reachable by scanning the records only.
    for auth in all_auths:
        auth_ref = auth.get("record_id")
        if auth_ref in declared_refs:
            continue
        body = auth.get("authorization") if isinstance(auth.get("authorization"), Mapping) else {}
        result["unregistered_auths"].append({
            "auth_ref": auth_ref, "action": body.get("action"), "actual_status": auth.get("status"),
            "actual_consumption_state": body.get("consumption_state"), "reachable_via": "record_scan_only",
        })
    result["summary"] = {
        "declared_total": len(result["declared_entries"]),
        "verified": tally["verified"],
        "unverifiable": tally["unverifiable"],
        "live_slot": tally["live_slot"],
        "unregistered_total": len(result["unregistered_auths"]),
    }
    return result


def mode_lifecycle(ctx: Context, as_of: datetime) -> dict[str, Any]:
    assignment = ctx.assignment
    assignment_id = assignment["record_id"]
    action = assignment.get("authorization_action")
    planning = ctx.values.get(PLANNING)
    report: dict[str, Any] = {"authorization_action": action}
    approved = plan_approval(ctx, planning, report)
    auths = [item for item in ctx.records if item.get("record_type") == "authorization"
             and isinstance(item.get("authorization"), Mapping) and item["authorization"].get("target") == assignment_id]
    # V-F01-1: before Plan Approval only plan_only, and every AUTH excludes source_change; a plan_only AUTH always does.
    if not approved and action != "plan_only":
        ctx.add("pre_approval_action_not_plan_only", "$assignment.authorization_action",
                f"authorization_action {action!r} without an accepted Plan Approval (kos.planning.plan_ref)")
    for auth in auths:
        body = auth["authorization"]
        if (not approved or body.get("action") == "plan_only") and "source_change" not in (body.get("exclusions") or []):
            ctx.add("source_change_exclusion_missing", f"$.{auth['record_id']}.authorization.exclusions",
                    "an AUTH issued before Plan Approval, or any plan_only AUTH, must exclude source_change")
    # V-F01-4: supersedes_ref across actions.
    cross: set[str] = set()
    for auth in auths:
        previous = auth["authorization"].get("supersedes_ref")
        target = ctx.index.get(previous) if isinstance(previous, str) else None
        if target is not None and target.get("record_type") == "authorization":
            previous_action = (target.get("authorization") or {}).get("action")
            if previous_action != auth["authorization"].get("action"):
                cross.add(auth["record_id"])
                ctx.add("cross_action_supersedes", f"$.{auth['record_id']}.authorization.supersedes_ref",
                        f"{auth['authorization'].get('action')!r} supersedes {previous!r} ({previous_action!r})")
    # V-F01-5 / V-X-1 / V-X-2: A-01 resolution of every top-level reference.
    resolved = []
    for ref in assignment.get("authorization_refs") or []:
        result = kw.resolve_authorization(ctx.records, assignment, ref, slot="top", as_of=as_of, accept_proposed=ctx.args.accept_proposed)
        ctx.non_authoritative |= result.non_authoritative
        for item in result.diagnostics:
            if item.path.startswith("$assignment"):
                continue  # the Assignment's own extensions are already reported by the Context
            if ref in cross and item.token == "supersedes_chain_invalid":
                continue  # the chain problem is the cross-action supersedes already reported (exit 1)
            if item not in ctx.diagnostics:
                ctx.diagnostics.append(item)
        resolved.append({"auth_ref": ref, "exit_code": kw.exit_code_for([d for d in result.diagnostics if not d.path.startswith("$assignment")]),
                         "chain": result.chain})
        if result.authorization is not None and action != "plan_only" and approved:
            check_phase_authority(ctx, planning, result.authorization, report)
    report["authorizations"] = resolved
    # B18 / R2S4-08: traverse authorization_history entries from the envelope and report per-AUTH status.
    if planning is not None:
        report["authorization_history_coverage"] = check_authorization_history(ctx, planning, auths)
    return {"lifecycle": report}


# --------------------------------------------------------------------------
# --fast-path (V-F01-6)
# --------------------------------------------------------------------------
def changed_paths(ctx: Context) -> list[tuple[str, str]] | None:
    args = ctx.args
    if args.path:
        return [("M", item) for item in args.path]
    if not args.base:
        raise UsageError("--fast-path / --assignment-diff need --base (and optionally --head) or --path")
    changes = ctx.git.changes(args.base, args.head)
    if changes is None:
        ctx.add("record_unreadable", "$git", f"git diff {args.base} {args.head} failed")
    return changes


def content_at(ctx: Context, status: str, path: str) -> str | None:
    if ctx.args.path:
        data = ctx.file_bytes(path)
        return data.decode("utf-8", errors="replace") if data is not None else None
    return ctx.git.show(ctx.args.base if status == "D" else ctx.args.head, path)


def mode_fast_path(ctx: Context, as_of: datetime) -> dict[str, Any]:
    profile_ext = ((ctx.profile or {}).get("extensions") or {}).get(PLANNING) if isinstance((ctx.profile or {}).get("extensions"), Mapping) else None
    if profile_ext is None:
        ctx.add("docs_only_paths_unresolved", "$profile.extensions['kos.planning']", "no Profile kos.planning.docs_only_paths declared")
        return {}
    view = kw.interpret_extensions({"extensions": {PLANNING: profile_ext}}, "$profile", accept_proposed=ctx.args.accept_proposed, record_type="profile")
    ctx.diagnostics.extend(item for item in view.diagnostics if item not in ctx.diagnostics)
    ctx.non_authoritative |= view.non_authoritative
    if PLANNING not in view.values:
        ctx.add("docs_only_paths_unresolved", "$profile.extensions['kos.planning']", "Profile kos.planning is not interpretable")
        return {}
    allowed = view.values[PLANNING]["docs_only_paths"]
    changes = changed_paths(ctx)
    if changes is None:
        return {}
    rows = []
    for status, path in changes:
        if any(path.startswith(prefix) for prefix in kw.AUTHORITY_BEARING_PREFIXES):
            verdict = "authority_bearing_path"
        else:
            text = content_at(ctx, status, path)
            if text is None:
                ctx.add("record_unreadable", path, "changed file cannot be read")
                verdict = "unreadable"
            else:
                # G33-E owns KOS2114 and KOS2111. G33-J owns KOS2112, KOS2113, KOS2115, and KOS2116.
                # code is None with no ```kos-record line is a missing fence and stays docs_only.
                # The same code with that line present means the fence was ignored (nested inside a
                # generic fence). B22: that is not a readable document — fail closed as unreadable,
                # so an authority record cannot hide inside another fence and take the fast path.
                # J does not use a carried envelope (KOS2116 must not become authority_bearing_record).
                # On a docs_only path the verdict is unreadable. A path that is already outside
                # docs_only_paths keeps that verdict, so V-ARC-10 still sees outside_docs_only_paths,
                # and still gets the record_unreadable diagnostic.
                failed_extraction = False
                envelope = None
                if path.endswith(".md"):
                    extracted = kw.extract_kos_record(text, limits=ctx.limits)
                    if extracted.code in ("KOS2111", "KOS2114"):
                        ctx.add("record_unreadable", path, extracted.message)
                        verdict = "unreadable"
                        failed_extraction = True
                    elif extracted.code in ("KOS2112", "KOS2113", "KOS2115", "KOS2116"):
                        ctx.add("record_unreadable", path, extracted.message)
                        if any(kw.path_matches(path, pattern) for pattern in allowed):
                            verdict = "unreadable"
                            failed_extraction = True
                    elif extracted.code is None and extracted.envelope is None and any(line == kw.KOS_RECORD_OPEN for line in text.splitlines()):
                        ctx.add("record_unreadable", path, "kos-record fence is nested inside another fence and was not read")
                        if any(kw.path_matches(path, pattern) for pattern in allowed):
                            verdict = "unreadable"
                            failed_extraction = True
                    elif extracted.code is None:
                        envelope = extracted.envelope
                if not failed_extraction:
                    if isinstance(envelope, Mapping) and envelope.get("record_type") in kw.AUTHORITY_RECORD_TYPES:
                        verdict = "authority_bearing_record"
                    elif any(kw.path_matches(path, pattern) for pattern in allowed):
                        verdict = "docs_only"
                    else:
                        verdict = "outside_docs_only_paths"
        if verdict in ("authority_bearing_path", "authority_bearing_record", "outside_docs_only_paths"):
            ctx.add("fast_path_path_out_of_bounds", path, verdict)
        rows.append({"path": path, "status": status, "verdict": verdict})
    return {"fast_path": {"docs_only_paths": allowed, "paths": rows}}


# --------------------------------------------------------------------------
# --assignment-diff (V-F01-7)
# --------------------------------------------------------------------------
def load_allowlist(ctx: Context) -> dict[str, Any] | None:
    data, found = read_json(ctx.args.allowlist, "allowlist_invalid")
    ctx.diagnostics.extend(found)
    if found:
        return None
    problems = []
    if not isinstance(data, dict) or data.get("version") != 1:
        problems.append("version must be 1")
    else:
        w = data.get("w")
        if not isinstance(w, dict) or not all(isinstance(w.get(key), str) for key in ("assignment_path", "evidence_path")):
            problems.append("w.assignment_path / w.evidence_path must be strings")
        if not isinstance(data.get("steps"), dict) or not data["steps"]:
            problems.append("steps must be a non-empty object")
        else:
            for name, step in data["steps"].items():
                if not isinstance(step, dict) or not isinstance(step.get("paths"), list):
                    problems.append(f"steps.{name}.paths must be a list")
                elif not all(isinstance(item, dict) and isinstance(item.get("path"), str) and isinstance(item.get("authorization_ref"), str)
                             and item["authorization_ref"].startswith("AUTH-") for item in step.get("authorized_paths", [])
                             ) or not isinstance(step.get("authorized_paths", []), list):
                    problems.append(f"steps.{name}.authorized_paths entries need a path and an AUTH- authorization_ref")
        if not isinstance(data.get("supplements", {}), dict):
            problems.append("supplements must be an object")
    if problems:
        ctx.add("allowlist_invalid", str(ctx.args.allowlist), "; ".join(problems))
        return None
    return data


def _strings(spec: Mapping[str, Any], key: str) -> list[str]:
    value = spec.get(key, [])
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


def collect_rules(allowlist: Mapping[str, Any], step: str, supplements: list[str]) -> dict[str, Any]:
    w = allowlist["w"]
    spec = allowlist["steps"][step]
    rules: dict[str, Any] = {
        "paths": [(pattern, f"{step}.paths") for pattern in _strings(spec, "paths")]
                 + [(w["assignment_path"], "W.assignment"), (w["evidence_path"], "W.evidence")],
        "append_only_paths": {path: "W" for path in _strings(w, "append_only_paths")},
        "new_file_prefixes": [],
        "envelope_fields": {name: "W" for name in _strings(w, "envelope_fields")},
        "sections": [(name, "W") for name in _strings(w, "sections")],
        "append_only_sections": _strings(w, "append_only_sections"),
        "row_prefixes": {},
        "lifecycle": [tuple(item) for item in spec.get("lifecycle", []) if isinstance(item, list) and len(item) == 2],
    }
    rules["append_only_paths"].update({path: step for path in _strings(spec, "append_only_paths")})
    # paths added to a step by a separate authorization (annotated with its id; e.g. AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX)
    for item in spec.get("authorized_paths", []):
        label = f"{step}.paths ({item['authorization_ref']})"
        rules["paths"].append((item["path"], label))
        if item.get("append_only") is True:
            rules["append_only_paths"][item["path"]] = label
    rules["envelope_fields"].update({name: step for name in _strings(spec, "envelope_fields")})
    rules["sections"].extend((name, step) for name in _strings(spec, "sections"))
    for name in supplements:
        for item in allowlist.get("supplements", {}).get(name, []):
            steps = item.get("steps")
            if steps != "all" and step not in (steps or []):
                continue
            label = f"{name} item {item.get('item')}"
            rules["new_file_prefixes"].extend((prefix, label) for prefix in _strings(item, "new_file_prefixes"))
            rules["append_only_paths"].update({path: label for path in _strings(item, "append_only_paths")})
            rules["paths"].extend((path, label) for path in _strings(item, "append_only_paths"))
            rules["envelope_fields"].update({field: label for field in _strings(item, "envelope_fields")})
            rules["sections"].extend((section, label) for section in _strings(item, "sections"))
            for section, prefixes in (item.get("row_prefixes") or {}).items():
                rules["row_prefixes"][section] = [prefix for prefix in prefixes if isinstance(prefix, str)]
    return rules


def envelope_changes(before: Mapping[str, Any], after: Mapping[str, Any]) -> list[str]:
    fields = []
    for key in sorted(set(before) | set(after)):
        if key == "extensions":
            a = before.get(key) if isinstance(before.get(key), Mapping) else {}
            b = after.get(key) if isinstance(after.get(key), Mapping) else {}
            fields.extend(f"extensions.{name}" for name in sorted(set(a) | set(b)) if a.get(name, None) != b.get(name, None) or (name in a) != (name in b))
        elif before.get(key, None) != after.get(key, None) or (key in before) != (key in after):
            fields.append(key)
    return fields


def section_rule(rules: Mapping[str, Any], heading: str) -> str | None:
    for name, label in rules["sections"]:
        if heading.startswith(name):
            return label
    return None


def check_assignment(ctx: Context, rules: Mapping[str, Any], path: str, status: str, report: dict[str, Any]) -> None:
    args = ctx.args
    before = ctx.git.show(args.base, path) if status != "A" else None
    after = ctx.git.show(args.head, path) if status != "D" else None
    if after is None or before is None:
        ctx.add("assignment_change_out_of_bounds" if (status in ("A", "D")) else "record_unreadable", path,
                "the Assignment was added or deleted" if status in ("A", "D") else "git show failed")
        return
    old, new = kw.record_envelope_text(before, limits=ctx.limits), kw.record_envelope_text(after, limits=ctx.limits)
    if not isinstance(old, dict) or not isinstance(new, dict):
        ctx.add("record_unreadable", path, "kos-record envelope not readable at base or head")
        return
    fields = []
    for field in envelope_changes(old, new):
        rule = rules["envelope_fields"].get(field)
        if field == "lifecycle":
            rule = rule if (old.get("lifecycle"), new.get("lifecycle")) in rules["lifecycle"] else None
        if rule is None:
            ctx.add("assignment_change_out_of_bounds", f"$assignment.{field}", f"{field} is not changeable in step {args.step}")
        fields.append({"field": field, "rule": rule})
    commit_time = ctx.git.commit_time(args.head)
    try:
        updated = kw.parse_datetime(new.get("updated_at"))
    except ValueError:
        updated = None
    if commit_time is None or updated is None:
        ctx.add("record_unreadable", f"$assignment.updated_at", "head commit time or updated_at not readable")
    elif updated > commit_time:
        ctx.add("updated_at_after_commit", "$assignment.updated_at", f"updated_at {new.get('updated_at')} is later than the head commit time {commit_time.isoformat()}")
    sections = []
    old_sections, new_sections = dict(kw.markdown_sections(before)), dict(kw.markdown_sections(after))
    for heading in sorted(set(old_sections) | set(new_sections)):
        a, b = old_sections.get(heading), new_sections.get(heading)
        if a == b:
            continue
        rule = section_rule(rules, heading) if a is not None and b is not None else None
        if rule is None:
            ctx.add("assignment_change_out_of_bounds", f"{path}:{heading or '(preamble)'}", "section changed, added or removed outside the allowed sections")
        elif any(heading.startswith(name) for name in rules["append_only_sections"]) and not b.startswith(a.rstrip("\n")):
            ctx.add("append_only_violation", f"{path}:{heading}", "append-only section rewritten")
            rule = None
        else:
            prefixes = next((value for name, value in rules["row_prefixes"].items() if heading.startswith(name)), None)
            if prefixes is not None and rule not in ("W", args.step):
                stray = [line for line in kw.changed_lines(a, b) if not any(line.startswith(prefix) for prefix in prefixes)]
                if stray:
                    ctx.add("assignment_change_out_of_bounds", f"{path}:{heading}", f"only rows starting with {prefixes} may change")
                    rule = None
        sections.append({"heading": heading, "rule": rule})
    report["envelope_fields"], report["sections"] = fields, sections


# FIX-2 R2S4-04 / S4-Q-03 (A-01 part): every authorization_ref the run relies on is resolved through A-01.
def allowlist_authorization_refs(allowlist: Mapping[str, Any], step: str, supplements: list[str]) -> list[tuple[str, str]]:
    """``(json_path, auth_id)`` of the AUTH annotations that the rules of ``step`` and the named supplements rely on: the
    step row's ``authorization_ref``, every ``authorized_paths[].authorization_ref`` and a supplement whose name is an
    AUTH id."""
    spec = allowlist["steps"][step]
    refs: list[tuple[str, str]] = []
    if "authorization_ref" in spec:
        refs.append((f"$allowlist.steps.{step}.authorization_ref", spec["authorization_ref"]))
    for index, item in enumerate(spec.get("authorized_paths", [])):
        refs.append((f"$allowlist.steps.{step}.authorized_paths[{index}].authorization_ref", item["authorization_ref"]))
    for name in supplements:
        if name.startswith("AUTH-"):
            refs.append((f"$allowlist.supplements.{name}", name))
    return refs


def resolve_allowlist_ref(ctx: Context, json_path: str, auth_id: Any, as_of: datetime) -> bool:
    """A-01 for an allowlist annotation: the AUTH must exist, be ``active`` and ``unconsumed``, not be expired, have the
    Assignment's action, target and ``issuer_role`` and an accepted ``decision_source`` (``kw.resolve_authorization``).
    The annotation is reached through the Assignment History, not the top-level ``authorization_refs`` slot (W), so the
    slot listing is the annotation itself; every failure keeps the resolver's ``authorization_*`` token (exit 2)."""
    if not isinstance(auth_id, str) or not auth_id.startswith("AUTH-"):
        ctx.add("authorization_missing", json_path, f"authorization_ref {auth_id!r} is not an AUTH id")
        return False
    if ctx.assignment is None:
        ctx.add("authorization_missing", json_path, "no Assignment to resolve the authorization_ref against")
        return False
    view = dict(ctx.assignment, authorization_refs=[auth_id])
    result = kw.resolve_authorization(ctx.records, view, auth_id, slot="top", as_of=as_of, accept_proposed=ctx.args.accept_proposed)
    found = [item for item in result.diagnostics if not item.path.startswith("$assignment")]
    for item in found:
        ctx.add(item.token, json_path, f"{auth_id}: {item.message}".rstrip(": "))
    return kw.exit_code_for(found) != kw.EXIT_UNKNOWN


# FIX-2 R2S5-08: field-level check of an AUTH lifecycle transition (ops/planning-lifecycle.md section 5).
AUTH_LIFECYCLE_TRANSITIONS: frozenset[tuple[str, str, str, str]] = frozenset({
    ("active", "consumed", "unconsumed", "consumed"),
    ("active", "superseded", "unconsumed", "unconsumed"),
})
AUTH_MIRROR_ROW_PREFIXES: tuple[str, ...] = ("| Status |", "| Consumption state |", "| consumption_state |")
AUTH_LIFECYCLE_RULE = "PL section 5 AUTH lifecycle transition (field-level)"


def auth_lifecycle_change(before: str | None, after: str | None, limits: Mapping[str, int] | None = None) -> str | None:
    """``None`` when ``before`` -> ``after`` is an allowed AUTH lifecycle transition, else the reason. Allowed: the envelope
    differs only in ``status``, ``updated_at`` and ``authorization.consumption_state`` along an allowed transition (active ->
    consumed with unconsumed -> consumed, or active -> superseded); outside the envelope only Current Status mirror rows
    of these values are replaced and new lines are appended at the end; nothing else changes."""
    import difflib

    if before is None or after is None:
        return "not readable at base or head"
    old, new = kw.record_envelope_text(before, limits=limits), kw.record_envelope_text(after, limits=limits)
    if not isinstance(old, dict) or not isinstance(new, dict) or old.get("record_type") != "authorization" or new.get("record_type") != "authorization":
        return "not an authorization record at base and head"
    if old.get("record_id") != new.get("record_id"):
        return "record_id changed"
    top = {key for key in set(old) | set(new) if old.get(key, None) != new.get(key, None) or (key in old) != (key in new)}
    if not top <= {"status", "updated_at", "authorization"}:
        return f"envelope fields {sorted(top - {'status', 'updated_at', 'authorization'})} changed"
    a, b = old.get("authorization"), new.get("authorization")
    if not isinstance(a, dict) or not isinstance(b, dict):
        return "authorization body not an object"
    inner = {key for key in set(a) | set(b) if a.get(key, None) != b.get(key, None) or (key in a) != (key in b)}
    if not inner <= {"consumption_state"}:
        return f"authorization fields {sorted(inner - {'consumption_state'})} changed"
    transition = (old.get("status"), new.get("status"), a.get("consumption_state"), b.get("consumption_state"))
    if transition not in AUTH_LIFECYCLE_TRANSITIONS:
        return f"transition {transition} is not an allowed lifecycle transition"
    if "updated_at" in new or "updated_at" in old:
        try:
            if kw.parse_datetime(new.get("updated_at")) is None:
                return "updated_at not readable"
            if "updated_at" in old and kw.parse_datetime(new.get("updated_at")) < kw.parse_datetime(old.get("updated_at")):
                return "updated_at moved backwards"
        except (TypeError, ValueError):
            return "updated_at not readable"
    lines_a, lines_b = kw.mask_kos_record(before).split("\n"), kw.mask_kos_record(after).split("\n")
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=lines_a, b=lines_b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "insert" and i1 >= len(lines_a) - (1 if lines_a and lines_a[-1] == "" else 0):
            continue
        mirror = lambda rows: rows and all(row.startswith(AUTH_MIRROR_ROW_PREFIXES) for row in rows)
        if tag == "replace" and i2 - i1 == j2 - j1 and mirror(lines_a[i1:i2]) and mirror(lines_b[j1:j2]):
            continue
        return f"body lines {i1 + 1}-{i2} changed outside the mirror rows and the appended note"
    return None


def mode_assignment_diff(ctx: Context, as_of: datetime) -> dict[str, Any]:
    args = ctx.args
    if not args.step or not args.allowlist:
        raise UsageError("--assignment-diff needs --step and --allowlist")
    allowlist = load_allowlist(ctx)
    if allowlist is None:
        return {}
    if args.step not in allowlist["steps"]:
        raise UsageError(f"unknown --step {args.step!r} (allowlist steps: {sorted(allowlist['steps'])})")
    for name in args.supplement:
        if name not in allowlist.get("supplements", {}):
            raise UsageError(f"unknown --supplement {name!r}")
    if args.path:
        raise UsageError("--assignment-diff reads git: give --base / --head, not --path")
    rules = collect_rules(allowlist, args.step, args.supplement)
    for json_path, auth_id in allowlist_authorization_refs(allowlist, args.step, args.supplement):
        resolve_allowlist_ref(ctx, json_path, auth_id, as_of)
    changes = changed_paths(ctx)
    if changes is None:
        return {}
    report: dict[str, Any] = {"step": args.step, "base": args.base, "head": args.head, "supplements": list(args.supplement), "paths": []}
    for status, path in changes:
        rule = next((label for pattern, label in rules["paths"] if kw.path_matches(path, pattern)), None)
        if rule is None and status == "A":
            rule = next((label for prefix, label in rules["new_file_prefixes"] if path.startswith(prefix)), None)
        reason = None
        if rule is None and status == "M" and path.endswith(".md"):
            reason = auth_lifecycle_change(ctx.git.show(args.base, path), ctx.git.show(args.head, path), limits=ctx.limits)
            rule = AUTH_LIFECYCLE_RULE if reason is None else None
        if rule is None:
            ctx.add("path_outside_allowlist", path, f"not in the {args.step} allowlist or W" + (f"; AUTH lifecycle check: {reason}" if reason else ""))
        elif path in rules["append_only_paths"] and status != "A":
            before, after = ctx.git.show(args.base, path), ctx.git.show(args.head, path) if status != "D" else None
            if before is None or (after is None and status != "D"):
                ctx.add("record_unreadable", path, "git show failed")
            elif after is None or not after.startswith(before):
                ctx.add("append_only_violation", path, "append-only file is not a byte-prefix extension of its base")
        report["paths"].append({"path": path, "status": status, "rule": rule})
        if path == allowlist["w"]["assignment_path"]:
            check_assignment(ctx, rules, path, status, report)
    return {"assignment_diff": report}


HANDLERS: dict[str, Callable[[Context, datetime], dict[str, Any]]] = {
    "lifecycle": mode_lifecycle, "fast_path": mode_fast_path, "assignment_diff": mode_assignment_diff,
}


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # usage errors exit 64 (section 3.3)
        raise UsageError(message)


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="kos_plan_check.py", description="Read-only F-01 planning checks (exit 0 / 1 / 2 / 64).")
    modes = parser.add_mutually_exclusive_group(required=True)
    for name in MODES:
        modes.add_argument("--" + name.replace("_", "-"), dest=name, action="store_true")
    parser.add_argument("assignment_id")
    parser.add_argument("--records-root", action="append", default=[])
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--profile")
    parser.add_argument("--accept-proposed", action="store_true")
    parser.add_argument("--as-of")
    parser.add_argument("--git-dir")
    parser.add_argument("--base")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--path", action="append", default=[], help="changed path (instead of --base/--head; --fast-path only)")
    parser.add_argument("--step")
    parser.add_argument("--allowlist")
    parser.add_argument("--supplement", action="append", default=[])
    return parser


def main(argv: list[str] | None = None, stdout: Any = None) -> int:
    stdout = stdout or sys.stdout
    try:
        args = build_parser().parse_args(argv)
        mode = next(name for name in MODES if getattr(args, name, False))
        as_of = parse_as_of(args.as_of)
        ctx = Context(args)
        output: dict[str, Any] = {}
        if ctx.skipped is not None and not ctx.fatal:
            output["skipped"] = ctx.skipped
        elif ctx.assignment is not None and not ctx.fatal:
            output.update(HANDLERS[mode](ctx, as_of))
    except UsageError as error:
        print(f"usage error: {error}", file=sys.stderr)
        return kw.EXIT_USAGE
    result = kw.tool_result(TOOL, mode, ctx.diagnostics, non_authoritative=ctx.non_authoritative)
    output.update({"tool_result": result, "as_of": as_of.isoformat(), "assignment_id": args.assignment_id})
    print(kw.dumps(output), file=stdout)
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())

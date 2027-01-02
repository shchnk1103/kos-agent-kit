#!/usr/bin/env python3
"""Atomic CURRENT.json (schema 2) state machine for KOS O41 minimal relay loop."""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
import sys
import uuid
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))
import kos_xcode_guard


def _now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_json(target_path, data):
    directory = os.path.dirname(os.path.abspath(target_path))
    tmp_path = os.path.join(directory, f"CURRENT.json.tmp.{os.getpid()}")
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, target_path)


def _verify_input_hashes(current):
    for path_key, sha_key in (
        ("package_path", "package_sha256"),
        ("params_path", "params_sha256"),
        ("authorization_path", "authorization_sha256"),
    ):
        p = current.get(path_key, "")
        if not os.path.isfile(p):
            return 8, f"STOPPED: missing {path_key}: {p}"
        actual = _sha256(p)
        if actual != current.get(sha_key):
            return 8, f"STOPPED: {sha_key} mismatch for {p}"
    return 0, ""


def _ensure_writable_task_dir(task_dir):
    if os.environ.get("KOS_ALLOW_LIVE_WRITE") == "1":
        return 0
    real_dir = os.path.realpath(task_dir)
    live_root = os.path.realpath(
        os.environ.get("KOS_WORK_ROOT")
        or os.environ.get("KOS_WORK_DIR")
        or os.environ.get("KOS_HOME")
        or os.path.join(os.path.expanduser("~"), ".kos-work", "default")
    )
    if real_dir == live_root or real_dir.startswith(live_root + os.sep):
        rel = os.path.relpath(real_dir, live_root)
        parts = rel.split(os.sep)
        # Allow only explicit scratch/ or fixtures/ subdirectories under a task dir unless authorized
        if "scratch" not in parts:
            print(
                f"DENIED: refusing write to live/shared task dir {real_dir} without KOS_ALLOW_LIVE_WRITE=1",
                file=sys.stderr,
            )
            return 9
    return 0


def _with_lock(task_dir, fn):
    rc = _ensure_writable_task_dir(task_dir)
    if rc != 0:
        return rc
    os.makedirs(task_dir, exist_ok=True)
    lock_path = os.path.join(task_dir, ".CURRENT.lock")
    current_path = os.path.join(task_dir, "CURRENT.json")
    lock_fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
        current = None
        if os.path.isfile(current_path):
            with open(current_path, "r", encoding="utf-8") as f:
                current = json.load(f)
        return fn(current_path, current)
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


def cmd_dispatch(args):
    for label, p in (
        ("authorization_path", args.authorization_path),
        ("package_path", args.package_path),
        ("params_path", args.params_path),
    ):
        if not os.path.isfile(p):
            print(f"STOPPED: missing {label}: {p}", file=sys.stderr)
            return 2

    pkg_sha = _sha256(args.package_path)
    params_sha = _sha256(args.params_path)
    auth_sha = _sha256(args.authorization_path)

    def _op(current_path, current):
        if current is None:
            if args.expect_rev != 0:
                print(
                    f"CONFLICT: CURRENT.json absent, expect_rev={args.expect_rev} != 0",
                    file=sys.stderr,
                )
                return 3
            prev_entry = None
            prev_claim = None
        else:
            if current.get("revision") != args.expect_rev:
                print(
                    f"CONFLICT: revision={current.get('revision')} != expect_rev={args.expect_rev}",
                    file=sys.stderr,
                )
                return 3
            state = current.get("state")
            if state == "CLAIMED":
                if not args.claim_id or args.claim_id != current.get("claim_id"):
                    print(
                        "DENIED: state is CLAIMED and claim_id missing or mismatched",
                        file=sys.stderr,
                    )
                    return 4
            elif state not in ("COMPLETED", "UPGRADED_TO_PM", "READY_TO_DISPATCH"):
                print(f"DENIED: invalid source state {state}", file=sys.stderr)
                return 5
            prev_entry = {
                "package_path": current.get("package_path"),
                "package_sha256": current.get("package_sha256"),
                "superseded_at": _now_iso(),
            }
            prev_claim = current.get("prev_claim")

        new_data = {
            "schema": 2,
            "task_id": args.task_id,
            "revision": args.expect_rev + 1,
            "active_step": args.active_step,
            "role": args.role,
            "state": "READY_TO_DISPATCH",
            "claimed_by": None,
            "claim_id": None,
            "claimed_at": None,
            "resume_from_report": None,
            "package_path": os.path.realpath(args.package_path),
            "package_sha256": pkg_sha,
            "params_path": os.path.realpath(args.params_path),
            "params_sha256": params_sha,
            "authorization_path": os.path.realpath(args.authorization_path),
            "authorization_sha256": auth_sha,
            "prev_entry": prev_entry,
            "prev_claim": prev_claim,
            "cleanup_mode": getattr(args, "cleanup_mode", None) or "manual_only",
            "task_terminal": False,
            "updated_by": args.updated_by,
            "updated_at": _now_iso(),
        }
        if getattr(args, "final_step", False):
            new_data["final_step"] = True
        build_intent_type = getattr(args, "build_intent", None)
        if getattr(args, "require_explicit_intent", False) and not build_intent_type:
            print("DENIED: --build-intent (none|xcodebuild|xcode_test) is required on new managed packets", file=sys.stderr)
            return 2
        if not build_intent_type:
            # H8: a packet dispatched without --build-intent is recorded as an
            # explicit non-build intent, so completing it still checks for
            # build evidence instead of skipping the gate entirely.
            new_data["build_intent"] = {"type": "none", "defaulted": True}
        elif build_intent_type == "none":
            new_data["build_intent"] = {"type": "none"}
        elif build_intent_type in kos_xcode_guard.BUILD_INTENT_TYPES:
            for fld, val in (
                ("--cas-path", getattr(args, "cas_path", None)),
                ("--derived-data-path", getattr(args, "derived_data_path", None)),
                ("--scheme", getattr(args, "scheme", None)),
                ("--destination", getattr(args, "destination", None)),
            ):
                if not val:
                    print(f"DENIED: {fld} is required when --build-intent={build_intent_type}", file=sys.stderr)
                    return 2
            try:
                new_data["build_intent"] = kos_xcode_guard.make_build_intent(
                    intent_type=build_intent_type,
                    task_dir=args.task_dir,
                    task_id=args.task_id,
                    cas_path=args.cas_path,
                    derived_data_path=args.derived_data_path,
                    scheme=args.scheme,
                    destination=args.destination,
                )
            except kos_xcode_guard.GuardError as exc:
                print(f"DENIED: {exc.code}: {exc.detail}", file=sys.stderr)
                return 2
        _atomic_write_json(current_path, new_data)
        print(json.dumps(new_data, ensure_ascii=False))
        return 0

    return _with_lock(args.task_dir, _op)


def cmd_claim(args):
    def _op(current_path, current):
        if current is None:
            print("STOPPED: CURRENT.json does not exist", file=sys.stderr)
            return 2
        state = current.get("state")
        if state == "CLAIMED":
            print(
                f"STOPPED: already CLAIMED by {current.get('claimed_by')} at {current.get('claimed_at')}; "
                "direct takeover forbidden without PM --recover",
                file=sys.stderr,
            )
            return 5
        if state != "READY_TO_DISPATCH":
            print(f"STOPPED: cannot claim from state {state}", file=sys.stderr)
            return 5
        if current.get("role") != args.role:
            print(
                f"STOPPED: role mismatch (expected {current.get('role')}, got {args.role})",
                file=sys.stderr,
            )
            return 6
        if args.expect_rev is not None and current.get("revision") != args.expect_rev:
            print(
                f"CONFLICT: revision={current.get('revision')} != expect_rev={args.expect_rev}",
                file=sys.stderr,
            )
            return 3
        rc_hash, err_hash = _verify_input_hashes(current)
        if rc_hash != 0:
            print(err_hash, file=sys.stderr)
            return rc_hash

        now = _now_iso()
        new_claim_id = uuid.uuid4().hex
        updated = dict(current)
        updated["revision"] = current["revision"] + 1
        updated["state"] = "CLAIMED"
        updated["claimed_by"] = args.claimed_by
        updated["claim_id"] = new_claim_id
        updated["claimed_at"] = now
        updated.setdefault("cleanup_mode", "manual_only")
        updated.setdefault("task_terminal", False)
        if getattr(args, "session_id", None):
            updated["session_id"] = args.session_id
        if getattr(args, "cleanup_mode", None):
            updated["cleanup_mode"] = args.cleanup_mode
        if getattr(args, "final_step", False):
            updated["final_step"] = True
        updated["updated_by"] = args.claimed_by
        updated["updated_at"] = now
        _atomic_write_json(current_path, updated)
        print(json.dumps(updated, ensure_ascii=False))
        return 0

    return _with_lock(args.task_dir, _op)


def _finish_claimed(args, target_state):
    def _op(current_path, current):
        if current is None:
            print("STOPPED: CURRENT.json does not exist", file=sys.stderr)
            return 2
        if current.get("state") != "CLAIMED":
            print(f"STOPPED: state is {current.get('state')}, not CLAIMED", file=sys.stderr)
            return 5
        if current.get("revision") != args.expect_rev:
            print(
                f"CONFLICT: revision={current.get('revision')} != expect_rev={args.expect_rev}",
                file=sys.stderr,
            )
            return 3
        if not args.claim_id or current.get("claim_id") != args.claim_id:
            print("DENIED: claim_id mismatch or revoked", file=sys.stderr)
            return 4

        report_path = None
        report_sha256 = None
        if target_state == "COMPLETED" and getattr(args, "report_path", None):
            rp = os.path.realpath(args.report_path)
            if not os.path.isfile(rp):
                print(f"STOPPED: missing report_path: {rp}", file=sys.stderr)
                return 2
            actual_hash = _sha256(rp)
            expected = getattr(args, "report_sha256", None)
            if expected and actual_hash != expected:
                print(f"STOPPED: report_sha256 mismatch for {rp}", file=sys.stderr)
                return 8
            report_path = rp
            report_sha256 = actual_hash

        build_intent = current.get("build_intent")
        if target_state == "COMPLETED" and isinstance(build_intent, dict):
            if build_intent.get("type") in kos_xcode_guard.BUILD_INTENT_TYPES:
                receipt_arg = getattr(args, "build_receipt", None) or build_intent.get("receipt_path", "")
                ok, reasons = kos_xcode_guard.validate_build_receipt(
                    receipt_path=Path(receipt_arg),
                    expected_task_id=str(current.get("task_id", "")),
                    expected_run_nonce=str(build_intent.get("run_nonce", "")),
                    expected_claim_id=args.claim_id,
                    expected_dd_path=str(build_intent.get("derived_data_path", "")),
                    expected_cas_path=str(build_intent.get("cas_path", "")),
                    expected_intent_type=str(build_intent.get("type", "")),
                    # H7: prefix mapping is enforced on the live complete path.
                    require_prefix_mapping=True,
                )
                if not ok:
                    print(f"DENIED: invalid or missing Xcode build receipt ({','.join(reasons)})", file=sys.stderr)
                    return 7
            elif build_intent.get("type") == "none":
                if getattr(args, "build_receipt", None):
                    print("DENIED: declared nonbuild task received --build-receipt", file=sys.stderr)
                    return 7
                findings = kos_xcode_guard.detect_undeclared_build_evidence(Path(args.task_dir))
                if findings:
                    print(f"DENIED: declared nonbuild task has build evidence ({','.join(findings)})", file=sys.stderr)
                    return 7

        updated = dict(current)
        updated["revision"] = current["revision"] + 1
        updated["state"] = target_state
        updated["claim_id"] = None
        if target_state == "COMPLETED":
            updated["report_path"] = report_path
            updated["report_sha256"] = report_sha256
        updated["updated_by"] = args.updated_by
        updated["updated_at"] = _now_iso()
        if getattr(args, "reason", None):
            updated["upgrade_reason"] = args.reason

        # Final step only: emit task_close (task_terminal=true) once, with the
        # matching claim_id and chained authority record. Step completion alone
        # never sets task_terminal.
        final_step = bool(getattr(args, "final_step", False)) or current.get("final_step") is True
        if target_state == "COMPLETED" and final_step and current.get("task_terminal") is not True:
            updated["task_terminal"] = True
            if os.environ.get("KOS_AUTHORITY_DIR") or updated.get("cleanup_mode") == "new_task_scoped":
                import kos_authority
                auth_dir = kos_authority.resolve_authority_dir()
                disp_arg = getattr(args, "disposable_root", None)
                try:
                    rec = kos_authority.append_record(
                        auth_dir,
                        "task_close",
                        task_id=str(updated.get("task_id") or ""),
                        revision=int(updated["revision"]),
                        active_step=str(updated.get("active_step") or ""),
                        seat=str(updated.get("claimed_by") or args.updated_by),
                        claim_id=args.claim_id,
                        session_id=updated.get("session_id"),
                        workspace_root=Path(args.task_dir),
                        disposable_root=Path(disp_arg) if disp_arg else None,
                        task_terminal=True,
                    )
                except (OSError, ValueError, PermissionError) as exc:
                    print(f"DENIED: authority record append failed: {exc}", file=sys.stderr)
                    return 2
                updated["authority_ref"] = f"{rec['task_id']}:{rec['claim_id']}:{rec['authority_nonce']}"
                updated["authority_nonce"] = rec["authority_nonce"]
        _atomic_write_json(current_path, updated)
        print(json.dumps(updated, ensure_ascii=False))
        return 0

    return _with_lock(args.task_dir, _op)


def cmd_complete(args):
    return _finish_claimed(args, "COMPLETED")


def cmd_upgrade(args):
    return _finish_claimed(args, "UPGRADED_TO_PM")


def cmd_task_close(args):
    """Mark a task as terminally closed (`task_terminal: true`) and log to authority ledger."""
    def _op(current_path, current):
        if current is None:
            print("STOPPED: CURRENT.json does not exist", file=sys.stderr)
            return 2
        if current.get("revision") != args.expect_rev:
            print(
                f"CONFLICT: revision={current.get('revision')} != expect_rev={args.expect_rev}",
                file=sys.stderr,
            )
            return 3
        if current.get("task_terminal") is True:
            print("STOPPED: task is already terminal (task_terminal=true)", file=sys.stderr)
            return 5
        if current.get("claim_id") != args.claim_id:
            print(
                f"CONFLICT: claim_id={current.get('claim_id')} != expected={args.claim_id}",
                file=sys.stderr,
            )
            return 4

        updated = dict(current)
        updated["revision"] = current["revision"] + 1
        updated["task_terminal"] = True
        updated["updated_by"] = args.updated_by
        updated["updated_at"] = _now_iso()

        if os.environ.get("KOS_AUTHORITY_DIR") or updated.get("cleanup_mode") == "new_task_scoped":
            import kos_authority
            auth_dir = kos_authority.resolve_authority_dir()
            disp = Path(args.disposable_root) if args.disposable_root else None
            rec = kos_authority.append_record(
                auth_dir,
                "task_close",
                task_id=str(updated.get("task_id") or ""),
                revision=int(updated["revision"]),
                active_step=str(updated.get("active_step") or ""),
                seat=str(updated.get("claimed_by") or args.updated_by),
                claim_id=str(updated.get("claim_id") or ""),
                session_id=updated.get("session_id"),
                workspace_root=Path(args.task_dir),
                disposable_root=disp,
                task_terminal=True,
            )
            updated["authority_ref"] = (
                f"{rec['task_id']}:{rec['claim_id']}:{rec['authority_nonce']}"
            )

        _atomic_write_json(current_path, updated)
        print(json.dumps(updated, ensure_ascii=False))
        return 0

    return _with_lock(args.task_dir, _op)


def cmd_recover(args):
    if not args.recover:
        print("DENIED: --recover flag is required", file=sys.stderr)
        return 6
    if "Jack" not in args.updated_by:
        print("DENIED: only PM (Jack) may recover a CLAIMED entry", file=sys.stderr)
        return 6

    def _op(current_path, current):
        if current is None:
            print("STOPPED: CURRENT.json does not exist", file=sys.stderr)
            return 2
        if current.get("state") != "CLAIMED":
            print(f"STOPPED: recover requires state CLAIMED, got {current.get('state')}", file=sys.stderr)
            return 5
        if current.get("revision") != args.expect_rev:
            print(
                f"CONFLICT: revision={current.get('revision')} != expect_rev={args.expect_rev}",
                file=sys.stderr,
            )
            return 3

        now = _now_iso()
        updated = dict(current)
        updated["prev_claim"] = {
            "claimed_by": current.get("claimed_by"),
            "claim_id": current.get("claim_id"),
            "claimed_at": current.get("claimed_at"),
            "recovered_at": now,
            "recovered_by": args.updated_by,
            "reason": args.reason,
        }
        updated["revision"] = current["revision"] + 1
        updated["state"] = "READY_TO_DISPATCH"
        updated["claimed_by"] = None
        updated["claim_id"] = None
        updated["claimed_at"] = None
        updated["resume_from_report"] = args.resume_from_report
        updated["updated_by"] = args.updated_by
        updated["updated_at"] = now
        _atomic_write_json(current_path, updated)
        print(json.dumps(updated, ensure_ascii=False))
        return 0

    return _with_lock(args.task_dir, _op)


def cmd_verify(args):
    current_path = os.path.join(args.task_dir, "CURRENT.json")
    if not os.path.isfile(current_path):
        print(f"STOPPED: CURRENT.json not found in {args.task_dir}", file=sys.stderr)
        return 2
    with open(current_path, "r", encoding="utf-8") as f:
        current = json.load(f)

    if args.package_path:
        given = os.path.realpath(args.package_path)
        expected = os.path.realpath(current.get("package_path", ""))
        if given != expected:
            print(
                f"STOPPED: stale or mismatched entry {given}; current valid entry is {expected}",
                file=sys.stderr,
            )
            return 7

    state = current.get("state")
    if state != "READY_TO_DISPATCH":
        print(
            f"STOPPED: state is {state} (claimed_by={current.get('claimed_by')}), not READY_TO_DISPATCH",
            file=sys.stderr,
        )
        return 5

    if current.get("role") != args.role:
        print(
            f"STOPPED: role mismatch (expected {current.get('role')}, got {args.role})",
            file=sys.stderr,
        )
        return 6

    rc_hash, err_hash = _verify_input_hashes(current)
    if rc_hash != 0:
        print(err_hash, file=sys.stderr)
        return rc_hash

    print(json.dumps({"status": "OK", "task_id": current.get("task_id"), "revision": current.get("revision")}, ensure_ascii=False))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="KOS O41 atomic CURRENT.json manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_disp = sub.add_parser("dispatch")
    p_disp.add_argument("--task-dir", required=True)
    p_disp.add_argument("--task-id", required=True)
    p_disp.add_argument("--active-step", required=True)
    p_disp.add_argument("--role", required=True)
    p_disp.add_argument("--package-path", required=True)
    p_disp.add_argument("--params-path", required=True)
    p_disp.add_argument("--authorization-path", required=True)
    p_disp.add_argument("--updated-by", required=True)
    p_disp.add_argument("--expect-rev", type=int, default=0)
    p_disp.add_argument("--claim-id", default=None)
    p_disp.add_argument("--build-intent", choices=("none", "xcodebuild", "xcode_test"), default=None)
    p_disp.add_argument("--require-explicit-intent", action="store_true")
    p_disp.add_argument("--cas-path", default=None)
    p_disp.add_argument("--derived-data-path", default=None)
    p_disp.add_argument("--scheme", default=None)
    p_disp.add_argument("--destination", default=None)
    p_disp.add_argument("--cleanup-mode", choices=("manual_only", "new_task_scoped"), default=None)
    p_disp.add_argument("--final-step", action="store_true", default=False)

    p_claim = sub.add_parser("claim")
    p_claim.add_argument("--task-dir", required=True)
    p_claim.add_argument("--role", required=True)
    p_claim.add_argument("--claimed-by", required=True)
    p_claim.add_argument("--expect-rev", type=int, default=None)
    p_claim.add_argument("--session-id", default=None)
    p_claim.add_argument("--cleanup-mode", choices=("manual_only", "new_task_scoped"), default=None)
    p_claim.add_argument("--final-step", action="store_true", default=False)

    p_comp = sub.add_parser("complete")
    p_comp.add_argument("--task-dir", required=True)
    p_comp.add_argument("--expect-rev", type=int, required=True)
    p_comp.add_argument("--claim-id", required=True)
    p_comp.add_argument("--updated-by", required=True)
    p_comp.add_argument("--build-receipt", default=None)
    p_comp.add_argument("--report-path", default=None)
    p_comp.add_argument("--report-sha256", default=None)
    p_comp.add_argument("--final-step", action="store_true", default=False)
    p_comp.add_argument("--disposable-root", default=None)

    p_upg = sub.add_parser("upgrade")
    p_upg.add_argument("--task-dir", required=True)
    p_upg.add_argument("--expect-rev", type=int, required=True)
    p_upg.add_argument("--claim-id", required=True)
    p_upg.add_argument("--updated-by", required=True)
    p_upg.add_argument("--reason", default="")

    p_close = sub.add_parser("task-close")
    p_close.add_argument("--task-dir", required=True)
    p_close.add_argument("--expect-rev", type=int, required=True)
    p_close.add_argument("--claim-id", required=True)
    p_close.add_argument("--updated-by", required=True)
    p_close.add_argument("--disposable-root", default=None)

    p_rec = sub.add_parser("recover")
    p_rec.add_argument("--task-dir", required=True)
    p_rec.add_argument("--expect-rev", type=int, required=True)
    p_rec.add_argument("--updated-by", required=True)
    p_rec.add_argument("--resume-from-report", required=True)
    p_rec.add_argument("--reason", default="")
    p_rec.add_argument("--recover", action="store_true")

    p_ver = sub.add_parser("verify")
    p_ver.add_argument("--task-dir", required=True)
    p_ver.add_argument("--role", required=True)
    p_ver.add_argument("--package-path", default=None)

    args = parser.parse_args(argv)
    dispatch_map = {
        "dispatch": cmd_dispatch,
        "claim": cmd_claim,
        "complete": cmd_complete,
        "upgrade": cmd_upgrade,
        "task-close": cmd_task_close,
        "recover": cmd_recover,
        "verify": cmd_verify,
    }
    return dispatch_map[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())

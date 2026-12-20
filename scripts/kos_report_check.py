#!/usr/bin/env python3
"""KOS report check tool (F05 / A-01).

Checks a report file against a profile of required assertions. Read-only.
Does not execute report-embedded commands. Facts without verifiable source
are UNKNOWN.

Usage:
    kos_report_check.py --profile ABS --report ABS --roots ABS --repo ABS --revision FULL40

Profile format (version 1):
    {
        "version": 1,
        "repo_id": "<string>",
        "revision": "<40-char git commit ID>",
        "report_root": "<root name>",
        "required": [
            {"id": "<string>", "kind": "literal|sha256|count|git_head", "expected": <value>}
        ]
    }

Output: single versioned JSON to stdout, diagnostics to stderr.
Exit codes: 0 = all MATCH, 1 = at least one non-MATCH, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_path_safety as kps
import kos_xcode_guard  # noqa: E402

VALID_KINDS = {"literal", "sha256", "count", "git_head"}


def parse_profile(path: str) -> dict[str, Any]:
    """Parse and validate profile structure."""
    data = kps.load_strict_json(path)
    if not isinstance(data, dict):
        raise kps.PathSafetyError("profile must be a JSON object")
    if data.get("version") != 1:
        raise kps.PathSafetyError(f"unsupported profile version: {data.get('version')!r}")
    if not isinstance(data.get("repo_id"), str) or not data["repo_id"]:
        raise kps.PathSafetyError("profile repo_id must be non-empty string")
    revision = data.get("revision")
    if not kps.is_full_git_commit_id(revision):
        raise kps.PathSafetyError(
            f"profile revision must be 40-char hex: {revision!r}"
        )
    report_root = data.get("report_root")
    if not isinstance(report_root, str) or not report_root:
        raise kps.PathSafetyError("profile report_root must be non-empty string")
    required = data.get("required")
    if not isinstance(required, list) or not required:
        raise kps.PathSafetyError("profile required must be a non-empty list")
    seen_ids: set[str] = set()
    for i, item in enumerate(required):
        if not isinstance(item, dict):
            raise kps.PathSafetyError(f"required[{i}] is not an object")
        rid = item.get("id")
        if not isinstance(rid, str) or not rid:
            raise kps.PathSafetyError(f"required[{i}] id must be non-empty string")
        if rid in seen_ids:
            raise kps.PathSafetyError(f"duplicate required id: {rid!r}")
        seen_ids.add(rid)
        kind = item.get("kind")
        if kind not in VALID_KINDS:
            raise kps.PathSafetyError(
                f"required[{rid}] kind must be one of {VALID_KINDS}: {kind!r}"
            )
        if "expected" not in item:
            raise kps.PathSafetyError(f"required[{rid}] missing 'expected'")
    return data


def read_report_bytes(report_abs: str, roots: kps.RootsConfig, report_root_name: str) -> bytes:
    """Read report bytes from trusted root."""
    root_abs = roots.get_root(report_root_name)
    root_fd = kps.open_root_fd(root_abs)
    try:
        # report_abs should be under root_abs
        if not kps.is_path_under_root(root_abs, report_abs):
            raise kps.PathSafetyError(f"report {report_abs} not under root {root_abs}")
        rel = os.path.relpath(report_abs, root_abs)
        components = kps.validate_relative_path(rel)
        return kps.read_file_bytes(root_fd, components)
    finally:
        try:
            os.close(root_fd)
        except OSError:
            pass


def check_literal(report_text: str, expected: str) -> kps.CheckItem:
    """Check that expected literal text appears in report."""
    if expected in report_text:
        return kps.CheckItem(id="literal", status="MATCH", reason="")
    return kps.CheckItem(
        id="literal", status="MISMATCH",
        reason=f"literal not found in report"
    )


def check_sha256(
    report_text: str,
    expected: dict[str, Any],
    roots: kps.RootsConfig,
) -> kps.CheckItem:
    """Check that a file at expected_path has the expected SHA-256.

    expected is {"root": "<root name>", "path": "<relative>", "sha256": "<64 hex>"}
    """
    root_name = expected.get("root")
    rel_path = expected.get("path")
    sha = expected.get("sha256")

    if not isinstance(root_name, str) or not root_name:
        return kps.CheckItem(id="sha256", status="UNKNOWN", reason="missing root in expected")
    if not kps.sha256_hex_is_valid(sha):
        return kps.CheckItem(id="sha256", status="UNKNOWN", reason="invalid sha256 in expected")

    try:
        root_abs = roots.get_root(root_name)
    except kps.PathSafetyError:
        return kps.CheckItem(id="sha256", status="UNKNOWN", reason=f"unknown root: {root_name}")

    try:
        components = kps.validate_relative_path(rel_path)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(id="sha256", status="SKIP", reason=f"invalid path: {exc}")

    try:
        root_fd = kps.open_root_fd(root_abs)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(id="sha256", status="UNKNOWN", reason=f"cannot open root: {exc}")

    try:
        data = kps.read_file_bytes(root_fd, components)
    except kps.PathSafetyError as exc:
        msg = str(exc)
        if "not found" in msg:
            return kps.CheckItem(id="sha256", status="MISSING", reason=f"file not found: {rel_path}")
        if "not a regular file" in msg:
            return kps.CheckItem(id="sha256", status="SKIP", reason=f"not regular: {rel_path}")
        return kps.CheckItem(id="sha256", status="UNKNOWN", reason=str(exc))
    finally:
        try:
            os.close(root_fd)
        except OSError:
            pass

    actual = kps.sha256_bytes(data)
    if actual == sha:
        return kps.CheckItem(id="sha256", status="MATCH", reason="")
    return kps.CheckItem(
        id="sha256", status="MISMATCH",
        reason=f"sha256 mismatch: expected {sha}, got {actual}"
    )


def check_count(
    report_text: str,
    expected: dict[str, Any],
    roots: kps.RootsConfig,
) -> kps.CheckItem:
    """Count exact occurrences of specified text in a trusted file.

    expected is {"root": "<name>", "path": "<rel>", "needle": "<text>", "count": <int>}
    """
    root_name = expected.get("root")
    rel_path = expected.get("path")
    needle = expected.get("needle")
    expected_count = expected.get("count")

    if not isinstance(root_name, str) or not root_name:
        return kps.CheckItem(id="count", status="UNKNOWN", reason="missing root")
    if not isinstance(needle, str):
        return kps.CheckItem(id="count", status="UNKNOWN", reason="missing needle")
    if not isinstance(expected_count, int) or expected_count < 0:
        return kps.CheckItem(id="count", status="UNKNOWN", reason="invalid expected count")

    try:
        root_abs = roots.get_root(root_name)
    except kps.PathSafetyError:
        return kps.CheckItem(id="count", status="UNKNOWN", reason=f"unknown root: {root_name}")

    try:
        components = kps.validate_relative_path(rel_path)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(id="count", status="SKIP", reason=f"invalid path: {exc}")

    try:
        root_fd = kps.open_root_fd(root_abs)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(id="count", status="UNKNOWN", reason=f"cannot open root: {exc}")

    try:
        data = kps.read_file_bytes(root_fd, components)
    except kps.PathSafetyError as exc:
        msg = str(exc)
        if "not found" in msg:
            return kps.CheckItem(id="count", status="MISSING", reason=f"file not found: {rel_path}")
        return kps.CheckItem(id="count", status="UNKNOWN", reason=str(exc))
    finally:
        try:
            os.close(root_fd)
        except OSError:
            pass

    text = data.decode("utf-8", errors="replace")
    actual_count = text.count(needle)
    if actual_count == expected_count:
        return kps.CheckItem(id="count", status="MATCH", reason="")
    return kps.CheckItem(
        id="count", status="MISMATCH",
        reason=f"count mismatch: expected {expected_count}, got {actual_count}"
    )


def check_git_head(repo_abs: str, expected: str) -> kps.CheckItem:
    """Check that repo HEAD == expected commit ID."""
    if not kps.is_full_git_commit_id(expected):
        return kps.CheckItem(id="git_head", status="UNKNOWN", reason="invalid expected commit ID")
    try:
        result = subprocess.run(
            ["git", "-C", repo_abs, "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode != 0:
            return kps.CheckItem(id="git_head", status="UNKNOWN", reason="git rev-parse failed")
        head = result.stdout.strip()
        if head == expected:
            return kps.CheckItem(id="git_head", status="MATCH", reason="")
        return kps.CheckItem(
            id="git_head", status="MISMATCH",
            reason=f"HEAD {head} != expected {expected}"
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return kps.CheckItem(id="git_head", status="UNKNOWN", reason="git unavailable")


def check_build_receipt(
    current_json_path: str,
    receipt_override: str | None = None,
    report_text: str = "",
) -> kps.CheckItem:
    try:
        current = json.loads(Path(current_json_path).read_text(encoding="utf-8"))
    except Exception as exc:
        return kps.CheckItem(id="build_receipt", status="UNKNOWN", reason=f"unreadable CURRENT.json: {exc}")
    intent = current.get("build_intent")
    if not isinstance(intent, dict):
        return kps.CheckItem(id="build_receipt", status="MATCH", reason="historical_no_intent")
    if intent.get("type") == "none":
        findings = kos_xcode_guard.detect_undeclared_build_evidence(Path(current_json_path).parent, report_text)
        if receipt_override:
            findings.append("receipt_override_supplied_for_nonbuild")
        if findings:
            return kps.CheckItem(
                id="build_receipt",
                status="MISMATCH",
                reason=f"declared_nonbuild_with_build_evidence:{','.join(findings)}",
            )
        return kps.CheckItem(id="build_receipt", status="MATCH", reason="non_build_task")
    if intent.get("type") not in kos_xcode_guard.BUILD_INTENT_TYPES:
        return kps.CheckItem(id="build_receipt", status="MISMATCH", reason=f"unknown_intent:{intent.get('type')}")
    receipt_path = receipt_override or str(intent.get("receipt_path", ""))
    ok, reasons = kos_xcode_guard.validate_build_receipt(
        receipt_path=Path(receipt_path),
        expected_task_id=str(current.get("task_id", "")),
        expected_run_nonce=str(intent.get("run_nonce", "")),
        expected_claim_id=current.get("claim_id"),
        expected_dd_path=str(intent.get("derived_data_path", "")),
        expected_cas_path=str(intent.get("cas_path", "")),
        # H7: the report check also enforces the intent's phases and prefix map.
        expected_intent_type=str(intent.get("type", "")),
        require_prefix_mapping=True,
    )
    if ok:
        return kps.CheckItem(id="build_receipt", status="MATCH", reason="")
    return kps.CheckItem(id="build_receipt", status="MISMATCH", reason=",".join(reasons))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check report against profile (read-only)"
    )
    parser.add_argument("--profile", required=True, type=str)
    parser.add_argument("--report", required=True, type=str, help="Absolute path to report file")
    parser.add_argument("--roots", required=True, type=str)
    parser.add_argument("--repo", required=True, type=str)
    parser.add_argument("--revision", required=True, type=str)
    parser.add_argument("--current-json", default=None, type=str)
    parser.add_argument("--require-build-receipt", default=None, type=str)
    args = parser.parse_args()

    for arg_name in ("profile", "roots", "repo", "report"):
        val = getattr(args, arg_name)
        if not os.path.isabs(val):
            print(f"--{arg_name} must be absolute", file=sys.stderr)
            print(kps.emit_error(f"--{arg_name} not absolute"), file=sys.stdout)
            return 2

    if not kps.is_full_git_commit_id(args.revision):
        print(f"--revision must be 40-char hex: {args.revision!r}", file=sys.stderr)
        print(kps.emit_error("invalid revision"), file=sys.stdout)
        return 2

    try:
        kps._check_platform()
    except kps.PathSafetyError as exc:
        print(f"platform check failed: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        profile = parse_profile(args.profile)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"profile error: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        roots = kps.RootsConfig.load(args.roots)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"roots config error: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    # Verify profile revision matches --revision
    if profile["revision"] != args.revision:
        print("profile revision != --revision", file=sys.stderr)
        items = [kps.CheckItem(id="profile_revision", status="MISMATCH", reason="")]
        print(kps.emit_json(items), file=sys.stdout)
        return 1

    # Read report from trusted root
    report_root_name = profile["report_root"]
    try:
        report_bytes = read_report_bytes(args.report, roots, report_root_name)
    except kps.PathSafetyError as exc:
        msg = str(exc)
        print(f"cannot read report: {msg}", file=sys.stderr)
        if "not found" in msg:
            items = [kps.CheckItem(id="report", status="MISSING", reason=msg)]
        else:
            items = [kps.CheckItem(id="report", status="UNKNOWN", reason=msg)]
        print(kps.emit_json(items), file=sys.stdout)
        return kps.exit_code_for_status(kps.aggregate_status(items), items)

    report_text = report_bytes.decode("utf-8", errors="replace")

    # Check each required item
    items: list[kps.CheckItem] = []
    for req in profile["required"]:
        rid = req["id"]
        kind = req["kind"]
        expected = req["expected"]

        if kind == "literal":
            if not isinstance(expected, str):
                items.append(kps.CheckItem(id=rid, status="UNKNOWN", reason="literal expected must be string"))
                continue
            if expected in report_text:
                items.append(kps.CheckItem(id=rid, status="MATCH", reason=""))
            else:
                items.append(kps.CheckItem(id=rid, status="MISMATCH", reason="literal not found"))
        elif kind == "sha256":
            if isinstance(expected, dict):
                item = check_sha256(report_text, expected, roots)
                items.append(kps.CheckItem(id=rid, status=item.status, reason=item.reason))
            else:
                items.append(kps.CheckItem(id=rid, status="UNKNOWN", reason="sha256 expected must be object"))
        elif kind == "count":
            if isinstance(expected, dict):
                item = check_count(report_text, expected, roots)
                items.append(kps.CheckItem(id=rid, status=item.status, reason=item.reason))
            else:
                items.append(kps.CheckItem(id=rid, status="UNKNOWN", reason="count expected must be object"))
        elif kind == "git_head":
            if isinstance(expected, str):
                item = check_git_head(args.repo, expected)
                items.append(kps.CheckItem(id=rid, status=item.status, reason=item.reason))
            else:
                items.append(kps.CheckItem(id=rid, status="UNKNOWN", reason="git_head expected must be string"))

    if args.current_json:
        items.append(check_build_receipt(args.current_json, args.require_build_receipt, report_text))

    status = kps.aggregate_status(items)
    print(kps.emit_json(items, status), file=sys.stdout)
    return kps.exit_code_for_status(status, items)


if __name__ == "__main__":
    sys.exit(main())

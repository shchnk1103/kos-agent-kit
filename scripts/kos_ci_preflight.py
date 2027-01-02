#!/usr/bin/env python3
"""Offline Shift Left preflight checks for CI benchmark subsets.

Turns concrete lessons from UK-CI-LINUX-BENCH-161 and CI-BENCHMARK-PLAYBOOK.md
into three fail-closed checks:

  closure      Swift subset dependency closure.  A type referenced by a subset
               file but defined only outside the subset is refused even when a
               heuristic ``declared_dependencies`` list says ``[]``.
  counts       Deduplicated file-count reconciliation.  The narrative count must
               equal the number of distinct paths (161: 79 narrative vs 76
               unique paths), and declared group/file counts must match.
  diagnostics  Raw stdout/stderr must retain the required ``file:line[:col]:
               error:`` compiler diagnostics.  A ``Build failed`` /
               ``fatalError`` tail only is refused.
  platform     Native-first gate.  If the native subset fails, Linux is
               ``UNTESTED`` and ``LINUX_INCOMPATIBLE`` is refused.

Usage:
    kos_ci_preflight.py {closure,counts,diagnostics,platform,manifest} --input FILE [--json]

Exit codes: 0 = PASS, 1 = REFUSED (one or more findings), 2 = input/usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

_SWIFT_DEF = re.compile(
    r"\b(?:struct|class|enum|protocol|actor|typealias)\s+"
    r"(?!func\b|var\b|let\b|subscript\b|init\b|override\b|final\b|static\b)"
    r"([A-Za-z_][A-Za-z0-9_]*)"
)
_IDENTIFIER = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")
_DIAG_LINE = re.compile(
    r"^\s*(?P<file>[^\s:][^:\n]*?):(?P<line>\d+)(?::(?P<col>\d+))?:"
    r"\s*(?:fatal\s+)?error:\s*(?P<message>.*)$",
    re.MULTILINE,
)

VALID_NATIVE_STATUS = ("PASS", "FAIL")
VALID_LINUX_STATUS = ("PASS", "FAIL", "UNTESTED", "LINUX_COMPATIBLE", "LINUX_INCOMPATIBLE")


def _strip_swift_comments_and_strings(text):
    """Remove comments and string literals so only code identifiers remain."""
    text = re.sub(r'"""(?:\\.|[^\\])*?"""', '""', text, flags=re.DOTALL)
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.DOTALL)
    text = re.sub(r"//[^\n]*", " ", text)
    text = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    return text


def _swift_definitions(text):
    return set(_SWIFT_DEF.findall(_strip_swift_comments_and_strings(text)))


def check_dependency_closure(sources, subset_files, declared_dependencies=None):
    """Refuse a Swift subset that references types defined outside the subset."""
    findings = []
    if not isinstance(sources, dict):
        raise ValueError("closure.sources must be an object mapping path to text")
    if not isinstance(subset_files, list):
        raise ValueError("closure.subset_files must be a list")
    subset = list(dict.fromkeys(str(f) for f in subset_files))
    if not subset:
        findings.append({"code": "empty_subset", "detail": "subset_files is empty"})
        return {"ok": False, "missing_types": [], "findings": findings,
                "declared_dependencies_trusted": False}

    defined_by_file = {}
    defining_files = {}
    for path, text in sources.items():
        if not isinstance(text, str):
            raise ValueError("closure.sources[%r] must be text" % (path,))
        names = _swift_definitions(text)
        defined_by_file[path] = names
        for name in names:
            defining_files.setdefault(name, set()).add(path)

    known = [f for f in subset if f in sources]
    unknown = [f for f in subset if f not in sources]
    if unknown:
        findings.append({"code": "unknown_subset_file", "files": unknown})

    subset_defs = set()
    for path in known:
        subset_defs |= defined_by_file[path]

    missing = {}
    for path in known:
        code = _strip_swift_comments_and_strings(sources[path])
        for name in set(_IDENTIFIER.findall(code)):
            if name in subset_defs or name not in defining_files:
                continue
            outside = sorted(defining_files[name] - set(subset))
            if not outside:
                continue
            entry = missing.setdefault(name, {"type": name, "referenced_in": [], "defined_outside": outside})
            if path not in entry["referenced_in"]:
                entry["referenced_in"].append(path)

    missing_list = [missing[name] for name in sorted(missing)]
    for entry in missing_list:
        findings.append({"code": "missing_type", "type": entry["type"],
                         "referenced_in": entry["referenced_in"],
                         "defined_outside": entry["defined_outside"]})
    return {"ok": not findings, "missing_types": missing_list, "findings": findings,
            "declared_dependencies_trusted": False,
            "declared_dependencies_supplied": declared_dependencies is not None}


def check_file_count_reconciliation(narrative_count, groups, declared_counts=None):
    """Refuse narrative/JSON file-count drift after deduplicating paths."""
    findings = []
    if not isinstance(groups, list):
        raise ValueError("counts.groups must be a list")
    if not groups:
        findings.append({"code": "empty_groups", "detail": "groups is empty"})
        return {"ok": False, "deduplicated_file_count": 0, "group_count": 0,
                "duplicate_references": 0, "findings": findings}

    all_files = []
    for index, group in enumerate(groups):
        if not isinstance(group, dict) or not isinstance(group.get("files"), list):
            findings.append({"code": "malformed_group", "index": index})
            continue
        all_files.extend(str(f) for f in group["files"])
    unique = sorted(set(all_files))
    duplicates = len(all_files) - len(unique)
    if not unique:
        findings.append({"code": "empty_file_list", "detail": "no files in groups"})
    if isinstance(narrative_count, bool) or not isinstance(narrative_count, int):
        findings.append({"code": "invalid_narrative_count", "value": narrative_count})
    elif narrative_count != len(unique):
        findings.append({"code": "narrative_count_mismatch",
                         "narrative_count": narrative_count,
                         "deduplicated_file_count": len(unique)})
    if declared_counts is not None:
        if not isinstance(declared_counts, dict):
            raise ValueError("counts.declared_counts must be an object")
        for key, actual, code in (("file_count", len(unique), "declared_file_count_mismatch"),
                                  ("group_count", len(groups), "declared_group_count_mismatch")):
            if key in declared_counts and declared_counts[key] != actual:
                findings.append({"code": code, "declared": declared_counts[key],
                                 "recomputed": actual})
    return {"ok": not findings, "narrative_count": narrative_count,
            "deduplicated_file_count": len(unique), "group_count": len(groups),
            "duplicate_references": duplicates, "findings": findings}


def _diagnostic_matches(combined, required):
    matches = list(_DIAG_LINE.finditer(combined))
    if isinstance(required, str):
        return any(required in m.group(0) for m in matches)
    path = str(required.get("file", ""))
    line = required.get("line")
    column = required.get("column")
    message = required.get("message")
    for m in matches:
        if m.group("file") != path:
            continue
        if line is not None and int(m.group("line")) != int(line):
            continue
        if column is not None and (m.group("col") is None or int(m.group("col")) != int(column)):
            continue
        if message is not None and str(message) not in m.group("message"):
            continue
        return True
    return False


def check_diagnostic_preservation(stdout, stderr, required_diagnostics, exit_code=None):
    """Refuse logs that dropped required file:line compiler diagnostics."""
    if not isinstance(stdout, str) or not isinstance(stderr, str):
        raise ValueError("diagnostics stdout/stderr must be text")
    if not isinstance(required_diagnostics, list):
        raise ValueError("diagnostics.required_diagnostics must be a list")
    findings = []
    combined = stdout + "\n" + stderr
    diag_lines = list(_DIAG_LINE.finditer(combined))
    found = 0
    for required in required_diagnostics:
        if _diagnostic_matches(combined, required):
            found += 1
        else:
            entry = {"code": "missing_required_diagnostic"}
            if isinstance(required, dict):
                entry["file"] = required.get("file")
                entry["line"] = required.get("line")
            else:
                entry["expected"] = required
            findings.append(entry)
    if not required_diagnostics and exit_code is None:
        findings.append({"code": "empty_diagnostics_contract"})
    if exit_code is not None and isinstance(exit_code, bool):
        raise ValueError("diagnostics.exit_code must be an integer")
    if exit_code not in (None, 0) and not diag_lines:
        findings.append({"code": "no_file_line_diagnostic",
                         "detail": "raw stdout/stderr has no file:line error diagnostic"})
    if not diag_lines and ("error: Build failed" in combined or "fatalError" in combined):
        findings.append({"code": "fatal_only_tail",
                         "detail": "only Build failed / fatalError survives; fix capture before running the batch"})
    return {"ok": not findings, "required_total": len(required_diagnostics),
            "required_found": found, "file_line_diagnostic_count": len(diag_lines),
            "findings": findings}


def classify_platform(native, linux=None):
    """Native-first gate: a native failure never proves LINUX_INCOMPATIBLE."""
    findings = []
    native_status = native.get("status") if isinstance(native, dict) else None
    if native_status not in VALID_NATIVE_STATUS:
        findings.append({"code": "invalid_native_status", "value": native_status})
        return {"ok": False, "classification": "UNTESTED", "findings": findings}
    if isinstance(native, dict) and "exit_code" in native and native["exit_code"] is not None:
        if (native_status == "PASS") != (native["exit_code"] == 0):
            findings.append({"code": "status_exit_code_conflict", "status": native_status,
                             "exit_code": native["exit_code"]})

    linux_status = linux.get("status") if isinstance(linux, dict) else linux
    if linux_status is not None and linux_status not in VALID_LINUX_STATUS:
        findings.append({"code": "invalid_linux_status", "value": linux_status})

    if native_status == "FAIL":
        classification = "UNTESTED"
        if linux_status == "LINUX_INCOMPATIBLE":
            findings.append({"code": "linux_incompatible_claimed_after_native_failure",
                             "classification": "UNTESTED"})
        elif linux_status not in (None, "UNTESTED"):
            findings.append({"code": "linux_result_claimed_after_native_failure",
                             "value": linux_status, "classification": "UNTESTED"})
    elif linux_status in (None, "UNTESTED"):
        classification = "UNTESTED"
    elif linux_status in ("PASS", "LINUX_COMPATIBLE"):
        classification = "LINUX_COMPATIBLE"
    elif linux_status in ("FAIL", "LINUX_INCOMPATIBLE"):
        classification = "LINUX_INCOMPATIBLE"
    else:
        classification = "UNTESTED"
    return {"ok": not findings, "classification": classification, "findings": findings}


def run_manifest(manifest):
    """Run every check section present in a manifest object."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")
    checks = {}
    if "closure" in manifest:
        c = manifest["closure"]
        if not isinstance(c, dict):
            raise ValueError("manifest.closure must be an object")
        checks["closure"] = check_dependency_closure(
            c.get("sources"), c.get("subset_files"), c.get("declared_dependencies"))
    if "counts" in manifest:
        c = manifest["counts"]
        if not isinstance(c, dict):
            raise ValueError("manifest.counts must be an object")
        checks["counts"] = check_file_count_reconciliation(
            c.get("narrative_count"), c.get("groups"), c.get("declared_counts"))
    if "diagnostics" in manifest:
        c = manifest["diagnostics"]
        if not isinstance(c, dict):
            raise ValueError("manifest.diagnostics must be an object")
        checks["diagnostics"] = check_diagnostic_preservation(
            c.get("stdout", ""), c.get("stderr", ""),
            c.get("required_diagnostics", []), c.get("exit_code"))
    if "platform" in manifest:
        c = manifest["platform"]
        if not isinstance(c, dict):
            raise ValueError("manifest.platform must be an object")
        checks["platform"] = classify_platform(c.get("native"), c.get("linux"))
    if not checks:
        raise ValueError("manifest has no checks")
    ok = all(result["ok"] for result in checks.values())
    return {"ok": ok, "status": "PASS" if ok else "REFUSED", "checks": checks}


def _single_check(name, payload):
    if not isinstance(payload, dict):
        raise ValueError("%s input must be a JSON object" % name)
    if name == "closure":
        return check_dependency_closure(payload.get("sources"), payload.get("subset_files"),
                                        payload.get("declared_dependencies"))
    if name == "counts":
        return check_file_count_reconciliation(payload.get("narrative_count"),
                                               payload.get("groups"), payload.get("declared_counts"))
    if name == "diagnostics":
        return check_diagnostic_preservation(payload.get("stdout", ""), payload.get("stderr", ""),
                                             payload.get("required_diagnostics", []),
                                             payload.get("exit_code"))
    return classify_platform(payload.get("native"), payload.get("linux"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline Shift Left CI preflight checks")
    parser.add_argument("check", choices=("closure", "counts", "diagnostics", "platform", "manifest"))
    parser.add_argument("--input", required=True)
    parser.add_argument("--json", action="store_true", dest="as_json")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0
    try:
        with open(args.input, "r", encoding="utf-8") as fh:
            payload = json.load(fh)
        if args.check == "manifest":
            result = run_manifest(payload)
            output = dict(result)
            output["check"] = "manifest"
        else:
            result = _single_check(args.check, payload)
            output = {"status": "PASS" if result["ok"] else "REFUSED",
                      "ok": result["ok"], "check": args.check, "result": result}
    except (OSError, ValueError, TypeError) as exc:
        output = {"status": "INPUT_ERROR", "ok": False, "error": str(exc)}
        print(json.dumps(output, indent=2, sort_keys=True) if args.as_json else output["status"])
        return 2
    print(json.dumps(output, indent=2, sort_keys=True) if args.as_json else output["status"])
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

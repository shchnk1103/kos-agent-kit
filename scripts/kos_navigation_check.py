#!/usr/bin/env python3
"""KOS navigation profile check tool (F01).

Checks a navigation profile for valid routes, entry point, and reading maps.
Read-only: never writes, never mutates state. Checks routing only; does not
claim the reader has actually read anything.

Usage:
    kos_navigation_check.py --profile ABS --roots ABS

Profile format (version 1):
    {
        "version": 1,
        "entry": "<relative path>",
        "read_maps": ["<relative path>", ...],
        "routes": [{"id": "<string>", "from": "<relative>", "to": "<relative>"}]
    }

Relative paths resolve against the profile file's directory and must fall
within an explicit read-only root.

Output: single versioned JSON to stdout, diagnostics to stderr.
Exit codes: 0 = all MATCH, 1 = at least one non-MATCH, 2 = error.
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_path_safety as kps  # noqa: E402


def parse_profile(path: str) -> dict[str, Any]:
    """Parse and validate navigation profile structure."""
    data = kps.load_strict_json(path)
    if not isinstance(data, dict):
        raise kps.PathSafetyError("profile must be a JSON object")
    if data.get("version") != 1:
        raise kps.PathSafetyError(f"unsupported profile version: {data.get('version')!r}")
    entry = data.get("entry")
    if not isinstance(entry, str) or not entry:
        raise kps.PathSafetyError("profile entry must be non-empty string")
    read_maps = data.get("read_maps")
    if not isinstance(read_maps, list):
        raise kps.PathSafetyError("profile read_maps must be a list")
    routes = data.get("routes")
    if not isinstance(routes, list):
        raise kps.PathSafetyError("profile routes must be a list")
    seen_route_ids: set[str] = set()
    for i, route in enumerate(routes):
        if not isinstance(route, dict):
            raise kps.PathSafetyError(f"route[{i}] is not an object")
        rid = route.get("id")
        if not isinstance(rid, str) or not rid:
            raise kps.PathSafetyError(f"route[{i}] id must be non-empty string")
        if rid in seen_route_ids:
            raise kps.PathSafetyError(f"duplicate route id: {rid!r}")
        seen_route_ids.add(rid)
        if not isinstance(route.get("from"), str) or not route["from"]:
            raise kps.PathSafetyError(f"route[{rid}] from must be non-empty string")
        if not isinstance(route.get("to"), str) or not route["to"]:
            raise kps.PathSafetyError(f"route[{rid}] to must be non-empty string")
    return data


def check_file_in_roots(
    rel_path: str,
    profile_dir: str,
    roots: kps.RootsConfig,
) -> kps.CheckItem:
    """Check that a file exists as a regular file under a trusted root."""
    try:
        components = kps.validate_relative_path(rel_path)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(id=f"file:{rel_path}", status="SKIP", reason=f"invalid path: {exc}")

    # Resolve the absolute path relative to profile dir
    abs_path = os.path.normpath(os.path.join(profile_dir, rel_path))

    # Check it's under some trusted root
    found_root = False
    for _name, root_path in roots.roots.items():
        if kps.is_path_under_root(root_path, abs_path):
            found_root = True
            root_abs = root_path
            break

    if not found_root:
        return kps.CheckItem(
            id=f"file:{rel_path}", status="UNKNOWN",
            reason=f"not under any trusted root: {abs_path}"
        )

    # Safely read to verify it's a regular file
    try:
        root_fd = kps.open_root_fd(root_abs)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(
            id=f"file:{rel_path}", status="UNKNOWN",
            reason=f"cannot open root: {exc}"
        )

    try:
        rel_to_root = os.path.relpath(abs_path, root_abs)
        components = kps.validate_relative_path(rel_to_root)
        kps.read_file_bytes(root_fd, components)
        return kps.CheckItem(id=f"file:{rel_path}", status="MATCH", reason="")
    except kps.PathSafetyError as exc:
        msg = str(exc)
        if "not found" in msg:
            return kps.CheckItem(id=f"file:{rel_path}", status="MISSING", reason=msg)
        if "not a regular file" in msg:
            return kps.CheckItem(id=f"file:{rel_path}", status="SKIP", reason=msg)
        if "symlink" in msg:
            return kps.CheckItem(id=f"file:{rel_path}", status="SKIP", reason=msg)
        return kps.CheckItem(id=f"file:{rel_path}", status="UNKNOWN", reason=msg)
    finally:
        try:
            os.close(root_fd)
        except OSError:
            pass


def check_routes_for_cycles(routes: list[dict[str, str]]) -> kps.CheckItem | None:
    """Check that routes don't form cycles or have missing nodes."""
    # Build adjacency: from -> set of to
    adj: dict[str, set[str]] = {}
    all_nodes: set[str] = set()
    for route in routes:
        f, t = route["from"], route["to"]
        adj.setdefault(f, set()).add(t)
        all_nodes.add(f)
        all_nodes.add(t)

    # Check for missing nodes (a 'to' that's not a 'from' unless it's a leaf is OK;
    # the design says "图中不得缺点或成环" - no missing nodes or cycles)
    # A "missing node" means a route references a node that doesn't exist as a file.
    # The file existence check is done separately; here we check cycles.

    # DFS cycle detection
    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {n: WHITE for n in all_nodes}

    def has_cycle(node: str) -> bool:
        color[node] = GRAY
        for neighbor in adj.get(node, set()):
            if color[neighbor] == GRAY:
                return True
            if color[neighbor] == WHITE and has_cycle(neighbor):
                return True
        color[node] = BLACK
        return False

    for node in all_nodes:
        if color[node] == WHITE:
            if has_cycle(node):
                return kps.CheckItem(
                    id="routes:cycle", status="MISMATCH",
                    reason="cycle detected in route graph"
                )

    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check navigation profile (read-only)"
    )
    parser.add_argument("--profile", required=True, type=str)
    parser.add_argument("--roots", required=True, type=str)
    args = parser.parse_args()

    for arg_name in ("profile", "roots"):
        val = getattr(args, arg_name)
        if not os.path.isabs(val):
            print(f"--{arg_name} must be absolute", file=sys.stderr)
            print(kps.emit_error(f"--{arg_name} not absolute"), file=sys.stdout)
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

    profile_dir = os.path.dirname(args.profile)
    items: list[kps.CheckItem] = []

    # Check entry file
    items.append(check_file_in_roots(profile["entry"], profile_dir, roots))

    # Check read maps
    for rm in profile["read_maps"]:
        items.append(check_file_in_roots(rm, profile_dir, roots))

    # Check route target files
    for route in profile["routes"]:
        items.append(check_file_in_roots(route["from"], profile_dir, roots))
        items.append(check_file_in_roots(route["to"], profile_dir, roots))

    # Check for cycles
    cycle_item = check_routes_for_cycles(profile["routes"])
    if cycle_item is not None:
        items.append(cycle_item)

    status = kps.aggregate_status(items)
    print(kps.emit_json(items, status), file=sys.stdout)
    return kps.exit_code_for_status(status, items)


if __name__ == "__main__":
    sys.exit(main())

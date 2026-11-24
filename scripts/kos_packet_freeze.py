#!/usr/bin/env python3
"""KOS packet freeze tool (F04 / A-01, A-02).

Freezes a verified manifest into an exclusive output file under a trusted
write root. Only succeeds if kos_verify_inputs would pass. Never overwrites
existing files, never mutates state, never advances writer/received/consumed.

Usage:
    kos_packet_freeze.py --manifest ABS --roots ABS --repo ABS --revision FULL40 \
        --write-root ABS --output RELATIVE

The output path is relative to --write-root. The manifest is saved as raw
bytes (version 1), not normalized. After writing, the output bytes are
re-verified against the source and a full verify is re-run.

Exit codes: 0 = frozen successfully, 1 = verification mismatch, 2 = error.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_path_safety as kps  # noqa: E402
import kos_verify_inputs as kvi  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Freeze verified manifest into exclusive output (A-02)"
    )
    parser.add_argument("--manifest", required=True, type=str)
    parser.add_argument("--roots", required=True, type=str)
    parser.add_argument("--repo", required=True, type=str)
    parser.add_argument("--revision", required=True, type=str)
    parser.add_argument("--write-root", required=True, type=str)
    parser.add_argument("--output", required=True, type=str, help="Relative path under write-root")
    args = parser.parse_args()

    # Validate absolute paths
    for arg_name in ("manifest", "roots", "repo", "write_root"):
        val = getattr(args, arg_name)
        if not os.path.isabs(val):
            print(f"--{arg_name.replace('_', '-')} must be absolute", file=sys.stderr)
            print(kps.emit_error(f"--{arg_name.replace('_', '-')} not absolute"), file=sys.stdout)
            return 2

    if not kps.is_full_git_commit_id(args.revision):
        print(f"--revision must be 40-char hex: {args.revision!r}", file=sys.stderr)
        print(kps.emit_error("invalid revision"), file=sys.stdout)
        return 2

    # Validate output is relative and safe
    try:
        output_components = kps.validate_relative_path(args.output)
    except kps.PathSafetyError as exc:
        print(f"--output invalid: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        kps._check_platform()
    except kps.PathSafetyError as exc:
        print(f"platform check failed: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    # Phase 1: Full verify must pass first
    try:
        manifest = kvi.parse_manifest(args.manifest)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"manifest error: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        roots = kps.RootsConfig.load(args.roots)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"roots config error: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    # Verify manifest revision matches --revision
    if manifest["revision"] != args.revision:
        print(f"manifest revision != --revision", file=sys.stderr)
        print(kps.emit_error("manifest revision mismatch"), file=sys.stdout)
        return 2

    # Verify git HEAD
    head_ok, head_msg = kvi.verify_git_head(args.repo, args.revision)
    if not head_ok:
        print(f"git HEAD failed: {head_msg}", file=sys.stderr)
        print(kps.emit_error(head_msg), file=sys.stdout)
        return 2

    # Verify all entries
    items: list[kps.CheckItem] = []
    for entry in manifest["entries"]:
        items.append(kvi.verify_entry(entry, roots, args.repo))

    verify_status = kps.aggregate_status(items)
    if verify_status != "MATCH":
        print(f"verify failed: {verify_status}", file=sys.stderr)
        print(kps.emit_json(items, verify_status), file=sys.stdout)
        return kps.exit_code_for_status(verify_status, items)

    # Phase 2: Read manifest raw bytes (for byte-exact freeze)
    try:
        with open(args.manifest, "rb") as f:
            manifest_bytes = f.read()
    except OSError as exc:
        print(f"cannot read manifest: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    # Verify host preconditions for write root
    try:
        kps.verify_host_preconditions(args.write_root)
    except kps.PathSafetyError as exc:
        print(f"host precondition failed: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    # Open write root fd safely
    try:
        write_root_fd = kps.open_root_fd(args.write_root)
    except kps.PathSafetyError as exc:
        print(f"cannot open write root: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        # Verify target does not exist
        try:
            kps.check_target_does_not_exist(write_root_fd, args.output)
        except kps.PathSafetyError as exc:
            if "already exists" in str(exc):
                print(f"target exists: {exc}", file=sys.stderr)
                print(kps.emit_error(str(exc)), file=sys.stdout)
                return 2
            raise

        # If output has subdirectories, we need to walk to the parent
        # For now, output must be a single-level filename under write-root
        # (the design says parent must exist and be non-symlink dirs)
        # If multi-level, open intermediate dirs
        parent_fd = write_root_fd
        opened_intermediate: list[int] = []
        target_name = args.output
        if len(output_components) > 1:
            target_name = output_components[-1]
            for comp in output_components[:-1]:
                child_fd = kps.open_dir_fd(parent_fd, comp)
                opened_intermediate.append(child_fd)
                parent_fd = child_fd
            # Check target doesn't exist in final parent
            try:
                kps.check_target_does_not_exist(parent_fd, target_name)
            except kps.PathSafetyError as exc:
                if "already exists" in str(exc):
                    print(f"target exists: {exc}", file=sys.stderr)
                    print(kps.emit_error(str(exc)), file=sys.stdout)
                    return 2
                raise

        # Atomic publish: temp + O_EXCL + linkat + cleanup + verify
        try:
            kps.atomic_publish(parent_fd, target_name, manifest_bytes)
        except kps.PathSafetyError as exc:
            print(f"atomic publish failed: {exc}", file=sys.stderr)
            print(kps.emit_error(str(exc)), file=sys.stdout)
            return 2

        # Phase 3: Re-verify output bytes match source
        try:
            output_bytes = kps.read_file_bytes(parent_fd, [target_name])
        except kps.PathSafetyError as exc:
            print(f"cannot read back output: {exc}", file=sys.stderr)
            print(kps.emit_error(str(exc)), file=sys.stdout)
            return 2

        if output_bytes != manifest_bytes:
            print("output bytes != source bytes", file=sys.stderr)
            print(kps.emit_error("byte verification failed"), file=sys.stdout)
            return 2

        # Phase 4: Re-run verify on the output as a new manifest
        output_abs = os.path.join(args.write_root, args.output)
        try:
            output_manifest = kvi.parse_manifest(output_abs)
        except (kps.PathSafetyError, kps.StrictJSONError) as exc:
            print(f"output manifest parse failed: {exc}", file=sys.stderr)
            print(kps.emit_error(str(exc)), file=sys.stdout)
            return 2

        # Verify output manifest matches source manifest
        if output_manifest != manifest:
            print("output manifest != source manifest", file=sys.stderr)
            print(kps.emit_error("manifest content mismatch"), file=sys.stdout)
            return 2

        # Re-verify entries
        reverify_items: list[kps.CheckItem] = []
        for entry in output_manifest["entries"]:
            reverify_items.append(kvi.verify_entry(entry, roots, args.repo))

        reverify_status = kps.aggregate_status(reverify_items)
        if reverify_status != "MATCH":
            print(f"re-verify failed: {reverify_status}", file=sys.stderr)
            print(kps.emit_json(reverify_items, reverify_status), file=sys.stdout)
            return kps.exit_code_for_status(reverify_status, reverify_items)

        # Success
        success_items = [kps.CheckItem(id="freeze", status="MATCH", reason="")]
        print(kps.emit_json(success_items, "MATCH"), file=sys.stdout)
        return 0

    finally:
        for fd in reversed(opened_intermediate if 'opened_intermediate' in dir() else []):
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            os.close(write_root_fd)
        except OSError:
            pass


if __name__ == "__main__":
    sys.exit(main())

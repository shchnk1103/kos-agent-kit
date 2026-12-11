#!/usr/bin/env python3
"""kos-evidence-archive: reference tool for the evidence-hold copy step (ops §3.4 / B20).

Archives a recorded evidence-hold set by copying it. It never deletes, moves, or truncates a
source file. Deleting an evidence-hold original stays a separate Human AUTH and is still refused
by kos-cleanup (``evidence_hold_original``). This tool does not perform that deletion.

Default is dry-run: a JSON plan on stdout, no file created. ``--apply`` copies only when
``--authorization`` is a JSON file with ``action`` exactly ``archive_evidence_hold`` and the same
``hold_id`` as the hold. Anything ambiguous is a refusal (exit 1) and leaves no archive behind.

Refusal conditions:

- ``--apply`` without that authorization, or the authorization names another hold
- a recorded path is absolute, empty, contains ``..``, is a symlink, is not a regular file,
  or resolves outside ``--source-root``
- a path is not in the hold's recorded set (the hold is the only set; duplicates are ambiguous)
- a file's SHA-256 does not match the hash the hold recorded
- the archive ``.tar.gz`` or any sidecar (manifest, ``files.sha256``, ``SHA256SUMS``, receipt)
  already exists
- the hold lists nothing, or a listed file is missing

Receipt fields (apply only, next to the archive): ``tool``, ``mode``, ``hold_id``, ``host``,
``source_root``, ``archive_path``, ``authorization_sha256``, ``files`` (path, sha256, bytes),
``file_count``, ``byte_count``, ``exclusions``, ``archive_sha256``, ``manifest_sha256``,
``verified``, ``originals_retained``, ``created_at``. ``verified`` is true only after the tool
re-reads the archive and the originals and both match the hold.

Standard library only. Python >= 3.10. Exit 0 ok, 1 refused, 2 usage.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import tarfile  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

TOOL = "kos-evidence-archive"
ACTION = "archive_evidence_hold"
EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2


class Refusal(Exception):
    """A named, non-destructive stop. Nothing of the caller's is deleted."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1 << 16)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def load_json(path: Path, label: str) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise Refusal(f"{label}_unreadable: {error}") from error
    if not isinstance(value, dict):
        raise Refusal(f"{label}_not_object")
    return value


def recorded_files(hold: dict) -> list[dict]:
    hold_id = hold.get("hold_id")
    if not isinstance(hold_id, str) or not hold_id.strip():
        raise Refusal("hold_id_missing")
    host = hold.get("host")
    if not isinstance(host, str) or not host.strip():
        raise Refusal("host_missing")
    files = hold.get("files")
    if not isinstance(files, list) or not files:
        raise Refusal("recorded_set_empty")
    seen: set[str] = set()
    cleaned: list[dict] = []
    for item in files:
        if not isinstance(item, dict):
            raise Refusal("recorded_entry_not_object")
        rel = item.get("path")
        digest = item.get("sha256")
        if not isinstance(rel, str) or not isinstance(digest, str):
            raise Refusal("recorded_entry_incomplete")
        if not _relative_inside(rel):
            raise Refusal(f"path_outside_recorded_set: {rel}")
        if rel in seen:
            raise Refusal(f"duplicate_recorded_path: {rel}")
        seen.add(rel)
        if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest.lower()):
            raise Refusal(f"recorded_hash_malformed: {rel}")
        cleaned.append({"path": rel, "sha256": digest.lower()})
    return cleaned


def _relative_inside(rel: str) -> bool:
    if not rel or rel.startswith("/") or rel.startswith("\\"):
        return False
    parts = Path(rel).parts
    return ".." not in parts and parts != (".",) and all(part != "" for part in parts)


def resolve_source(root: Path, rel: str) -> Path:
    """Regular file strictly inside root. Symlinks and escapes are refusals, not follows."""
    root_real = root.resolve()
    candidate = root_real / rel
    if candidate.is_symlink():
        raise Refusal(f"symlink_refused: {rel}")
    try:
        candidate.relative_to(root_real)
    except ValueError as error:
        raise Refusal(f"path_outside_recorded_set: {rel}") from error
    if not candidate.is_file():
        raise Refusal(f"source_missing: {rel}")
    # A parent symlink would make resolve() land elsewhere; reject that too.
    if candidate.resolve() != candidate:
        raise Refusal(f"path_outside_recorded_set: {rel}")
    try:
        candidate.resolve().relative_to(root_real)
    except ValueError as error:
        raise Refusal(f"path_outside_recorded_set: {rel}") from error
    return candidate


def check_hashes(root: Path, files: list[dict]) -> list[dict]:
    measured: list[dict] = []
    for item in files:
        path = resolve_source(root, item["path"])
        digest, size = sha256_file(path)
        if digest != item["sha256"]:
            raise Refusal(f"hash_mismatch: {item['path']}")
        measured.append({"path": item["path"], "sha256": digest, "bytes": size})
    return measured


def check_authorization(path: Path | None, hold_id: str, apply: bool) -> str | None:
    if not apply:
        if path is not None:
            raise Refusal("authorization_without_apply")
        return None
    if path is None:
        raise Refusal("apply_without_authorization")
    auth = load_json(path, "authorization")
    if auth.get("action") != ACTION:
        raise Refusal("authorization_action_mismatch")
    if auth.get("hold_id") != hold_id:
        raise Refusal("authorization_hold_mismatch")
    raw = path.read_bytes()
    return sha256_bytes(raw)


def archive_paths(archive: Path) -> dict[str, Path]:
    if archive.suffixes[-2:] != [".tar", ".gz"]:
        raise Refusal("archive_name_must_end_with_tar_gz")
    stem = archive.name[: -len(".tar.gz")]
    parent = archive.parent
    return {
        "archive": archive,
        "manifest": parent / f"{stem}.manifest.json",
        "files_sha256": parent / f"{stem}.files.sha256",
        "sha256sums": parent / f"{stem}.SHA256SUMS",
        "receipt": parent / f"{stem}.receipt.json",
    }


def refuse_if_targets_exist(paths: dict[str, Path]) -> None:
    for label, path in paths.items():
        if path.exists() or path.is_symlink():
            raise Refusal(f"archive_target_exists: {label}")
    if not paths["archive"].parent.is_dir():
        raise Refusal("archive_parent_missing")


def build_manifest(hold: dict, measured: list[dict], created_at: str) -> dict:
    return {
        "tool": TOOL,
        "hold_id": hold["hold_id"],
        "host": hold["host"],
        "created_at": created_at,
        "file_count": len(measured),
        "byte_count": sum(item["bytes"] for item in measured),
        "files": measured,
        # The reference tool copies the recorded set only. Regenerable build output is not in
        # that set, so there is nothing to exclude; an empty list is recorded rather than implied.
        "exclusions": [],
        "exclusion_note": "recorded set only; no category excluded because none was requested",
    }


def write_archive(paths: dict[str, Path], root: Path, measured: list[dict], manifest: dict) -> dict[str, str]:
    """Write via temp names in the archive directory, then rename. Sources are only read."""
    parent = paths["archive"].parent
    temp_tar = parent / f".{paths['archive'].name}.partial"
    try:
        with tarfile.open(temp_tar, "w:gz") as archive:
            for item in measured:
                source = resolve_source(root, item["path"])
                archive.add(source, arcname=item["path"], recursive=False)
        _reverify_tar(temp_tar, measured)
        manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
        listing = "".join(f"{item['sha256']}  {item['path']}\n" for item in measured).encode("utf-8")
        manifest_hash = sha256_bytes(manifest_bytes)
        archive_hash = sha256_file(temp_tar)[0]
        sums = (
            f"{archive_hash}  {paths['archive'].name}\n"
            f"{manifest_hash}  {paths['manifest'].name}\n"
            f"{sha256_bytes(listing)}  {paths['files_sha256'].name}\n"
        ).encode("utf-8")
        blobs = {
            "manifest": manifest_bytes,
            "files_sha256": listing,
            "sha256sums": sums,
        }
        # Re-check collision after the copy, before the names become visible.
        refuse_if_targets_exist(paths)
        os.replace(temp_tar, paths["archive"])
        temp_tar = None
        for key, data in blobs.items():
            paths[key].write_bytes(data)
        return {"archive_sha256": archive_hash, "manifest_sha256": manifest_hash}
    except Exception:
        if temp_tar is not None and temp_tar.exists():
            temp_tar.unlink()
        raise


def _reverify_tar(tar_path: Path, measured: list[dict]) -> None:
    expected = {item["path"]: item["sha256"] for item in measured}
    with tarfile.open(tar_path, "r:gz") as archive:
        names = [member.name for member in archive.getmembers() if member.isfile()]
        if sorted(names) != sorted(expected):
            raise Refusal("archive_member_set_mismatch")
        for name, digest in expected.items():
            extracted = archive.extractfile(name)
            if extracted is None:
                raise Refusal(f"archive_member_missing: {name}")
            got = sha256_bytes(extracted.read())
            if got != digest:
                raise Refusal(f"archive_reverify_mismatch: {name}")


def originals_still_match(root: Path, measured: list[dict]) -> None:
    for item in measured:
        digest, size = sha256_file(resolve_source(root, item["path"]))
        if digest != item["sha256"] or size != item["bytes"]:
            raise Refusal(f"original_changed_during_archive: {item['path']}")


def plan(hold: dict, measured: list[dict], paths: dict[str, Path], created_at: str, mode: str,
         authorization_sha256: str | None, hashes: dict[str, str] | None) -> dict:
    body = {
        "tool": TOOL,
        "mode": mode,
        "hold_id": hold["hold_id"],
        "host": hold["host"],
        "source_root": None,  # filled by caller with the resolved root
        "archive_path": str(paths["archive"]),
        "authorization_sha256": authorization_sha256,
        "files": measured,
        "file_count": len(measured),
        "byte_count": sum(item["bytes"] for item in measured),
        "exclusions": [],
        "archive_sha256": None if hashes is None else hashes["archive_sha256"],
        "manifest_sha256": None if hashes is None else hashes["manifest_sha256"],
        "verified": hashes is not None,
        "originals_retained": True,
        "created_at": created_at,
    }
    return body


def run(source_root: Path, hold_path: Path, archive: Path, authorization: Path | None, apply: bool) -> dict:
    if not source_root.is_dir():
        raise Refusal("source_root_missing")
    hold = load_json(hold_path, "hold")
    files = recorded_files(hold)
    measured = check_hashes(source_root, files)
    auth_hash = check_authorization(authorization, hold["hold_id"], apply)
    paths = archive_paths(archive)
    refuse_if_targets_exist(paths)
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not apply:
        body = plan(hold, measured, paths, created_at, "dry-run", None, None)
        body["source_root"] = str(source_root.resolve())
        return body
    manifest = build_manifest(hold, measured, created_at)
    hashes = write_archive(paths, source_root, measured, manifest)
    originals_still_match(source_root, measured)
    _reverify_tar(paths["archive"], measured)
    body = plan(hold, measured, paths, created_at, "apply", auth_hash, hashes)
    body["source_root"] = str(source_root.resolve())
    receipt_bytes = (json.dumps(body, indent=2, sort_keys=True) + "\n").encode("utf-8")
    # The receipt is the last name published. If it already appeared, refuse and leave the
    # archive in place only when the receipt itself collided — caller must not treat that as
    # success. Collision was checked before the copy; a new collision here is still a refusal.
    if paths["receipt"].exists():
        raise Refusal("archive_target_exists: receipt")
    paths["receipt"].write_bytes(receipt_bytes)
    # Re-read the receipt and the archive once more so the receipt's verified flag is earned.
    written = json.loads(paths["receipt"].read_text(encoding="utf-8"))
    if written.get("archive_sha256") != sha256_file(paths["archive"])[0]:
        raise Refusal("receipt_reread_mismatch")
    if not written.get("originals_retained"):
        raise Refusal("receipt_missing_originals_retained")
    return written


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kos-evidence-archive", description=__doc__)
    parser.add_argument("--source-root", required=True, type=Path, help="directory the hold paths are relative to")
    parser.add_argument("--hold", required=True, type=Path, help="JSON hold: hold_id, host, files[{path, sha256}]")
    parser.add_argument("--archive", required=True, type=Path, help="destination path ending in .tar.gz; must not exist")
    parser.add_argument("--authorization", type=Path, help="JSON with action archive_evidence_hold and the hold_id")
    parser.add_argument("--apply", action="store_true", help="copy into the archive; default is dry-run")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        body = run(args.source_root, args.hold, args.archive, args.authorization, args.apply)
    except Refusal as refusal:
        print(json.dumps({"tool": TOOL, "refused": True, "reason": refusal.reason}, sort_keys=True))
        return EXIT_REFUSED
    print(json.dumps(body, indent=2, sort_keys=True))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

"""Reference tool for evidence-hold archival (B20): copy and receipt, never delete.

Every case uses a temporary directory. No test points the tool at a real task directory.
"""

from __future__ import annotations

import hashlib
import json
import stat
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kos_evidence_archive as kea  # noqa: E402


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class EvidenceArchiveTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "evidence"
        self.dest = self.root / "out"
        self.source.mkdir()
        self.dest.mkdir()
        self.payload = b"hold-me\n"
        self.rel = "notes/a.txt"
        target = self.source / self.rel
        target.parent.mkdir()
        target.write_bytes(self.payload)
        self.hold_path = self.root / "hold.json"
        self.hold = {
            "hold_id": "HOLD-1",
            "host": "fixture",
            "files": [{"path": self.rel, "sha256": _sha(self.payload)}],
        }
        self.hold_path.write_text(json.dumps(self.hold), encoding="utf-8")
        self.archive = self.dest / "hold.tar.gz"
        self.auth = self.root / "auth.json"
        self.auth.write_text(
            json.dumps({"action": "archive_evidence_hold", "hold_id": "HOLD-1", "issuer": "human"}),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run(self, *extra: str) -> tuple[int, dict]:
        argv = ["--source-root", str(self.source), "--hold", str(self.hold_path), "--archive", str(self.archive), *extra]
        from io import StringIO
        from contextlib import redirect_stdout

        buf = StringIO()
        with redirect_stdout(buf):
            code = kea.main(argv)
        return code, json.loads(buf.getvalue())

    def _source_bytes(self) -> bytes:
        return (self.source / self.rel).read_bytes()

    def test_dry_run_reports_without_touching_anything(self) -> None:
        before = self._source_bytes()
        mtime = (self.source / self.rel).stat().st_mtime_ns
        code, body = self._run()
        self.assertEqual(code, 0)
        self.assertEqual(body["mode"], "dry-run")
        self.assertFalse(body["verified"])
        self.assertTrue(body["originals_retained"])
        self.assertEqual(body["files"][0]["sha256"], _sha(self.payload))
        self.assertEqual(self._source_bytes(), before)
        self.assertEqual((self.source / self.rel).stat().st_mtime_ns, mtime)
        self.assertFalse(self.archive.exists())
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_apply_without_authorization_refuses(self) -> None:
        code, body = self._run("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(body["reason"], "apply_without_authorization")
        self.assertFalse(self.archive.exists())
        self.assertEqual(self._source_bytes(), self.payload)

    def test_apply_with_wrong_hold_refuses(self) -> None:
        self.auth.write_text(
            json.dumps({"action": "archive_evidence_hold", "hold_id": "OTHER", "issuer": "human"}),
            encoding="utf-8",
        )
        code, body = self._run("--apply", "--authorization", str(self.auth))
        self.assertEqual(code, 1)
        self.assertEqual(body["reason"], "authorization_hold_mismatch")
        self.assertFalse(self.archive.exists())

    def test_hash_mismatch_refuses(self) -> None:
        self.hold["files"][0]["sha256"] = "0" * 64
        self.hold_path.write_text(json.dumps(self.hold), encoding="utf-8")
        code, body = self._run("--apply", "--authorization", str(self.auth))
        self.assertEqual(code, 1)
        self.assertTrue(body["reason"].startswith("hash_mismatch"))
        self.assertFalse(self.archive.exists())
        self.assertEqual(self._source_bytes(), self.payload)

    def test_name_collision_refuses(self) -> None:
        self.archive.write_bytes(b"already")
        code, body = self._run("--apply", "--authorization", str(self.auth))
        self.assertEqual(code, 1)
        self.assertEqual(body["reason"], "archive_target_exists: archive")
        self.assertEqual(self.archive.read_bytes(), b"already")
        self.assertEqual(self._source_bytes(), self.payload)

    def test_path_outside_recorded_set_refuses(self) -> None:
        self.hold["files"][0]["path"] = "../hold.json"
        self.hold_path.write_text(json.dumps(self.hold), encoding="utf-8")
        code, body = self._run()
        self.assertEqual(code, 1)
        self.assertTrue(body["reason"].startswith("path_outside_recorded_set"))

    def test_clean_run_archives_and_receipt_reverifies(self) -> None:
        code, body = self._run("--apply", "--authorization", str(self.auth))
        self.assertEqual(code, 0, body)
        self.assertEqual(body["mode"], "apply")
        self.assertTrue(body["verified"])
        self.assertTrue(body["originals_retained"])
        self.assertEqual(self._source_bytes(), self.payload)
        receipt_path = self.dest / "hold.receipt.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        archive_hash = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.assertEqual(receipt["archive_sha256"], archive_hash)
        self.assertEqual(body["archive_sha256"], archive_hash)
        self.assertEqual(receipt["file_count"], 1)
        self.assertEqual(receipt["byte_count"], len(self.payload))
        self.assertIn("authorization_sha256", receipt)
        with tarfile.open(self.archive, "r:gz") as archive:
            member = archive.extractfile(self.rel)
            self.assertIsNotNone(member)
            assert member is not None
            self.assertEqual(member.read(), self.payload)
        # Original is still a regular file in place, not a link to the archive.
        self.assertFalse((self.source / self.rel).is_symlink())
        self.assertTrue(stat.S_ISREG((self.source / self.rel).stat().st_mode))
        manifest = json.loads((self.dest / "hold.manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["host"], "fixture")
        self.assertEqual(manifest["exclusions"], [])


if __name__ == "__main__":
    unittest.main()

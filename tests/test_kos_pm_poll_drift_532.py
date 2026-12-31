"""Opt-in read-only drift classification tests for kos_pm_poll.py drift.

All fixtures are private temp trees.  No ACK operation, live state root,
network, source change or real report identity is touched.  The denied-read
control patches os.open inside a child process so it is deterministic even
when the test runner is privileged (chmod 000 alone would not deny root).
"""

import contextlib
import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import kos_pm_poll  # noqa: E402

STATE_ENV = ("KOS_STATE_HOME", "KOS_WORK_DIR", "KOS_HOME")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_snapshot(path: Path, entries: dict) -> Path:
    book = {"acked": {
        rel: {"sha256": digest, "acked_at": "2026-12-01T00:00:00+08:00"}
        for rel, digest in entries.items()
    }}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
    return path


def write_snapshot_raw(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def write_report(root: Path, rel: str, data: bytes) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return p


def inventory(root: Path) -> list:
    rows = []
    for p in sorted(root.rglob("*")):
        rel = str(p.relative_to(root))
        mode = stat.S_IMODE(p.lstat().st_mode)
        if p.is_symlink():
            rows.append([rel, "symlink", os.readlink(p), oct(mode)])
        elif p.is_dir():
            rows.append([rel, "dir", None, oct(mode)])
        elif p.is_file():
            rows.append([rel, "file", sha(p.read_bytes()), oct(mode)])
        else:
            rows.append([rel, "other", None, oct(mode)])
    return rows


class DriftMixin:
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="pm532-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.saved_env = {k: os.environ.get(k) for k in STATE_ENV}
        for k in STATE_ENV:
            os.environ.pop(k, None)
        self.addCleanup(self._restore_env)
        self.root = self.base / "reports-root"
        self.root.mkdir()
        self.snapshot_dir = self.base / "snapshots"
        self.snapshot_dir.mkdir()
        self.env = {
            "HOME": str(self.base / "home"),
            "TMPDIR": str(self.base / "tmp"),
            "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONHASHSEED": "0",
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
        }
        (self.base / "home").mkdir()
        (self.base / "tmp").mkdir()

    def _restore_env(self):
        for k, v in self.saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def snapshot(self, entries: dict, name="ack.json") -> Path:
        return write_snapshot(self.snapshot_dir / name, entries)

    def run_drift(self, snapshot, root=None, extra_env=None):
        env = dict(self.env)
        if extra_env:
            env.update(extra_env)
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "kos_pm_poll.py"), "drift",
             "--snapshot", str(snapshot),
             "--report-root", str(root or self.root)],
            cwd=str(self.base), env=env, capture_output=True, text=True)
        return proc.returncode, proc.stdout, proc.stderr

    def run_main(self, argv, extra_env=None):
        old = {}
        if extra_env:
            for k, v in extra_env.items():
                old[k] = os.environ.get(k)
                os.environ[k] = v
        out, err = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = kos_pm_poll.main(argv)
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        return rc, out.getvalue(), err.getvalue()

    def json_run(self, snapshot, root=None, expect_rc=None):
        rc, out, err = self.run_drift(snapshot, root)
        if expect_rc is not None:
            self.assertEqual(rc, expect_rc, (out, err))
        try:
            data = json.loads(out)
        except json.JSONDecodeError:
            self.fail(f"drift output was not JSON: {out!r} stderr={err!r}")
        self.assertEqual(err, "")
        return rc, data


class DriftSingleAndMixedTests(DriftMixin, unittest.TestCase):
    def test_unchanged_is_clean_and_repeated_runs_are_identical(self):
        data = b"PASS\nsynthetic only\n"
        write_report(self.root, "DEMO/reports/check.md", data)
        snap = self.snapshot({"DEMO/reports/check.md": sha(data)})
        before = inventory(self.base)
        rc1, out1, err1 = self.run_drift(snap)
        rc2, out2, err2 = self.run_drift(snap)
        self.assertEqual((rc1, rc2), (0, 0), (err1, err2))
        self.assertEqual(out1, out2)
        data1 = json.loads(out1)
        self.assertEqual(data1["status"], "clean")
        self.assertEqual(data1["exit_code"], 0)
        self.assertEqual(data1["counts"], {
            "total": 1, "unchanged": 1, "changed": 0, "missing": 0,
            "unreadable": 0, "invalid": 0})
        self.assertEqual(data1["entries"], [{
            "path": "DEMO/reports/check.md", "class": "unchanged",
            "reason": "digest_match"}])
        self.assertEqual(inventory(self.base), before, "drift must be read-only")

    def test_missing_leaf_under_trusted_existing_parents(self):
        (self.root / "DEMO" / "reports").mkdir(parents=True)
        snap = self.snapshot({"DEMO/reports/check.md": "a" * 64})
        rc, data = self.json_run(snap, expect_rc=1)
        self.assertEqual(data["status"], "drift")
        self.assertEqual(data["counts"]["missing"], 1)
        self.assertEqual(data["entries"][0]["class"], "missing")
        self.assertEqual(data["entries"][0]["reason"], "absent_leaf")

    def test_same_size_one_byte_change_is_changed_not_missing(self):
        original = b"PASS\nsynthetic only\n"
        changed = bytearray(original)
        changed[len(changed) // 2] = (changed[len(changed) // 2] + 1) % 256
        self.assertEqual(len(original), len(changed))
        write_report(self.root, "DEMO/reports/check.md", bytes(changed))
        snap = self.snapshot({"DEMO/reports/check.md": sha(original)})
        rc, data = self.json_run(snap, expect_rc=1)
        self.assertEqual(data["status"], "drift")
        self.assertEqual(data["counts"]["changed"], 1)
        self.assertEqual(data["entries"][0]["class"], "changed")
        self.assertEqual(data["entries"][0]["reason"], "digest_mismatch")

    def test_mixed_nested_same_basename_and_counts(self):
        a = b"alpha\n"
        b = b"bravo\n"
        write_report(self.root, "GROUP/TASK-A/reports/check.md", a)
        write_report(self.root, "GROUP/TASK-B/reports/check.md", b)
        (self.root / "GROUP" / "TASK-C" / "reports").mkdir(parents=True)
        snap = self.snapshot({
            "GROUP/TASK-A/reports/check.md": sha(a),
            "GROUP/TASK-B/reports/check.md": sha(b"bravo-CHANGED\n"),
            "GROUP/TASK-C/reports/check.md": "b" * 64,
        })
        rc, data = self.json_run(snap, expect_rc=1)
        by_path = {e["path"]: e for e in data["entries"]}
        self.assertEqual(by_path["GROUP/TASK-A/reports/check.md"]["class"], "unchanged")
        self.assertEqual(by_path["GROUP/TASK-B/reports/check.md"]["class"], "changed")
        self.assertEqual(by_path["GROUP/TASK-C/reports/check.md"]["class"], "missing")
        self.assertEqual(data["counts"], {
            "total": 3, "unchanged": 1, "changed": 1, "missing": 1,
            "unreadable": 0, "invalid": 0})

    def test_empty_book_is_clean(self):
        snap = self.snapshot({})
        rc, data = self.json_run(snap, expect_rc=0)
        self.assertEqual(data["status"], "clean")
        self.assertEqual(data["counts"]["total"], 0)
        self.assertEqual(data["entries"], [])

    def test_missing_snapshot_is_invalid(self):
        rc, data = self.json_run(self.snapshot_dir / "nope.json", expect_rc=3)
        self.assertEqual(data["status"], "invalid")
        self.assertFalse(data["snapshot"]["valid"])
        self.assertIn("snapshot_missing", [e["code"] for e in data["errors"]])

        rel_snap = os.path.relpath(self.snapshot_dir / "nope.json", self.base)
        rc, out, err = self.run_main(["drift", "--snapshot", rel_snap,
                                      "--report-root", str(self.root)])
        payload = json.loads(out)
        self.assertEqual(rc, 3, err)
        self.assertIn("snapshot_path_not_absolute",
                      [e["code"] for e in payload["errors"]])

    def test_missing_or_untrusted_report_root_is_invalid(self):
        snap = self.snapshot({})
        rc, data = self.json_run(snap, self.base / "absent-root", expect_rc=3)
        self.assertEqual(data["status"], "invalid")
        self.assertTrue(data["snapshot"]["valid"])
        self.assertIn("report_root_missing", [e["code"] for e in data["errors"]])
        rel_root = os.path.relpath(self.root, self.base)
        rc, out, err = self.run_main(["drift", "--snapshot", str(snap),
                                      "--report-root", rel_root])
        payload = json.loads(out)
        self.assertEqual(rc, 3, err)
        self.assertIn("report_root_path_not_absolute",
                      [e["code"] for e in payload["errors"]])

    def test_denied_read_is_unreadable_not_missing_even_if_privileged(self):
        data = b"PASS\nsynthetic only\n"
        target = write_report(self.root, "DEMO/reports/check.md", data)
        snap = self.snapshot({"DEMO/reports/check.md": sha(data)})
        wrapper = (
            "import os, sys\n"
            "sys.path.insert(0, sys.argv[1])\n"
            "import kos_pm_poll\n"
            "target = sys.argv[2]\n"
            "orig = os.open\n"
            "def denied(path, flags, *a, **k):\n"
            "    if isinstance(path, str) and os.path.normpath(path) == target:\n"
            "        raise PermissionError(13, 'Permission denied')\n"
            "    return orig(path, flags, *a, **k)\n"
            "kos_pm_poll.os.open = denied\n"
            "raise SystemExit(kos_pm_poll.main(sys.argv[3:]))\n"
        )
        proc = subprocess.run(
            [sys.executable, "-B", "-c", wrapper, str(SCRIPTS), str(target),
             "drift", "--snapshot", str(snap), "--report-root", str(self.root)],
            cwd=str(self.base), env=self.env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2, (proc.stdout, proc.stderr))
        self.assertEqual(proc.stderr, "")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "incomplete")
        self.assertEqual(payload["counts"]["missing"], 0)
        self.assertEqual(payload["counts"]["unreadable"], 1)
        self.assertEqual(payload["entries"][0]["class"], "unreadable")
        self.assertEqual(payload["entries"][0]["reason"], "permission_denied")

    def test_partial_and_race_reads_are_incomplete_not_missing(self):
        data = b"PASS\nrace fixture\n"
        target = write_report(self.root, "DEMO/reports/check.md", data)
        snap = self.snapshot({"DEMO/reports/check.md": sha(data)})
        original = kos_pm_poll._drift_read_regular_bytes
        for reason in ("partial_read", "race_detected"):
            def wrapped(path, st, _reason=reason):
                if os.path.normpath(path) == str(target):
                    raise kos_pm_poll._DriftFailure(_reason)
                return original(path, st)
            with mock.patch.object(kos_pm_poll, "_drift_read_regular_bytes", wrapped):
                rc, out, err = self.run_main([
                    "drift", "--snapshot", str(snap),
                    "--report-root", str(self.root)])
            self.assertEqual(rc, 2, err)
            payload = json.loads(out)
            self.assertEqual(payload["status"], "incomplete")
            self.assertEqual(payload["entries"][0]["class"], "unreadable")
            self.assertEqual(payload["entries"][0]["reason"], reason)

    def test_unreadable_mixed_with_drift_stays_incomplete(self):
        data = b"PASS\nmixed\n"
        write_report(self.root, "TASK-A/reports/check.md", data)
        write_report(self.root, "TASK-B/reports/check.md", b"changed\n")
        write_report(self.root, "TASK-C/reports/check.md", data)
        snap = self.snapshot({
            "TASK-A/reports/check.md": sha(data),
            "TASK-B/reports/check.md": sha(b"expected\n"),
            "TASK-C/reports/check.md": sha(data),
        })
        original = kos_pm_poll._drift_read_regular_bytes
        target_c = str(self.root / "TASK-C" / "reports" / "check.md")
        def wrapped(path, st):
            if os.path.normpath(path) == target_c:
                raise kos_pm_poll._DriftFailure("permission_denied")
            return original(path, st)
        with mock.patch.object(kos_pm_poll, "_drift_read_regular_bytes", wrapped):
            rc, out, err = self.run_main([
                "drift", "--snapshot", str(snap),
                "--report-root", str(self.root)])
        self.assertEqual(rc, 2, err)
        payload = json.loads(out)
        self.assertEqual(payload["status"], "incomplete")
        self.assertEqual(payload["counts"]["unchanged"], 1)
        self.assertEqual(payload["counts"]["changed"], 1)
        self.assertEqual(payload["counts"]["unreadable"], 1)
        by_path = {e["path"]: e for e in payload["entries"]}
        self.assertEqual(by_path["TASK-C/reports/check.md"]["class"], "unreadable")


class DriftInvalidTests(DriftMixin, unittest.TestCase):
    def test_invalid_snapshot_cases_are_never_clean(self):
        good = b"ok\n"
        write_report(self.root, "DEMO/reports/check.md", good)
        cases = {
            "bad_json": "{not json",
            "empty_file": "",
            "top_list": "[]",
            "missing_acked": '{}',
            "extra_top": '{"acked": {}, "x": 1}',
            "acked_list": '{"acked": []}',
            "record_list": '{"acked": {"DEMO/reports/check.md": []}}',
            "record_extra": ('{"acked": {"DEMO/reports/check.md": '
                             '{"sha256": "%s", "other": 1}}}' % ("a" * 64)),
            "missing_digest": '{"acked": {"DEMO/reports/check.md": {}}}',
            "short_digest": '{"acked": {"DEMO/reports/check.md": {"sha256": "abc"}}}',
            "uppercase_digest": ('{"acked": {"DEMO/reports/check.md": '
                                 '{"sha256": "%s"}}}' % ("A" * 64)),
            "nonhex_digest": ('{"acked": {"DEMO/reports/check.md": '
                              '{"sha256": "%s"}}}' % ("g" * 64)),
            "acked_at_type": ('{"acked": {"DEMO/reports/check.md": '
                              '{"sha256": "%s", "acked_at": 2}}}' % ("a" * 64)),
            "legacy_type": ('{"acked": {"DEMO/reports/check.md": '
                            '{"sha256": "%s", "legacy": "yes"}}}' % ("a" * 64)),
            "lint_type": ('{"acked": {"DEMO/reports/check.md": '
                          '{"sha256": "%s", "lint_gate": 2}}}' % ("a" * 64)),
        }
        for name, text in cases.items():
            snap = write_snapshot_raw(self.snapshot_dir / (name + ".json"), text)
            rc, data = self.json_run(snap, expect_rc=3)
            self.assertEqual(data["status"], "invalid", name)
            self.assertFalse(data["snapshot"]["valid"], name)
            self.assertEqual(data["counts"]["total"], 0, name)
            self.assertTrue(data["errors"], name)

    def test_duplicate_json_keys_rejected_including_nested(self):
        good = b"ok\n"
        write_report(self.root, "DEMO/reports/check.md", good)
        text = ('{"acked": {"DEMO/reports/check.md": '
                '{"sha256": "%s", "sha256": "%s"}}}' % ("a" * 64, "b" * 64))
        snap = write_snapshot_raw(self.snapshot_dir / "dup.json", text)
        rc, data = self.json_run(snap, expect_rc=3)
        self.assertEqual(data["status"], "invalid")
        self.assertIn("snapshot_duplicate_key",
                      [e["code"] for e in data["errors"]])

    def test_unsafe_paths_rejected_before_any_report_read(self):
        outside = self.base / "outside-sentinel.txt"
        outside.write_text("SENTINEL-DO-NOT-READ", encoding="utf-8")
        bad_paths = [
            "/DEMO/reports/check.md",
            "../outside-sentinel.txt",
            "DEMO/../../outside-sentinel.txt",
            "./DEMO/reports/check.md",
            "DEMO//reports/check.md",
            "DEMO/reports/check.md/",
            "DEMO\\reports\\check.md",
            "DEMO/reports/check.md\n",
            "DEMO/./reports/check.md",
            "DEMO/../check.md",
        ]
        original = kos_pm_poll._drift_read_regular_bytes
        for i, rel in enumerate(bad_paths):
            snap = self.snapshot({rel: "a" * 64}, name=f"unsafe-{i}.json")
            reads = []
            def wrapped(path, st):
                reads.append(path)
                return original(path, st)
            with mock.patch.object(kos_pm_poll, "_drift_read_regular_bytes", wrapped):
                rc, out, err = self.run_main([
                    "drift", "--snapshot", str(snap),
                    "--report-root", str(self.root)])
            self.assertEqual(rc, 3, (rel, out, err))
            payload = json.loads(out)
            self.assertEqual(payload["status"], "invalid", rel)
            self.assertIn("snapshot_unsafe_path",
                          [e["code"] for e in payload["errors"]], rel)
            self.assertEqual(reads, [str(snap)], rel)
            self.assertEqual(outside.read_text(encoding="utf-8"),
                             "SENTINEL-DO-NOT-READ")

    def test_symlinks_in_roots_or_components_rejected_without_outside_read(self):
        outside_dir = self.base / "outside"
        outside_dir.mkdir()
        sentinel = outside_dir / "sentinel.md"
        sentinel.write_text("SENTINEL-DO-NOT-READ", encoding="utf-8")
        outside_snap = self.base / "outside-ack.json"
        outside_snap.write_text(
            json.dumps({"acked": {"x/reports/y.md": {
                "sha256": "a" * 64, "acked_at": "x"}}}), encoding="utf-8")
        # Snapshot symlink and root symlink.
        snap_link = self.snapshot_dir / "link.json"
        snap_link.symlink_to(outside_snap)
        rc, data = self.json_run(snap_link, expect_rc=3)
        self.assertIn("snapshot_symlink", [e["code"] for e in data["errors"]])
        root_link = self.base / "root-link"
        root_link.symlink_to(self.root)
        snap = self.snapshot({"DEMO/reports/check.md": "a" * 64})
        rc, data = self.json_run(snap, root_link, expect_rc=3)
        self.assertIn("report_root_symlink", [e["code"] for e in data["errors"]])
        # Leaf symlink and intermediate symlink inside a trusted root.
        write_report(self.root, "DEMO/reports/real.md", b"real\n")
        leaf = self.root / "DEMO/reports/check.md"
        leaf.symlink_to(sentinel)
        rc, data = self.json_run(snap, expect_rc=3)
        by_path = {e["path"]: e for e in data["entries"]}
        self.assertEqual(by_path["DEMO/reports/check.md"]["class"], "invalid")
        self.assertEqual(by_path["DEMO/reports/check.md"]["reason"], "symlink_target")
        leaf.unlink()
        linked_dir = self.root / "LINKED"
        linked_dir.symlink_to(outside_dir)
        snap2 = self.snapshot({"LINKED/sentinel.md": "a" * 64}, name="linkdir.json")
        rc, data = self.json_run(snap2, expect_rc=3)
        self.assertEqual(data["entries"][0]["reason"], "symlink_component")

    def test_nonregular_target_and_hardlink_alias_are_invalid(self):
        snap = self.snapshot({"TASK/reports/dir": "a" * 64,
                              "TASK/reports/hard.md": "a" * 64,
                              "TASK/reports/fifo": "a" * 64})
        (self.root / "TASK" / "reports" / "dir").mkdir(parents=True)
        real = self.base / "real-outside.md"
        real.write_text("alias\n", encoding="utf-8")
        os.link(real, self.root / "TASK" / "reports" / "hard.md")
        os.mkfifo(self.root / "TASK" / "reports" / "fifo")
        rc, data = self.json_run(snap, expect_rc=3)
        by_path = {e["path"]: e for e in data["entries"]}
        self.assertEqual(by_path["TASK/reports/dir"]["class"], "invalid")
        self.assertEqual(by_path["TASK/reports/dir"]["reason"], "nonregular_target")
        self.assertEqual(by_path["TASK/reports/hard.md"]["class"], "invalid")
        self.assertEqual(by_path["TASK/reports/hard.md"]["reason"], "unsafe_alias")
        self.assertEqual(by_path["TASK/reports/fifo"]["class"], "invalid")
        self.assertEqual(by_path["TASK/reports/fifo"]["reason"], "nonregular_target")

    def test_non_directory_intermediate_component_is_invalid(self):
        write_report(self.root, "TASK", b"not a dir\n")
        snap = self.snapshot({"TASK/reports/check.md": "a" * 64})
        rc, data = self.json_run(snap, expect_rc=3)
        self.assertEqual(data["entries"][0]["class"], "invalid")
        self.assertEqual(data["entries"][0]["reason"], "non_directory_component")


class DriftContainmentAndRegressionTests(DriftMixin, unittest.TestCase):
    def test_no_live_defaults_and_no_ledger_write(self):
        data = b"PASS\nsynthetic only\n"
        write_report(self.root, "DEMO/reports/check.md", data)
        snap = self.snapshot({"DEMO/reports/check.md": sha(data)})
        # Plant a ledger-looking sentinel and a live-looking env root; drift
        # must neither read the env root nor change the planted ledger.
        ledger = self.root / "REPORT_ACK.json"
        ledger.write_text('{"acked": {"SENTINEL": {"sha256": "%s"}}}' % ("0" * 64),
                          encoding="utf-8")
        live = self.base / "live-state"
        live.mkdir()
        (live / "REPORT_ACK.json").write_text("LIVE-DO-NOT-READ\n", encoding="utf-8")
        before = inventory(self.base)
        rc, out, err = self.run_drift(snap, extra_env={
            "KOS_STATE_HOME": str(live), "KOS_HOME": str(live),
            "KOS_WORK_DIR": str(live)})
        self.assertEqual(rc, 0, err)
        payload = json.loads(out)
        self.assertEqual(payload["status"], "clean")
        self.assertEqual(inventory(self.base), before)
        self.assertEqual(ledger.read_text(encoding="utf-8"),
                         '{"acked": {"SENTINEL": {"sha256": "%s"}}}' % ("0" * 64))
        self.assertFalse((self.root / "REPORT_ACK.lock").exists())
        self.assertFalse((self.root / "REPORT_ACK.json.tmp").exists())

    def test_write_denied_fixture_still_clean_and_unchanged(self):
        data = b"PASS\nsynthetic only\n"
        target = write_report(self.root, "DEMO/reports/check.md", data)
        snap = self.snapshot({"DEMO/reports/check.md": sha(data)})
        os.chmod(target, 0o444)
        os.chmod(target.parent, 0o555)
        os.chmod(self.root / "DEMO", 0o555)
        os.chmod(self.root, 0o555)
        self.addCleanup(lambda: os.chmod(self.root, 0o755))
        self.addCleanup(lambda: os.chmod(self.root / "DEMO", 0o755))
        self.addCleanup(lambda: os.chmod(target.parent, 0o755))
        self.addCleanup(lambda: os.chmod(target, 0o644))
        before = inventory(self.base)
        rc, out, err = self.run_drift(snap)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["status"], "clean")
        self.assertEqual(inventory(self.base), before)

    def test_required_explicit_options_and_no_env_fallback(self):
        snap = self.snapshot({})
        for argv in (["drift"], ["drift", "--snapshot", str(snap)],
                     ["drift", "--report-root", str(self.root)]):
            res = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "kos_pm_poll.py")] + argv,
                cwd=str(self.base), env=self.env, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0, argv)

    def test_default_poll_and_existing_cli_contract_still_work(self):
        # Minimal board root for the existing read-only --json poll path.
        roles = self.root / "KOS-ROLES-001"
        (roles / "roles").mkdir(parents=True)
        (roles / "BOARD.md").write_text(
            "# 岗位牌子\n| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n|---|---|---|---|---|\n",
            encoding="utf-8")
        (roles / "roles" / "ROSTER.md").write_text(
            "# 名册\n\n| 名字 | 角色 | 当前担任者 | 角色卡 |\n|---|---|---|---|\n",
            encoding="utf-8")
        # Drift route is dispatched before work-dir resolution and leaves the
        # same fixture untouched.
        snap = self.snapshot({})
        before = inventory(self.base)
        rc, out, err = self.run_main([
            "--work-dir", str(self.root), "--repo", "", "--json"])
        self.assertEqual(rc, 0, err)
        payload = json.loads(out)
        self.assertIn("active_lines", payload)
        self.assertIn("recent_reports", payload)
        self.assertIn("disk", payload)
        rc, out, err = self.run_main([
            "drift", "--snapshot", str(snap),
            "--report-root", str(self.root)])
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["status"], "clean")
        self.assertEqual(inventory(self.base), before)


if __name__ == "__main__":
    unittest.main()

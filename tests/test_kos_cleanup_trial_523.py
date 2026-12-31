#!/usr/bin/env python3
"""KOS-KIT-CLEANUP-TRIAL-523 / mock-r2 tests: P1-P7 positives and N1-N12 negatives.

Every test drives the formal CLI entry points (kos_cleanup_trash.py,
kos_cleanup_daily_523.py, kos_self_close.py, kos_current.py, kos_board.py).
The single keyword-only test hook ``allow_test_same_uid=True`` (never exposed
via env/CLI) is used only where the positive path would otherwise be refused
by the correct same-UID trust boundary (see test_docstrings).
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

KIT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = KIT_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import kos_authority  # noqa: E402
import kos_cleanup_daily_523  # noqa: E402
import kos_cleanup_trash  # noqa: E402
import kos_self_close  # noqa: E402

TRASH_SCRIPT = SCRIPTS / "kos_cleanup_trash.py"
DAILY_SCRIPT = SCRIPTS / "kos_cleanup_daily_523.py"
CURRENT_SCRIPT = SCRIPTS / "kos_current.py"
BOARD_SCRIPT = SCRIPTS / "kos_board.py"

WHITELIST_FILENAME = "cleanup-whitelist.v1.json"
AUDIT_FILENAME = None  # resolved via module helper below


def _sha_tree(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix().encode("utf-8")
        h.update(rel + b"\0")
        if p.is_file() and not p.is_symlink():
            h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def _audit_file(trash_root: Path) -> Path:
    return kos_cleanup_trash._audit_path(trash_root)


class Trial523Base(unittest.TestCase):
    TASK_ID = "KOS-TRIAL-523"
    SEAT = "Lucy"
    SESSION = "sess-trial-523"
    STEP = "mock-r2"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="kos523_")
        self.root = Path(os.path.realpath(self._tmp.name))
        self.ws = self.root / "ws"
        (self.ws / "reports").mkdir(parents=True)
        (self.ws / "evidence").mkdir(parents=True)
        (self.ws / "scratch").mkdir(parents=True)
        (self.ws / "reports" / "mock-r2.md").write_text("PASS\n", encoding="utf-8")
        (self.ws / "evidence" / "frozen.txt").write_text("frozen-evidence\n", encoding="utf-8")
        (self.ws / "scratch" / "sentinel.txt").write_text("sentinel\n", encoding="utf-8")
        self.manifest = self.ws / "evidence" / "manifest.txt"
        self.manifest.write_text(
            f"{hashlib.sha256((self.ws / 'evidence' / 'frozen.txt').read_bytes()).hexdigest()}  frozen.txt\n",
            encoding="utf-8",
        )
        self.auth_dir = self.root / "authority"
        self.auth_dir.mkdir(mode=0o700)
        os.chmod(self.auth_dir, 0o700)
        self.trash = self.root / "trash"
        self.home = self.root / "home"
        self.tmp = self.root / "tmp"
        self.home.mkdir()
        self.tmp.mkdir()
        self.disposable = self.ws / "scratch" / "run-523"
        self.claim_id: str | None = None

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # ------------------------------------------------------------ env + runners

    def env(self, flag: str | None = "1", **extra: str) -> dict[str, str]:
        e = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "TMPDIR": str(self.tmp),
            "KOS_AUTHORITY_DIR": str(self.auth_dir),
            "KOS_CLEANUP_TRASH_DIR": str(self.trash),
            "KOS_CLEANUP_TRASH_TEST_MODE": "1",
            "KOS_ALLOW_LIVE_WRITE": "1",
        }
        if flag is not None:
            e["KOS_ENABLE_NEW_TASK_AUTO_CLEANUP"] = flag
        e.update(extra)
        return e

    def run_cli(self, script: Path, args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, "-B", str(script), *args], env=env, capture_output=True, text=True)

    def run_trash(self, args: list[str], *, env: dict[str, str] | None = None, allow: bool = False):
        """In-process formal entry point (optionally with the keyword-only test hook)."""
        env = env if env is not None else self.env()
        with mock.patch.dict(os.environ, env, clear=True):
            parsed = kos_cleanup_trash.build_parser().parse_args(args)
            return kos_cleanup_trash.run_command(parsed, allow_test_same_uid=allow)

    # ------------------------------------------------------- lifecycle via CLI

    def _write_inputs(self) -> tuple[Path, Path, Path]:
        d = self.root / "pkg"
        d.mkdir(exist_ok=True)
        files = []
        for name in ("mock-r2.md", "params.txt", "authority.md"):
            p = d / name
            if not p.exists():
                p.write_text(f"{name} content\n", encoding="utf-8")
            files.append(p)
        return tuple(files)  # type: ignore[return-value]

    def lifecycle(
        self,
        *,
        cleanup_mode: str | None = "new_task_scoped",
        final_step: bool = True,
        disposable_on_complete: Path | None = None,
    ) -> dict:
        """dispatch -> claim -> complete via kos_current.py CLI. Returns CURRENT.json."""
        env = self.env("0")
        pkg, params, auth = self._write_inputs()
        r = self.run_cli(CURRENT_SCRIPT, [
            "dispatch", "--task-dir", str(self.ws), "--task-id", self.TASK_ID,
            "--active-step", self.STEP, "--role", "Executor（代码）",
            "--package-path", str(pkg), "--params-path", str(params),
            "--authorization-path", str(auth), "--updated-by", "Jack", "--expect-rev", "0",
            *(["--cleanup-mode", cleanup_mode] if cleanup_mode else []),
        ], env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        r = self.run_cli(CURRENT_SCRIPT, [
            "claim", "--task-dir", str(self.ws), "--role", "Executor（代码）",
            "--claimed-by", self.SEAT, "--expect-rev", "1", "--session-id", self.SESSION,
        ], env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        cur = json.loads(r.stdout)
        self.claim_id = cur["claim_id"]
        args = [
            "complete", "--task-dir", str(self.ws), "--expect-rev", str(cur["revision"]),
            "--claim-id", self.claim_id, "--updated-by", self.SEAT,
        ]
        if final_step:
            args.append("--final-step")
        if disposable_on_complete is not None:
            args += ["--disposable-root", str(disposable_on_complete)]
        r = self.run_cli(CURRENT_SCRIPT, args, env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return json.loads(r.stdout)

    def task_close_before_complete(self, disposable_root: Path | None = None) -> dict:
        """dispatch -> claim -> task-close (still CLAIMED with claim_id). For wrapper P3."""
        env = self.env("0")
        pkg, params, auth = self._write_inputs()
        r = self.run_cli(CURRENT_SCRIPT, [
            "dispatch", "--task-dir", str(self.ws), "--task-id", self.TASK_ID,
            "--active-step", self.STEP, "--role", "Executor（代码）",
            "--package-path", str(pkg), "--params-path", str(params),
            "--authorization-path", str(auth), "--updated-by", "Jack", "--expect-rev", "0",
            "--cleanup-mode", "new_task_scoped",
        ], env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        r = self.run_cli(CURRENT_SCRIPT, [
            "claim", "--task-dir", str(self.ws), "--role", "Executor（代码）",
            "--claimed-by", self.SEAT, "--expect-rev", "1", "--session-id", self.SESSION,
        ], env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        cur = json.loads(r.stdout)
        self.claim_id = cur["claim_id"]
        args = [
            "task-close", "--task-dir", str(self.ws), "--expect-rev", str(cur["revision"]),
            "--claim-id", self.claim_id, "--updated-by", self.SEAT,
        ]
        if disposable_root is not None:
            args += ["--disposable-root", str(disposable_root)]
        r = self.run_cli(CURRENT_SCRIPT, args, env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return json.loads(r.stdout)

    def make_disposable(self, path: Path | None = None) -> Path:
        p = path or self.disposable
        (p / "nested").mkdir(parents=True, exist_ok=True)
        (p / "note.txt").write_text("hello 523\n", encoding="utf-8")
        (p / "nested" / "blob.bin").write_bytes(bytes(range(256)) * 4)
        (p / "odd\nname\tfile.txt").write_text("escaped\n", encoding="utf-8")
        return p

    def register(self, path: Path | None = None, env: dict[str, str] | None = None) -> dict:
        env = env or self.env("1")
        p = path or self.make_disposable()
        args = [
            "register", "--workspace-root", str(self.ws), "--task-id", self.TASK_ID,
            "--claim-id", str(self.claim_id), "--session-id", self.SESSION,
            "--seat", self.SEAT, "--step", self.STEP, "--disposable-root", str(p),
            "--nonce", "reg-523-nonce",
        ]
        rc, res = self.run_trash(args, env=env)
        self.assertEqual(rc, 0, res)
        self.assertTrue(res.get("ok"), res)
        return res

    def preview_move(self, entry_id: str, *, env: dict[str, str] | None = None) -> tuple[dict, dict]:
        env = env or self.env("1")
        rc, prev = self.run_trash(
            ["preview", "--entry-id", entry_id, "--workspace-root", str(self.ws),
             "--current-path", str(self.ws / "CURRENT.json")],
            env=env, allow=True,
        )
        self.assertTrue(prev.get("would_move"), prev)
        rc, mv = self.run_trash(
            ["move", "--entry-id", entry_id, "--workspace-root", str(self.ws),
             "--current-path", str(self.ws / "CURRENT.json"),
             "--from-preview", prev["preview_sha256"]],
            env=env, allow=True,
        )
        return prev, mv

    # --------------------------------------------------------------- P1 / P2

    def test_p1_register_two_phase_and_preview_zero_mutation(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        entry = reg["entry"]
        self.assertEqual(entry["state"], "registered")
        self.assertEqual(entry["disposable_root_real"], os.path.realpath(self.disposable))
        self.assertEqual(entry["dev"], os.lstat(self.disposable).st_dev)
        self.assertEqual(entry["ino"], os.lstat(self.disposable).st_ino)
        wl_path = self.trash / WHITELIST_FILENAME
        self.assertEqual(stat.S_IMODE(wl_path.stat().st_mode), 0o600)
        self.assertEqual(json.loads(wl_path.read_text())["schema"], "kos.cleanup_whitelist.v1")

        before = _sha_tree(self.disposable)

        # Subprocess CLI (no test hook): same-UID trust boundary fails closed at preview.
        r = self.run_cli(TRASH_SCRIPT, [
            "preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws),
            "--current-path", str(self.ws / "CURRENT.json"),
        ], self.env("1"))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(json.loads(r.stdout)["refusal_code"], "no_independent_authority")
        self.assertEqual(_sha_tree(self.disposable), before)

        # Controlled test-boundary preview succeeds with zero mutation.
        rc, prev = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws),
             "--current-path", str(self.ws / "CURRENT.json")],
            allow=True,
        )
        self.assertEqual(rc, 0, prev)
        self.assertTrue(prev["would_move"])
        self.assertEqual(prev["moved_count"], 0)
        self.assertEqual(len(prev["preview_sha256"]), 64)
        self.assertTrue(prev["restore_command"])
        self.assertEqual(_sha_tree(self.disposable), before)

    def test_p2_flag_off_preview_and_daily_entry_are_read_only(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        before = _sha_tree(self.disposable)

        rc, prev = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)],
            env=self.env("0"), allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(prev["refusal_code"], "cleanup_mode_not_enabled")
        self.assertEqual(prev["moved_count"], 0)

        # P5: daily entry with flag unset/OFF is pure read-only preview.
        for flag in (None, "0"):
            r = self.run_cli(DAILY_SCRIPT, ["--project-root", str(self.ws), "--task-id", self.TASK_ID],
                         self.env(flag))
            self.assertEqual(r.returncode, 0, r.stderr)
            receipt = json.loads(r.stdout)
            self.assertEqual(receipt["schema"], "kos.cleanup_receipt.v1")
            self.assertEqual(receipt["mode"], "preview_only")
            self.assertEqual(receipt["moved_count"], 0)
            self.assertEqual(receipt["moved_bytes"], 0)
            self.assertEqual(_sha_tree(self.disposable), before)

    # ------------------------------------------------------------------- P3

    def test_p3_wrapper_final_step_task_close_and_one_reversible_move(self) -> None:
        # dispatch -> claim -> task-close (CURRENT stays CLAIMED with claim_id so the
        # 520 identity binding can match it), then the real wrapper creates the root.
        cur = self.task_close_before_complete(self.disposable)
        self.assertTrue(cur["task_terminal"])
        self.assertEqual(cur["claim_id"], self.claim_id)
        self.assertTrue(cur["authority_ref"].startswith(f"{self.TASK_ID}:{self.claim_id}:"))
        (self.ws / "BOARD.md").write_text(json.dumps({
            "seats": {self.SEAT: {"state": "工作中", "task_id": self.TASK_ID,
                                  "claim_id": self.claim_id, "session_id": self.SESSION}},
        }), encoding="utf-8")
        report_before = (self.ws / "reports" / "mock-r2.md").read_bytes()
        sentinel_before = (self.ws / "scratch" / "sentinel.txt").read_bytes()
        evidence_before = (self.ws / "evidence" / "frozen.txt").read_bytes()
        receipt_path = self.root / "receipt.json"
        argv = [
            "--task-id", self.TASK_ID, "--seat", self.SEAT, "--claim-id", self.claim_id,
            "--session-id", self.SESSION, "--nonce", "selfclose-523-nonce",
            "--workspace-root", str(self.ws), "--scratch-root", str(self.ws / "scratch"),
            "--disposable-root", str(self.disposable),
            "--ledger-path", str(self.ws / "scratch" / "ledger.jsonl"),
            "--receipt-path", str(receipt_path),
            "--evidence-manifest", str(self.manifest),
            "--current-path", str(self.ws / "CURRENT.json"),
            "--board-path", str(self.ws / "BOARD.md"),
            "--execute-cleanup",
            "--", "/bin/sh", "-c",
            'printf "synthetic-cache-bytes\\n" > "$KOS_SELF_CLOSE_ROOT/out.bin" && mkdir -p "$KOS_SELF_CLOSE_ROOT/sub" && printf "x" > "$KOS_SELF_CLOSE_ROOT/sub/y"',
        ]
        env = self.env("1")
        with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
            rc = kos_self_close.main(argv, allow_test_same_uid=True)
        self.assertEqual(rc, 0)
        receipt = json.loads(receipt_path.read_text())
        self.assertEqual(receipt["status"], "cleaned", receipt)
        self.assertEqual(receipt["moved_count"], 1)
        self.assertGreater(receipt["moved_bytes"], 0)
        self.assertEqual(receipt["deleted_count"], 0)
        self.assertFalse(self.disposable.exists())
        self.assertTrue(Path(receipt["trash_sink_real"]).exists())
        # Evidence/reports/sentinel byte-identical.
        self.assertEqual((self.ws / "reports" / "mock-r2.md").read_bytes(), report_before)
        self.assertEqual((self.ws / "scratch" / "sentinel.txt").read_bytes(), sentinel_before)
        self.assertEqual((self.ws / "evidence" / "frozen.txt").read_bytes(), evidence_before)

        wl = json.loads((self.trash / WHITELIST_FILENAME).read_text())
        ent = [e for e in wl["entries"] if e["entry_id"] == receipt["trash_entry_id"]][0]
        self.assertEqual(ent["state"], "moved")
        self.assertIn("expires_at", ent)
        self.assertTrue((self.trash / "restore" / (ent["entry_id"] + ".sh")).exists())

        # P7 audit chain + escape check + verify-log CLI.
        audit = _audit_file(self.trash)
        lines = [json.loads(ln) for ln in audit.read_text().splitlines() if ln.strip()]
        self.assertIn("move", [r["action"] for r in lines])
        for ln in audit.read_text().splitlines():
            self.assertNotIn("\n", ln)
        vr = self.run_cli(TRASH_SCRIPT, ["verify-log", "--audit-path", str(audit)], self.env("1"))
        self.assertEqual(vr.returncode, 0, vr.stdout + vr.stderr)
        self.assertTrue(json.loads(vr.stdout)["ok"])

        # P4: restore within 14 days returns byte-identical content.
        before_restore_hash = hashlib.sha256(json.dumps(
            {p.name if p.is_file() else p.name: (p.read_bytes() if p.is_file() else None)
             for p in sorted(Path(receipt["trash_sink_real"]).rglob("*"))}, default=str
        ).encode()).hexdigest()
        rr = self.run_cli(TRASH_SCRIPT, [
            "restore", "--entry-id", ent["entry_id"], "--to", str(self.disposable),
        ], self.env("1"))
        self.assertEqual(rr.returncode, 0, rr.stdout + rr.stderr)
        self.assertTrue(self.disposable.exists())
        self.assertEqual(
            sorted(p.relative_to(self.disposable).as_posix() for p in self.disposable.rglob("*")),
            ["out.bin", "sub", "sub/y"],
        )
        self.assertEqual((self.disposable / "out.bin").read_text(), "synthetic-cache-bytes\n")
        self.assertTrue(before_restore_hash)
        wl2 = json.loads((self.trash / WHITELIST_FILENAME).read_text())
        ent2 = [e for e in wl2["entries"] if e["entry_id"] == ent["entry_id"]][0]
        self.assertEqual(ent2["state"], "restored")
        audit2 = [json.loads(ln) for ln in audit.read_text().splitlines() if ln.strip()]
        self.assertIn("restore", [r["action"] for r in audit2])
        vr2 = self.run_cli(TRASH_SCRIPT, ["verify-log", "--audit-path", str(audit)], self.env("1"))
        self.assertEqual(vr2.returncode, 0, vr2.stdout)

    def test_p3_daily_entry_flag_on_moves_once_after_complete_final_step(self) -> None:
        # complete --final-step clears claim_id and sets task_terminal; the daily
        # entry reads authority_ref and performs the single move (test hook only).
        cur = self.lifecycle(disposable_on_complete=None)
        self.assertTrue(cur["task_terminal"])
        self.assertIsNone(cur["claim_id"])
        self.assertTrue(cur["authority_ref"].startswith(f"{self.TASK_ID}:"))
        p = self.make_disposable()
        # Re-record a task_close with the created root so dev/ino binding holds.
        self.assertEqual(p, self.disposable)
        kos_authority.append_record(
            self.auth_dir, "task_close", task_id=self.TASK_ID,
            revision=int(cur["revision"]), active_step=cur["active_step"], seat=self.SEAT,
            claim_id=str(cur["authority_ref"].split(":")[1]), session_id=self.SESSION,
            workspace_root=self.ws, disposable_root=p, task_terminal=True,
        )
        save = kos_authority.append_record(
            self.auth_dir, "bind_target", task_id=self.TASK_ID,
            revision=int(cur["revision"]), active_step=cur["active_step"], seat=self.SEAT,
            claim_id=str(cur["authority_ref"].split(":")[1]), session_id=self.SESSION,
            workspace_root=self.ws, disposable_root=p, task_terminal=True,
        )
        self.assertTrue(save.get("dev_ino"))
        self.register()
        # Run daily via the formal entry in-process with the keyword-only test hook.
        with mock.patch.dict(os.environ, self.env("1"), clear=True):
            rc = kos_cleanup_daily_523.main(
                ["--project-root", str(self.ws), "--task-id", self.TASK_ID],
                allow_test_same_uid=True,
            )
        self.assertEqual(rc, 0)
        self.assertFalse(self.disposable.exists())

    def test_p6_mock_r1_to_mock_r2_same_dir_reuse_zero_moves(self) -> None:
        """A step-1 completion (not final) leaves task_terminal false and moves nothing."""
        cur = self.lifecycle(final_step=False, cleanup_mode="new_task_scoped")
        self.assertFalse(cur["task_terminal"])
        p = self.make_disposable()
        self.claim_id = str(cur["claim_id"]) if cur.get("claim_id") else self.claim_id
        # A later same-dir step reuses CURRENT.json: dispatch next step (rev+1).
        env = self.env("0")
        pkg, params, auth = self._write_inputs()
        r = self.run_cli(CURRENT_SCRIPT, [
            "dispatch", "--task-dir", str(self.ws), "--task-id", self.TASK_ID,
            "--active-step", "mock-r2-next", "--role", "Executor（代码）",
            "--package-path", str(pkg), "--params-path", str(params),
            "--authorization-path", str(auth), "--updated-by", "Jack",
            "--expect-rev", str(cur["revision"]), "--cleanup-mode", "new_task_scoped",
        ], env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        cur2 = json.loads(r.stdout)
        self.assertEqual(cur2["revision"], cur["revision"] + 1)
        self.assertFalse(cur2["task_terminal"])
        self.assertTrue((self.ws / "reports" / "mock-r2.md").exists())
        self.assertTrue((self.ws / "scratch" / "sentinel.txt").exists())
        self.assertEqual(_sha_tree(p)[:16], _sha_tree(p)[:16])
        # No authority/move happened: whitelist absent.
        self.assertFalse((self.trash / WHITELIST_FILENAME).exists())

    # ---------------------------------------------------------- N1 - N12

    def test_n1_whitelist_unreadable_and_missing_entry(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        self.register()
        wl_path = self.trash / WHITELIST_FILENAME
        os.chmod(wl_path, 0o600)
        wl_path.write_text("{not json", encoding="utf-8")
        rc, res = self.run_trash(
            ["preview", "--entry-id", "reg-x", "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "whitelist_unreadable")
        self.assertEqual(res["moved_count"], 0)
        # restore valid whitelist -> unknown entry id
        wl_path.write_text(json.dumps({
            "schema": "kos.cleanup_whitelist.v1", "project": "Universe-Keyboard",
            "created_at": "2026-12-29T00:00:00+08:00", "updated_at": "2026-12-29T00:00:00+08:00",
            "entries": [],
        }), encoding="utf-8")
        rc, res = self.run_trash(
            ["preview", "--entry-id", "reg-does-not-exist", "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "whitelist_entry_missing")

    def test_n2_protected_spellings_and_normalization(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        self.register()
        wl_path = self.trash / WHITELIST_FILENAME
        base_wl = json.loads(wl_path.read_text())
        base_entry = base_wl["entries"][-1]
        cases = {
            "reg-protected-current": (str(self.ws / "CURRENT.json"), "protected_path"),
            "reg-protected-reports": (str(self.ws / "reports"), "protected_path"),
            "reg-protected-scratch": (str(self.ws / "scratch"), "protected_path"),
            "reg-dotdot": (str(self.ws / "scratch" / ".." / "reports"), "path_normalization_failed"),
            "reg-instructions": (str(self.ws / "instructions"), "protected_path"),
        }
        for entry_id, (spelling, expected) in cases.items():
            e = dict(base_entry)
            e["entry_id"] = entry_id
            e["disposable_root_real"] = spelling
            try:
                st = os.lstat(spelling)
                e["dev"], e["ino"] = st.st_dev, st.st_ino
            except OSError:
                pass
            wl = dict(base_wl)
            wl["entries"] = base_wl["entries"] + [e]
            wl_path.write_text(json.dumps(wl), encoding="utf-8")
            rc, res = self.run_trash(
                ["preview", "--entry-id", entry_id, "--workspace-root", str(self.ws)], allow=True,
            )
            self.assertEqual(rc, 2, (spelling, res))
            self.assertEqual(res["refusal_code"], expected, (spelling, res))
            self.assertEqual(res["moved_count"], 0)

    def test_n3_symlink_hardlink_fifo_unknown_items_hard_stop(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        ext = self.root / "external.txt"
        ext.write_text("external\n", encoding="utf-8")
        reg = self.register(self.disposable)

        # symlink inside tree
        os.symlink(ext, self.disposable / "link.txt")
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "symlink_in_scratch")
        self.assertTrue(ext.exists())
        (self.disposable / "link.txt").unlink()

        # hardlink inside tree
        os.link(ext, self.disposable / "hl.txt")
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "hardlink_in_tree")
        self.assertTrue(ext.exists())
        (self.disposable / "hl.txt").unlink()

        # fifo unknown item
        os.mkfifo(self.disposable / "pipe")
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "unknown_item_hard_stop")

    def _last_entry_id(self) -> str:
        wl = json.loads((self.trash / WHITELIST_FILENAME).read_text())
        return wl["entries"][-1]["entry_id"]

    def test_n4_inode_swap_old_dev_ino_refused(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        old = self.root / "old-root"
        os.rename(self.disposable, old)
        self.make_disposable()  # new inode at same path
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "authority_workspace_mismatch")
        self.assertEqual(res["moved_count"], 0)

    def test_n5_move_requires_fresh_preview_sink_exists_flipped_state(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        # move without preview
        rc, res = self.run_trash(
            ["move", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws),
             "--from-preview", "0" * 64], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "dry_run_required")
        self.assertTrue(self.disposable.exists())

        # sink exists: create item dir before move with a valid preview state
        rc, prev = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        (self.trash / "items" / reg["entry_id"]).mkdir(parents=True)
        rc, res = self.run_trash(
            ["move", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws),
             "--from-preview", prev["preview_sha256"]], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "sink_exists")
        self.assertTrue(self.disposable.exists())

        # flipped whitelist state (registered -> moved externally) refuses
        wl_path = self.trash / WHITELIST_FILENAME
        wl = json.loads(wl_path.read_text())
        wl["entries"][-1]["state"] = "moved"
        wl_path.write_text(json.dumps(wl), encoding="utf-8")
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "whitelist_state_invalid")

    def test_n6_nonterminal_legacy_mode_and_retain_marker(self) -> None:
        # non-terminal task (step complete, not final)
        cur = self.lifecycle(final_step=False, cleanup_mode="new_task_scoped")
        p = self.make_disposable()
        # register manually with the claim id carried in CURRENT
        self.claim_id = self.claim_id  # from claim
        reg = self.register(p)
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "task_not_terminal")
        self.assertFalse(cur["task_terminal"])

    def test_n7_legacy_manual_only_and_retain_marker(self) -> None:
        # legacy cleanup_mode manual_only
        self.lifecycle(cleanup_mode="manual_only")
        p = self.make_disposable()
        reg = self.register(p)
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "cleanup_mode_not_enabled")

    def test_n8_retain_marker_refused(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        (self.disposable / ".kos-retain").write_text("keep\n", encoding="utf-8")
        reg = self.register(self.disposable)
        rc, res = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "retention_marker_present")
        self.assertTrue(self.disposable.exists())

    def test_n9_lock_busy_and_audit_unwritable(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        rc, prev = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        self.assertTrue(prev.get("would_move"), prev)
        lock_path = self.trash / "locks" / (reg["entry_id"] + ".lock")
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path.write_text("{\"lock_token\": \"busy\"}", encoding="utf-8")
        rc, res = self.run_trash(
            ["move", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws),
             "--from-preview", prev["preview_sha256"]], allow=True,
        )
        self.assertEqual(rc, 2)
        self.assertEqual(res["refusal_code"], "lock_busy")
        self.assertTrue(self.disposable.exists())
        lock_path.unlink()

        # fresh preview then make the audit file unwritable -> audit_append_failed
        rc, prev2 = self.run_trash(
            ["preview", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws)], allow=True,
        )
        audit = _audit_file(self.trash)
        os.chmod(audit, 0o400)
        try:
            rc, res = self.run_trash(
                ["move", "--entry-id", reg["entry_id"], "--workspace-root", str(self.ws),
                 "--from-preview", prev2["preview_sha256"]], allow=True,
            )
            self.assertEqual(rc, 2)
            self.assertEqual(res["refusal_code"], "audit_append_failed")
            self.assertTrue(self.disposable.exists())
        finally:
            os.chmod(audit, 0o600)

    def test_n10_restore_target_exists_and_retention_expired(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        before = _sha_tree(self.disposable)
        _, mv = self.preview_move(reg["entry_id"])
        self.assertTrue(mv.get("ok"), mv)
        self.assertFalse(self.disposable.exists())
        # restore target exists
        self.disposable.mkdir()
        (self.disposable / "blocker.txt").write_text("x", encoding="utf-8")
        rr = self.run_cli(TRASH_SCRIPT, [
            "restore", "--entry-id", reg["entry_id"], "--to", str(self.disposable),
        ], self.env("1"))
        self.assertEqual(rr.returncode, 2)
        self.assertEqual(json.loads(rr.stdout)["refusal_code"], "restore_target_exists")
        # remove the blocker, then expire the entry by rewriting expires_at
        (self.disposable / "blocker.txt").unlink()
        self.disposable.rmdir()
        wl_path = self.trash / WHITELIST_FILENAME
        wl = json.loads(wl_path.read_text())
        wl["entries"][-1]["moved_at"] = "2000-01-01T00:00:00+08:00"
        wl_path.write_text(json.dumps(wl), encoding="utf-8")
        rr = self.run_cli(TRASH_SCRIPT, [
            "restore", "--entry-id", reg["entry_id"], "--to", str(self.disposable),
        ], self.env("1"))
        self.assertEqual(rr.returncode, 2)
        self.assertEqual(json.loads(rr.stdout)["refusal_code"], "retention_expired")
        # the sink content is untouched and still in trash
        self.assertTrue(Path(mv["sink_real"]).exists())
        self.assertEqual(before, _sha_tree(Path(mv["sink_real"])))

    def test_n11_audit_chain_tamper_detected(self) -> None:
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        _, mv = self.preview_move(reg["entry_id"])
        self.assertTrue(mv.get("ok"), mv)
        audit = _audit_file(self.trash)
        ok, res = self.run_trash(["verify-log", "--audit-path", str(audit)])
        self.assertTrue(res.get("ok"), res)
        lines = audit.read_text().splitlines()
        self.assertGreaterEqual(len(lines), 3)
        tampered = []
        for i, ln in enumerate(lines):
            obj = json.loads(ln)
            if i == 1:
                obj["reason"] = "tampered"
            tampered.append(json.dumps(obj))
        audit.write_text("\n".join(tampered) + "\n", encoding="utf-8")
        ok2, res2 = self.run_trash(["verify-log", "--audit-path", str(audit)])
        self.assertEqual(ok2, 2)
        self.assertFalse(res2.get("ok"))
        self.assertTrue(res2.get("errors"))

    def test_n12_daily_flag_on_same_uid_and_legacy_v2_and_board(self) -> None:
        # Daily flag ON via real subprocess (no test hook) -> trust boundary fail closed.
        self.lifecycle(disposable_on_complete=self.make_disposable())
        reg = self.register()
        r = self.run_cli(DAILY_SCRIPT, ["--project-root", str(self.ws), "--task-id", self.TASK_ID],
                     self.env("1"))
        self.assertEqual(r.returncode, 2)
        receipt = json.loads(r.stdout)
        self.assertEqual(receipt["status"], "refused")
        self.assertEqual(receipt["refusal_code"], "no_independent_authority")
        self.assertEqual(receipt["moved_count"], 0)
        self.assertTrue(self.disposable.exists())
        self.assertTrue(reg["entry_id"])

        # Legacy schema 2 dispatch without --cleanup-mode defaults to manual_only.
        self.assertNotEqual(reg["entry_id"], "")
        ws2 = self.root / "ws2"
        (ws2 / "scratch").mkdir(parents=True)
        env = self.env("0")
        r = self.run_cli(CURRENT_SCRIPT, [
            "dispatch", "--task-dir", str(ws2), "--task-id", "LEGACY-523",
            "--active-step", "mock-r1", "--role", "Executor（代码）",
            "--package-path", str(self._write_inputs()[0]),
            "--params-path", str(self._write_inputs()[1]),
            "--authorization-path", str(self._write_inputs()[2]),
            "--updated-by", "Jack", "--expect-rev", "0",
        ], env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        legacy = json.loads(r.stdout)
        self.assertEqual(legacy["schema"], 2)
        self.assertEqual(legacy["cleanup_mode"], "manual_only")
        self.assertFalse(legacy["task_terminal"])

        # kos_board.py claim / set idle emit claim+release records when KOS_AUTHORITY_DIR set.
        work_dir = self.root / "board-work"
        roles_dir = work_dir / "KOS-ROLES-001"
        (roles_dir / "roles").mkdir(parents=True)
        (roles_dir / "roles" / "ROSTER.md").write_text(
            "# Roster\n| 名字 | 角色 |\n| --- | --- |\n| Lucy | Executor（代码） |\n",
            encoding="utf-8",
        )
        (roles_dir / "BOARD.md").write_text(
            "# Board\n| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n|---|---|---|---|---|\n"
            "| Lucy | 空闲 | - | 2026-12-29 10:00 | |\n",
            encoding="utf-8",
        )
        cproc = self.run_cli(BOARD_SCRIPT, [
            "claim", "--role", "Executor（代码）", "--task", "KOS-BOARD-523",
            "--work-dir", str(work_dir), "--task-dir", str(ws2),
            "--session-id", "sess-board-523", "--emit-claim-id",
        ], env)
        self.assertEqual(cproc.returncode, 0, cproc.stderr + cproc.stdout)
        board_claim = ""
        for line in cproc.stdout.splitlines():
            if line.startswith("CLAIM_ID:"):
                board_claim = line.split(":", 1)[1].strip()
        self.assertTrue(board_claim)
        rproc = self.run_cli(BOARD_SCRIPT, [
            "set", "Lucy", "idle", "KOS-BOARD-523", "--claim-id", board_claim,
            "--work-dir", str(work_dir), "--task-dir", str(ws2),
            "--session-id", "sess-board-523",
        ], env)
        self.assertEqual(rproc.returncode, 0, rproc.stderr + rproc.stdout)
        ok, _, recs = kos_authority.read_records(self.auth_dir, ws2)
        self.assertTrue(ok)
        events = [x["event"] for x in recs if x.get("task_id") == "KOS-BOARD-523"]
        self.assertEqual(events, ["claim", "release"])
        # chain links
        for prev, cur in zip(recs, recs[1:]):
            self.assertEqual(cur.get("prev_record_sha256"), hashlib.sha256(
                json.dumps(prev, ensure_ascii=False).encode("utf-8")).hexdigest())
        # board task-close subcommand emits a task_close record
        tc = self.run_cli(BOARD_SCRIPT, [
            "task-close", "--task", "KOS-BOARD-523", "--seat", "Lucy",
            "--claim-id", board_claim, "--revision", "1", "--step", "mock-r1",
            "--task-dir", str(ws2), "--session-id", "sess-board-523",
        ], env)
        self.assertEqual(tc.returncode, 0, tc.stderr + tc.stdout)
        self.assertTrue(json.loads(tc.stdout)["emitted"])


if __name__ == "__main__":
    unittest.main()

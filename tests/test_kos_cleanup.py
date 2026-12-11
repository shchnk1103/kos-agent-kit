"""KOS-WORKSPACE-001 R2 S5: kos-cleanup (scripts/kos_cleanup.py) and the S5 additions of kos_workspace.py.

V rows (phase doc section 6.1 / section 3.2 S5 row): V-L01-3, V-L01-4, V-L01-5, V-L01-6, V-L01-8, V-L01-9, V-L01-10,
V-L01-11, V-L01-12, V-L01-13, V-L01-14, V-L01-15, V-L01-16, V-L01-20 and V-X-1 (cleanup caller). It also carries the
S4 verification condition "kos_cleanup.py in the tool guard" (Architecture R2S4-10, last item). Every test method
names the V-ID(s) it covers in its docstring.

``--apply`` runs only inside temporary fixture directories (phase doc section 3.2 S5 row, S5-C-9): records are rendered
from tests/fixtures/kos_cleanup_world.json into a throw-away git repository with a local bare ``origin``; host probes
(mount, clock, open files) are injected fakes so the result does not depend on the host file system. No test runs
``git worktree add``: the linked-worktree paths use a fake git runner (disclosed in the evidence). Standard library
only; no network.
"""

import ast
import contextlib
import copy
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import kos_cleanup as kc  # noqa: E402
import kos_workspace as kw  # noqa: E402
import test_kos_ledger_check as tlc  # noqa: E402  (record rendering and the throw-away git helper)
import test_kos_plan_check as tpc  # noqa: E402  (superseded_uses tool-guard scanner)

FIXTURES = ROOT / "tests" / "fixtures"
WORLD = json.loads((FIXTURES / "kos_cleanup_world.json").read_text(encoding="utf-8"))
REPORTS = kw.load_schema("kos-workspace-reports-v1.schema.json")
HOST = "kos-test-host"
ROOTS = ["--records-root", "docs/assignments", "--records-root", "docs/authorizations", "--records-root", "docs/product-decisions"]
LATER = datetime.now(timezone.utc) + timedelta(days=2)


class FakeProbes(kc.Probes):
    """Host probes with an injected clock, mount, cwd and open-file view; file-system reads stay real."""

    def __init__(self, now=None, fstype="ext4", holders=None, mounts=(), cwd=None, devices=None, runner=kc.run):
        super().__init__(runner=runner, platform="linux")
        self._now = now or LATER
        self._fstype = fstype
        self._holders = ([], "global") if holders is None else holders
        self._mounts = set(mounts)
        self._cwd = cwd
        self._devices = devices or {}

    def now(self):
        return self._now

    def fstype(self, path):
        return self._fstype

    def open_holders(self, target):
        return self._holders

    def ismount(self, path):
        return path in self._mounts

    def cwd(self):
        return self._cwd or super().cwd()

    def lstat(self, path):
        info = os.lstat(path)
        if path in self._devices:
            values = list(info[:10])
            values[2] = self._devices[path]
            return os.stat_result(values)
        return info


class FakeGit:
    """Runner that answers selected git commands (by a substring of the joined command) and records every command."""

    def __init__(self, answers=None):
        self.answers = answers or {}
        self.commands = []

    def __call__(self, command):
        self.commands.append(list(command))
        joined = " ".join(command)
        for needle, answer in self.answers.items():
            if needle in joined:
                return answer
        return kc.run(command)


class Env:
    """A temporary world: task root with the fixture files, a git repository with the records, a bare origin."""

    def __init__(self, tmp, mutate=None, files=True, auth_mutate=None):
        base = Path(tmp).resolve()
        self.base, self.task, self.repo, self.origin = base, base / "task", base / "repo", base / "origin.git"
        self.task.mkdir()
        if files:
            for relative, text in WORLD["files"].items():
                path = self.task / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
        w = json.loads(json.dumps({key: WORLD[key] for key in ("assignment", "decision", "authorizations")})
                       .replace("{task}", str(self.task)).replace("{host}", HOST))
        if mutate:
            mutate(w)
        self.world = w
        digest = kw.rows_digest(self.rows)
        text = json.dumps(w["authorizations"]).replace("{digest}", digest)
        w["authorizations"] = json.loads(text)
        if auth_mutate:
            auth_mutate(w)
        self.digest = digest
        self.repo.mkdir()
        tlc.git(self.repo, "init", "-q", "-b", "main")
        (self.repo / "README").write_text("base\n", encoding="utf-8")
        tlc.git(self.repo, "add", "README")
        tlc.git(self.repo, "commit", "-q", "-m", "base")
        self.base_commit = tlc.git(self.repo, "rev-parse", "HEAD").strip()
        tlc.git(self.repo, "branch", "kos-t-1/merged")
        tlc.git(self.repo, "checkout", "-q", "-b", "kos-t-1/squashed")
        (self.repo / "side").write_text("side\n", encoding="utf-8")
        tlc.git(self.repo, "add", "side")
        tlc.git(self.repo, "commit", "-q", "-m", "side")
        self.squashed = tlc.git(self.repo, "rev-parse", "HEAD").strip()
        tlc.git(self.repo, "checkout", "-q", "main")
        self.write_records()
        self.snapshot = self.commit("records")
        tlc.git(self.base, "init", "-q", "--bare", str(self.origin))
        tlc.git(self.repo, "remote", "add", "origin", str(self.origin))
        tlc.git(self.repo, "push", "-q", "origin", "main")

    @property
    def rows(self):
        return self.world["assignment"]["extensions"]["kos.resource-ledger"]["rows"]

    def row(self, res_id):
        return next(item for item in self.rows if item["res_id"] == res_id)

    def write_records(self):
        docs = self.repo / "docs"
        for sub in ("assignments", "authorizations", "product-decisions"):
            (docs / sub).mkdir(parents=True, exist_ok=True)
        (docs / "assignments" / "KOS-T-1.md").write_text(tlc.render_record(self.world["assignment"]), encoding="utf-8")
        for auth in self.world["authorizations"]:
            (docs / "authorizations" / f"{auth['record_id']}.md").write_text(tlc.render_record(auth), encoding="utf-8")
        (docs / "product-decisions" / "PD-T-1.md").write_text(tlc.render_record(self.world["decision"]), encoding="utf-8")

    def commit(self, message):
        tlc.git(self.repo, "add", "docs")
        tlc.git(self.repo, "commit", "-q", "-m", message)
        return tlc.git(self.repo, "rev-parse", "HEAD").strip()

    def argv(self, *extra, apply=True, auth="AUTH-T-CLEAN", triggers=("assignment_close", "pr_merge"), receipt=True):
        args = ["KOS-T-1", "--task-root", str(self.task), *ROOTS, "--project-root", str(self.repo), "--git-dir", str(self.repo), "--host", HOST]
        if apply:
            args += ["--apply", "--auth", auth, "--snapshot-commit", self.snapshot, "--triggered-by", "test-operator", "--run-id", "run-1"]
            for trigger in triggers:
                args += ["--trigger", trigger]
            # A legal receipt is the default so existing apply cases keep their assertions. receipt=False
            # leaves trigger / evidence / scope_hash unset so the refusal tests can omit them one at a time.
            if receipt:
                evidence = self.base / "trigger-evidence.txt"
                payload = b"cleanup-trigger-evidence\n"
                evidence.write_bytes(payload)
                args += ["--receipt-trigger", "assignment_close", "--evidence", str(evidence),
                         "--evidence-sha256", hashlib.sha256(payload).hexdigest(), "--scope-hash", "ab" * 32]
        return [*args, *extra]

    def auth_bytes(self):
        return (self.repo / "docs" / "authorizations" / "AUTH-T-CLEAN.md").read_bytes()


def execute(argv, probes=None, runner=None, before_delete=None):
    runner = runner or kc.run
    with contextlib.redirect_stderr(io.StringIO()):
        code, out = kc.execute(argv, probes=probes or FakeProbes(runner=runner), runner=runner, before_delete=before_delete)
    if out is not None:
        assert out["tool_result"]["exit_code"] == code
        assert kw.schema_errors(REPORTS, out["tool_result"]) == [], out["tool_result"]
        assert kw.evaluate_report(out["tool_result"]) == []
        if out.get("receipt") is not None:
            assert kw.evaluate_report(out["receipt"]) == [], out["receipt"]
            assert kw.schema_errors(REPORTS, out["receipt"], "cleanup_receipt") == [], out["receipt"]
    return code, out


def results(out):
    rows = out["executed_rows"] if "executed_rows" in out else out["plan"]["rows"]
    return {row["res_id"]: (row["result"], row["token"]) for row in rows}


def tokens(out):
    return sorted({item["token"] for item in out["tool_result"]["diagnostics"]})


def snapshot_tree(base):
    return kc.tree_snapshot(str(base))


EXPECTED_DEFAULT = {
    "RES-1": ("released", None), "RES-2": ("released", None), "RES-3": ("skipped", "evidence_hold_original"),
    "RES-4": ("skipped", "keep_row"), "RES-5": ("skipped", "remote_branch_delete"), "RES-6": ("released", None),
    "RES-7": ("release-failed", "tool_unavailable"), "RES-8": ("skipped", "operate_non_leased_resource"),
    "RES-9": ("skipped", "row_outside_snapshot_or_bounds"),
}


class FixtureTests(unittest.TestCase):
    def test_fixture_world_is_schema_valid(self):
        """V-L01-8: the fixture Assignment ledger and the cleanup AUTH extension interpret cleanly at version 1.0, and the AUTH
        carries the fixed 18-token floor."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            self.assertEqual(kw.interpret_extensions(env.world["assignment"], record_type="assignment").diagnostics, [])
            auth = env.world["authorizations"][1]
            self.assertEqual(kw.interpret_extensions(auth, record_type="authorization").diagnostics, [])
            self.assertEqual(kw.check_exclusion_floor(auth, "cleanup_task_resources"), [])


class ApplyTests(unittest.TestCase):
    def test_apply_releases_and_emits_receipt_auth_stays_unconsumed(self):
        """V-L01-20, V-L01-15: --apply deletes the due snapshot rows that pass every guard (directories, an ancestor local
        branch), emits a schema-valid cleanup_receipt with the A-01 chain blobs at the fetched default commit, and never
        writes the AUTH: after an intermediate run and a second run it is byte-identical and still unconsumed."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            before = env.auth_bytes()
            code, out = execute(env.argv())
            self.assertEqual(code, 1)
            self.assertEqual(results(out), EXPECTED_DEFAULT)
            self.assertFalse((env.task / "derived").exists())
            self.assertFalse((env.task / "cache").exists())
            self.assertTrue((env.task / "capture.png").exists() and (env.task / "keep").exists() and (env.task / "wt").exists())
            self.assertNotIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
            receipt = out["receipt"]
            self.assertEqual(receipt["report_type"], "cleanup_receipt")
            self.assertEqual((receipt["run_id"], receipt["auth_id"], receipt["triggered_by"]), ("run-1", "AUTH-T-CLEAN", "test-operator"))
            self.assertEqual(receipt["default_branch_commit"], env.snapshot)
            self.assertEqual(receipt["snapshot_sha256"], env.digest)
            chain = {item["record_id"]: item for item in receipt["a01_chain"]}
            self.assertEqual(set(chain), {"KOS-T-1", "AUTH-T-CLEAN", "PD-T-1"})
            for item in chain.values():
                self.assertEqual(item["git_blob"], tlc.git(env.repo, "rev-parse", f"{env.snapshot}:{item['path']}").strip())
            self.assertEqual(env.auth_bytes(), before)
            code, again = execute(env.argv("--run-id", "run-2"))
            self.assertEqual(results(again)["RES-1"], ("release-failed", "target_absent"))
            self.assertIsNotNone(again["receipt"])
            self.assertEqual(env.auth_bytes(), before)
            auth = kw.record_envelope_text(tlc.git(env.repo, "show", "origin/main:docs/authorizations/AUTH-T-CLEAN.md"))
            self.assertEqual((auth["status"], auth["authorization"]["consumption_state"]), ("active", "unconsumed"))

    def test_apply_exit_zero_when_every_due_row_releases(self):
        """V-L01-20, V-L01-11: with only releasable rows the run exits 0; an unregistered file under the task root is reported
        (orphan_reported, info) and left in place."""
        keep = {"RES-1", "RES-2", "RES-6"}

        def mutate(w):
            ledger = w["assignment"]["extensions"]["kos.resource-ledger"]
            ledger["rows"] = [row for row in ledger["rows"] if row["res_id"] in keep]
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=mutate, auth_mutate=lambda w: w["authorizations"][1]["extensions"]["kos.resource-ledger"].update(res_ids=sorted(keep)))
            for name in ("capture.png", "keep", "wt", "env", "bundle.tar"):
                path = env.task / name
                shutil.rmtree(path) if path.is_dir() else path.unlink()
            (env.task / "stray.txt").write_text("not registered\n", encoding="utf-8")
            code, out = execute(env.argv())
            self.assertEqual(code, 0, out["tool_result"])
            self.assertEqual(results(out), {key: ("released", None) for key in keep})
            self.assertEqual(out["orphans"], ["stray.txt"])
            self.assertEqual(tokens(out), ["orphan_reported"])
            self.assertTrue((env.task / "stray.txt").exists())

    def test_dry_run_reads_only_and_matches_apply(self):
        """V-L01-6, V-L01-11: the default dry-run leaves the whole temporary world ((path, size, mtime_ns, mode) of the task
        root, the repository including .git, and origin) unchanged, deletes nothing, reports orphans, and its per-row
        verdicts equal the later --apply results."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            (env.task / "stray").mkdir()
            before = snapshot_tree(env.base)
            code, out = execute(env.argv("--auth", "AUTH-T-CLEAN", "--snapshot-commit", env.snapshot, "--trigger", "assignment_close",
                                         "--trigger", "pr_merge", apply=False))
            self.assertEqual(snapshot_tree(env.base), before)
            self.assertEqual(code, 1)
            self.assertEqual(out["orphans"], ["stray"])
            planned = {key: ("released" if value[0] == "would_release" else value[0], value[1]) for key, value in results(out).items()}
            self.assertEqual(planned, EXPECTED_DEFAULT)
            self.assertFalse(any("fetch" in command or "update-ref" in command or "worktree remove" in command for command in out["commands"]))
            code, applied = execute(env.argv())
            self.assertEqual(results(applied), EXPECTED_DEFAULT)

    def test_dry_run_without_auth_and_without_trigger(self):
        """V-L01-6: dry-run needs no AUTH (coverage is then not evaluated and reported as null) and evaluates every live row."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = execute(env.argv(apply=False))
            self.assertEqual(results(out)["RES-9"], ("would_release", None))
            self.assertTrue(all(row["coverage"] is None for row in out["plan"]["rows"]))


class GuardTests(unittest.TestCase):
    def apply(self, env, probes=None, runner=None, before_delete=None, extra=()):
        return execute(env.argv(*extra), probes=probes, runner=runner, before_delete=before_delete)

    def test_evidence_hold_and_keep_rows_are_never_touched(self):
        """V-L01-5: an evidence-hold original and a keep row are skipped (evidence_hold_original / keep_row) and their files
        remain, even when the closeout exemption is requested."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, extra=("--closeout",))
            self.assertEqual(results(out)["RES-3"], ("skipped", "evidence_hold_original"))
            self.assertEqual(results(out)["RES-4"], ("skipped", "keep_row"))
            self.assertTrue((env.task / "capture.png").exists())
            self.assertTrue((env.task / "keep" / "k.txt").exists())

    def test_recent_write_clock_skew_and_closeout_exemption(self):
        """V-L01-4: a write within 24 h is recent_write_24h; a timestamp later than now + 300 s is clock_skew; --closeout
        exempts only ephemeral derived_data / cache rows without evidence_refs."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            now = datetime.now(timezone.utc) + timedelta(seconds=30)
            code, out = self.apply(env, probes=FakeProbes(now=now))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "recent_write_24h"))
            self.assertEqual(results(out)["RES-6"], ("released", None))
            self.assertTrue((env.task / "derived").exists())
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=lambda w: w["assignment"]["extensions"]["kos.resource-ledger"]["rows"][1].update(evidence_refs=["docs/x.md#y"]))
            code, out = self.apply(env, probes=FakeProbes(now=now), extra=("--closeout",))
            self.assertEqual(results(out)["RES-1"], ("released", None))
            self.assertEqual(results(out)["RES-2"], ("release-failed", "recent_write_24h"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=FakeProbes(now=datetime.now(timezone.utc) - timedelta(days=1)))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "clock_skew"))
            self.assertTrue((env.task / "derived").exists())

    def test_open_files_and_caller_cwd(self):
        """V-L01-4: a process holding a file inside the target, or the caller's cwd inside it, is open_files."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=FakeProbes(holders=(["4242:3"], "global")))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "open_files"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=FakeProbes(cwd=str(env.task / "derived" / "sub")))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "open_files"))
            self.assertEqual(results(out)["RES-2"], ("released", None))

    def test_probe_unavailable_is_tool_unavailable(self):
        """V-L01-14: a missing file-system type probe, a failed open-file probe, partial visibility and a missing git are
        tool_unavailable and nothing is deleted for that row."""
        cases = [FakeProbes(fstype=None), FakeProbes(holders=(None, "global")), FakeProbes(holders=([], "partial"))]
        for probes in cases:
            with self.subTest(probes=vars(probes)), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp)
                code, out = self.apply(env, probes=probes)
                self.assertEqual(results(out)["RES-1"], ("release-failed", "tool_unavailable"))
                self.assertTrue((env.task / "derived").exists())
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            runner = FakeGit({" status ": (127, "", "git: not found")})
            code, out = self.apply(env, runner=runner)
            self.assertEqual(results(out)["RES-7"], ("release-failed", "tool_unavailable"))

    def test_linux_proc_scan_visibility_and_holders(self):
        """V-L01-14, V-L01-4: the Linux /proc scan finds holders by fd and cwd, includes every pid, and any PermissionError
        makes the visibility partial (so no "no holder" verdict is possible)."""
        class Proc(kc.Probes):
            def __init__(self, table, denied=()):
                super().__init__(platform="linux", proc_root="/fakeproc")
                self.table, self.denied = table, set(denied)

            def listdir(self, path):
                if path in self.denied:
                    raise PermissionError(path)
                if path == "/fakeproc":
                    return ["1", "2", "self"]
                pid = path.split("/")[2]
                return list(self.table[pid]["fd"])

            def readlink(self, path):
                if path in self.denied:
                    raise PermissionError(path)
                parts = path.split("/")
                entry = self.table[parts[2]]
                return entry["cwd"] if parts[3] == "cwd" else entry["fd"][parts[4]]
        table = {"1": {"cwd": "/", "fd": {"0": "/dev/null", "3": "/t/target/a.txt (deleted)"}}, "2": {"cwd": "/t/target/sub", "fd": {}}}
        self.assertEqual(Proc(table).open_holders("/t/target"), (["1:3", "2:cwd"], "global"))
        self.assertEqual(Proc(table).open_holders("/t/other"), ([], "global"))
        self.assertEqual(Proc(table, denied={"/fakeproc/2/fd"}).open_holders("/t/other")[1], "partial")
        self.assertEqual(Proc(table, denied={"/fakeproc/1/fd/0"}).open_holders("/t/other")[1], "partial")
        self.assertEqual(Proc(table, denied={"/fakeproc"}).open_holders("/t/other"), (None, "partial"))

    def test_lsof_exit_codes_and_visibility(self):
        """V-L01-14: lsof exit 1 counts as "no match" only with empty stdout and stderr; exit 1 with output, other exit codes
        and an unparsable listing are unavailable; visibility is global only for euid 0."""
        class Mac(kc.Probes):
            def __init__(self, answer, euid):
                super().__init__(runner=lambda command: answer, platform="darwin")
                self._euid = euid

            def euid(self):
                return self._euid
        self.assertEqual(Mac((1, "", ""), 0).open_holders("/t"), ([], "global"))
        self.assertEqual(Mac((1, "", ""), 501).open_holders("/t"), ([], "partial"))
        self.assertEqual(Mac((1, "", "lsof: WARNING"), 0).open_holders("/t")[0], None)
        self.assertEqual(Mac((1, "p1\n", ""), 0).open_holders("/t")[0], None)
        self.assertEqual(Mac((0, "p77\nn/t/a\n", ""), 0).open_holders("/t"), (["77"], "global"))
        self.assertEqual(Mac((0, "garbage\n", ""), 0).open_holders("/t")[0], None)
        self.assertEqual(Mac((127, "", "not found"), 0).open_holders("/t")[0], None)
        self.assertEqual(kc.Probes(platform="sunos").open_holders("/t"), (None, "partial"))

    def test_mount_table_parsing(self):
        """V-L01-10, V-L01-14: mountinfo is parsed (escaped mount points, longest prefix wins); an unparsable or missing
        table makes the type probe unavailable; the macOS mount listing is parsed the same way."""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "self").mkdir()
            info = Path(tmp) / "self" / "mountinfo"
            info.write_text("22 1 8:1 / / rw - ext4 /dev/sda1 rw\n23 22 0:5 / /srv/my\\040disk rw - tmpfs tmpfs rw\n", encoding="utf-8")
            probes = kc.Probes(proc_root=tmp, platform="linux")
            self.assertEqual(probes.fstype("/home/x"), "ext4")
            self.assertEqual(probes.fstype("/srv/my disk/a"), "tmpfs")
            info.write_text("garbage line\n", encoding="utf-8")
            self.assertIsNone(probes.fstype("/home/x"))
            self.assertIsNone(kc.Probes(proc_root=tmp + "/missing", platform="linux").fstype("/"))
        mac = kc.Probes(runner=lambda command: (0, "/dev/disk1s1 on / (apfs, local, journaled)\nmap auto_home on /System/Volumes/Data/home (autofs, automounted)\n", ""), platform="darwin")
        self.assertEqual(mac.fstype("/Users/x"), "apfs")
        self.assertEqual(mac.fstype("/System/Volumes/Data/home/x"), "autofs")
        self.assertIsNone(kc.Probes(runner=lambda command: (1, "", "err"), platform="darwin").fstype("/"))

    def test_virtual_or_foreign_mount(self):
        """V-L01-10: a mount point inside the target, a descendant on another st_dev, a file-system type outside the allowlist
        (tmpfs, overlay, nfs4, fuse.sshfs) and a type removed with --fstype-deny are virtual_or_foreign_mount; the fake
        mount probe makes this independent of the host file system."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=FakeProbes(mounts={str(env.task / "derived" / "sub")}))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "virtual_or_foreign_mount"))
            self.assertEqual(results(out)["RES-2"], ("released", None))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=FakeProbes(devices={str(env.task / "cache" / "c.bin"): 4242}))
            self.assertEqual(results(out)["RES-2"], ("release-failed", "virtual_or_foreign_mount"))
            self.assertTrue((env.task / "cache" / "c.bin").exists())
        for fstype in ("tmpfs", "overlay", "nfs4", "fuse.sshfs"):
            with self.subTest(fstype=fstype), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp)
                code, out = self.apply(env, probes=FakeProbes(fstype=fstype))
                self.assertEqual(results(out)["RES-1"], ("release-failed", "virtual_or_foreign_mount"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, extra=("--fstype-deny", "ext4"))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "virtual_or_foreign_mount"))
        self.assertEqual(kw.CLEANUP_FSTYPE_ALLOWLIST, frozenset({"ext4", "xfs", "btrfs", "apfs", "hfs"}))

    def write_filesystem(self, env, allowed, deny):
        """Write a Profile whose only extra content is the filesystem block under test."""
        path = env.repo / ".kos" / "project.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"filesystem": {"allowed_roots": allowed, "deny": deny}}), encoding="utf-8")

    def test_filesystem_scope_narrowing(self):
        """B02: the Profile filesystem block narrows path clean-up and fails closed.

        A target outside every allowed root, one reached through a symlink that resolves outside, and one inside a deny
        path are refused with symlink_or_root_escape and left untouched on disk. deny wins over an allowed root that
        also covers the target. A block that is not an object, a relative path and a non-string entry all deny rather
        than allow. An absent block adds no narrowing, and a target inside an allowed root is admitted."""
        cases = {
            "outside-allow": lambda env: ([[str(env.base / "elsewhere")], []], "symlink_or_root_escape"),
            "denied": lambda env: ([[str(env.task)], [str(env.task / "derived")]], "symlink_or_root_escape"),
            "deny-wins": lambda env: ([[str(env.base)], [str(env.task)]], "symlink_or_root_escape"),
            "no-block": lambda env: (None, None),
            "not-object": lambda env: ("garbage", "symlink_or_root_escape"),
            "relative": lambda env: ([["task"], []], "symlink_or_root_escape"),
            "non-string": lambda env: ([[str(env.task), 7], []], "symlink_or_root_escape"),
            "admitted": lambda env: ([[str(env.task)], [str(env.task / "unrelated")]], None),
        }
        for name, build in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp)
                spec, token = build(env)
                if spec == "garbage":
                    path = env.repo / ".kos" / "project.json"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(json.dumps({"filesystem": "garbage"}), encoding="utf-8")
                elif spec is not None:
                    self.write_filesystem(env, *spec)
                target = env.task / "derived" / "a.txt"
                before = target.read_bytes()
                code, out = self.apply(env)
                self.assertEqual(results(out)["RES-1"], ("release-failed", token) if token else ("released", None))
                if token:
                    self.assertEqual(target.read_bytes(), before)
        with self.subTest(case="symlink-escape"), tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            outside = env.base / "outside"
            (env.task / "derived").rename(outside)
            link = env.task / "derived"
            link.symlink_to(outside, target_is_directory=True)
            self.write_filesystem(env, [str(link)], [])
            before = (outside / "a.txt").read_bytes()
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "symlink_or_root_escape"))
            self.assertEqual((outside / "a.txt").read_bytes(), before)

    def test_symlink_root_escape_and_provider_roots(self):
        """V-L01-3: a target that is a symlink, a realpath outside the task root, the task root itself and an unregistered
        provider root are refused; a provider root that is itself a ledger row admits the rows inside it."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            outside = env.base / "outside"
            (env.task / "derived").rename(outside)
            os.symlink(outside, env.task / "derived")
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "symlink_or_root_escape"))
            self.assertTrue((outside / "a.txt").exists())
        provider = None

        def mutate(w):
            rows = w["assignment"]["extensions"]["kos.resource-ledger"]["rows"]
            rows[0]["locator"] = str(provider / "item")
            rows[1]["locator"] = os.path.dirname(rows[1]["locator"])
            rows.append(dict(copy.deepcopy(rows[8]), res_id="RES-10", locator=str(provider)))
        with tempfile.TemporaryDirectory() as tmp:
            provider = Path(tmp).resolve() / "provider"
            (provider / "item").mkdir(parents=True)
            env = Env(tmp, mutate=mutate)
            code, out = execute(env.argv(apply=False), probes=FakeProbes())
            self.assertEqual(results(out)["RES-1"], ("release-failed", "symlink_or_root_escape"))
            self.assertEqual(results(out)["RES-2"], ("release-failed", "symlink_or_root_escape"))
            code, out = execute(env.argv("--provider-root", str(provider), apply=False), probes=FakeProbes())
            self.assertEqual(results(out)["RES-1"], ("would_release", None))
            code, out = execute(env.argv("--provider-root", str(env.base / "unregistered"), apply=False), probes=FakeProbes())
            self.assertIn("path_not_in_ledger", tokens(out))

    def test_inventory_changed_between_inventory_and_delete(self):
        """V-L01-13: replacing a target by a symlink, or by a new directory (other st_ino), between inventory and delete is
        inventory_changed; the symlink's destination survives; a moved local branch ref is refused by update-ref -d."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            moved = env.base / "moved"

            def swap():
                (env.task / "derived").rename(moved)
                os.symlink(moved, env.task / "derived")
                (env.task / "cache").rename(env.base / "cache-old")
                (env.task / "cache").mkdir()
                tlc.git(env.repo, "update-ref", "refs/heads/kos-t-1/merged", env.squashed)
            code, out = self.apply(env, before_delete=swap)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "inventory_changed"))
            self.assertEqual(results(out)["RES-2"], ("release-failed", "inventory_changed"))
            self.assertEqual(results(out)["RES-6"], ("release-failed", "inventory_changed"))
            self.assertTrue((moved / "sub" / "b.txt").exists())
            self.assertTrue((env.task / "cache").is_dir())
            self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
            self.assertIsNotNone(out["receipt"])

    def test_rmtree_requires_symlink_attack_protection(self):
        """V-L01-13: recursive delete requires shutil.rmtree.avoids_symlink_attacks; without it the row is tool_unavailable."""
        class Unsafe(FakeProbes):
            def rmtree_safe(self):
                return False
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=Unsafe())
            self.assertEqual(results(out)["RES-1"], ("release-failed", "tool_unavailable"))
            self.assertTrue((env.task / "derived").exists())

    def test_worktree_guards(self):
        """V-L01-3: dirty, ignored files, main worktree and locked worktree are refused; a clean, unlocked linked worktree is
        removed with `git worktree remove` without --force. Linked worktrees are simulated with a fake git runner (no
        `git worktree add` in the tests)."""
        def listing(target, locked=False):
            return (0, f"worktree /main/repo\nHEAD {'1' * 40}\nbranch refs/heads/main\n\nworktree {target}\nHEAD {'2' * 40}\n"
                       + ("locked\n" if locked else "") + "detached\n", "")
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            wt = str(env.task / "wt")
            clean = {"--untracked-files=all": (0, "", ""), "--ignored": (0, "", "")}
            cases = [
                ({**clean, "--untracked-files=all": (0, " M README\n", "")}, "dirty_worktree"),
                ({**clean, "--untracked-files=all": (0, "?? new\n", "")}, "dirty_worktree"),
                ({**clean, "--ignored": (0, "!! build/\n", "")}, "ignored_files_in_worktree"),
                ({**clean, "worktree list": (0, f"worktree {wt}\nHEAD {'1' * 40}\nbranch refs/heads/main\n", "")}, "main_or_locked_worktree"),
                ({**clean, "worktree list": listing(wt, locked=True)}, "main_or_locked_worktree"),
                ({**clean, "worktree list": (0, "nonsense", "")}, "tool_unavailable"),
            ]
            for answers, token in cases:
                with self.subTest(token=token, answers=answers):
                    code, out = execute(env.argv(apply=False), runner=FakeGit(answers))
                    self.assertEqual(results(out)["RES-7"], ("release-failed", token))
            runner = FakeGit({**clean, f"-C {wt} worktree list": listing(wt), "worktree remove": (0, "", "")})
            code, out = self.apply(env, runner=runner)
            self.assertEqual(results(out)["RES-7"], ("released", None))
            removes = [command for command in runner.commands if "remove" in command]
            self.assertEqual(removes, [["git", "--no-optional-locks", "-C", "/main/repo", "worktree", "remove", wt]])

    def test_local_branch_ancestor_squash_archive_tag_and_checked_out(self):
        """V-L01-15, V-L01-3: an ancestor of the fetched default commit is deleted with update-ref -d <expected-sha>; a
        squash-merged (non-ancestor) branch without archive tag is unmerged_or_unarchived_branch; a pushed archive tag
        (lightweight or annotated) pointing at its head makes it deletable; the current HEAD or a branch checked out in a
        worktree is branch_checked_out."""
        squashed = lambda w: w["assignment"]["extensions"]["kos.resource-ledger"]["rows"][5].update(locator="refs/heads/kos-t-1/squashed")
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=squashed)
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-6"], ("release-failed", "unmerged_or_unarchived_branch"))
            self.assertIn("kos-t-1/squashed", tlc.git(env.repo, "branch", "--list"))
            tlc.git(env.repo, "tag", "archive/other", env.base_commit)
            tlc.git(env.repo, "push", "-q", "origin", "refs/tags/archive/other")
            self.assertEqual(results(self.apply(env)[1])["RES-6"], ("release-failed", "unmerged_or_unarchived_branch"))
            tlc.git(env.repo, "tag", "archive/kos-t-1/squashed", env.squashed)
            self.assertEqual(results(self.apply(env)[1])["RES-6"], ("release-failed", "unmerged_or_unarchived_branch"))
            tlc.git(env.repo, "push", "-q", "origin", "refs/tags/archive/kos-t-1/squashed")
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-6"], ("released", None))
            self.assertNotIn("kos-t-1/squashed", tlc.git(env.repo, "branch", "--list"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=squashed)
            tlc.git(env.repo, "tag", "-a", "-m", "archive", "archive/kos-t-1/squashed", env.squashed)
            tlc.git(env.repo, "push", "-q", "origin", "refs/tags/archive/kos-t-1/squashed")
            self.assertEqual(results(self.apply(env)[1])["RES-6"], ("released", None))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            tlc.git(env.repo, "symbolic-ref", "HEAD", "refs/heads/kos-t-1/merged")
            self.assertEqual(results(self.apply(env)[1])["RES-6"], ("release-failed", "branch_checked_out"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            listing = (0, f"worktree {env.repo}\nHEAD {'1' * 40}\nbranch refs/heads/main\n\nworktree /x/wt\nHEAD {'2' * 40}\nbranch refs/heads/kos-t-1/merged\n", "")
            code, out = self.apply(env, runner=FakeGit({f"-C {env.repo} worktree list": listing}))
            self.assertEqual(results(out)["RES-6"], ("release-failed", "branch_checked_out"))
            self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=lambda w: w["assignment"]["extensions"]["kos.resource-ledger"]["rows"][5].update(locator="refs/heads/kos-t-1/none"))
            self.assertEqual(results(self.apply(env)[1])["RES-6"], ("release-failed", "target_absent"))

    def test_remote_branch_rows_are_skipped_without_network_write(self):
        """V-L01-16: a remote locator row is skip + remote_branch_delete; no push, no ls-remote / delete of that ref, and no
        hosting call is made (every executed command is recorded)."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            runner = FakeGit()
            code, out = self.apply(env, runner=runner)
            self.assertEqual(results(out)["RES-5"], ("skipped", "remote_branch_delete"))
            joined = [" ".join(command) for command in runner.commands]
            self.assertFalse([item for item in joined if " push" in item or "kos-t-1/s1" in item or "gh " in item or "curl" in item])
            self.assertEqual({command[0] for command in runner.commands}, {"git"})

    def test_rows_outside_snapshot_bounds_and_digest(self):
        """V-L01-8: a row neither in the snapshot nor in the bounded future class is skipped; a host outside the AUTH hosts
        is skipped; future rows over max_rows are future_rows_bound_exceeded; a snapshot digest that does not match the
        AUTH (or its artifact binding) and a snapshot row whose locator changed afterwards are UNKNOWN and nothing is
        deleted."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            self.assertEqual(results(self.apply(env)[1])["RES-9"], ("skipped", "row_outside_snapshot_or_bounds"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=lambda w: (
                w["authorizations"][1]["extensions"]["kos.resource-ledger"].update(hosts=["elsewhere", "github.com"]),
                _scope_of(w).__setitem__("scope", _scope_of(w)["scope"].replace(HOST, "elsewhere", 1)),
            ))
            out = self.apply(env)[1]
            self.assertEqual(results(out)["RES-1"], ("skipped", "row_outside_snapshot_or_bounds"))
            self.assertTrue((env.task / "derived").exists())

        def future(w):
            rows = w["assignment"]["extensions"]["kos.resource-ledger"]["rows"]
            for index in range(4):
                rows.append(dict(copy.deepcopy(rows[1]), res_id=f"RES-F{index}", locator=f"{rows[1]['locator']}-{index}"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=future)
            for index in range(4):
                (env.task / f"cache-{index}").mkdir()
            out = self.apply(env)[1]
            self.assertEqual({results(out)[f"RES-F{index}"] for index in range(4)}, {("release-failed", "future_rows_bound_exceeded")})
            self.assertTrue((env.task / "cache-0").exists())
        def digest_only(w):
            ext = w["authorizations"][1]["extensions"]["kos.resource-ledger"]
            old = ext["snapshot_sha256"]
            ext["snapshot_sha256"] = "5" * 64
            _scope_of(w)["scope"] = _scope_of(w)["scope"].replace(old, "5" * 64, 1)

        for auth_mutate in (digest_only,
                            lambda w: w["authorizations"][1]["authorization"]["artifact_bindings"][0].update(sha256="5" * 64)):
            with tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp, auth_mutate=auth_mutate)
                code, out = self.apply(env)
                self.assertEqual((code, tokens(out)), (2, ["snapshot_digest_mismatch"]))
                self.assertEqual(out["executed_rows"], [])
                self.assertTrue((env.task / "derived").exists())
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            env.row("RES-1")["locator"] = str(env.task / "cache")
            env.write_records()
            env.commit("move RES-1")
            tlc.git(env.repo, "push", "-q", "origin", "main")
            code, out = self.apply(env)
            self.assertEqual((code, tokens(out)), (2, ["snapshot_row_changed"]))
            self.assertTrue((env.task / "cache").exists())

    def test_b_item4_floor_exclusion_pins(self):
        """Debt item 4 (refusal matrix 55 and 61–69): removing any single fixed-floor exclusion from the AUTH is refused
        with cleanup_auth_floor_missing (exit 2) and nothing is deleted. Matrix numbers 70–76 name tokens that are not in
        the 18-token CLEANUP_FLOOR, so removing one changes nothing and is not a refusal condition; the matrix records
        that instead of a pin."""
        floor = list(kw.CLEANUP_FLOOR)
        self.assertEqual(len(floor), 18)
        for name in floor:
            with self.subTest(token=name), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp, auth_mutate=lambda w, name=name: w["authorizations"][1]["authorization"]["exclusions"].remove(name))
                code, out = execute(env.argv())
                self.assertEqual(code, 2)
                self.assertIn("cleanup_auth_floor_missing", tokens(out))
                self.assertEqual(out["executed_rows"], [])
                self.assertTrue((env.task / "derived").exists())
                self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))

    def test_no_valid_a01_chain_refuses(self):
        """V-L01-9: a missing AUTH, an AUTH outside the ledger slot, a consumed / expired / wrong-action AUTH, an unaccepted
        Decision and a missing floor exclusion are UNKNOWN (exit 2) and nothing is deleted; --apply without --auth is a
        usage error."""
        auth = lambda w: w["authorizations"][1]
        cases = [
            ({"auth": "AUTH-T-NONE"}, "authorization_slot_mismatch"),
            ({"auth": "AUTH-T-PHASE"}, "authorization_slot_mismatch"),
            ({"auth_mutate": lambda w: auth(w)["authorization"].update(consumption_state="consumed")}, "authorization_consumption_invalid"),
            ({"auth_mutate": lambda w: auth(w)["authorization"].update(expires_at="2026-01-01T00:00:00+08:00")}, "authorization_expired"),
            ({"auth_mutate": lambda w: auth(w)["authorization"].update(action="delete_task_remote_branch")}, "authorization_action_mismatch"),
            ({"auth_mutate": lambda w: w["decision"].update(status="proposed")}, "decision_source_unresolved"),
            ({"auth_mutate": lambda w: auth(w)["authorization"]["exclusions"].remove("open_files")}, "cleanup_auth_floor_missing"),
        ]
        for spec, token in cases:
            with self.subTest(token=token), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp, auth_mutate=spec.get("auth_mutate"))
                code, out = execute(env.argv(auth=spec.get("auth", "AUTH-T-CLEAN")))
                self.assertEqual(code, 2)
                self.assertIn(token, tokens(out))
                self.assertEqual(out["executed_rows"], [])
                self.assertTrue((env.task / "derived").exists() and (env.task / "cache").exists())
                self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            argv = [item for item in env.argv() if item not in ("--auth", "AUTH-T-CLEAN")]
            self.assertEqual(execute(argv), (64, None))

    def test_apply_reads_records_at_the_fetched_default_commit(self):
        """V-L01-9, V-L01-8: --apply fetches <remote>/<default> and resolves A-01 there: a working-tree AUTH that is not on
        origin/main does not count, and a failed fetch is UNKNOWN."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=lambda w: w["authorizations"][1]["authorization"].update(consumption_state="consumed"))
            fixed = json.loads(json.dumps(env.world["authorizations"][1]))
            fixed["authorization"]["consumption_state"] = "unconsumed"
            (env.repo / "docs" / "authorizations" / "AUTH-T-CLEAN.md").write_text(tlc.render_record(fixed), encoding="utf-8")
            code, out = execute(env.argv())
            self.assertEqual((code, "authorization_consumption_invalid" in tokens(out)), (2, True))
            tlc.git(env.repo, "remote", "set-url", "origin", str(env.base / "missing.git"))
            code, out = execute(env.argv())
            self.assertEqual((code, tokens(out)), (2, ["record_unreadable"]))
            self.assertIsNone(out["receipt"])

    def test_proposed_versions_and_unknown_namespaces_are_refused_by_apply(self):
        """V-X-1, V-L01-9: an unknown kos.* namespace or a "1.0-proposed" version on the AUTH or the Assignment is exit 2 for
        --apply; --apply never accepts --accept-proposed or --as-of (usage 64); dry-run with --accept-proposed reads the
        proposed records and marks the output non_authoritative."""
        auth = lambda w: w["authorizations"][1]
        cases = [
            (lambda w: auth(w)["extensions"].update({"kos.unknown": {"version": "1.0"}}), "extension_namespace_unknown"),
            (lambda w: auth(w)["extensions"]["kos.resource-ledger"].update(version="2.0"), "extension_version_unsupported"),
            (lambda w: auth(w)["extensions"]["kos.resource-ledger"].update(version="1.0-proposed"), "extension_version_unsupported"),
            (lambda w: w["assignment"]["extensions"]["kos.resource-ledger"].update(version="1.0-proposed"), "extension_version_unsupported"),
        ]
        for auth_mutate, token in cases:
            with self.subTest(token=token), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp, auth_mutate=auth_mutate)
                code, out = execute(env.argv())
                self.assertEqual(code, 2)
                self.assertIn(token, tokens(out))
                self.assertTrue((env.task / "derived").exists())
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=cases[2][0])
            self.assertEqual(execute(env.argv("--accept-proposed"))[0], 64)
            self.assertEqual(execute(env.argv("--as-of", "2026-10-01T12:00:00+08:00"))[0], 64)
            code, out = execute(env.argv("--auth", "AUTH-T-CLEAN", "--accept-proposed", apply=False))
            self.assertTrue(out["tool_result"]["non_authoritative"])
            self.assertIn("proposed_version_non_authoritative", tokens(out))

    def test_other_task_env_clone_and_trigger(self):
        """V-L01-3, V-L01-8: a row owned by another task is other_task; env_clone / lease rows are never operated
        (operate_non_leased_resource); a row whose release_trigger has not fired is skipped without a token."""
        def mutate(w):
            rows = w["assignment"]["extensions"]["kos.resource-ledger"]["rows"]
            rows[0].update(owner="KOS-T-2/executor", owner_lane="KOS-T-2/executor")
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=mutate)
            code, out = execute(env.argv(triggers=("pr_merge",)))
            self.assertEqual(results(out)["RES-1"], ("skipped", "other_task"))
            self.assertEqual(results(out)["RES-2"], ("skipped", None))
            self.assertEqual(results(out)["RES-8"], ("skipped", None))
            code, out = execute(env.argv())
            self.assertEqual(results(out)["RES-8"], ("skipped", "operate_non_leased_resource"))
            self.assertTrue((env.task / "env" / "disk.img").exists())


class CommandTests(unittest.TestCase):
    def test_command_builders_carry_no_force_arguments(self):
        """V-L01-12: every command builder's output is free of force-type arguments (--force, -f, -D, -rf, +refspec ...);
        the runtime check refuses such a command with force_flags; every command executed by a full --apply is clean."""
        samples = {"cmd_worktree_remove": ("/m", "/w"), "cmd_branch_delete": ("/r", "b", "1" * 40), "cmd_is_ancestor": ("/r", "a", "b"),
                   "cmd_ls_tree": ("/r", "c", ["docs"]), "cmd_show": ("/r", "c", "p"), "cmd_fetch": ("/r", "origin", "main"),
                   "cmd_archive_tags": ("/r", "origin"), "cmd_rev_parse": ("/r", "x")}
        for builder in kc.BUILDERS:
            args = samples.get(builder.__name__, ("/r",))
            command = builder(*args)
            with self.subTest(builder=builder.__name__):
                self.assertEqual(kc.force_arguments(command), [])
                self.assertFalse(set(command) & {"--force", "-f", "-D", "-rf", "-fr", "--force-with-lease"})
        self.assertEqual(kc.force_arguments(["git", "push", "--force", "+main:main", "-D"]), ["--force", "+main:main", "-D"])
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            runner = FakeGit()
            execute(env.argv(), runner=runner)
            self.assertTrue(runner.commands)
            self.assertEqual([command for command in runner.commands if kc.force_arguments(command)], [])
            cleanup = kc.Cleanup(kc.parse_options(env.argv()), FakeProbes(), runner)
            self.assertEqual(cleanup.git(["git", "branch", "-D", "x"])[0], 126)
            self.assertEqual([item.token for item in cleanup.diagnostics], ["force_flags"])
        source = (ROOT / "scripts" / "kos_cleanup.py").read_text(encoding="utf-8")
        for literal in ('"--force"', '"-D"', '"-rf"', "'--force'"):
            self.assertNotIn(literal, source)

    def test_cli_usage_and_output(self):
        """V-L01-6, V-L01-9: the CLI prints deterministic JSON with a schema-valid tool_result; a missing --task-root or
        --records-root, a bad --as-of and an incomplete --apply are usage errors (64)."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            out = io.StringIO()
            code = kc.main(env.argv(apply=False), stdout=out)
            data = json.loads(out.getvalue())
            self.assertEqual(code, data["tool_result"]["exit_code"])
            self.assertEqual(out.getvalue().strip(), kw.dumps(data))
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(kc.main(["KOS-T-1", *ROOTS]), 64)
                self.assertEqual(kc.main(["KOS-T-1", "--task-root", str(env.task)]), 64)
                self.assertEqual(kc.main(env.argv("--as-of", "yesterday", apply=False)), 64)
                self.assertEqual(kc.main(["KOS-T-1", "--task-root", str(env.task), *ROOTS, "--apply"]), 64)


class ToolGuardTests(unittest.TestCase):
    def test_kos_cleanup_tool_guard(self):
        """V-L01-12, V-X-1: kos_cleanup.py is under the R2S3-01 / R2S3-02 tool guard (Architecture S4 R2S4-10): it uses no
        SUPERSEDED_FOR_TOOLS function through any import form, never names KOS3527 / remote_head_unverifiable, imports
        neither kos_ledger_check nor kos_plan_check; the S5 codes are appended in KOS35xx without collisions, every token
        literal it reports is in the code table, and every S5 blocking token exits 1 or 2."""
        source = (ROOT / "scripts" / "kos_cleanup.py").read_text(encoding="utf-8")
        self.assertEqual(tpc.superseded_uses(source), set())
        self.assertNotIn("KOS3527", source)
        self.assertNotIn("remote_head_unverifiable", source)
        tree = ast.parse(source)
        imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        imported |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        self.assertFalse(imported & {"kos_ledger_check", "kos_plan_check"})
        self.assertEqual(set(kw.S5_CODES), {"KOS3528", "KOS3529", "KOS3530", "KOS3531", "KOS3532", "KOS3533"})
        earlier = set(kw.CODES) - set(kw.S5_CODES)
        for code, (token, exit_code) in kw.S5_CODES.items():
            self.assertRegex(code, r"^KOS35[0-9]{2}$")
            self.assertEqual(kw.CODES[code], (token, exit_code))
            self.assertNotIn(code, earlier)
            self.assertEqual([other for other in earlier if kw.CODES[other][0] == token], [])
            self.assertIn(exit_code, (1, 2))
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and node.func.attr in ("stop", "add") and node.args and isinstance(node.args[0], ast.Constant)]
        literals = {node.args[0].value for node in calls if isinstance(node.args[0].value, str)}
        self.assertTrue(literals)
        self.assertEqual(sorted(literal for literal in literals if literal not in kw.TOKEN_TO_CODE), [])
        for token in kc.SKIP_TOKENS:
            self.assertIn(token, kw.TOKEN_TO_CODE)
        self.assertTrue(set(kw.CLEANUP_FLOOR) - {"merge", "release", "path_not_in_ledger", "erase_or_delete_base_device"} <= literals | {"force_flags"})


# --- FIX-1 (AUTH-KOS-WORKSPACE-001-R2-E1-FIX): appended tests -------------------------------------------------------------
# S6-Q-04 / R2S6-08: host-file-system independence. On overlay file systems (the R2 box /tmp and /workspace) a file and its
# directory can report different st_dev, which the real-tree device guard reads as a foreign mount (20 failures under
# TMPDIR on overlay). The injected probe reports one fixed st_dev for every path that a test does not map explicitly in
# ``devices``; the fd-based delete compares the same injected value. Real directory st_dev values are still used for the
# descendant walk inside the delete (directories share one device on overlay as well).
FIX1_FAKE_DEV = 0x7F1C
_FIX1_REAL_LSTAT = FakeProbes.lstat


def _fix1_hermetic_lstat(self, path):
    info = _FIX1_REAL_LSTAT(self, path)
    if path in self._devices:
        return info
    values = list(info[:10])
    values[2] = FIX1_FAKE_DEV
    return os.stat_result(values)


FakeProbes.lstat = _fix1_hermetic_lstat
FakeProbes.identity_dev = lambda self, info: FIX1_FAKE_DEV


def fix1_rows(w):
    return w["assignment"]["extensions"]["kos.resource-ledger"]["rows"]


def fix1_ext(w):
    return w["authorizations"][1]["extensions"]["kos.resource-ledger"]


class SequencedGit(FakeGit):
    """FakeGit whose answer for a needle can change with the number of times the needle was seen."""

    def __init__(self, answers=None, sequences=None):
        super().__init__(answers)
        self.sequences = sequences or {}
        self.seen = {}

    def __call__(self, command):
        joined = " ".join(command)
        for needle, answers in self.sequences.items():
            if needle in joined:
                index = self.seen.get(needle, 0)
                self.seen[needle] = index + 1
                if index < len(answers) and answers[index] is not None:
                    self.commands.append(list(command))
                    return answers[index]
        return super().__call__(command)


class CleanupFix1Tests(unittest.TestCase):
    def apply(self, env, probes=None, runner=None, before_delete=None, extra=()):
        return execute(env.argv(*extra), probes=probes, runner=runner, before_delete=before_delete)

    # S6-Q-04 / R2S6-08 ---------------------------------------------------------------------------------------------------
    def test_fix1_hermetic_device_numbers(self):
        """S6-Q-04, R2S6-08: FakeProbes reports one fixed st_dev unless a test maps the path, so the default apply result
        does not depend on the host file system (overlay / tmpfs / ext4)."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            probes = FakeProbes(devices={str(env.task / "cache" / "c.bin"): 4242})
            self.assertEqual(probes.lstat(str(env.task / "derived" / "a.txt")).st_dev, FIX1_FAKE_DEV)
            self.assertEqual(probes.lstat(str(env.task)).st_dev, FIX1_FAKE_DEV)
            self.assertEqual(probes.lstat(str(env.task / "cache" / "c.bin")).st_dev, 4242)
            code, out = execute(env.argv())
            self.assertEqual(results(out), EXPECTED_DEFAULT)

    # S5-Q-06 -------------------------------------------------------------------------------------------------------------
    def test_fix1_cleanup_script_is_executable(self):
        """S5-Q-06: scripts/kos_cleanup.py is executable (git mode 100755) like the other entry points."""
        self.assertTrue(os.access(ROOT / "scripts" / "kos_cleanup.py", os.X_OK))

    # R2S5-01 -------------------------------------------------------------------------------------------------------------
    def clone_env(self, tmp):
        def mutate(w):
            rows = fix1_rows(w)
            rows.append(dict(copy.deepcopy(rows[0]), res_id="RES-C", kind="clone", locator=str(Path(tmp).resolve() / "task" / "clone")))

        def auth(w):
            fix1_ext(w)["res_ids"].append("RES-C")
            _scope_of(w)["scope"] = _scope_of(w)["scope"].replace("RES-8", "RES-8, RES-C", 1)
        env = Env(tmp, mutate=mutate, auth_mutate=auth)
        clone = env.task / "clone"
        clone.mkdir()
        (clone / "f.txt").write_text("clone\n", encoding="utf-8")
        return env, str(clone)

    def clone_answers(self, clone):
        return {f"-C {clone} rev-parse --show-toplevel": (0, clone + "\n", ""),
                f"-C {clone} status --porcelain --untracked-files=all": (0, "", ""),
                f"-C {clone} status --porcelain --ignored": (0, "", ""),
                f"-C {clone} rev-list --branches HEAD --not --remotes": (0, "", ""),
                f"-C {clone} stash list": (0, "", ""),
                f"-C {clone} for-each-ref": (0, "", ""),
                f"-C {clone} submodule status --recursive": (0, "", "")}

    def test_fix1_clone_rows_require_clean_git_state(self):
        """R2S5-01: a clone row is deleted only when git proves it clean; uncommitted / untracked changes, unpushed commits
        and stash entries are dirty_worktree, ignored files are ignored_files_in_worktree, and a failed probe or a target
        that is not its own work-tree top level is tool_unavailable (fake git runner only)."""
        with tempfile.TemporaryDirectory() as tmp:
            env, clone = self.clone_env(tmp)
            clean = self.clone_answers(clone)
            status, ignored = f"-C {clone} status --porcelain --untracked-files=all", f"-C {clone} status --porcelain --ignored"
            unpushed, stash, top = f"-C {clone} rev-list --branches HEAD --not --remotes", f"-C {clone} stash list", f"-C {clone} rev-parse --show-toplevel"
            cases = [
                ({status: (0, " M f.txt\n", "")}, "dirty_worktree"),
                ({status: (0, "?? new\n", "")}, "dirty_worktree"),
                ({ignored: (0, "!! build/\n", "")}, "ignored_files_in_worktree"),
                ({unpushed: (0, "1" * 40 + "\n", "")}, "dirty_worktree"),
                ({stash: (0, "stash@{0}: WIP on main\n", "")}, "dirty_worktree"),
                ({status: (128, "", "fatal")}, "tool_unavailable"),
                ({ignored: (128, "", "fatal")}, "tool_unavailable"),
                ({unpushed: (128, "", "fatal")}, "tool_unavailable"),
                ({stash: (128, "", "fatal")}, "tool_unavailable"),
                ({top: (128, "", "fatal: not a git repository")}, "tool_unavailable"),
                ({top: (0, str(env.task) + "\n", "")}, "tool_unavailable"),
            ]
            for change, token in cases:
                with self.subTest(change=change):
                    code, out = self.apply(env, runner=FakeGit({**clean, **change}))
                    self.assertEqual(results(out)["RES-C"], ("release-failed", token))
                    self.assertTrue(os.path.exists(os.path.join(clone, "f.txt")))
            code, out = self.apply(env, runner=FakeGit(clean))
            self.assertEqual(results(out)["RES-C"], ("released", None))
            self.assertFalse(os.path.exists(clone))

    def test_b03_remote_and_submodule_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            env, clone = self.clone_env(tmp)
            child = os.path.join(clone, "nested")
            os.mkdir(child)
            oid = "a" * 40
            refs = f"-C {clone} for-each-ref"
            remote = f"-C {clone} remote"
            config = f"-C {clone} config --get-all remote.origin.fetch"
            lsremote = f"-C {clone} ls-remote --refs origin"
            subs = f"-C {clone} submodule status --recursive"
            childrefs = f"-C {child} for-each-ref"
            childtop = f"-C {child} rev-parse --show-toplevel"
            childcommits = f"-C {child} rev-list --branches HEAD --not --remotes"
            childstash = f"-C {child} stash list"
            spaced = os.path.join(clone, "nested dir")
            os.mkdir(spaced)
            decoy = os.path.join(clone, "sub")
            os.mkdir(decoy)
            clean = {**self.clone_answers(clone), refs: (0, f"refs/remotes/origin/main {oid}\n", ""),
                     remote: (0, "origin\n", ""), config: (0, "+refs/heads/*:refs/remotes/origin/*\n", ""),
                     lsremote: (0, f"{oid}\trefs/heads/main\n", ""),
                     subs: (0, f" {oid} nested (heads/main)\n", ""),
                     childtop: (0, child + "\n", ""), childrefs: (0, "", ""), childcommits: (0, "", ""),
                     childstash: (0, "", "")}
            cases = [({lsremote: (0, f"{'b' * 40}\trefs/heads/main\n", "")}, "dirty_worktree"),
                     ({lsremote: (1, "", "failed")}, "tool_unavailable"),
                     ({refs: (1, "", "failed")}, "tool_unavailable"),
                     ({subs: (1, "", "failed")}, "tool_unavailable"),
                     ({subs: (0, f"-{oid} nested\n", "")}, "tool_unavailable"),
                     ({subs: (0, f" {oid} sub (x) (heads/main)\n", ""),
                       f"-C {decoy} rev-parse --show-toplevel": (0, decoy + "\n", ""),
                       f"-C {decoy} for-each-ref": (0, "", ""),
                       f"-C {decoy} rev-list --branches HEAD --not --remotes": (0, "", ""),
                       f"-C {decoy} stash list": (0, "", "")}, "tool_unavailable"),
                     ({childcommits: (0, oid + "\n", "")}, "dirty_worktree"),
                     ({childcommits: (1, "", "failed")}, "tool_unavailable"),
                     ({childstash: (0, "stash@{0}: WIP\n", "")}, "dirty_worktree"),
                     ({childstash: (1, "", "failed")}, "tool_unavailable")]
            for change, token in cases:
                with self.subTest(change=change):
                    _, out = self.apply(env, runner=FakeGit({**clean, **change}))
                    self.assertEqual(results(out)["RES-C"], ("release-failed", token))
                    # A refusal must leave the clone on disk; release-failed alone does not show that.
                    self.assertTrue(os.path.isdir(clone))
            spaced_top = f"-C {spaced} rev-parse --show-toplevel"
            legal = {**clean, subs: (0, f" {oid} nested dir (heads/main)\n", ""),
                     spaced_top: (0, spaced + "\n", ""),
                     f"-C {spaced} for-each-ref": (0, "", ""),
                     f"-C {spaced} rev-list --branches HEAD --not --remotes": (0, "", ""),
                     f"-C {spaced} stash list": (0, "", "")}
            _, out = execute(env.argv(apply=False), probes=FakeProbes(), runner=FakeGit(legal))
            self.assertEqual(results(out)["RES-C"], ("would_release", None))
            _, out = self.apply(env, runner=FakeGit(clean))
            self.assertEqual(results(out)["RES-C"], ("released", None))

    def test_fix1_clone_without_git_answers_is_not_clean(self):
        """R2S5-01: a clone directory that is not a git work tree is never treated as clean (real git, no fake answers)."""
        with tempfile.TemporaryDirectory() as tmp:
            env, clone = self.clone_env(tmp)
            code, out = execute(env.argv(apply=False), probes=FakeProbes())
            self.assertEqual(results(out)["RES-C"], ("release-failed", "tool_unavailable"))

    # R2S5-02 -------------------------------------------------------------------------------------------------------------
    def test_fix1_host_and_task_root_bound_to_the_auth(self):
        """R2S5-02: with an AUTH, --host must be one of its hosts and --task-root must equal its future_rows.task_root_prefix;
        a mismatch is authorization_target_mismatch (exit 2), an AUTH without a task root is record_unreadable, and nothing
        is deleted; the operator parameters are echoed in bound_parameters (--trigger / --closeout are not bound)."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=lambda w: (
                fix1_ext(w).update(hosts=["elsewhere", "github.com"]),
                _scope_of(w).__setitem__("scope", _scope_of(w)["scope"].replace(HOST, "elsewhere", 1)),
            ))
            code, out = self.apply(env)
            self.assertEqual(code, 2)
            self.assertIn("authorization_target_mismatch", tokens(out))
            self.assertTrue((env.task / "derived").exists() and (env.task / "cache").exists())
            self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
            self.assertIs(out["bound_parameters"]["bound"]["host"], False)
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=lambda w: (
                fix1_ext(w)["future_rows"].update(task_root_prefix=str(Path(tmp).resolve() / "other")),
                _scope_of(w).__setitem__("scope", _scope_of(w)["scope"].replace(str(Path(tmp).resolve() / "task"), str(Path(tmp).resolve() / "other"), 1)),
            ))
            code, out = self.apply(env)
            self.assertEqual(code, 2)
            self.assertIn("authorization_target_mismatch", tokens(out))
            self.assertEqual({value for value in results(out).values() if value[0] == "released"}, set())
            self.assertTrue((env.task / "derived").exists() and (env.task / "cache").exists())
            self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
            code, out = execute(env.argv("--auth", "AUTH-T-CLEAN", apply=False), probes=FakeProbes())
            self.assertEqual(code, 2)
            self.assertNotIn("would_release", {value[0] for value in results(out).values()})
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=lambda w: fix1_ext(w).pop("future_rows"))
            code, out = self.apply(env)
            self.assertEqual(code, 2)
            self.assertIn("record_unreadable", tokens(out))
            self.assertTrue((env.task / "derived").exists())
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env)
            bound = out["bound_parameters"]
            self.assertEqual((bound["host"], bound["task_root"], bound["triggers"]), (HOST, str(env.task), ["assignment_close", "pr_merge"]))
            self.assertEqual(bound["bound"], {"host": True, "task_root": True, "triggers": "not_bound", "closeout": "not_bound"})
            self.assertEqual(results(out), EXPECTED_DEFAULT)

    # R2S5-09 -------------------------------------------------------------------------------------------------------------
    def test_fix1_replacement_after_last_check_is_inventory_changed(self):
        """R2S5-09: a directory replaced after the last lstat check (right before the descriptor-based delete) is detected on
        the opened descriptor: inventory_changed, and neither the original content nor the replacement is removed."""
        class SwapAtDelete(FakeProbes):
            def __init__(self, env, **kwargs):
                super().__init__(**kwargs)
                self.env = env

            def rmtree_safe(self):
                derived = self.env.task / "derived"
                if derived.exists() and not (self.env.base / "moved").exists():
                    derived.rename(self.env.base / "moved")
                    derived.mkdir()
                    (derived / "new.txt").write_text("new\n", encoding="utf-8")
                return True
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=SwapAtDelete(env))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "inventory_changed"))
            self.assertTrue((env.base / "moved" / "sub" / "b.txt").exists())
            self.assertTrue((env.task / "derived" / "new.txt").exists())

    def test_fix1_descriptor_delete_does_not_follow_inner_symlinks(self):
        """R2S5-09: the descriptor-based walk unlinks a symlink inside the target and never removes what it points to; a file
        whose identity differs is not unlinked."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            outside = env.base / "outside"
            outside.mkdir()
            (outside / "keep.txt").write_text("keep\n", encoding="utf-8")
            os.symlink(outside, env.task / "derived" / "sub" / "link")
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-1"], ("released", None))
            self.assertFalse((env.task / "derived").exists())
            self.assertTrue((outside / "keep.txt").exists())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "f.txt"
            path.write_text("x\n", encoding="utf-8")
            info = os.lstat(path)
            with self.assertRaises(kc.ChangedError):
                kc.Probes().remove_checked(str(path), (info.st_dev, info.st_ino + 1), False)
            self.assertTrue(path.exists())
            kc.Probes().remove_checked(str(path), (info.st_dev, info.st_ino), False)
            self.assertFalse(path.exists())

    def test_fix1_descriptor_walk_refuses_another_device(self):
        """R2S5-09: the descriptor walk never enters a directory on another device (a mount point reports the mounted root,
        so only the st_dev comparison sees it). The other device is simulated by patching os.open / os.lstat / os.fstat
        for one directory; nothing below it is removed."""
        import unittest.mock
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "target"
            (root / "sub").mkdir(parents=True)
            (root / "sub" / "f.txt").write_text("x\n", encoding="utf-8")
            info = os.lstat(root)
            real_open, real_lstat, real_fstat = os.open, os.lstat, os.fstat
            names = {}

            def fake_open(path, flags, mode=0o777, *, dir_fd=None):
                fd = real_open(path, flags, mode, dir_fd=dir_fd)
                names[fd] = path
                return fd

            def shifted(result):
                values = list(result[:10])
                values[2] += 1
                return os.stat_result(values)

            def fake_lstat(path, *, dir_fd=None):
                result = real_lstat(path, dir_fd=dir_fd)
                return shifted(result) if path == "sub" and dir_fd is not None else result

            def fake_fstat(fd):
                result = real_fstat(fd)
                return shifted(result) if names.get(fd) == "sub" else result
            with unittest.mock.patch.object(kc.os, "open", fake_open), unittest.mock.patch.object(kc.os, "lstat", fake_lstat), \
                    unittest.mock.patch.object(kc.os, "fstat", fake_fstat):
                with self.assertRaises(kc.ChangedError):
                    kc.Probes().remove_checked(str(root), (info.st_dev, info.st_ino), True)
            self.assertTrue((root / "sub" / "f.txt").exists())

    # S5-Q-02 -------------------------------------------------------------------------------------------------------------
    def test_fix1_branch_rechecked_right_before_update_ref(self):
        """S5-Q-02: a branch that becomes checked out (worktree list or HEAD) between the guards and update-ref -d is
        branch_checked_out, and a failed re-check is tool_unavailable; the branch is not deleted."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            later = (0, f"worktree {env.repo}\nHEAD {'1' * 40}\nbranch refs/heads/main\n\nworktree /x/wt\nHEAD {'2' * 40}\nbranch refs/heads/kos-t-1/merged\n", "")
            for sequences, token in (({f"-C {env.repo} worktree list": [None, later]}, "branch_checked_out"),
                                     ({f"-C {env.repo} symbolic-ref -q HEAD": [None, (0, "refs/heads/kos-t-1/merged\n", "")]}, "branch_checked_out"),
                                     ({f"-C {env.repo} worktree list": [None, (128, "", "fatal")]}, "tool_unavailable"),
                                     ({f"-C {env.repo} symbolic-ref -q HEAD": [None, (128, "", "fatal")]}, "tool_unavailable")):
                with self.subTest(token=token, sequences=sequences):
                    runner = SequencedGit(sequences=sequences)
                    code, out = self.apply(env, runner=runner)
                    self.assertEqual(results(out)["RES-6"], ("release-failed", token))
                    self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
                    self.assertFalse([command for command in runner.commands if "update-ref" in command])

    # S5-Q-05 -------------------------------------------------------------------------------------------------------------
    def test_b01_receipt_fields_are_required_and_checked(self):
        """B01: the receipt names one closed-set trigger, evidence whose sha256 matches the file, and a scope_hash.
        Anything else is refused (record_unreadable, exit 2) and the task tree is left byte-for-byte."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = execute(env.argv())
            self.assertEqual(code, 1)  # the base world's blocked rows; the receipt itself is valid
            evidence = out["receipt"]["evidence"]
            self.assertEqual(out["receipt"]["trigger"], "assignment_close")
            self.assertEqual(evidence["sha256"], hashlib.sha256((env.base / "trigger-evidence.txt").read_bytes()).hexdigest())
            self.assertEqual(evidence["path"], str(env.base / "trigger-evidence.txt"))
            self.assertEqual(out["receipt"]["scope_hash"], "ab" * 32)

        def refused(build, label, missing):
            with tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp)
                target = env.task / "derived"
                before = sorted(str(path.relative_to(env.task)) for path in target.rglob("*"))
                code, out = execute(build(env))
                self.assertEqual(code, 2, label)
                self.assertIsNone(out["receipt"], label)
                self.assertIn("record_unreadable", tokens(out), label)
                self.assertFalse(out["receipt_status"]["produced"], label)
                for name in missing:
                    self.assertIn(name, out["receipt_status"]["missing"], label)
                after = sorted(str(path.relative_to(env.task)) for path in target.rglob("*"))
                self.assertEqual(after, before, label)
                self.assertTrue(target.exists(), label)

        scope = "cd" * 32
        digest = "ab" * 32

        def with_flags(env, flags):
            return [*env.argv(receipt=False), *flags]

        refused(lambda env: with_flags(env, ["--receipt-trigger", "not-a-trigger", "--evidence", str(env.base / "missing"),
                                              "--evidence-sha256", digest, "--scope-hash", scope]),
                "trigger", ["trigger"])
        refused(lambda env: with_flags(env, ["--receipt-trigger", "assignment_close", "--scope-hash", scope]),
                "evidence-missing", ["evidence"])

        def mismatched(env):
            evidence = env.base / "evidence.txt"
            evidence.write_bytes(b"real-bytes\n")
            return with_flags(env, ["--receipt-trigger", "assignment_close", "--evidence", str(evidence),
                                     "--evidence-sha256", digest, "--scope-hash", scope])

        refused(mismatched, "evidence-mismatch", ["evidence"])
        refused(lambda env: with_flags(env, ["--receipt-trigger", "assignment_close", "--evidence", str(env.base / "missing"),
                                              "--evidence-sha256", digest, "--scope-hash", scope]),
                "evidence-unreadable", ["evidence"])
        refused(lambda env: with_flags(env, ["--receipt-trigger", "pr_merge", "--evidence", str(env.base / "missing"),
                                              "--evidence-sha256", digest]),
                "scope-missing", ["scope_hash"])

    def test_fix1_missing_receipt_is_reported(self):
        """S5-Q-05: an --apply run that produces no cleanup_receipt says so (receipt_status) and exits 2; a run with a receipt
        reports produced = true."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = execute(env.argv())
            self.assertEqual(out["receipt_status"], {"produced": True, "missing": [], "reason": ""})
            tlc.git(env.repo, "remote", "set-url", "origin", str(env.base / "missing.git"))
            code, out = execute(env.argv())
            self.assertEqual(code, 2)
            self.assertIsNone(out["receipt"])
            self.assertIs(out["receipt_status"]["produced"], False)
            self.assertIn("default_branch_commit", out["receipt_status"]["missing"])
            self.assertTrue(out["receipt_status"]["reason"])

    # S5-Q-01 surviving mutants -------------------------------------------------------------------------------------------
    def test_fix1_g3_apply_without_trigger_is_usage(self):
        """S5-Q-01 G3: --apply without any --trigger is a usage error (64) and deletes nothing."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(kc.main(env.argv(triggers=()), stdout=io.StringIO()), 64)
            self.assertTrue((env.task / "derived").exists())

    def test_fix1_g14_row_on_another_host(self):
        """S5-Q-01 G14: a snapshot row whose host is another AUTH host (not --host) is row_outside_snapshot_or_bounds."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=lambda w: fix1_rows(w)[0].update(host="other-host"),
                      auth_mutate=lambda w: (
                          fix1_ext(w)["hosts"].append("other-host"),
                          _scope_of(w).__setitem__("scope", _scope_of(w)["scope"].replace("github.com", "github.com and other-host", 1)),
                      ))
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-1"], ("skipped", "row_outside_snapshot_or_bounds"))
            self.assertTrue((env.task / "derived").exists())
            self.assertEqual(results(out)["RES-2"], ("released", None))

    def test_fix1_g16_future_rows_max_bytes(self):
        """S5-Q-01 G16: future rows within max_rows but over max_bytes are future_rows_bound_exceeded."""
        def future(w):
            rows = fix1_rows(w)
            rows.append(dict(copy.deepcopy(rows[1]), res_id="RES-F0", locator=f"{rows[1]['locator']}-0"))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=future, auth_mutate=lambda w: (
                fix1_ext(w)["future_rows"].update(max_bytes=4),
                _scope_of(w).__setitem__("scope", _scope_of(w)["scope"].replace("1048576", "4", 1)),
            ))
            (env.task / "cache-0").mkdir()
            (env.task / "cache-0" / "big.bin").write_text("x" * 64, encoding="utf-8")
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-F0"], ("release-failed", "future_rows_bound_exceeded"))
            self.assertTrue((env.task / "cache-0" / "big.bin").exists())

    def test_fix1_g17_future_row_equal_to_prefix(self):
        """S5-Q-01 G17: a future row whose locator is the task_root_prefix itself is not in the bounded class."""
        def future(w):
            rows = fix1_rows(w)
            rows.append(dict(copy.deepcopy(rows[1]), res_id="RES-F0", locator=os.path.dirname(rows[1]["locator"])))
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=future)
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-F0"], ("skipped", "row_outside_snapshot_or_bounds"))
            self.assertTrue((env.task / "keep" / "k.txt").exists())

    def test_fix1_w3_w5_w6_w9_worktree_probes(self):
        """S5-Q-01 W3, W5, W6, W9: `locked <reason>` is main_or_locked_worktree; a failed git status / status --ignored and a
        target that the worktree list does not show are tool_unavailable (fake git runner)."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            wt = str(env.task / "wt")

            def listing(target, extra=""):
                return (0, f"worktree /main/repo\nHEAD {'1' * 40}\nbranch refs/heads/main\n\nworktree {target}\nHEAD {'2' * 40}\n{extra}detached\n", "")
            clean = {"--untracked-files=all": (0, "", ""), "--ignored": (0, "", ""), f"-C {wt} worktree list": listing(wt)}
            cases = [
                ({f"-C {wt} worktree list": listing(wt, "locked kept for a reason\n")}, "main_or_locked_worktree"),
                ({"--untracked-files=all": (128, "", "fatal")}, "tool_unavailable"),
                ({"--ignored": (128, "", "fatal")}, "tool_unavailable"),
                ({f"-C {wt} worktree list": listing("/somewhere/else")}, "tool_unavailable"),
            ]
            for change, token in cases:
                with self.subTest(token=token, change=change):
                    code, out = execute(env.argv(apply=False), runner=FakeGit({**clean, **change}))
                    self.assertEqual(results(out)["RES-7"], ("release-failed", token))
            code, out = execute(env.argv(apply=False), runner=FakeGit(clean))
            self.assertEqual(results(out)["RES-7"], ("would_release", None))

    def test_fix1_b3_b4_b6_branch_probe_failures(self):
        """S5-Q-01 B3, B4, B6: a failed symbolic-ref, a failed worktree list in the branch guards and a merge-base error (rc
        128) are tool_unavailable; the branch is kept."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            for needle in (f"-C {env.repo} symbolic-ref -q HEAD", f"-C {env.repo} worktree list", "merge-base --is-ancestor"):
                with self.subTest(needle=needle):
                    runner = FakeGit({needle: (128, "", "fatal")})
                    code, out = self.apply(env, runner=runner)
                    self.assertEqual(results(out)["RES-6"], ("release-failed", "tool_unavailable"))
                    self.assertIn("kos-t-1/merged", tlc.git(env.repo, "branch", "--list"))
                    # the dry run has no delete-time re-check (S5-Q-02), so the inventory guard itself must refuse
                    code, out = execute(env.argv(apply=False), probes=FakeProbes(), runner=FakeGit({needle: (128, "", "fatal")}))
                    self.assertEqual(results(out)["RES-6"], ("release-failed", "tool_unavailable"))

    def test_fix1_b9_only_archive_tags_count(self):
        """S5-Q-01 B9: a pushed tag outside refs/tags/archive/ at the branch head does not make a squash-merged branch
        deletable; the probe asks for archive tags only."""
        squashed = lambda w: fix1_rows(w)[5].update(locator="refs/heads/kos-t-1/squashed")
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=squashed)
            tlc.git(env.repo, "tag", "release/kos-t-1/squashed", env.squashed)
            tlc.git(env.repo, "push", "-q", "origin", "refs/tags/release/kos-t-1/squashed")
            runner = FakeGit({"ls-remote": (0, f"{env.squashed}\trefs/tags/release/kos-t-1/squashed\n", "")})
            code, out = self.apply(env, runner=runner)
            self.assertEqual(results(out)["RES-6"], ("release-failed", "unmerged_or_unarchived_branch"))
            self.assertIn("kos-t-1/squashed", tlc.git(env.repo, "branch", "--list"))
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-6"], ("release-failed", "unmerged_or_unarchived_branch"))
            probes = [" ".join(command) for command in runner.commands if "ls-remote" in command]
            self.assertTrue(probes and all("refs/tags/archive/" in command for command in probes))

    def test_fix1_b10_dry_run_uses_the_remote_default_branch(self):
        """S5-Q-01 B10: the dry run judges ancestry against refs/remotes/origin/main, not the local main: a branch merged only
        into an unpushed local main is unmerged_or_unarchived_branch."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            (env.repo / "local-only").write_text("x\n", encoding="utf-8")
            tlc.git(env.repo, "add", "local-only")
            tlc.git(env.repo, "commit", "-q", "-m", "local only")
            tlc.git(env.repo, "update-ref", "refs/heads/kos-t-1/merged", tlc.git(env.repo, "rev-parse", "HEAD").strip())
            code, out = execute(env.argv(apply=False), probes=FakeProbes())
            self.assertEqual(results(out)["RES-6"], ("release-failed", "unmerged_or_unarchived_branch"))

    def test_fix1_d1_ctime_counts_as_a_write(self):
        """S5-Q-01 D1: a write is judged by max(mtime, ctime): back-dating mtime does not bypass recent_write_24h."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            old = (datetime.now(timezone.utc) - timedelta(days=3)).timestamp()
            for current, dirnames, filenames in os.walk(env.task / "derived"):
                for name in dirnames + filenames:
                    os.utime(os.path.join(current, name), (old, old))
            os.utime(env.task / "derived", (old, old))
            code, out = self.apply(env, probes=FakeProbes(now=datetime.now(timezone.utc) + timedelta(hours=1)))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "recent_write_24h"))
            self.assertTrue((env.task / "derived").exists())

    def test_fix1_d4_closeout_exemption_is_kind_limited(self):
        """S5-Q-01 D4: --closeout exempts only derived_data / cache; another ephemeral path kind written recently stays
        recent_write_24h."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, mutate=lambda w: fix1_rows(w)[0].update(kind="export"))
            now = datetime.now(timezone.utc) + timedelta(seconds=30)
            code, out = self.apply(env, probes=FakeProbes(now=now), extra=("--closeout",))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "recent_write_24h"))
            self.assertEqual(results(out)["RES-2"], ("released", None))
            self.assertTrue((env.task / "derived").exists())

    def test_fix1_d13_one_bad_mountinfo_line_voids_the_table(self):
        """S5-Q-01 D13: a mountinfo table with one malformed line among good ones is unparsable (None), not partially used."""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "self").mkdir()
            (Path(tmp) / "self" / "mountinfo").write_text("22 1 8:1 / / rw - ext4 /dev/sda1 rw\ngarbage line\n", encoding="utf-8")
            self.assertIsNone(kc.Probes(proc_root=tmp, platform="linux").fstype("/home/x"))

    def test_fix1_d14_symlink_into_the_root_is_refused(self):
        """S5-Q-01 D14: a target that is a symlink is refused even when it points inside the task root; the destination
        survives."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            inner = env.task / "inner"
            (env.task / "derived").rename(inner)
            os.symlink(inner, env.task / "derived")
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "symlink_or_root_escape"))
            self.assertTrue((inner / "sub" / "b.txt").exists())

    def test_fix1_d16_deep_mount_point(self):
        """S5-Q-01 D16: a mount point three levels below the target is virtual_or_foreign_mount (the whole tree is checked)."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            deep = env.task / "derived" / "sub" / "deeper" / "deepest"
            deep.mkdir(parents=True)
            code, out = self.apply(env, probes=FakeProbes(mounts={str(deep)}))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "virtual_or_foreign_mount"))
            self.assertTrue(deep.exists())

    def test_fix1_d19_orphan_scan_failure(self):
        """S5-Q-01 D19: a failed task-root scan for orphans is tool_unavailable, never an empty orphan list."""
        class Unscannable(FakeProbes):
            def __init__(self, root, **kwargs):
                super().__init__(**kwargs)
                self.root = root

            def scandir(self, path):
                if os.path.realpath(path) == self.root:
                    raise PermissionError("denied")
                return super().scandir(path)
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = execute(env.argv(apply=False), probes=Unscannable(str(env.task)))
            self.assertIn("tool_unavailable", [item["token"] for item in out["tool_result"]["diagnostics"] if item["path"] == str(env.task)])
            self.assertNotEqual(code, 0)



class CleanupFix2Tests(unittest.TestCase):
    """FIX-2 (AUTH-KOS-WORKSPACE-001-R2-FIX-2) section 2.3: the R2F1-02 parts that fit the existing tests (tag / notes
    commits, submodule status, GIT_* scrubbing) and the FIX1-Q-01 cleanup survivors QG16b, QB4c, QD1b, QD16c, QMNT2,
    QDEL1, QR8, QH6, QQ5 (FQ section 8). Fake git runner only for git-state cases; no worktree is created."""

    apply = CleanupFix1Tests.apply
    clone_env = CleanupFix1Tests.clone_env
    clone_answers = CleanupFix1Tests.clone_answers

    # R2F1-02 -------------------------------------------------------------------------------------------------------------
    def test_fix2_git_subprocesses_run_without_inherited_git_variables(self):
        """R2F1-02: an inherited GIT_DIR / GIT_WORK_TREE / GIT_INDEX_FILE / GIT_CONFIG_* never reaches a subprocess started by
        kos_cleanup.run (GIT_DIR injection case); other variables pass through."""
        from unittest import mock
        probe = [sys.executable, "-c", "import json, os; print(json.dumps(sorted(k for k in os.environ if k.startswith(('GIT_', 'KOS_FIX2_')))))"]
        injected = {"GIT_DIR": "/nonexistent/.git", "GIT_WORK_TREE": "/nonexistent", "GIT_INDEX_FILE": "/nonexistent/index",
                    "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.worktree", "GIT_CONFIG_VALUE_0": "/x", "KOS_FIX2_KEEP": "1"}
        with mock.patch.dict(os.environ, injected):
            self.assertFalse([key for key in kc.scrubbed_environment() if key.startswith("GIT_")])
            code, out, _err = kc.run(probe)
        self.assertEqual((code, json.loads(out)), (0, ["KOS_FIX2_KEEP"]))

    def test_fix2_unpushed_probe_counts_tag_and_notes_commits(self):
        """R2F1-02: the unpushed-commit probe of a clone also enumerates commits reachable only from tags, notes or other
        non-remote refs (refs/remotes/* and refs/stash excluded, the stash has its own probe): a commit reported by that
        probe is dirty_worktree and the clone is kept."""
        command = kc.cmd_unpushed("/r")
        self.assertEqual(command[command.index("rev-list"):],
                         ["rev-list", "--branches", "HEAD", "--not", "--remotes", "--not", "--exclude=refs/remotes/*", "--exclude=refs/stash", "--all"])
        with tempfile.TemporaryDirectory() as tmp:
            env, clone = self.clone_env(tmp)
            clean = self.clone_answers(clone)
            full = " ".join(kc.cmd_unpushed(clone))
            code, out = self.apply(env, runner=FakeGit({full: (0, "4" * 40 + "\n", ""), **clean}))
            self.assertEqual(results(out)["RES-C"], ("release-failed", "dirty_worktree"))
            self.assertTrue(os.path.exists(os.path.join(clone, "f.txt")))
            runner = FakeGit(clean)
            code, out = self.apply(env, runner=runner)
            self.assertIn(kc.cmd_unpushed(clone), runner.commands)
            self.assertEqual(results(out)["RES-C"], ("released", None))

    def test_fix2_status_probes_do_not_ignore_submodules(self):
        """R2F1-02 (submodule part): both git status probes of clone and worktree rows run with --ignore-submodules=none, so a
        submodule with modified or untracked content (reported as ` M sub`) is dirty_worktree whatever the repository's
        diff.ignoreSubmodules / submodule.<name>.ignore says."""
        self.assertIn("--ignore-submodules=none", kc.cmd_status("/r"))
        self.assertIn("--ignore-submodules=none", kc.cmd_status_ignored("/r"))
        with tempfile.TemporaryDirectory() as tmp:
            env, clone = self.clone_env(tmp)
            runner = FakeGit({" ".join(kc.cmd_status(clone)): (0, " M sub\n", ""), **self.clone_answers(clone)})
            code, out = self.apply(env, runner=runner)
            self.assertEqual(results(out)["RES-C"], ("release-failed", "dirty_worktree"))
            self.assertIn(kc.cmd_status(clone), runner.commands)

    # FIX1-Q-01 cleanup survivors -------------------------------------------------------------------------------------------
    def test_fix2_qg16b_max_bytes_boundary(self):
        """QG16b: the future-row byte bound is exact: a total equal to max_bytes is released, one byte more is
        future_rows_bound_exceeded and the row is kept."""
        def future(w):
            rows = fix1_rows(w)
            rows.append(dict(copy.deepcopy(rows[1]), res_id="RES-F0", locator=f"{rows[1]['locator']}-0"))
        for slack, expected in ((0, ("released", None)), (-1, ("release-failed", "future_rows_bound_exceeded"))):
            with self.subTest(slack=slack), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp, mutate=future)
                target = env.task / "cache-0"
                target.mkdir()
                (target / "data.bin").write_text("x" * 37, encoding="utf-8")
                total = sum(info.st_size for _path, info in kc.tree_entries(FakeProbes(), str(target)))
                ext = env.world["authorizations"][1]["extensions"]["kos.resource-ledger"]
                ext["future_rows"]["max_bytes"] = total + slack
                # The bound is part of the AUTH scope. Changing it without restating it is a scope mismatch, not this case.
                scope = _scope_of(env.world)
                scope["scope"] = scope["scope"].replace("1048576", str(total + slack), 1)
                env.write_records()
                env.commit("max_bytes")
                tlc.git(env.repo, "push", "-q", "origin", "main")
                code, out = self.apply(env)
                self.assertEqual(results(out)["RES-F0"], expected)
                self.assertEqual(target.exists(), expected[0] != "released")

    def test_fix2_qb4c_branch_checked_out_in_a_later_worktree_in_the_dry_run(self):
        """QB4c: the dry-run plan reads every block of `git worktree list`: a branch checked out in the second (or a later)
        worktree is branch_checked_out, never would_release."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            listing = (0, f"worktree {env.repo}\nHEAD {'1' * 40}\nbranch refs/heads/main\n\nworktree /x/a\nHEAD {'2' * 40}\ndetached\n\n"
                          f"worktree /x/b\nHEAD {'3' * 40}\nbranch refs/heads/kos-t-1/merged\n", "")
            code, out = execute(env.argv(apply=False), probes=FakeProbes(), runner=FakeGit({f"-C {env.repo} worktree list": listing}))
            self.assertEqual(results(out)["RES-6"], ("release-failed", "branch_checked_out"))
            code, out = execute(env.argv(apply=False), probes=FakeProbes())
            self.assertEqual(results(out)["RES-6"], ("would_release", None))

    def test_fix2_qd1b_future_ctime_is_clock_skew(self):
        """QD1b: a ctime later than now + 300 s is clock_skew even when every mtime is old."""
        class FutureCtime(FakeProbes):
            def __init__(self, target, **kwargs):
                super().__init__(**kwargs)
                self.target = target

            def lstat(self, path):
                info = super().lstat(path)
                if path == self.target:
                    values = list(info[:10])
                    values[9] = int(self.now().timestamp()) + 1000
                    return os.stat_result(values)
                return info
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            target = str(env.task / "derived" / "a.txt")
            code, out = self.apply(env, probes=FutureCtime(target))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "clock_skew"))
            self.assertTrue(os.path.exists(target))

    def test_fix2_qd16c_whole_tree_is_walked(self):
        """QD16c: the inventory walks the whole tree: an entry six levels below the target on another device is
        virtual_or_foreign_mount."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            deep = env.task / "derived" / "l1" / "l2" / "l3" / "l4" / "l5"
            deep.mkdir(parents=True)
            (deep / "f.bin").write_text("x", encoding="utf-8")
            self.assertEqual(len([p for p, _info in kc.tree_entries(FakeProbes(), str(env.task / "derived")) if p.startswith(str(deep))]), 2)
            code, out = self.apply(env, probes=FakeProbes(devices={str(deep / "f.bin"): 4242}))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "virtual_or_foreign_mount"))
            self.assertTrue((deep / "f.bin").exists())

    def test_fix2_qmnt2_device_baseline_is_the_root(self):
        """QMNT2: the device baseline is the task / provider root, not the target: a target that is itself on another device
        (a bind-mounted directory whose descendants share its device) is virtual_or_foreign_mount."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            target = env.task / "derived"
            paths = [str(target)] + [os.path.join(current, name) for current, dirs, files in os.walk(target) for name in dirs + files]
            code, out = self.apply(env, probes=FakeProbes(devices={path: 4242 for path in paths}))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "virtual_or_foreign_mount"))
            self.assertTrue(target.exists())

    def test_fix2_qdel1_worktree_identity_rechecked_before_worktree_remove(self):
        """QDEL1: a worktree directory replaced between inventory and delete is inventory_changed and `git worktree remove`
        is never run (fake git runner; no worktree is created)."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            wt = str(env.task / "wt")
            listing = (0, f"worktree /main/repo\nHEAD {'1' * 40}\nbranch refs/heads/main\n\nworktree {wt}\nHEAD {'2' * 40}\ndetached\n", "")
            runner = FakeGit({"--untracked-files=all": (0, "", ""), "--ignored": (0, "", ""), f"-C {wt} worktree list": listing,
                              "worktree remove": (0, "", "")})

            def swap():
                os.rename(wt, wt + "-old")
                os.mkdir(wt)
            code, out = self.apply(env, runner=runner, before_delete=swap)
            self.assertEqual(results(out)["RES-7"], ("release-failed", "inventory_changed"))
            self.assertFalse([command for command in runner.commands if "remove" in command])

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "needs /proc/self/fd to map a descriptor to its path")
    def test_fix2_qr8_child_identity_checked_after_open(self):
        """QR8: the fd-based delete compares each opened sub-directory with the entry it inspected; a sub-directory whose
        opened identity differs raises ChangedError and its content survives."""
        from unittest import mock
        real_fstat = os.fstat
        with tempfile.TemporaryDirectory() as tmp:
            top = Path(tmp) / "t"
            (top / "a").mkdir(parents=True)
            (top / "a" / "f.txt").write_text("keep\n", encoding="utf-8")
            info = os.lstat(top)

            def fake_fstat(fd):
                result = real_fstat(fd)
                if os.readlink(f"/proc/self/fd/{fd}").endswith(os.sep + "a"):
                    values = list(result[:10])
                    values[1] = result.st_ino + 1
                    return os.stat_result(values)
                return result
            with mock.patch.object(kc.os, "fstat", fake_fstat):
                with self.assertRaises(kc.ChangedError):
                    kc.Probes().remove_checked(str(top), (info.st_dev, info.st_ino), True)
            self.assertTrue((top / "a" / "f.txt").exists())

    def test_fix2_qh6_task_root_must_equal_the_prefix(self):
        """QH6: --task-root must equal the AUTH task_root_prefix; a task root below the prefix (prefix match) is
        authorization_target_mismatch (exit 2) and nothing is deleted."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=lambda w: (
                fix1_ext(w)["future_rows"].update(task_root_prefix=str(Path(tmp).resolve())),
                _scope_of(w).__setitem__("scope", _scope_of(w)["scope"].replace(str(Path(tmp).resolve() / "task"), str(Path(tmp).resolve()), 1)),
            ))
            code, out = self.apply(env)
            self.assertEqual(code, 2)
            self.assertIn("authorization_target_mismatch", tokens(out))
            self.assertIs(out["bound_parameters"]["bound"]["task_root"], False)
            self.assertTrue((env.task / "derived").exists() and (env.task / "cache").exists())

    def test_fix2_qq5_receipt_status_names_exactly_what_is_missing(self):
        """QQ5: receipt_status.missing lists exactly the receipt inputs that were not established, in order: all three when
        the fetch fails; snapshot_sha256 and a01_chain when the AUTH does not resolve."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, extra=("--auth", "AUTH-T-NONE"))
            self.assertEqual(code, 2)
            self.assertEqual(out["receipt_status"]["missing"], ["snapshot_sha256", "a01_chain"])
            self.assertEqual(out["receipt_status"]["reason"], "no cleanup_receipt: snapshot_sha256, a01_chain not established")
            tlc.git(env.repo, "remote", "set-url", "origin", str(env.base / "missing.git"))
            code, out = self.apply(env)
            self.assertEqual(code, 2)
            self.assertEqual(out["receipt_status"]["missing"], ["default_branch_commit", "snapshot_sha256", "a01_chain"])


class RecordingProbes(FakeProbes):
    """Interpose every delete entry point. These tests must not unlink or rmdir anything, even under tmp."""

    def __init__(self):
        super().__init__()
        self.removed = []

    def remove_checked(self, path, identity, is_dir):
        self.removed.append(("remove_checked", path))

    def remove_file(self, path):
        self.removed.append(("remove_file", path))

    def remove_tree(self, path):
        self.removed.append(("remove_tree", path))


def _scope_of(world):
    return world["authorizations"][1]["authorization"]


class ScopeExtensionTests(unittest.TestCase):
    def test_scope_res_id_mismatch_refuses_and_records_no_delete(self):
        """The extension may grant RES-B only when the scope whitelist names RES-B. A scope that names only RES-A is exit 2 and no probe delete runs."""
        def auth_mutate(w):
            ext = w["authorizations"][1]["extensions"]["kos.resource-ledger"]
            ext["res_ids"] = ["RES-1"]
            _scope_of(w)["scope"] = f"KOS-T-1 resource ledger rows RES-A only on host {HOST} and github.com"

        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=auth_mutate)
            probes = RecordingProbes()
            code, out = execute(env.argv(), probes=probes)
            self.assertEqual(code, 2)
            self.assertIn("authorization_scope_mismatch", tokens(out))
            self.assertEqual(out["executed_rows"], [])
            self.assertEqual(probes.removed, [])
            self.assertTrue((env.task / "derived").exists())

    def test_substring_res_id_does_not_grant_a_longer_id(self):
        """``RES-1`` inside the scope must not authorize ``RES-10``, and ``XRES-1`` must not count as ``RES-1``."""
        def auth_mutate(w):
            ext = w["authorizations"][1]["extensions"]["kos.resource-ledger"]
            ext["res_ids"] = ["RES-10"]
            _scope_of(w)["scope"] = f"KOS-T-1 resource ledger rows RES-1, XRES-1 on host {HOST} and github.com"

        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=auth_mutate)
            probes = RecordingProbes()
            code, out = execute(env.argv(), probes=probes)
            self.assertEqual(code, 2)
            self.assertIn("authorization_scope_mismatch", tokens(out))
            self.assertEqual(probes.removed, [])

    def test_matching_scope_reports_no_mismatch(self):
        """A scope that restates the extension's checkable fields is not a mismatch. This does not run cleanup, so nothing is deleted."""
        ext = {
            "hosts": [HOST, "github.com"],
            "snapshot_sha256": "ab" * 32,
            "res_ids": ["RES-1"],
            "future_rows": {
                "kinds": ["derived_data", "cache"],
                "retention": "ephemeral",
                "task_root_prefix": "/tmp/task",
                "max_rows": 3,
                "max_bytes": 1048576,
            },
        }
        scope = (
            f"KOS-T-1 resource ledger rows RES-1 on host {HOST} and github.com, snapshot {'ab' * 32}, plus future rows of kind "
            "derived_data or cache, retention ephemeral, under task root /tmp/task, at most 3 rows and 1048576 bytes"
        )
        self.assertEqual(kc.scope_extension_mismatches(scope, kc.scope_tokens(scope), ext), [])

    def test_scope_that_names_no_resource_id_does_not_grant_the_extension(self):
        """The reproduced hole: a scope that never names RES-B must not let extension res_ids=[RES-B] through."""
        def auth_mutate(w):
            ext = w["authorizations"][1]["extensions"]["kos.resource-ledger"]
            ext["res_ids"] = ["RES-B"]
            _scope_of(w)["scope"] = f"KOS-T-1 cleanup on host {HOST} and github.com"

        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp, auth_mutate=auth_mutate)
            probes = RecordingProbes()
            code, out = execute(env.argv(), probes=probes)
            self.assertEqual(code, 2)
            self.assertIn("authorization_scope_mismatch", tokens(out))
            self.assertEqual(out["executed_rows"], [])
            self.assertEqual(probes.removed, [])
            self.assertTrue((env.task / "derived").exists())


class RealIdentityProbes(FakeProbes):
    """Real file identities with the fixture's stable clock and host answers."""

    def lstat(self, path):
        return os.lstat(path)

    # Undo the module-level hermetic-dev patch: identity comparisons must use the same real device the fd path sees.
    def identity_dev(self, info):
        return info.st_dev


# B04 / R2S5-09: make the residual pre-delete identity window observable without claiming atomicity.
class B04IdentityWindowTests(unittest.TestCase):
    def apply(self, env, probes=None, before_delete=None):
        # Use real file identities, stable clock, and synthetic host answers.
        # --closeout only exempts ephemeral rows from the 24h guard; identity guards and the apply ban are untouched.
        return execute(env.argv("--closeout"), probes=probes or RealIdentityProbes(), before_delete=before_delete)

    @staticmethod
    def only_derived_env(tmp):
        """Keep one real path row, with the AUTH snapshot and scope adjusted through the normal Env constructors."""
        def mutate(w):
            rows = w["assignment"]["extensions"]["kos.resource-ledger"]["rows"]
            rows[:] = [row for row in rows if row["res_id"] == "RES-1"]

        def auth(w):
            for item in w["authorizations"]:
                ext = item.get("extensions", {}).get("kos.resource-ledger")
                if ext is not None:
                    ext["res_ids"] = ["RES-1"]
            # scope must list RES-1 for the snapshot check; swap a different RES-8 reference if present.
            scope_text = _scope_of(w)["scope"]
            if "RES-8" in scope_text:
                _scope_of(w)["scope"] = scope_text.replace("RES-8", "RES-1")

        return Env(tmp, mutate=mutate, auth_mutate=auth)

    @staticmethod
    def only_bundle_env(tmp):
        """Keep the single real file row RES-9, with the AUTH snapshot and scope adjusted through Env constructors."""
        def mutate(w):
            rows = w["assignment"]["extensions"]["kos.resource-ledger"]["rows"]
            rows[:] = [row for row in rows if row["res_id"] == "RES-9"]

        def auth(w):
            for item in w["authorizations"]:
                ext = item.get("extensions", {}).get("kos.resource-ledger")
                if ext is not None:
                    ext["res_ids"] = ["RES-9"]
            # scope must list RES-9 for the snapshot check; swap the RES-8 reference, keeping every other token.
            scope_text = _scope_of(w)["scope"]
            if "RES-8" in scope_text:
                _scope_of(w)["scope"] = scope_text.replace("RES-8", "RES-9")

        return Env(tmp, mutate=mutate, auth_mutate=auth)

    @staticmethod
    def identity_rows(out):
        return {row["res_id"]: row.get("identity_check") for row in out["executed_rows"]}

    def test_b04_matched_check_is_recorded_before_path_deletion(self):
        """A matched delete-time lstat is recorded in executed_rows and the receipt; the real target is then removed."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            target = (env.task / "derived").resolve()
            expected = os.lstat(target)
            code, out = self.apply(env)
            self.assertEqual(code, 1)
            self.assertEqual(results(out)["RES-1"], ("released", None))
            self.assertEqual(results(out)["RES-7"], ("release-failed", "tool_unavailable"))  # No real registered worktree.
            self.assertFalse(target.exists())
            observation = {
                "check": "pre_delete_lstat", "result": "matched",
                "identity": {"st_dev": expected.st_dev, "st_ino": expected.st_ino},
            }
            self.assertEqual(self.identity_rows(out)["RES-1"], observation)
            self.assertEqual(out["receipt"]["rows"][0]["identity_check"], observation)
            self.assertNotIn("identity_check", out["receipt"]["rows"][5])  # RES-6 is a SHA-checked branch row.

    def test_b04_identity_mismatch_refuses_and_writes_no_check_record(self):
        """A replacement before the delete-time lstat is still caught; no matched observation is invented and the receipt survives."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)

            def swap():
                path = env.task / "derived"
                replacement = env.base / "replacement"
                path.rename(replacement)
                path.mkdir()
                (path / "substitute.txt").write_text("substitute\n", encoding="utf-8")

            code, out = self.apply(env, before_delete=swap)
            self.assertEqual(code, 1)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "inventory_changed"))
            self.assertTrue((env.task / "derived" / "substitute.txt").exists())
            self.assertIsNone(self.identity_rows(out)["RES-1"])
            self.assertNotIn("identity_check", out["receipt"]["rows"][0])
            self.assertEqual(out["receipt"]["rows"][0]["token"], "inventory_changed")

    def test_b04_unrecordable_identity_check_refuses_before_any_path_unlink(self):
        """If recording refuses (here an injected I/O failure), the row is record_unreadable and its target survives."""
        class RefusingRecorder(RealIdentityProbes):
            def record_identity_check(self, item, observation):
                raise OSError("injected identity-record failure")

        with tempfile.TemporaryDirectory() as tmp:
            env = self.only_derived_env(tmp)
            code, out = self.apply(env, probes=RefusingRecorder())
            self.assertEqual(code, 2)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "record_unreadable"))
            self.assertTrue((env.task / "derived").exists())  # Nothing was deleted.
            self.assertEqual(self.identity_rows(out)["RES-1"], None)
            self.assertEqual(out["receipt"]["rows"][0]["token"], "record_unreadable")

    def test_b04_final_check_to_unlink_is_the_pinned_residual_window(self):
        """Pin the real file window: replacement after remove_checked's last lstat but before unlink is NOT re-checked.
        The substitute is removed, while the receipt retains the earlier observed identity for attribution."""
        class SwapBetweenCheckAndUnlink(RealIdentityProbes):
            def remove_checked(self, path, identity, is_dir, before_unlink=None, before_rmdir=None):
                def swap():
                    replacement = Path(path).with_name("held-original")
                    os.rename(path, replacement)
                    Path(path).write_text("replacement after final identity check\n", encoding="utf-8")
                return super().remove_checked(path, identity, is_dir, before_unlink=swap)

        with tempfile.TemporaryDirectory() as tmp:
            env = self.only_bundle_env(tmp)
            target = env.task / "bundle.tar"
            expected = os.lstat(target)
            code, out = self.apply(env, probes=SwapBetweenCheckAndUnlink())
            self.assertEqual(code, 0)
            self.assertFalse(target.exists())
            # The substitute is unregistered content, so the run also reports it as an orphan (info only);
            # the held original keeps the earlier bytes for attribution.
            self.assertEqual((env.task / "held-original").read_text(encoding="utf-8"), "tar\n")
            self.assertEqual(self.identity_rows(out)["RES-9"]["identity"], {"st_dev": expected.st_dev, "st_ino": expected.st_ino})

    def test_b04_swap_before_final_check_is_detected(self):
        """The boundary of that window: a replacement visible to remove_checked's final lstat is refused."""
        class SwapBeforeFinalCheck(RealIdentityProbes):
            def remove_checked(self, path, identity, is_dir, before_unlink=None, before_rmdir=None):
                replacement = Path(path).with_name("held-original")
                os.rename(path, replacement)
                Path(path).write_text("replacement before final identity check\n", encoding="utf-8")
                return super().remove_checked(path, identity, is_dir)

        with tempfile.TemporaryDirectory() as tmp:
            env = self.only_bundle_env(tmp)
            code, out = self.apply(env, probes=SwapBeforeFinalCheck())
            self.assertEqual(code, 1)
            self.assertEqual(results(out)["RES-9"], ("release-failed", "inventory_changed"))
            self.assertTrue((env.task / "bundle.tar").exists())
            # The recorded observation is the earlier, matched lstat; it is not a claim about the final failed check.
            self.assertEqual(self.identity_rows(out)["RES-9"]["result"], "matched")

    def test_b04_final_check_to_rmdir_is_the_pinned_residual_window(self):
        """Pin the real directory window: a replacement after the opened-directory fstat but before rmdir is NOT
        re-checked. ``rmdir`` only removes an empty directory, so an empty substitute is deleted and the receipt
        retains the earlier observed identity."""
        class SwapBetweenCheckAndRmdir(RealIdentityProbes):
            def remove_checked(self, path, identity, is_dir, before_unlink=None, before_rmdir=None):
                def swap():
                    # The original has already been emptied through the descriptor; replace it with a new empty dir.
                    replacement = Path(path).with_name("held-original-dir")
                    os.rename(path, replacement)
                    os.mkdir(path)
                return super().remove_checked(path, identity, is_dir, before_rmdir=swap)

        with tempfile.TemporaryDirectory() as tmp:
            env = self.only_derived_env(tmp)
            target = env.task / "derived"
            expected = os.lstat(target)
            code, out = self.apply(env, probes=SwapBetweenCheckAndRmdir())
            self.assertEqual(code, 0)
            self.assertFalse(target.exists())  # The empty substitute was removed by rmdir.
            self.assertTrue((env.task / "held-original-dir").is_dir())
            self.assertEqual(self.identity_rows(out)["RES-1"]["identity"], {"st_dev": expected.st_dev, "st_ino": expected.st_ino})


class B16ToolUnavailablePrefixTests(GuardTests):
    """B16: tool_unavailable (KOS3517, exit 1) shares its exit code with every other blocked token, so
    callers distinguish it by the documented message prefix ``probe unavailable: `` (contract-registry
    KOS3517 row; the PREFIX_* form mirrors the B09 lease_file_invalid prefixes). The prefix is a
    documented contract interface: every emission carries it, no other token's message does, and the
    exit code itself is unchanged (FIX-2 evaluation stands)."""

    PREFIX = kw.PREFIX_TOOL_UNAVAILABLE

    def messages_of(self, out):
        return [item["message"] for item in out["tool_result"]["diagnostics"] if item["token"] == "tool_unavailable"]

    def test_tool_unavailable_messages_carry_the_documented_prefix(self):
        """The four probe-unavailable guard paths (fstype missing, holder probe failed, partial visibility,
        git missing) each emit tool_unavailable whose message starts with the documented prefix."""
        cases = [FakeProbes(fstype=None), FakeProbes(holders=(None, "global")), FakeProbes(holders=([], "partial"))]
        for probes in cases:
            with self.subTest(probes=vars(probes)), tempfile.TemporaryDirectory() as tmp:
                env = Env(tmp)
                code, out = self.apply(env, probes=probes)
                self.assertEqual(results(out)["RES-1"], ("release-failed", "tool_unavailable"))
                messages = self.messages_of(out)
                self.assertTrue(messages, "expected at least one tool_unavailable diagnostic")
                for message in messages:
                    self.assertTrue(message.startswith(self.PREFIX), f"{message!r} does not start with {self.PREFIX!r}")
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            runner = FakeGit({" status ": (127, "", "git: not found")})
            code, out = self.apply(env, runner=runner)
            self.assertEqual(results(out)["RES-7"], ("release-failed", "tool_unavailable"))
            for message in self.messages_of(out):
                self.assertTrue(message.startswith(self.PREFIX), f"{message!r} does not start with {self.PREFIX!r}")

    def test_other_exit_1_tokens_do_not_carry_the_prefix(self):
        """Blocking tokens that are not tool_unavailable (recent_write_24h, clock_skew, open_files,
        target_absent) keep their prose messages without the prefix. Per-diagnostic filter: the default
        world legitimately emits a prefixed tool_unavailable on RES-7, so only non-tool_unavailable
        diagnostics are checked here."""
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            now = datetime.now(timezone.utc) + timedelta(seconds=30)
            code, out = self.apply(env, probes=FakeProbes(now=now))
            self.assertEqual(code, 1)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "recent_write_24h"))
            for item in out["tool_result"]["diagnostics"]:
                if item["token"] != "tool_unavailable":
                    self.assertFalse(item["message"].startswith(self.PREFIX), f"unexpected prefix on {item['message']!r}")
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            code, out = self.apply(env, probes=FakeProbes(now=datetime.now(timezone.utc) - timedelta(days=1)))
            self.assertEqual(results(out)["RES-1"], ("release-failed", "clock_skew"))
            for item in out["tool_result"]["diagnostics"]:
                if item["token"] != "tool_unavailable":
                    self.assertFalse(item["message"].startswith(self.PREFIX), f"unexpected prefix on {item['message']!r}")
        # target_absent (exit 1): run apply, then run again after RES-1 is gone.
        with tempfile.TemporaryDirectory() as tmp:
            env = Env(tmp)
            self.apply(env)  # first run deletes RES-1
            code, out = self.apply(env)
            self.assertEqual(results(out)["RES-1"], ("release-failed", "target_absent"))
            self.assertEqual(code, 1)
            for item in out["tool_result"]["diagnostics"]:
                if item["token"] != "tool_unavailable":
                    self.assertFalse(item["message"].startswith(self.PREFIX), f"unexpected prefix on {item['message']!r}")

    def test_exit_code_unchanged_and_prefix_is_documented_constant(self):
        """KOS3517 keeps exit code 1 (FIX-2 evaluation), the constant equals the documented string,
        and the registry row declares the prefix verbatim."""
        self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["tool_unavailable"]][1], 1)
        self.assertEqual(self.PREFIX, "probe unavailable: ")
        registry = (ROOT / "ops" / "contract-registry.md").read_text(encoding="utf-8")
        row = next(line for line in registry.splitlines() if line.startswith("| KOS3517 |"))
        self.assertIn("`probe unavailable:`", row)
        self.assertIn("B16", row)

    def test_documented_prefix_set_is_complete_over_all_emission_paths(self):
        """AST guard: every tool_unavailable emission in kos_cleanup.py and kos_ledger_check.py builds
        its message from kw.PREFIX_TOOL_UNAVAILABLE. Covers .stop(token, message), .add(token, path,
        message), and .diag(token, path, message=). Count is locked at 44 (42 cleanup + 2 ledger)."""
        documented = "PREFIX_TOOL_UNAVAILABLE"

        def is_prefixed(message_node):
            m = message_node
            while isinstance(m, ast.BinOp) and isinstance(m.op, ast.Add):
                if isinstance(m.left, ast.Attribute) and m.left.attr == documented:
                    return True
                m = m.right
            return False

        total = 0
        for module in ("kos_cleanup.py", "kos_ledger_check.py"):
            source = (ROOT / "scripts" / module).read_text(encoding="utf-8")
            for node in ast.walk(ast.parse(source)):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
                    continue
                attr = node.func.attr
                if attr not in ("stop", "add", "diag"):
                    continue
                if not node.args:
                    continue
                token_node = node.args[0]
                if not (isinstance(token_node, ast.Constant) and token_node.value == "tool_unavailable"):
                    continue
                # Determine message node: keyword first, then positional.
                # .stop(token, message) -> args[1]
                # .add(token, path, message) -> args[2]
                # .diag(token, path, message=...) -> keyword "message"
                message_node = next((k.value for k in node.keywords if k.arg == "message"), None)
                if message_node is None:
                    pos = 1 if attr == "stop" else 2
                    message_node = node.args[pos] if len(node.args) > pos else None
                if message_node is None:
                    continue
                total += 1
                self.assertTrue(is_prefixed(message_node),
                                f"{module}:{node.lineno} tool_unavailable message not built from {documented}")
        self.assertEqual(total, 44, f"expected 44 prefixed emission sites, found {total}")


if __name__ == "__main__":
    unittest.main()

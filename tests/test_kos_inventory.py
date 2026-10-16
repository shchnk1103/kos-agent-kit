"""KOS-WORKSPACE-002 W1 S1: kos-inventory (scripts/kos_inventory.py), the read-only workspace inventory.

V rows (phase doc docs/design/kos-workspace-002-phase-W1.md section 5): V-W1-1..10, listed under ``w1_steps.S1`` in
tests/fixtures/kos_workspace_vrows.json. Every test method names the V-ID(s) it covers in its docstring.

Fixtures are temporary directories: the kos-cleanup world (tests/fixtures/kos_cleanup_world.json, through
``test_kos_cleanup.Env``) gives the task root, a git repository with the records and a bare ``origin``; a second
Assignment (``KOS-T-9``) owns rows outside the task. No test runs ``git worktree add``: the linked, locked and prunable
worktrees are hand-built ``.git/worktrees/<name>/`` directories (``gitdir``, ``HEAD``, ``commondir``, ``locked``) and are
read by the real ``git worktree list --porcelain``. Hosting answers are ``--observations`` (offline) or a fake
``gh api --include`` runner (no network).

Audit scope (findings Q-04): ``sys.addaudithook`` cannot be removed (PEP 578), so one hook is installed at import and
records events only while ``AUDIT.on`` is set, i.e. only during the tool call. The hook sees the tool process only; the
``kos_cleanup.py`` dry-run child process is covered by the before/after snapshots (and by its own dry-run contract), not by
the hook. Standard library only.
"""

import contextlib
import copy
import hashlib
import io
import json
import os
import socket
import stat
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import kos_inventory as kinv  # noqa: E402
import kos_workspace as kw  # noqa: E402
import test_kos_cleanup as tkc  # noqa: E402  (the cleanup fixture world: task root, records repository, bare origin)
import test_kos_ledger_check as tlc  # noqa: E402  (record rendering and the throw-away git helper)
import test_kos_vrow_coverage as coverage  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
VROWS = json.loads((FIXTURES / "kos_workspace_vrows.json").read_text(encoding="utf-8"))
REPORTS = kw.load_schema("kos-workspace-reports-v1.schema.json")
HOST = socket.gethostname()
AS_OF = "2026-10-20T12:00:00+08:00"
ROOTS = ["--records-root", "docs/assignments", "--records-root", "docs/product-decisions", "--records-root", "docs/authorizations"]
LEDGER = "kos.resource-ledger"
PREFIX = "kos-t-1/"
SHA_MAIN, SHA_OPEN, SHA_OLD, SHA_STRAY, SHA_OTHER, SHA_S1 = (c * 40 for c in "abcdef")
PAST = 1_600_000_000  # 2020-09-13: every fixture path is moved to this time before the "before" snapshot

WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
WRITE_EVENTS = {"os.mkdir", "os.remove", "os.rename", "os.chmod", "os.utime", "os.rmdir", "os.truncate", "os.link",
                "os.symlink", "os.chown", "os.chflags", "os.lchflags", "os.lchmod", "os.lchown", "os.mkfifo", "os.mknod",
                "os.setxattr", "os.removexattr", "os.startfile", "shutil.rmtree", "shutil.copyfile", "shutil.copymode",
                "shutil.copystat", "shutil.copytree", "shutil.move", "shutil.chown", "shutil.make_archive",
                "shutil.unpack_archive", "tempfile.mkstemp", "tempfile.mkdtemp"}
LIST_EVENTS = {"os.scandir", "os.listdir", "os.walk", "os.fwalk", "glob.glob", "os.lstat"}


class Audit:
    """One process-wide audit hook (it cannot be removed, PEP 578); it records only while ``on`` is set."""

    def __init__(self):
        self.on = False
        self.writes, self.opens, self.listings, self.popen = [], [], [], []

    def reset(self):
        self.writes, self.opens, self.listings, self.popen = [], [], [], []

    def __call__(self, event, args):
        if not self.on:
            return
        if event == "open":
            path, mode, flags = (list(args) + [None, None, None])[:3]
            writing = (isinstance(mode, str) and any(ch in mode for ch in "wax+")) or (isinstance(flags, int) and flags & WRITE_FLAGS)
            if writing:
                self.writes.append((event, str(path)))
            if isinstance(path, (str, bytes, os.PathLike)):
                self.opens.append(os.fsdecode(path))
        elif event in WRITE_EVENTS:
            self.writes.append((event, repr(args)))
        elif event in ("os.scandir", "os.listdir"):
            target = args[0] if args else None
            if isinstance(target, (str, bytes, os.PathLike)):
                self.listings.append(os.path.normpath(os.fsdecode(target)))
        elif event == "subprocess.Popen":
            self.popen.append([os.fsdecode(item) for item in args[1]])


AUDIT = Audit()
sys.addaudithook(AUDIT)


def other_assignment(base, scan):
    """KOS-T-9: rows of another Assignment (a path row in the scan root and a remote branch row), ledger 1.0-proposed."""
    world = copy.deepcopy(tkc.WORLD["assignment"])
    world["record_id"] = "KOS-T-9"
    ledger = world["extensions"][LEDGER]
    ledger["version"] = "1.0-proposed"
    template = copy.deepcopy(ledger["rows"])
    path_row = next(row for row in template if row["res_id"] == "RES-1")
    branch_row = next(row for row in template if row["res_id"] == "RES-5")
    path_row.update({"res_id": "RES-1", "kind": "clone", "host": HOST, "locator": str(scan / "other-clone"),
                     "owner_lane": "KOS-T-9/executor", "owner": "KOS-T-9/executor"})
    branch_row.update({"res_id": "RES-2", "locator": "origin:kos-t-9/live", "owner_lane": "KOS-T-9/executor",
                       "owner": "KOS-T-9/executor"})
    ledger["rows"] = [path_row, branch_row]
    return world


def wdoc(world):
    """The task ledger under w-doc-1 with one recorded carrier (merged #4, head kos-t-1/old)."""
    ledger = world["assignment"]["extensions"][LEDGER]
    ledger["carrier_rules"] = "w-doc-1"
    ledger["carrier_prefix"] = PREFIX
    ledger["carrier_history"] = [{"pr": 4, "head_ref": "kos-t-1/old", "head_sha": SHA_OLD, "merge_commit": "1" * 40,
                                  "merged_at": "2026-10-02T10:00:00+08:00", "head_ref_deleted_at": None,
                                  "deletion_before": "unverifiable",
                                  "raw_sha256": {"pull": "2" * 64, "events": "3" * 64, "activity": "4" * 64}}]
    for row in ledger["rows"]:
        if row["host"] == tkc.HOST:
            row["host"] = HOST


def observations(fail_branch_page=None, fail_pull_page=False):
    pulls = [
        {"number": 4, "state": "closed", "merged_at": "2026-10-02T02:00:00Z", "merge_commit_sha": "1" * 40,
         "head": {"ref": "kos-t-1/old", "sha": SHA_OLD}},
        {"number": 7, "state": "open", "merged_at": None, "merge_commit_sha": None, "head": {"ref": "kos-t-1/open", "sha": SHA_OPEN}},
        {"number": 6, "state": "closed", "merged_at": "2026-10-03T02:00:00Z", "merge_commit_sha": "3" * 40,
         "head": {"ref": "kos-t-1/s1", "sha": SHA_S1}},
    ]
    branches = [{"name": name, "commit": {"sha": sha}} for name, sha in (
        ("main", SHA_MAIN), ("kos-t-9/live", SHA_OTHER), ("kos-t-1/old", SHA_OLD), ("kos-t-1/open", SHA_OPEN),
        ("stray/branch", SHA_STRAY), ("kos-t-1/s1", SHA_S1))]
    data = {"carrier_pages": [[500, None]] if fail_pull_page else [[200, pulls]],
            "branch_pages": [[200, branches[:3]], [200, branches[3:]]]}
    if fail_branch_page is not None:
        data["branch_pages"][fail_branch_page - 1] = [502, None]
    return data


class World:
    """Task root, records repository (+ hand-built linked / locked / prunable worktrees), bare origin, provider, tmp, scan,
    name-only and outside directories, a cwd and a TMPDIR, all under one temporary base directory."""

    def __init__(self, tmp, task=True, unreadable=True):
        base = Path(tmp).resolve()
        self.base = base
        self.scan = base / "scan"
        self.env = tkc.Env(tmp, mutate=wdoc, files=True)
        self.task, self.repo, self.origin = self.env.task, self.env.repo, self.env.origin
        tlc.git(self.repo, "branch", "kos-t-1/side")
        for name in ("provider", "tmp", "scan", "names", "outside", "inputs", "cwd", "tmpdir"):
            (base / name).mkdir()
        (base / "provider" / "p.txt").write_text("provider\n", encoding="utf-8")
        (base / "tmp" / "secret-tmp-name").mkdir()
        (base / "tmp" / "secret-tmp-name" / "inner.txt").write_text("x" * 10, encoding="utf-8")
        (base / "tmp" / "secret-tmp-file.txt").write_text("y" * 20, encoding="utf-8")
        (base / "outside" / "target").mkdir()
        (base / "outside" / "target" / "big.bin").write_bytes(b"z" * 5000)
        (self.scan / "other-clone").mkdir()
        (self.scan / "other-clone" / "README").write_text("other\n", encoding="utf-8")
        (self.scan / "unregistered-dir").mkdir()
        (self.scan / "unregistered-dir" / "content.txt").write_text("secret content\n", encoding="utf-8")
        (self.scan / "external-link").symlink_to(base / "outside" / "target")
        (self.task / "link-out").symlink_to(base / "outside" / "target")
        (base / "names" / "only-a-name").write_text("n\n", encoding="utf-8")
        (self.repo / "docs" / "assignments" / "KOS-T-9.md").write_text(tlc.render_record(other_assignment(base, self.scan)),
                                                                        encoding="utf-8")
        self.worktrees()
        self.unreadable = []
        if unreadable:
            for path in (self.scan / "no-permission", self.task / "no-permission"):
                path.mkdir()
                (path / "hidden.txt").write_text("hidden\n", encoding="utf-8")
                self.unreadable.append(path)
        if not task:
            self.move_task_away()

    def move_task_away(self):
        self.task.rename(self.base / "task-moved")

    def worktrees(self):
        admin = self.repo / ".git" / "worktrees"
        linked, gone = admin / "linked", admin / "gone"
        linked.mkdir(parents=True)
        gone.mkdir()
        (self.base / "linked").mkdir()
        (self.base / "linked" / ".git").write_text(f"gitdir: {linked}\n", encoding="utf-8")
        (self.base / "linked" / "README").write_text("linked\n", encoding="utf-8")
        (linked / "gitdir").write_text(f"{self.base / 'linked' / '.git'}\n", encoding="utf-8")
        (linked / "HEAD").write_text("ref: refs/heads/kos-t-1/side\n", encoding="utf-8")
        (linked / "commondir").write_text("../..\n", encoding="utf-8")
        (linked / "locked").write_text("fixture lock", encoding="utf-8")
        (gone / "gitdir").write_text(f"{self.base / 'gone' / '.git'}\n", encoding="utf-8")
        (gone / "HEAD").write_text(f"{self.env.base_commit}\n", encoding="utf-8")
        (gone / "commondir").write_text("../..\n", encoding="utf-8")

    def write_observations(self, data):
        path = self.base / "inputs" / "observations.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def argv(self, obs_path, *extra, task_root=None, proposed=True):
        args = ["KOS-T-1", *ROOTS, "--project-root", str(self.repo), "--as-of", AS_OF,
                "--git-dir", str(self.repo / ".git"), "--git-dir", str(self.origin),
                "--task-root", str(task_root or self.task), "--provider-root", str(self.base / "provider"),
                "--tmp-root", str(self.base / "tmp"), "--tmp-root", str(self.base / "tmp") + "/",
                "--scan-root", str(self.scan), "--name-only-root", str(self.base / "names"),
                "--observations", str(obs_path)]
        if proposed:
            args.append("--accept-proposed")
        return [*args, *extra]

    @contextlib.contextmanager
    def locked_down(self):
        for path in self.unreadable:
            path.chmod(0)
        try:
            yield
        finally:
            for path in self.unreadable:
                path.chmod(0o755)

    def age(self):
        for directory, dirs, files in os.walk(self.base, topdown=False):
            for name in [*files, *dirs]:
                os.utime(os.path.join(directory, name), (PAST, PAST), follow_symlinks=False)
        os.utime(self.base, (PAST, PAST))


def snapshot(base):
    """(relpath, mode, size, mtime_ns, ctime_ns, ino, link target, sha256) of every path under ``base``."""
    found = {}
    for directory, dirs, files in os.walk(base):
        dirs.sort()
        for name in sorted([*dirs, *files]) + ([] if directory != str(base) else ["."]):
            path = os.path.join(directory, name) if name != "." else str(base)
            info = os.lstat(path)
            target = os.readlink(path) if stat.S_ISLNK(info.st_mode) else None
            digest = None
            if stat.S_ISREG(info.st_mode):
                try:
                    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
                except PermissionError:
                    digest = "unreadable"
            found[os.path.relpath(path, base)] = (info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns,
                                                  info.st_ino, target, digest)
    return found


def run_tool(argv, runner=None, cwd=None, tmpdir=None):
    """Run in-process with the audit hook on, inside ``cwd`` and with ``TMPDIR`` pointing at ``tmpdir``."""
    old_cwd = os.getcwd()
    env = {"TMPDIR": str(tmpdir)} if tmpdir else {}
    stderr = io.StringIO()
    with mock.patch.dict(os.environ, env), mock.patch.object(tempfile, "tempdir", None), contextlib.redirect_stderr(stderr):
        if cwd:
            os.chdir(cwd)
        AUDIT.reset()
        AUDIT.on = True
        try:
            code, out = kinv.execute(argv, **({"runner": runner} if runner else {}))
        finally:
            AUDIT.on = False
            os.chdir(old_cwd)
    if out is not None:
        assert out["tool_result"]["exit_code"] == code
        assert kw.schema_errors(REPORTS, out["tool_result"]) == [], out["tool_result"]
    return code, out


def tokens(out):
    return [item["token"] for item in out["tool_result"]["diagnostics"]]


def allowed_subprocess(argv, git_dirs):
    """Section 3: the git read commands on a --git-dir, or the kos_cleanup dry-run (never --apply)."""
    if argv[:len(kinv.GIT_PREFIX)] == list(kinv.GIT_PREFIX):
        rest = argv[len(kinv.GIT_PREFIX):]
        return (len(rest) >= 3 and rest[0] == "-C" and rest[1] in git_dirs
                and any(tuple(rest[2:2 + len(sub)]) == sub for sub in kinv.GIT_SUBCOMMANDS))
    return (argv[:3] == [sys.executable, "-B", str(kinv.CLEANUP)] and "--apply" not in argv and "--accept-proposed" in argv)


def entries_by_name(out, section="scan"):
    return {entry["name"]: entry for root in out["roots"][section] for entry in root.get("entries", [])}


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = self._tmp.name

    def world(self, **kwargs):
        world = World(self.tmp, **kwargs)
        self.addCleanup(lambda: [path.chmod(0o755) for path in world.unreadable if path.exists()])
        return world

    def test_tree_unchanged_and_no_writes(self):
        """V-W1-1 / V-W1-9: with a git repository, bare origin, linked and prunable worktrees, local branches, task /
        provider / tmp / scan roots, a symlink to an outside directory (itself snapshotted) and unreadable directories,
        the (relpath, mode, size, mtime_ns, ctime_ns, ino, link target, sha256) snapshot of every path (including the
        .git index, refs, logs, packed-refs and worktrees/*, the cwd and TMPDIR of the run) is identical before and after;
        the in-process audit hook (on only during the call) sees no write event; every subprocess argv is a section 3
        git read on a --git-dir or the kos_cleanup dry-run without --apply; the prunable worktree is still listed. The
        kos_cleanup child is covered by the snapshot only (the hook does not see it)."""
        if os.geteuid() == 0:
            self.skipTest("running as root: the unreadable-directory fixture would be readable (V-W1-1 (3))")
        world = self.world()
        obs = world.write_observations(observations())
        world.age()
        with world.locked_down():
            time.sleep(0.06)
            before = snapshot(world.base)
            code, out = run_tool(world.argv(obs), cwd=world.base / "cwd", tmpdir=world.base / "tmpdir")
            time.sleep(0.06)
            after = snapshot(world.base)
        self.assertEqual(code, 0, out["tool_result"])
        self.assertEqual(before, after)
        self.assertTrue(any(key.startswith(os.path.join("repo", ".git", "worktrees")) for key in before))
        self.assertTrue(any(key.endswith(os.path.join(".git", "index")) for key in before))
        self.assertEqual(AUDIT.writes, [])
        git_dirs = {str(world.repo / ".git"), str(world.origin)}
        self.assertTrue(AUDIT.popen)
        for argv in AUDIT.popen:
            self.assertTrue(allowed_subprocess(argv, git_dirs), argv)
        self.assertEqual(sum(argv[:3] == [sys.executable, "-B", str(kinv.CLEANUP)] for argv in AUDIT.popen), 1)
        listed = [item for group in out["worktrees"] for item in group["worktrees"]]
        self.assertIn(str(world.base / "gone"), [item["path"] for item in listed])
        code, again = run_tool(world.argv(obs))
        self.assertIn(str(world.base / "gone"), [item["path"] for group in again["worktrees"] for item in group["worktrees"]])

    def test_audit_hook_and_snapshot_detect_writes(self):
        """V-W1-1 (negative control): the audit hook, while on, records a write-mode open, os.mkdir, os.utime and
        shutil.rmtree, and the snapshot differs after a one-byte append, so the equality asserted above is not vacuous;
        with the flag off nothing is recorded."""
        base = Path(self.tmp)
        (base / "f.txt").write_text("a", encoding="utf-8")
        before = snapshot(base)
        AUDIT.reset()
        AUDIT.on = True
        try:
            with open(base / "f.txt", "a", encoding="utf-8") as handle:
                handle.write("b")
            os.mkdir(base / "d")
            os.utime(base / "d")
            import shutil
            shutil.rmtree(base / "d")
        finally:
            AUDIT.on = False
        events = {event for event, _ in AUDIT.writes}
        self.assertTrue({"open", "os.mkdir", "os.utime", "shutil.rmtree"} <= events, events)
        self.assertNotEqual(before, snapshot(base))
        AUDIT.reset()
        os.mkdir(base / "e")
        self.assertEqual(AUDIT.writes, [])

    def test_prunable_and_locked_worktrees(self):
        """V-W1-2: the hand-built locked and prunable worktrees are reported as git lists them, with their reasons."""
        world = self.world(unreadable=False)
        code, out = run_tool(world.argv(world.write_observations(observations())))
        self.assertEqual(code, 0)
        group = next(item for item in out["worktrees"] if item["git_dir"] == str(world.repo / ".git"))
        listed = {item["path"]: item for item in group["worktrees"]}
        linked, gone = listed[str(world.base / "linked")], listed[str(world.base / "gone")]
        self.assertTrue(linked["locked"])
        self.assertEqual(linked["locked_reason"], "fixture lock")
        self.assertEqual(linked["branch"], "refs/heads/kos-t-1/side")
        self.assertTrue(gone["prunable"])
        self.assertEqual(gone["prunable_reason"], "gitdir file points to non-existent location")
        self.assertFalse(listed[str(world.repo)]["prunable"])
        self.assertEqual(out["summary"]["worktrees"], {"total": 4, "prunable": 1, "locked": 1})
        bare = next(item for item in out["worktrees"] if item["git_dir"] == str(world.origin))
        self.assertTrue(bare["worktrees"][0]["bare"])

    def test_remote_branch_classes(self):
        """V-W1-3: remote branches offline (--observations, two pages): another Assignment's registered row, a merged
        carrier head still present (carrier_history), an open PR head, the default branch, an unregistered branch, and
        the task's own registered branch row. Only classes are reported (no tokens for them); local branches carry their
        carrier PRs."""
        world = self.world(unreadable=False)
        code, out = run_tool(world.argv(world.write_observations(observations())))
        self.assertEqual(code, 0)
        classes = {item["name"]: item for item in out["remote_branches"]}
        self.assertEqual({name: item["classification"] for name, item in classes.items()}, {
            "main": "default", "kos-t-9/live": "registered", "kos-t-1/old": "carrier_merged_not_deleted",
            "kos-t-1/open": "open_pr_head", "stray/branch": "unregistered", "kos-t-1/s1": "registered"})
        self.assertEqual(classes["kos-t-9/live"]["registered"], [{"assignment": "KOS-T-9", "res_id": "RES-2", "state": "live"}])
        self.assertEqual(classes["kos-t-1/s1"]["registered"], [{"assignment": "KOS-T-1", "res_id": "RES-5", "state": "live"}])
        self.assertEqual(classes["kos-t-1/open"]["pulls"], [{"number": 7, "sha_matches": True}])
        self.assertEqual(classes["kos-t-1/old"]["pulls"], [4])
        self.assertTrue(all(item["eligibility"] == "not_assessed" for item in classes.values()))
        self.assertEqual(sorted(set(tokens(out))), ["proposed_version_non_authoritative"])
        self.assertEqual(len(out["hosting"]["branch_pages"]), 2)
        local = {item["branch"]: item for group in out["local_branches"] for item in group.get("branches", [])}
        self.assertEqual(local["main"]["classification"], "default")
        self.assertEqual(local["kos-t-1/merged"]["classification"], "registered")
        self.assertEqual(local["kos-t-1/side"]["classification"], "unregistered")

    def test_page_failure_is_exit_2_without_partial_report(self):
        """V-W1-4: a failed page (branches page 2, the PR enumeration page, or a live gh GET answering 502 on page 2)
        gives exit 2, hosting_observation_unavailable, and no partial report (only the tool_result and the run keys)."""
        world = self.world(unreadable=False)
        cases = {"branch page 2": observations(fail_branch_page=2), "pull page": observations(fail_pull_page=True)}
        for label, data in cases.items():
            with self.subTest(case=label):
                code, out = run_tool(world.argv(world.write_observations(data)))
                self.assertEqual(code, 2)
                self.assertIn("hosting_observation_unavailable", tokens(out))
                self.assertEqual(sorted(out), ["as_of", "assignment_id", "tool_result"])
        page_one = [{"name": f"b{n:03d}", "commit": {"sha": SHA_STRAY}} for n in range(100)]
        calls = []

        def fake(command, cwd=None):
            calls.append(command)
            if command[:2] == ["gh", "api"]:
                path = command[-1]
                if "/pulls?" in path:
                    return 0, "HTTP/2.0 200 OK\n\n[]"
                if "page=1" in path:
                    return 0, "HTTP/2.0 200 OK\n\n" + json.dumps(page_one)
                return 0, "HTTP/2.0 502 Bad Gateway\n\n{}"
            return kinv.run(command, cwd)

        argv = [item for item in world.argv("unused") if item not in ("--observations", "unused")]
        code, out = run_tool([*argv, "--repository", "o/r"], runner=fake)
        self.assertEqual(code, 2)
        self.assertIn("hosting_observation_unavailable", tokens(out))
        self.assertEqual(sorted(out), ["as_of", "assignment_id", "tool_result"])
        self.assertTrue(any("branches?per_page=100&page=2" in command[-1] for command in calls if command[0] == "gh"))
        self.assertFalse(any(command[0] == "git" or "kos_cleanup.py" in " ".join(command) for command in calls))
        code, out = run_tool(argv)
        self.assertEqual(code, 2, "live mode without --repository is a hosting failure")
        self.assertIn("hosting_observation_unavailable", tokens(out))

    def test_symlink_device_and_entry_limit(self):
        """V-W1-5: a symlink in the task root is not followed (its target's 5000 bytes are not counted), a directory on
        another st_dev is not crossed, and a walk over --max-entries is size_partial: true."""
        world = self.world(unreadable=False)
        obs = world.write_observations(observations())
        code, out = run_tool(world.argv(obs))
        self.assertEqual(code, 0)
        task = entries_by_name(out, "task")
        self.assertEqual(task["link-out"]["type"], "symlink")
        self.assertEqual(task["link-out"]["size"], os.lstat(world.task / "link-out").st_size)
        self.assertFalse(task["link-out"]["size_partial"])
        derived = task["derived"]
        self.assertEqual(derived["other_device_dirs_skipped"], 0)
        real_stat = kinv.entry_stat

        def foreign(entry):
            info = real_stat(entry)
            if entry.path == str(world.task / "derived" / "sub"):
                values = list(info[:10])
                values[2] = info.st_dev + 1
                return os.stat_result(values)
            return info

        with mock.patch.object(kinv, "entry_stat", foreign):
            code, crossed = run_tool(world.argv(obs))
        skipped = entries_by_name(crossed, "task")["derived"]
        self.assertEqual(skipped["other_device_dirs_skipped"], 1)
        self.assertEqual(skipped["size"], derived["size"] - (world.task / "derived" / "sub" / "b.txt").stat().st_size)
        code, limited = run_tool(world.argv(obs, "--max-entries", "2"))
        self.assertEqual(code, 0)
        self.assertTrue(entries_by_name(limited, "task")["derived"]["size_partial"])
        self.assertEqual(entries_by_name(limited, "task")["derived"]["entries_counted"], 2)
        self.assertEqual(run_tool(world.argv(obs, "--max-entries", "0"))[0], 64)

    def test_unreadable_directory_is_an_entry_error(self):
        """V-W1-6: an unreadable directory under the task root gives an entry with error and the run exits 0; the
        unreadable report_only directory under the scan root is only lstat-ed (no error)."""
        if os.geteuid() == 0:
            self.skipTest("running as root: permissions are not enforced")
        world = self.world()
        with world.locked_down():
            code, out = run_tool(world.argv(world.write_observations(observations())))
        self.assertEqual(code, 0)
        task_entry = entries_by_name(out, "task")["no-permission"]
        self.assertIn("error", task_entry)
        self.assertTrue(task_entry["size_partial"])
        scan_entry = entries_by_name(out)["no-permission"]
        self.assertNotIn("error", scan_entry)
        self.assertEqual(scan_entry["size"], "not_measured")
        self.assertGreaterEqual(out["summary"]["entries_with_error"], 1)

    def test_eligibility(self):
        """V-W1-7: unregistered entries are not_eligible:unregistered; the task's ephemeral path rows carry the kos_cleanup
        dry-run conclusion and the keep row keep_row; a missing task root records tool_unavailable; another Assignment's
        rows are not_assessed:other_assignment and kos_cleanup runs once, for the task Assignment only; every subprocess
        argv is on the section 3 allowlist and never carries --apply."""
        world = self.world(unreadable=False)
        obs = world.write_observations(observations())
        code, out = run_tool(world.argv(obs))
        self.assertEqual(code, 0)
        rows = {(item["assignment"], item["res_id"]): item for item in out["eligibility"]["rows"]}
        self.assertTrue(rows[("KOS-T-1", "RES-1")]["conclusion"].startswith("dry_run:"))
        self.assertEqual(rows[("KOS-T-1", "RES-4")]["token"], "keep_row")
        self.assertEqual(rows[("KOS-T-1", "RES-5")]["conclusion"], "not_assessed")
        self.assertEqual(rows[("KOS-T-9", "RES-1")]["conclusion"], "not_assessed:other_assignment")
        self.assertEqual(rows[("KOS-T-9", "RES-2")]["conclusion"], "not_assessed:other_assignment")
        scan = entries_by_name(out)
        self.assertEqual(scan["unregistered-dir"]["eligibility"], "not_eligible:unregistered")
        self.assertEqual(scan["other-clone"]["eligibility"], "not_assessed:other_assignment")
        self.assertEqual(scan["other-clone"]["attribution"], "report_only")
        self.assertEqual(entries_by_name(out, "task")["keep"]["eligibility"], rows[("KOS-T-1", "RES-4")]["conclusion"])
        cleanup = [argv for argv in AUDIT.popen if "kos_cleanup.py" in " ".join(argv)]
        self.assertEqual(len(cleanup), 1)
        self.assertEqual(cleanup[0][3], "KOS-T-1")
        self.assertNotIn("--apply", cleanup[0])
        self.assertEqual(out["eligibility"]["cleanup"]["cwd"], str(world.repo))
        git_dirs = {str(world.repo / ".git"), str(world.origin)}
        self.assertTrue(all(allowed_subprocess(argv, git_dirs) for argv in AUDIT.popen))
        world.move_task_away()
        code, missing = run_tool(world.argv(obs))
        self.assertEqual(code, 0)
        self.assertEqual(missing["roots"]["task"][0]["status"], "absent")
        self.assertEqual(missing["eligibility"]["cleanup"]["exit_code"], 1)
        self.assertIn("tool_unavailable", [item[1] for item in missing["eligibility"]["cleanup"]["diagnostics"]])
        self.assertEqual({item["conclusion"] for item in missing["eligibility"]["rows"] if item["assignment"] == "KOS-T-9"},
                         {"not_assessed:other_assignment"})

    def test_deterministic(self):
        """V-W1-8: two runs on the same input are byte-identical except observed_at; KOS3418 is reported once per proposed
        extension of every Assignment read, and without --accept-proposed the run is exit 2 (KOS3402)."""
        world = self.world(unreadable=False)
        obs = world.write_observations(observations())
        texts = []
        for _ in range(2):
            code, out = run_tool(world.argv(obs))
            self.assertEqual(code, 0)
            self.assertIn("observed_at", out)
            out.pop("observed_at")
            texts.append(kw.dumps(out))
        self.assertEqual(texts[0], texts[1])
        self.assertEqual(tokens(out), ["proposed_version_non_authoritative"])
        self.assertEqual(out["summary"]["proposed_tokens"], 1)
        self.assertTrue(out["tool_result"]["non_authoritative"])
        code, refused = run_tool(world.argv(obs, proposed=False))
        self.assertEqual(code, 2)
        self.assertIn("extension_version_unsupported", tokens(refused))
        self.assertEqual(sorted(refused), ["as_of", "assignment_id", "tool_result"])
        self.assertEqual(run_tool(["KOS-T-1"])[0], 64)

    def test_report_only_untouched(self):
        """V-W1-10: under the audit hook and the subprocess record, report_only paths get no content-reading open, no git
        run and no directory listing (only the roots themselves are listed); tmp-root report_only names are absent from
        the output (count and lstat size total only); the name-only root lists names only; the summary carries the note."""
        world = self.world(unreadable=False)
        code, out = run_tool(world.argv(world.write_observations(observations())))
        self.assertEqual(code, 0)
        report_only = [str(world.scan / name) for name in ("other-clone", "unregistered-dir", "external-link")]
        report_only += [str(world.base / "tmp" / name) for name in ("secret-tmp-name", "secret-tmp-file.txt")]
        report_only += [str(world.base / "names" / "only-a-name"), str(world.base / "outside" / "target")]
        for path in report_only:
            with self.subTest(path=path):
                self.assertFalse([item for item in AUDIT.opens if kinv.inside(os.path.normpath(item), path)])
                self.assertFalse([item for item in AUDIT.listings if kinv.inside(item, path)])
                self.assertFalse([argv for argv in AUDIT.popen if any(kinv.inside(part, path) for part in argv)])
        text = kw.dumps(out)
        self.assertNotIn("secret-tmp-name", text)
        self.assertNotIn("secret-tmp-file", text)
        tmp = out["roots"]["tmp"]
        self.assertEqual(len(tmp), 1, "tmp roots are deduplicated by realpath")
        self.assertEqual(tmp[0]["report_only"]["count"], 2)
        self.assertEqual(tmp[0]["report_only"]["lstat_size_total"],
                         sum(os.lstat(world.base / "tmp" / name).st_size for name in ("secret-tmp-name", "secret-tmp-file.txt")))
        self.assertEqual(out["roots"]["name_only"][0]["names"], ["only-a-name"])
        self.assertEqual(sorted(out["roots"]["name_only"][0]), ["names", "realpath", "root", "status"])
        scan = entries_by_name(out)
        for name in ("other-clone", "unregistered-dir", "external-link"):
            self.assertEqual(scan[name]["attribution"], "report_only")
            self.assertEqual(scan[name]["size"], "not_measured")
        self.assertEqual(out["summary"]["note"], kinv.SUMMARY_NOTE)
        ledger = {(item["assignment"], item["res_id"]): item for item in out["roots"]["ledger_paths"]}
        self.assertEqual(ledger[("KOS-T-9", "RES-1")]["attribution"], "report_only")
        self.assertEqual(ledger[("KOS-T-9", "RES-1")]["size"], "not_measured")
        self.assertIsInstance(ledger[("KOS-T-1", "RES-1")]["size"], int)


class W1CoverageTests(unittest.TestCase):
    def test_w1_vrows_are_listed_and_referenced(self):
        """V-W1-1..10 coverage (the V-COV-1 rule applied to the W1 rows): tests/fixtures/kos_workspace_vrows.json lists
        V-W1-1..10 under w1_steps.S1, without duplicates and in V-ID syntax, each named in at least one test method
        docstring, and disjoint from steps (the 60 R2 V-IDs) and wdoc_steps."""
        ids = VROWS["w1_steps"]["S1"]
        self.assertEqual(ids, [f"V-W1-{number}" for number in range(1, 11)])
        self.assertEqual(len(ids), len(set(ids)))
        found = coverage.test_docstrings()
        for vid in ids:
            with self.subTest(vid=vid):
                self.assertRegex(vid, coverage.VID)
                self.assertIn(vid, found)
        self.assertEqual(set(ids) & set(coverage.listed_ids(VROWS)), set())
        self.assertEqual(set(ids) & {vid for step in VROWS["wdoc_steps"].values() for vid in step}, set())


if __name__ == "__main__":
    unittest.main()

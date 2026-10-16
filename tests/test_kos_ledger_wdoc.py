"""KOS-WORKSPACE-002 W-DOC S1: the carrier rule set ``carrier_rules: "w-doc-1"`` of kos-ledger-check and the shared library.

V rows (phase doc docs/design/kos-workspace-002-phase-W-DOC.md section 6): V-WDOC-1..19, listed under ``wdoc_steps`` in
tests/fixtures/kos_workspace_vrows.json. Every test method names the V-ID(s) it covers in its docstring. Records are
rendered from tests/fixtures/kos_ledger_world.json into temporary directories; hosting answers are injected, either as
``--observations`` (offline) or through a fake ``gh api --include`` runner (online path, no network). The byte-identity
rows V-WDOC-1 / V-WDOC-10 compare against the pre-W-DOC scripts of ``014fea1d`` taken with ``git show`` into a scratch
directory when that commit object is present, and otherwise against tests/fixtures/kos_ledger_wdoc_golden.json, which
holds the outputs of those scripts for the same scenarios (a depth-1 CI checkout has no such object). Standard library only.
"""

import contextlib
import copy
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import kos_ledger_check as klc  # noqa: E402
import kos_workspace as kw  # noqa: E402
import test_kos_ledger_check as base_tests  # noqa: E402
import test_kos_vrow_coverage as coverage  # noqa: E402
from test_kos_ledger_archive import v_arc_12_check  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
GOLDEN = json.loads((FIXTURES / "kos_ledger_wdoc_golden.json").read_text(encoding="utf-8"))
PARITY = json.loads((FIXTURES / "kos_ledger_wdoc_parity_cases.json").read_text(encoding="utf-8"))  # parity: test_kos_workspace_schemas.py
VROWS = json.loads((FIXTURES / "kos_workspace_vrows.json").read_text(encoding="utf-8"))
BASELINE = "014fea1d7f74b9cf7125027f1327b83dd8dc14c8"
AS_OF = base_tests.AS_OF  # 2026-10-01T12:00:00+08:00
ROOTS = base_tests.ROOTS
PREFIX = "kos-t-1/"
SHA_A, SHA_B, SHA_C, SHA_D = "a" * 40, "b" * 40, "c" * 40, "d" * 40
LEDGER = "kos.resource-ledger"


# --------------------------------------------------------------------------
# worlds and hosting answers
# --------------------------------------------------------------------------
def wdoc_world(rows=None, history=None, prefix=PREFIX):
    w = base_tests.world()
    ledger = w["assignment"]["extensions"][LEDGER]
    ledger["carrier_rules"] = "w-doc-1"
    if prefix is not None:
        ledger["carrier_prefix"] = prefix
    if rows is not None:
        ledger["rows"] = rows
    if history is not None:
        ledger["carrier_history"] = history
    return w


def pr_item(number, ref, sha, merged_at=None, state="closed", merge=SHA_B):
    return {"number": number, "state": state, "merged_at": merged_at, "merge_commit_sha": merge if merged_at else None,
            "head": {"ref": ref, "sha": sha}}


def pull_body(number, ref, sha, merged_at=None, merge=SHA_B):
    return {"number": number, "merged": merged_at is not None, "merged_at": merged_at, "merge_commit_sha": merge if merged_at else None,
            "head": {"ref": ref, "sha": sha}, "state": "closed" if merged_at else "open"}


def carrier_observations(prs, deleted=None, before=None):
    """Offline carrier answers for ``prs`` (list of pr_item values): one page, pulls/<n>, issue events and activity."""
    deleted = deleted or {}
    before = before or {}
    data = {"carrier_pages": [[200, prs]], "pulls": {}, "issue_events": {}, "branch_deletions": {}}
    for item in prs:
        number, ref, sha, merged_at = item["number"], item["head"]["ref"], item["head"]["sha"], item["merged_at"]
        data["pulls"][str(number)] = [200, pull_body(number, ref, sha, merged_at, item["merge_commit_sha"] or SHA_B)]
        events = [{"event": "merged", "created_at": merged_at}] if merged_at else []
        if number in deleted:
            events.append({"event": "head_ref_deleted", "created_at": deleted[number]})
        data["issue_events"][str(number)] = [200, events]
        if merged_at:
            stamp = deleted.get(number)
            data["branch_deletions"][ref] = [200, ([{"before": before.get(number, sha), "after": "0" * 40, "ref": "refs/heads/" + ref,
                                                     "timestamp": stamp, "activity_type": "branch_deletion"}] if stamp else [])]
    return data


MERGED_7 = "2026-10-01T02:00:00Z"
DELETED_7 = "2026-10-01T02:00:03Z"


def entry_7(**overrides):
    entry = {"pr": 7, "head_ref": "kos-t-1/s1", "head_sha": SHA_A, "merge_commit": SHA_B, "merged_at": "2026-10-01T10:00:00+08:00",
             "head_ref_deleted_at": "2026-10-01T10:00:03+08:00", "deletion_before": SHA_A, "raw_sha256": {"pull": "0" * 64}}
    entry.update(overrides)
    return entry


def gh_text(status, body):
    reason = {200: "OK", 403: "Forbidden", 404: "Not Found", 500: "Internal Server Error", 502: "Bad Gateway"}.get(status, "X")
    return f"HTTP/2.0 {status} {reason}\r\nContent-Type: application/json\r\n\r\n{json.dumps(body)}"


class FakeHosting:
    """A fake ``klc.run``: ``gh api --include ... <path>`` answers from ``routes`` (path prefix -> (status, body)),
    ``git ls-remote`` answers from ``heads``; every other command runs for real."""

    def __init__(self, routes, heads=None):
        self.routes, self.heads, self.calls = routes, heads or {}, []
        self.real = klc.run

    def __call__(self, command, cwd=None):
        if command[:2] == ["gh", "api"]:
            path = command[-1]
            self.calls.append(path)
            for prefix, (status, body) in self.routes.items():
                if path == prefix or path.startswith(prefix + "?"):
                    return 0, gh_text(status, body)
            return 1, gh_text(502, {"message": "no route"})
        if command[:2] == ["git", "ls-remote"]:
            if command[2] == "--heads":
                return 0, "".join(f"{sha}\trefs/heads/{ref}\n" for ref, sha in sorted(self.heads.items()))
            ref = command[3][len("refs/heads/"):]
            return 0, (f"{self.heads[ref]}\t{command[3]}\n" if ref in self.heads else "")
        return self.real(command, cwd)


REPO = "repos/acme/widget"


def online_routes(prs, deleted=None):
    deleted = deleted or {}
    routes = {f"{REPO}/pulls": (200, prs)}
    for item in prs:
        number, ref = item["number"], item["head"]["ref"]
        routes[f"{REPO}/pulls/{number}"] = (200, pull_body(number, ref, item["head"]["sha"], item["merged_at"]))
        events = [{"event": "head_ref_deleted", "created_at": deleted[number]}] if number in deleted else []
        routes[f"{REPO}/issues/{number}/events"] = (200, events)
        activity = f"{REPO}/activity?activity_type=branch_deletion&ref={quote('refs/heads/' + ref, safe='')}"
        routes[activity] = (200, [{"before": item["head"]["sha"], "timestamp": deleted[number], "activity_type": "branch_deletion",
                                   "ref": "refs/heads/" + ref}] if number in deleted else [])
    return routes


def run(base, *args, assignment="KOS-T-1"):
    return base_tests.run_cli(base, *args, assignment=assignment)


def tokens(data):
    return base_tests.tokens_of(data)


def messages(data, token):
    return [item.get("message") for item in data["tool_result"]["diagnostics"] if item["token"] == token]


def write_json(base, name, value):
    return base_tests.write_json(base, name, value)


# --------------------------------------------------------------------------
# V-WDOC-1 / V-WDOC-10 byte identity (t1-t5)
# --------------------------------------------------------------------------
def t1t5_scenarios():
    """The pre-W-DOC scenarios (no carrier_rules key: the kos_ledger_world.json fixture of KOS-WORKSPACE-001's tests)."""
    events = json.loads((FIXTURES / "kos_ledger_events.json").read_text(encoding="utf-8"))
    present = {"observer": "fixture", "observed_at": "2026-10-01T11:00:00+08:00", "method": "injected",
               "resources": [{"locator": "/srv/kos-t-1/clone", "observed": "present", "deleted_at": None},
                             {"locator": "origin:kos-t-1/s1", "observed": "absent", "deleted_at": None},
                             {"locator": "origin:kos-t-1/s2", "observed": "present", "deleted_at": None},
                             {"locator": "origin:kos-t-1/s9", "observed": "present", "deleted_at": None, "sha": SHA_C}]}
    one_open = dict(present, open_pulls={"kos-t-1/s9": [200, [pr_item(9, "kos-t-1/s9", SHA_C, state="open")]]})
    failing = dict(present, open_pulls={"kos-t-1/s9": [500, {"message": "boom"}]})
    return {
        "timeliness_on_time": (["--timeliness", "--events", ("events", events["on_time"])], {}),
        "timeliness_late": (["--timeliness", "--events", ("events", events["late"])], {}),
        "consistency": (["--consistency", "--git-dir", "<TMP>", "--default-branch", "HEAD"], {}),
        "closeout": (["--closeout", "--git-dir", "<TMP>", "--default-branch", "HEAD"], {}),
        "ready": (["--ready"], {}),
        "digest": (["--digest"], {}),
        "size": (["--size"], {}),
        "reconcile_discover_a": (["--reconcile", "--observations", ("obs", one_open), "--discover-prefix", PREFIX], {}),
        "reconcile_discover_c": (["--reconcile", "--observations", ("obs", failing), "--discover-prefix", PREFIX], {}),
    }


def run_script(script_dir, base, args):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    command = [sys.executable, "-B", str(Path(script_dir) / "kos_ledger_check.py"), "--project-root", str(base), *ROOTS,
               "--as-of", AS_OF, *args, "KOS-T-1"]
    completed = subprocess.run(command, capture_output=True, text=True, env=env, cwd=str(base), timeout=120)
    return completed.returncode, completed.stdout


def materialize(base, args):
    out = []
    for item in args:
        if isinstance(item, tuple):
            out.append(write_json(base, f"{item[0]}.json", item[1]))
        else:
            out.append(item.replace("<TMP>", str(base)))
    return out


def scenario_outputs(script_dir):
    """Run every t1-t5 scenario with the kos_ledger_check.py in ``script_dir``; the temporary path is normalized."""
    results = {}
    for name, (args, _options) in sorted(t1t5_scenarios().items()):
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp)
            base_tests.git(tmp, "init", "-q")
            base_tests.git(tmp, "add", "docs")
            base_tests.git(tmp, "commit", "-q", "-m", "fixture")
            code, out = run_script(script_dir, tmp, materialize(tmp, args))
            text = out.replace(str(Path(tmp).resolve()), "<TMP>").replace(str(tmp), "<TMP>")
            results[name] = {"exit": code, "stdout": text}
    return results


def baseline_scripts(scratch):
    """``git show 014fea1d:<path>`` of the pre-W-DOC scripts and schemas into ``scratch``; None without that commit."""
    probe = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{BASELINE}^{{commit}}"], capture_output=True)
    if probe.returncode != 0:
        return None
    listing = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", BASELINE, "schemas/"], capture_output=True, text=True, check=True)
    paths = ["scripts/kos_ledger_check.py", "scripts/kos_workspace.py"] + listing.stdout.split()
    for path in paths:
        blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASELINE}:{path}"], capture_output=True, check=True).stdout
        target = Path(scratch) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
    return Path(scratch) / "scripts"


class ByteIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new = scenario_outputs(ROOT / "scripts")
        cls.scratch = tempfile.TemporaryDirectory()
        old_dir = baseline_scripts(cls.scratch.name)
        cls.old = scenario_outputs(old_dir) if old_dir is not None else None
        cls.source = "git show 014fea1d" if old_dir is not None else "tests/fixtures/kos_ledger_wdoc_golden.json"

    @classmethod
    def tearDownClass(cls):
        cls.scratch.cleanup()

    def reference(self):
        return self.old if self.old is not None else GOLDEN["outputs"]

    def test_t1t5_timeliness_consistency_closeout_unchanged(self):
        """V-WDOC-1: a ledger without carrier_rules (the KOS-WORKSPACE-001 fixture world): --timeliness, --consistency and
        --closeout stdout are byte-identical to the pre-W-DOC script (014fea1d) with the same --git-dir, --default-branch,
        --as-of and --events."""
        reference = self.reference()
        for name in ["timeliness_on_time", "timeliness_late", "consistency", "closeout"]:
            with self.subTest(scenario=name, reference=self.source):
                self.assertEqual(self.new[name], reference[name])

    def test_t1t5_other_modes_unchanged(self):
        """V-WDOC-10 / V-WDOC-13 (t1-t5 part): the t1-t5 ledger on the revised tools: --ready, --digest, --size and
        --reconcile --discover-prefix (with open-PR answers present in the observations, which t1-t5 ignores) give the
        pre-W-DOC output byte for byte."""
        reference = self.reference()
        for name in ["ready", "digest", "size", "reconcile_discover_a", "reconcile_discover_c"]:
            with self.subTest(scenario=name, reference=self.source):
                self.assertEqual(self.new[name], reference[name])

    def test_golden_fixture_matches_the_baseline_when_available(self):
        """V-WDOC-1 / V-WDOC-10: the golden fixture used on a depth-1 checkout equals the 014fea1d outputs (checked whenever
        that commit object is present), and covers every scenario."""
        self.assertEqual(set(GOLDEN["outputs"]), set(t1t5_scenarios()))
        self.assertEqual(GOLDEN["baseline"], BASELINE)
        if self.old is None:
            self.skipTest("014fea1d not present (depth-1 checkout); the golden fixture is the reference")
        self.assertEqual(self.old, GOLDEN["outputs"])


# --------------------------------------------------------------------------
# --timeliness under w-doc-1
# --------------------------------------------------------------------------
class TimelinessTests(unittest.TestCase):
    def timeliness(self, events, as_of="2026-10-05T00:00:00+08:00", w=None):
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, w or wdoc_world(rows=[]))
            path = write_json(tmp, "events.json", {"events": events})
            out = io.StringIO()
            with contextlib.redirect_stderr(io.StringIO()):
                code = klc.main(["--project-root", tmp, *ROOTS, "--as-of", as_of, "--timeliness", "--events", path, "KOS-T-1"], stdout=out)
            data = json.loads(out.getvalue())
            self.assertEqual(kw.schema_errors(base_tests.REPORTS, data["tool_result"]), [])
            return code, data

    def test_t2_absent_within_24h(self):
        """V-WDOC-2: a merged carrier PR whose head is absent 23h59m after the merge: no branch_lingering."""
        code, data = self.timeliness([
            {"kind": "pr_merge", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T10:00:00+08:00"},
            {"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-02T09:59:00+08:00"}])
        self.assertEqual((code, tokens(data)), (0, []), data)
        self.assertEqual([(item["rule"], item["overdue"]) for item in data["timeliness"]], [("T2", False)])

    def test_t2_lingering_and_reused_head(self):
        """V-WDOC-3: absent only 24h01m after the merge -> branch_lingering; still present with no branch_absent after the
        deadline -> branch_lingering. The same head name used by two PRs, the first deleted and the second still inside its
        24h, is judged per (PR number, head ref) and not reported."""
        late = [{"kind": "pr_merge", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T10:00:00+08:00"},
                {"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-02T10:01:00+08:00"}]
        code, data = self.timeliness(late)
        self.assertEqual((code, tokens(data)), (1, ["branch_lingering"]), data)
        self.assertEqual(data["tool_result"]["diagnostics"][0]["code"], "KOS3126")
        code, data = self.timeliness(late[:1])
        self.assertEqual((code, tokens(data)), (1, ["branch_lingering"]), data)
        reused = [{"kind": "pr_merge", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T10:00:00+08:00"},
                  {"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T10:00:05+08:00"},
                  {"kind": "reconcile", "at": "2026-10-01T11:00:00+08:00"},
                  {"kind": "pr_merge", "pr": 8, "head_ref": "kos-t-1/s1", "at": "2026-10-01T12:00:00+08:00"}]
        code, data = self.timeliness(reused, as_of="2026-10-02T11:00:00+08:00")
        self.assertEqual((code, tokens(data)), (0, []), data)
        self.assertEqual(sorted((item["rule"], item["pr"], item["overdue"]) for item in data["timeliness"]),
                         [("T2", 7, False), ("T2", 8, False), ("T3", 7, False)])

    def test_t3_reconcile_before_the_next_work_pr(self):
        """V-WDOC-16: the next work PR merged without a reconcile before its merge -> reconcile_overdue (T3, the T5 path);
        with a reconcile entry in between there is no T3 violation."""
        merges = [{"kind": "pr_merge", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T10:00:00+08:00"},
                  {"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T10:00:05+08:00"},
                  {"kind": "pr_merge", "pr": 8, "head_ref": "kos-t-1/s2", "at": "2026-10-03T10:00:00+08:00"},
                  {"kind": "branch_absent", "pr": 8, "head_ref": "kos-t-1/s2", "at": "2026-10-03T10:00:05+08:00"}]
        code, data = self.timeliness(merges)
        self.assertEqual((code, tokens(data)), (1, ["reconcile_overdue"]), data)
        code, data = self.timeliness(merges + [{"kind": "reconcile", "at": "2026-10-02T10:00:00+08:00"}])
        self.assertEqual((code, tokens(data)), (0, []), data)

    def test_branch_absent_validation(self):
        """V-WDOC-18: a valid branch_absent event is used by T2; one with a missing field, or earlier than its pr_merge,
        is observation_input_invalid (KOS3118, exit 2) and is never taken as deleted."""
        merge = {"kind": "pr_merge", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T10:00:00+08:00"}
        code, data = self.timeliness([merge, {"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T11:00:00+08:00"}])
        self.assertEqual(code, 0, data)
        self.assertEqual(data["timeliness"][0]["done"], "2026-10-01T11:00:00+08:00")
        for bad in ({"kind": "branch_absent", "pr": 7, "at": "2026-10-01T11:00:00+08:00"},
                    {"kind": "branch_absent", "head_ref": "kos-t-1/s1", "at": "2026-10-01T11:00:00+08:00"},
                    {"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1"},
                    {"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T09:00:00+08:00"},
                    {"kind": "branch_absent", "pr": 9, "head_ref": "kos-t-1/s1", "at": "2026-10-01T11:00:00+08:00"}):
            with self.subTest(event=bad):
                code, data = self.timeliness([merge, bad])
                self.assertEqual(code, 2, data)
                self.assertIn("observation_input_invalid", tokens(data))
                self.assertIn("KOS3118", [item["code"] for item in data["tool_result"]["diagnostics"]])
                self.assertIsNone(data["timeliness"][0]["done"] if data.get("timeliness") else None)
        merge_missing = {"kind": "pr_merge", "pr": 7, "at": "2026-10-01T10:00:00+08:00"}
        code, data = self.timeliness([merge_missing])
        self.assertEqual((code, tokens(data)), (2, ["observation_input_invalid"]), data)

    def test_exception_list_pr_has_no_t2_t3_entry(self):
        """V-WDOC-8 (timeliness part): an exception-list PR merge (class 1-4, marked exception_class) has no T2 / T3 entry,
        even when its head is never reported absent; a work PR is still subject to T2."""
        events = [{"kind": "pr_merge", "pr": 7, "head_ref": "kos-t-1/close", "at": "2026-10-01T10:00:00+08:00", "exception_class": 1},
                  {"kind": "pr_merge", "pr": 8, "head_ref": "kos-t-1/s2", "at": "2026-10-01T11:00:00+08:00"}]
        code, data = self.timeliness(events)
        self.assertEqual((code, tokens(data)), (1, ["branch_lingering"]), data)
        self.assertEqual([(item["rule"], item["pr"]) for item in data["timeliness"]], [("T2", 8)])

    def test_branch_absent_is_unknown_under_t1t5(self):
        """V-WDOC-10 / V-WDOC-18: under t1-t5 the branch_absent kind stays unknown (observation_input_invalid), as before."""
        code, data = self.timeliness([{"kind": "branch_absent", "pr": 7, "head_ref": "kos-t-1/s1", "at": "2026-10-01T11:00:00+08:00"}],
                                     w=base_tests.world())
        self.assertEqual((code, tokens(data)), (2, ["observation_input_invalid"]), data)


# --------------------------------------------------------------------------
# schema / evaluator parity and the missing prefix
# --------------------------------------------------------------------------
class SchemaParityTests(unittest.TestCase):
    def test_invalid_shape_is_extension_schema_invalid(self):
        """V-WDOC-11 / V-WDOC-19 (g): an Assignment whose ledger fails the W-DOC shape rules is extension_schema_invalid
        (KOS3403) in the tools."""
        with tempfile.TemporaryDirectory() as tmp:
            for case in PARITY["cases"]:
                if case["valid"]:
                    continue
                with self.subTest(case=case["name"]):
                    w = base_tests.world()
                    w["assignment"]["extensions"][LEDGER] = case["value"]
                    base_tests.write_project(tmp, w)
                    code, data = run(tmp, "--ready")
                    self.assertEqual(code, 2, data)
                    self.assertIn("extension_schema_invalid", tokens(data))

    def test_missing_prefix_fails_closed(self):
        """V-WDOC-11: on a w-doc-1 ledger without carrier_prefix, --timeliness, --closeout and --derive-merged all exit 2
        (no enumeration with an empty prefix)."""
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, wdoc_world(rows=[], prefix=None))
            events = write_json(tmp, "events.json", {"events": []})
            obs = write_json(tmp, "obs.json", carrier_observations([]))
            for args in (("--timeliness", "--events", events), ("--closeout", "--observations", obs), ("--derive-merged", "--observations", obs)):
                with self.subTest(mode=args[0]):
                    code, data = run(tmp, *args)
                    self.assertEqual(code, 2, data)
                    self.assertIn("extension_schema_invalid", tokens(data))


# --------------------------------------------------------------------------
# --consistency, --derive-merged, --reconcile --query-prs
# --------------------------------------------------------------------------
def omitted_row(res_id="RES-3", ref="kos-t-1/s2", **pr_ref):
    row = copy.deepcopy(base_tests.row(base_tests.world(), "RES-3"))
    row.update(res_id=res_id, locator=f"origin:{ref}")
    row["pr_ref"] = dict({"merge_authorization_ref": "PD-T-1#M-1"}, **pr_ref)
    return row


class DerivedValueTests(unittest.TestCase):
    def test_consistency_accepts_omitted_keys_and_released_derived(self):
        """V-WDOC-4 / V-WDOC-12: under w-doc-1 a live pr_merge branch row whose pr_ref omits number, head_sha and
        merge_commit has no KOS3102 / KOS3125; a table cell "released (derived)" matches an envelope still live; an
        unregistered, merged and deleted work PR head needs no row. The same row under t1-t5 is invalid (schema)."""
        with tempfile.TemporaryDirectory() as tmp:
            w = wdoc_world(rows=[omitted_row()])
            base_tests.write_project(tmp, w)
            code, data = run(tmp, "--consistency")
            self.assertEqual((code, tokens(data)), (0, []), data)
            table = [dict(omitted_row(), state="released (derived)")]
            base_tests.write_project(tmp, w, table_rows=table)
            code, data = run(tmp, "--consistency")
            self.assertEqual((code, tokens(data)), (0, []), data)
            t1 = base_tests.world()
            t1["assignment"]["extensions"][LEDGER]["rows"] = [omitted_row()]
            base_tests.write_project(tmp, t1)
            code, data = run(tmp, "--consistency")
            self.assertEqual(code, 2, data)
            self.assertIn("extension_schema_invalid", tokens(data))

    def test_derive_merged_offline_and_online(self):
        """V-WDOC-4: --derive-merged outputs the derived values with derived: true and the raw sha256 of the response
        bodies (online: the gh api --include body text; offline raw-text answers give the same digest)."""
        prs = [pr_item(7, "kos-t-1/s1", SHA_A, MERGED_7), pr_item(8, "kos-t-1/s2", SHA_C, state="open"), pr_item(3, "other/x", SHA_D, MERGED_7)]
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, wdoc_world(rows=[omitted_row(number=8)]))
            fake = FakeHosting(online_routes(prs, {7: DELETED_7}))
            with mock.patch.object(klc, "run", fake):
                code, data = run(tmp, "--derive-merged", "--repository", "acme/widget")
            self.assertEqual(code, 0, data)
            carriers = data["derived_merged"]["carriers"]
            self.assertEqual([item["pr"] for item in carriers], [7])
            self.assertTrue(carriers[0]["derived"])
            self.assertEqual((carriers[0]["head_sha"], carriers[0]["merge_commit"], carriers[0]["deletion_before"]), (SHA_A, SHA_B, SHA_A))
            body = json.dumps(pull_body(7, "kos-t-1/s1", SHA_A, MERGED_7))
            self.assertEqual(carriers[0]["raw_sha256"]["pull"], hashlib.sha256(body.encode()).hexdigest())
            self.assertEqual(data["derived_merged"]["rows"][0]["res_id"], "RES-3")
            self.assertEqual(data["derived_merged"]["rows"][0]["head_sha"], SHA_C)
            self.assertTrue(data["derived_merged"]["rows"][0]["derived"])
            self.assertEqual(data["carrier_enumeration"]["raw_sha256_basis"], klc.RAW_BODY_BASIS)
            self.assertTrue(all(call.startswith(REPO) for call in fake.calls))
            offline = carrier_observations(prs, {7: DELETED_7})
            offline["pulls"]["7"] = [200, None, body]
            offline["pulls"]["8"] = [200, pull_body(8, "kos-t-1/s2", SHA_C)]
            obs = write_json(tmp, "obs.json", offline)
            code, data2 = run(tmp, "--derive-merged", "--observations", obs)
            self.assertEqual(code, 0, data2)
            self.assertEqual(data2["derived_merged"]["carriers"][0]["raw_sha256"]["pull"], carriers[0]["raw_sha256"]["pull"])
            self.assertEqual(data2["derived_merged"]["carriers"][0]["head_ref_deleted_at"], carriers[0]["head_ref_deleted_at"])

    def test_query_failure_is_unknown_and_read_only(self):
        """V-WDOC-5: a failed hosting query (injected 5xx or 403) is hosting_observation_unavailable, exit 2, and the
        fixture directory snapshot is the same before and after the run."""
        prs = [pr_item(7, "kos-t-1/s1", SHA_A, MERGED_7)]
        for status in (500, 403):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as tmp:
                base_tests.write_project(tmp, wdoc_world(rows=[], history=[entry_7()]))
                broken = carrier_observations(prs, {7: DELETED_7})
                broken["pulls"]["7"] = [status, {"message": "no"}]
                obs = write_json(tmp, "obs.json", broken)
                before = base_tests.tree_digest(tmp)
                for mode in ("--derive-merged", "--closeout"):
                    code, data = run(tmp, mode, "--observations", obs)
                    self.assertEqual(code, 2, data)
                    self.assertIn("hosting_observation_unavailable", tokens(data))
                routes = online_routes(prs, {7: DELETED_7})
                routes[f"{REPO}/issues/7/events"] = (status, {"message": "no"})
                with mock.patch.object(klc, "run", FakeHosting(routes)):
                    code, data = run(tmp, "--derive-merged", "--repository", "acme/widget")
                self.assertEqual(code, 2, data)
                self.assertIn("hosting_observation_unavailable", tokens(data))
                self.assertEqual(base_tests.tree_digest(tmp), before)

    def test_reconcile_query_prs(self):
        """V-WDOC-17: --reconcile --query-prs reports the derived values and raw sha256 for rows with omitted pr_ref keys;
        a failed query exits 2."""
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, wdoc_world(rows=[omitted_row()]))
            data = carrier_observations([pr_item(8, "kos-t-1/s2", SHA_C, state="open")])
            data.update({"observer": "fixture", "observed_at": "2026-10-01T11:00:00+08:00", "method": "injected",
                         "resources": [{"locator": "origin:kos-t-1/s2", "observed": "present", "deleted_at": None}],
                         "open_pulls": {"kos-t-1/s2": [200, [pr_item(8, "kos-t-1/s2", SHA_C, state="open")]]}})
            data["pulls"]["8"] = [200, None, json.dumps(pull_body(8, "kos-t-1/s2", SHA_C))]
            obs = write_json(tmp, "obs.json", data)
            code, out = run(tmp, "--reconcile", "--query-prs", "--observations", obs)
            self.assertEqual(code, 0, out)
            self.assertEqual(out["query_prs"][0]["number"], 8)
            self.assertEqual(out["query_prs"][0]["head_sha"], SHA_C)
            self.assertTrue(out["query_prs"][0]["derived"])
            self.assertEqual(out["query_prs"][0]["raw_sha256"]["pull"], hashlib.sha256(json.dumps(pull_body(8, "kos-t-1/s2", SHA_C)).encode()).hexdigest())
            data["open_pulls"]["kos-t-1/s2"] = [502, {"message": "down"}]
            obs = write_json(tmp, "obs.json", data)
            code, out = run(tmp, "--reconcile", "--query-prs", "--observations", obs)
            self.assertEqual(code, 2, out)
            self.assertIn("hosting_observation_unavailable", tokens(out))


# --------------------------------------------------------------------------
# --reconcile --discover-prefix, --registration
# --------------------------------------------------------------------------
def reconcile_obs(open_answer, sha=SHA_C):
    return {"observer": "fixture", "observed_at": "2026-10-01T11:00:00+08:00", "method": "injected",
            "resources": [{"locator": "origin:kos-t-1/s9", "observed": "present", "deleted_at": None, "sha": sha}],
            "open_pulls": {"kos-t-1/s9": open_answer}}


DISCOVER_CASES = {
    "a": ([200, [pr_item(9, "kos-t-1/s9", SHA_C, state="open")]], 0, ["open_pr_head"]),
    "b": ([200, []], 1, ["resource_unregistered"]),
    "c": ([500, {"message": "boom"}], 2, ["hosting_observation_unavailable"]),
    "d": ([200, [pr_item(9, "kos-t-1/s9", SHA_C, state="open"), pr_item(10, "kos-t-1/s9", SHA_C, state="open")]], 1, ["resource_unregistered"]),
    "e": ([200, [pr_item(9, "kos-t-1/s9", SHA_D, state="open")]], 1, ["resource_unregistered"]),
}


class DiscoverTests(unittest.TestCase):
    def test_discover_prefix_offline(self):
        """V-WDOC-13 (offline): an unregistered ref under the prefix: (a) head of exactly one open PR with the same sha ->
        open_pr_head (KOS3127, info), no resource_unregistered; (b) no open PR, (d) two open PRs, (e) one open PR with a
        different sha -> resource_unregistered; (c) PR query failure -> hosting_observation_unavailable, exit 2."""
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, wdoc_world(rows=[]))
            for name, (answer, exit_code, expected) in sorted(DISCOVER_CASES.items()):
                with self.subTest(case=name):
                    obs = write_json(tmp, "obs.json", reconcile_obs(answer))
                    code, data = run(tmp, "--reconcile", "--observations", obs, "--discover-prefix", PREFIX)
                    self.assertEqual((code, tokens(data)), (exit_code, expected), data)
                    if name == "a":
                        self.assertEqual(data["tool_result"]["diagnostics"][0]["code"], "KOS3127")
                        self.assertEqual(data["reconcile_report"]["rows"][0]["tokens"], ["open_pr_head"])

    def test_discover_prefix_online(self):
        """V-WDOC-13 (online): the same five cases through observe_live (git ls-remote keeps the ref sha) and the
        pulls?head=<o>:<ref>&state=open GET of the extended LiveObserver; the PR query body digest is reported."""
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, wdoc_world(rows=[]))
            for name, (answer, exit_code, expected) in sorted(DISCOVER_CASES.items()):
                with self.subTest(case=name):
                    routes = {f"{REPO}/pulls": (answer[0], answer[1])}
                    fake = FakeHosting(routes, heads={"kos-t-1/s9": SHA_C})
                    with mock.patch.object(klc, "run", fake):
                        code, data = run(tmp, "--reconcile", "--discover-remote", "origin", "--discover-prefix", PREFIX, "--repository", "acme/widget")
                    self.assertEqual((code, tokens(data)), (exit_code, expected), data)
                    self.assertEqual(fake.calls, [f"{REPO}/pulls?head=acme%3Akos-t-1%2Fs9&state=open"])
                    self.assertEqual(data["open_pr_queries"][0]["raw_sha256"], hashlib.sha256(json.dumps(answer[1]).encode()).hexdigest())

    def test_merged_and_deleted_work_pr_head_is_silent(self):
        """V-WDOC-12 (regression): an unregistered work PR head, deleted at merge: --consistency needs no row for it and
        --reconcile --discover-prefix does not report it once it no longer exists."""
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, wdoc_world(rows=[]))
            code, data = run(tmp, "--consistency")
            self.assertEqual((code, tokens(data)), (0, []), data)
            obs = write_json(tmp, "obs.json", {"observer": "fixture", "observed_at": "2026-10-01T11:00:00+08:00", "method": "injected", "resources": []})
            code, data = run(tmp, "--reconcile", "--observations", obs, "--discover-prefix", PREFIX)
            self.assertEqual((code, tokens(data)), (0, []), data)

    def test_exception_pr_branch_registration_and_lingering(self):
        """V-WDOC-7 / V-WDOC-8: an exception-list PR branch under the prefix is not registered: --registration does not
        report registered_late (t1-t5 still does); if it still exists after the merge, --reconcile --discover-prefix
        reports token resource_unregistered with drift unregistered."""
        with tempfile.TemporaryDirectory() as tmp:
            for rules, expected in (("w-doc-1", []), ("t1-t5", ["registered_late"])):
                with self.subTest(rules=rules):
                    shutil.rmtree(Path(tmp) / "repo", ignore_errors=True)
                    repo = Path(tmp) / "repo"
                    repo.mkdir()
                    w = wdoc_world(rows=[]) if rules == "w-doc-1" else base_tests.world()
                    if rules == "t1-t5":
                        w["assignment"]["extensions"][LEDGER]["rows"] = []
                    base_tests.write_project(repo, w)
                    base_tests.git(repo, "init", "-q", "-b", "main")
                    base_tests.git(repo, "add", "docs")
                    base_tests.git(repo, "commit", "-q", "-m", "records")
                    base_tests.git(repo, "checkout", "-q", "-b", "kos-t-1/close")
                    w["assignment"]["updated_at"] = "2026-10-01T11:00:00+08:00"
                    base_tests.write_project(repo, w)
                    base_tests.git(repo, "commit", "-q", "-am", "closeout")
                    base_tests.git(repo, "checkout", "-q", "main")
                    code, data = run(repo, "--registration", "--git-dir", str(repo), "--branch", "kos-t-1/close", "--default-branch", "main")
                    self.assertEqual(tokens(data), expected, data)
            obs = write_json(repo, "obs.json", {"observer": "fixture", "observed_at": "2026-10-01T11:00:00+08:00", "method": "injected",
                                                "resources": [{"locator": "origin:kos-t-1/close", "observed": "present", "deleted_at": None, "sha": SHA_A}],
                                                "open_pulls": {"kos-t-1/close": [200, []]}})
            base_tests.write_project(repo, wdoc_world(rows=[]))
            code, data = run(repo, "--reconcile", "--observations", obs, "--discover-prefix", PREFIX)
            self.assertEqual((code, tokens(data)), (1, ["resource_unregistered"]), data)
            self.assertEqual(data["reconcile_report"]["rows"][0]["drift"], "unregistered")


# --------------------------------------------------------------------------
# --closeout under w-doc-1
# --------------------------------------------------------------------------
class CloseoutTests(unittest.TestCase):
    def closeout(self, w, observations=None, routes=None):
        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, w)
            if routes is not None:
                with mock.patch.object(klc, "run", FakeHosting(routes)):
                    return run(tmp, "--closeout", "--repository", "acme/widget")
            return run(tmp, "--closeout", "--observations", write_json(tmp, "obs.json", observations))

    def test_history_entry_matches_and_open_carrier_does_not_count(self):
        """V-WDOC-14 / V-WDOC-6: a merged carrier PR whose carrier_history entry equals the query passes, online and
        offline alike; an open carrier PR does not count; a missing entry, an entry differing from the query, or an
        entry without a merged carrier PR is ledger_drift (exit 1, blocks closed), each with its own message."""
        prs = [pr_item(7, "kos-t-1/s1", SHA_A, MERGED_7), pr_item(8, "kos-t-1/s2", SHA_C, state="open")]
        obs = carrier_observations(prs, {7: DELETED_7})
        code, data = self.closeout(wdoc_world(rows=[], history=[entry_7()]), obs)
        self.assertEqual((code, tokens(data)), (0, []), data)
        self.assertEqual(data["carrier_history"][0]["result"], "match")
        self.assertEqual(data["open_carriers"], [8])
        code, online = self.closeout(wdoc_world(rows=[], history=[entry_7()]), routes=online_routes(prs, {7: DELETED_7}))
        self.assertEqual((code, tokens(online)), (0, []), online)
        self.assertEqual(online["carrier_history"][0]["result"], data["carrier_history"][0]["result"])
        code, data = self.closeout(wdoc_world(rows=[], history=[]), obs)
        self.assertEqual((code, tokens(data)), (1, ["ledger_drift"]), data)
        self.assertEqual(messages(data, "ledger_drift"), ["merged carrier PR has no carrier_history entry"])
        for field, value in (("head_sha", SHA_D), ("merge_commit", SHA_D), ("merged_at", "2026-10-01T10:00:01+08:00"),
                             ("deletion_before", "unverifiable"), ("head_ref_deleted_at", None)):
            with self.subTest(field=field):
                code, data = self.closeout(wdoc_world(rows=[], history=[entry_7(**{field: value})]), obs)
                self.assertEqual((code, tokens(data)), (1, ["ledger_drift"]), data)
                self.assertEqual(messages(data, "ledger_drift"), [f"carrier_history entry differs from the query: [{field!r}]"])
        code, data = self.closeout(wdoc_world(rows=[], history=[entry_7(), entry_7(pr=11)]), obs)
        self.assertEqual(messages(data, "ledger_drift"), ["carrier_history entry has no merged carrier PR in the enumeration"])

    def test_retained_row_finalized_values(self):
        """V-WDOC-6: a row registered because its merge authorization kept the branch, finalized at closeout: equal to the
        query passes; a different head_sha is ledger_drift; omitted keys at closeout are ledger_drift (not finalized)."""
        prs = [pr_item(7, "kos-t-1/s2", SHA_C, MERGED_7)]
        obs = carrier_observations(prs, {7: DELETED_7})
        released = copy.deepcopy(base_tests.row(base_tests.world(), "RES-2"))
        released.update(locator="origin:kos-t-1/s2", pr_ref={"number": 7, "head_sha": SHA_C, "merge_commit": SHA_B, "merge_authorization_ref": "PD-T-1#M-1"})
        code, data = self.closeout(wdoc_world(rows=[released], history=[]), obs)
        self.assertEqual((code, tokens(data)), (0, []), data)
        wrong = copy.deepcopy(released)
        wrong["pr_ref"]["head_sha"] = SHA_D
        code, data = self.closeout(wdoc_world(rows=[wrong], history=[]), obs)
        self.assertEqual((code, tokens(data)), (1, ["ledger_drift"]), data)
        self.assertEqual(messages(data, "ledger_drift"), ["finalized row differs from the query: ['head_sha']"])
        open_row = copy.deepcopy(released)
        open_row["pr_ref"] = {"merge_authorization_ref": "PD-T-1#M-1"}
        code, data = self.closeout(wdoc_world(rows=[open_row], history=[]), obs)
        self.assertIn("pr_ref not finalized at closeout", messages(data, "ledger_drift"))

    def test_enumeration_page_failure(self):
        """V-WDOC-15: one failed page of the carrier PR enumeration (offline injection, or an online 5xx on page 2) is
        hosting_observation_unavailable, exit 2; no partial result is used."""
        prs = [pr_item(7, "kos-t-1/s1", SHA_A, MERGED_7)]
        obs = carrier_observations(prs, {7: DELETED_7})
        obs["carrier_pages"].append([500, {"message": "boom"}])
        code, data = self.closeout(wdoc_world(rows=[], history=[entry_7()]), obs)
        self.assertEqual((code, tokens(data)), (2, ["hosting_observation_unavailable"]), data)
        self.assertFalse(data["carrier_enumeration"]["complete"])
        full_page = [pr_item(100 + index, f"other/{index}", SHA_D) for index in range(100)]

        class Paged(FakeHosting):
            def __call__(self, command, cwd=None):
                if command[:2] == ["gh", "api"] and "pulls?state=all" in command[-1]:
                    self.calls.append(command[-1])
                    return (0, gh_text(200, full_page)) if command[-1].endswith("&page=1") else (0, gh_text(502, {"message": "down"}))
                return super().__call__(command, cwd)

        with tempfile.TemporaryDirectory() as tmp:
            base_tests.write_project(tmp, wdoc_world(rows=[], history=[]))
            fake = Paged({})
            with mock.patch.object(klc, "run", fake):
                code, data = run(tmp, "--closeout", "--repository", "acme/widget")
        self.assertEqual((code, tokens(data)), (2, ["hosting_observation_unavailable"]), data)
        self.assertEqual(fake.calls, [f"{REPO}/pulls?state=all&base=main&per_page=100&page=1", f"{REPO}/pulls?state=all&base=main&per_page=100&page=2"])

    def test_terminal_item_rules(self):
        """V-WDOC-19 (a)-(f), WDOC7-Q-04 and WDOC7-A-06: the closeout terminal item. (a) lifecycle closed, one terminal item
        last, its PR the merged prefix PR with the latest merged_at, no finalized values: no ledger_drift; (b) two terminal
        items, or one not last; (c) another prefix PR merged after the terminal item's PR; (d) a terminal item while the
        lifecycle is not closed; (e) the terminal item names the last work PR while the closeout PR merged later; (f)
        before the merge, the terminal item's pr is not the only open prefix PR; plus a right pr with a wrong head_ref, a
        closed-unmerged PR, a PR absent from the enumeration and a merged_at tie: all ledger_drift, with distinct messages."""
        work = pr_item(7, "kos-t-1/s1", SHA_A, MERGED_7)
        close_at = "2026-10-01T05:00:00Z"
        closeout = pr_item(9, "kos-t-1/close", SHA_C, close_at)
        terminal = {"pr": 9, "head_ref": "kos-t-1/close", "closeout_carrier": True}

        def closed_world(history):
            w = wdoc_world(rows=[], history=history)
            w["assignment"]["lifecycle"] = "closed"
            return w

        def verdict(w, prs, deleted=None):
            code, data = self.closeout(w, carrier_observations(prs, deleted or {7: DELETED_7, 9: "2026-10-01T05:00:03Z"}))
            return code, data

        bind = "closeout terminal item: not bound to the closeout PR (the only open carrier PR before the merge, or the merged carrier PR with the latest merged_at after it, with the same head_ref)"
        count = "closeout terminal item: at most one, and it must be the last item"
        life = "closeout terminal item: the Assignment lifecycle must be closed"
        code, data = verdict(closed_world([entry_7(), terminal]), [work, closeout])
        self.assertEqual((code, tokens(data)), (0, []), data)  # (a)
        self.assertEqual([item["result"] for item in data["carrier_history"]], ["match", "terminal_exempt"])
        code, data = verdict(closed_world([entry_7(), terminal]), [work, pr_item(9, "kos-t-1/close", SHA_C, state="open")])
        self.assertEqual((code, tokens(data)), (0, []), data)  # (a) before the merge: the only open prefix PR
        cases = {
            "b-two": (closed_world([entry_7(), terminal, terminal]), [work, closeout], [count]),
            "b-not-last": (closed_world([terminal, entry_7()]), [work, closeout], [count]),
            "c-later-merge": (closed_world([entry_7(), terminal]), [work, closeout, pr_item(10, "kos-t-1/late", SHA_D, "2026-10-01T06:00:00Z")],
                              [bind, "merged carrier PR has no carrier_history entry"]),
            "d-not-closed": (wdoc_world(rows=[], history=[entry_7(), terminal]), [work, closeout], [life]),
            "e-last-work-pr": (closed_world([{"pr": 7, "head_ref": "kos-t-1/s1", "closeout_carrier": True}]), [work, closeout],
                               [bind, "merged carrier PR has no carrier_history entry"]),
            "f-not-only-open": (closed_world([entry_7(), terminal]), [work, pr_item(9, "kos-t-1/close", SHA_C, state="open"),
                                                                      pr_item(10, "kos-t-1/other", SHA_D, state="open")], [bind]),
            "q04-head-ref": (closed_world([entry_7(), dict(terminal, head_ref="kos-t-1/wrong")]), [work, closeout], [bind]),
            "q04-closed-unmerged": (closed_world([entry_7(), terminal]), [work, pr_item(9, "kos-t-1/close", SHA_C, state="closed")], [bind]),
            "q04-absent": (closed_world([entry_7(), terminal]), [work], [bind]),
            "q04-tie": (closed_world([entry_7(), terminal]), [work, closeout, pr_item(10, "kos-t-1/tie", SHA_D, close_at)],
                        [bind, "merged carrier PR has no carrier_history entry"]),
        }
        for name, (w, prs, expected) in cases.items():
            with self.subTest(case=name):
                code, data = verdict(w, prs)
                self.assertEqual(code, 1, data)
                self.assertEqual(set(tokens(data)), {"ledger_drift"}, data)
                self.assertEqual(sorted(messages(data, "ledger_drift")), sorted(expected))
        self.assertEqual(len({bind, count, life}), 3)


# --------------------------------------------------------------------------
# V-ARC-12 parameterized entry; V-ID coverage of the W-DOC rows
# --------------------------------------------------------------------------
def mutated_docs(tmp, mutate):
    target = Path(tmp) / "docs"
    shutil.copytree(ROOT / "docs", target)
    path = target / "assignments" / "KOS-WORKSPACE-001.md"
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    start = next(index for index, line in enumerate(lines) if line.startswith("```kos-record"))
    end = next(index for index in range(start + 1, len(lines)) if lines[index].startswith("```"))
    envelope = json.loads("\n".join(lines[start + 1:end]))
    rows = envelope["extensions"]["kos.resource-ledger"]["rows"]
    table_line = mutate(rows)
    body = lines[:start + 1] + json.dumps(envelope, indent=2, ensure_ascii=False).split("\n") + lines[end:]
    if table_line is not None:
        body = [line for line in body if not line.startswith(table_line)]
    path.write_text("\n".join(body), encoding="utf-8")
    return target


class ArchiveDerivationTests(unittest.TestCase):
    def test_v_arc_12_parameterized(self):
        """V-WDOC-9: V-ARC-12 derives its expectation; through the parameterized entry, deleting one live row from the
        docs copy still passes without editing the test file, and adding a live row whose id is not among the original 17
        fails the subset guard."""
        with tempfile.TemporaryDirectory() as tmp:
            def drop(rows):
                victim = next(row for row in rows if row["res_id"] == "RES-41")
                rows.remove(victim)
                return "| RES-41 |"

            v_arc_12_check(self, mutated_docs(Path(tmp) / "one", drop))

            def add(rows):
                extra = copy.deepcopy(next(row for row in rows if row["res_id"] == "RES-41"))
                extra["res_id"] = "RES-99"
                rows.append(extra)
                return None

            with self.assertRaisesRegex(AssertionError, "subset guard"):
                v_arc_12_check(self, mutated_docs(Path(tmp) / "two", add))


class WdocCoverageTests(unittest.TestCase):
    def test_wdoc_vrows_are_listed_and_referenced(self):
        """V-WDOC-1..19 coverage (the V-COV-1 rule applied to the W-DOC rows): tests/fixtures/kos_workspace_vrows.json lists
        V-WDOC-1..19 under wdoc_steps.S1, without duplicates and in V-ID syntax, and each is named in at least one test
        method docstring. They are kept apart from the R2 steps lists, which V-COV-1 pins to exactly the 60 R2 V-IDs."""
        ids = VROWS["wdoc_steps"]["S1"]
        self.assertEqual(ids, [f"V-WDOC-{number}" for number in range(1, 20)])
        found = coverage.test_docstrings()
        for vid in ids:
            with self.subTest(vid=vid):
                self.assertRegex(vid, coverage.VID)
                self.assertIn(vid, found)
        self.assertEqual(set(ids) & set(coverage.listed_ids(VROWS)), set())


if __name__ == "__main__":
    unittest.main()

"""KOS-WORKSPACE-001 R2 S3: kos-ledger-check (scripts/kos_ledger_check.py) and the S3 additions of kos_workspace.py.

V rows (phase doc section 6.1): V-L01-1, V-L01-2, V-L01-7, V-L01-17, V-L01-18, V-L01-19, V-L01-21, V-L01-22,
V-L01-23, V-L01-25 (CLI part), V-L01-26, V-L02-4, V-MIG-1, V-X-5. It also carries the S2 post-merge verification
fixes R2S2-01, R2S2-02, R2S2-05, S2-Q-02, S2-Q-03, S2-Q-04 and S2-Q-05 (see the disposition section 6 追加 6).
Every test method names the V-ID(s) it covers in its docstring. Records are rendered from
tests/fixtures/kos_ledger_world.json into a temporary directory; hosting observations are injected
(tests/fixtures/kos_ledger_observations.json); git is only used on throw-away local repositories.
Standard library only; no network.
"""

import ast
import contextlib
import copy
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kos_ledger_check as klc  # noqa: E402
import kos_workspace as kw  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
WORLD = json.loads((FIXTURES / "kos_ledger_world.json").read_text(encoding="utf-8"))
OBS = json.loads((FIXTURES / "kos_ledger_observations.json").read_text(encoding="utf-8"))
EVENTS = json.loads((FIXTURES / "kos_ledger_events.json").read_text(encoding="utf-8"))
CASES = json.loads((FIXTURES / "kos_workspace_cases.json").read_text(encoding="utf-8"))
REPORTS = kw.load_schema("kos-workspace-reports-v1.schema.json")
AS_OF = "2026-10-01T12:00:00+08:00"
HEAD = "1" * 40
MERGE = "2" * 40
ROOTS = ["--records-root", "docs/assignments", "--records-root", "docs/authorizations", "--records-root", "docs/product-decisions"]


def cell(value, column):
    if value is None:
        return "null"
    if column == "retention":
        return value["class"]
    if isinstance(value, (dict, list)):
        return kw.compact_json(value)
    return str(value)


def render_assignment(envelope, columns=None, omitted=None, table_rows=None):
    columns = columns or WORLD["columns"]
    omitted = WORLD["omitted_columns"] if omitted is None else omitted
    rows = envelope.get("extensions", {}).get("kos.resource-ledger", {}).get("rows", [])
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows if table_rows is None else table_rows:
        lines.append("| " + " | ".join(cell(row.get(column), column) for column in columns) + " |")
    declared = "、".join(f"`{name}`" for name in omitted)
    prose = f"本节是 envelope 的派生视图。省略的列：{declared}（完整值见 envelope）。\n\n" if omitted else "本节是 envelope 的派生视图。\n\n"
    return (f"# {envelope['record_id']}\n\n```kos-record\n{json.dumps(envelope, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## Resource Ledger\n\n{prose}" + "\n".join(lines) + "\n\n## History\n\n- fixture\n")


def render_record(envelope):
    return f"# {envelope['record_id']}\n\n```kos-record\n{json.dumps(envelope, indent=2, ensure_ascii=False)}\n```\n"


def world():
    return copy.deepcopy(WORLD)


def rows_of(w):
    return w["assignment"]["extensions"]["kos.resource-ledger"]["rows"]


def row(w, res_id):
    return next(item for item in rows_of(w) if item["res_id"] == res_id)


def write_project(base, w=None, **render):
    w = w or world()
    base = Path(base)
    for sub in ("assignments", "authorizations", "product-decisions"):
        (base / "docs" / sub).mkdir(parents=True, exist_ok=True)
    (base / "docs" / "assignments" / f"{w['assignment']['record_id']}.md").write_text(render_assignment(w["assignment"], **render), encoding="utf-8")
    for auth in w["authorizations"]:
        (base / "docs" / "authorizations" / f"{auth['record_id']}.md").write_text(render_record(auth), encoding="utf-8")
    (base / "docs" / "product-decisions" / "PD-T-1.md").write_text(render_record(w["decision"]), encoding="utf-8")
    return base


def run_cli(base, *args, assignment="KOS-T-1"):
    out = io.StringIO()
    with contextlib.redirect_stderr(io.StringIO()):
        code = klc.main(["--project-root", str(base), *ROOTS, "--as-of", AS_OF, *args, assignment], stdout=out)
    data = json.loads(out.getvalue()) if out.getvalue() else None
    if data is not None:
        assert data["tool_result"]["exit_code"] == code
        assert kw.schema_errors(REPORTS, data["tool_result"]) == [], data["tool_result"]
        assert kw.evaluate_report(data["tool_result"]) == []
    return code, data


def tokens_of(data):
    return [item["token"] for item in data["tool_result"]["diagnostics"]]


def write_json(base, name, value):
    path = Path(base) / name
    path.write_text(json.dumps(value), encoding="utf-8")
    return str(path)


def tree_digest(base):
    digest = hashlib.sha256()
    for path in sorted(Path(base).rglob("*")):
        if path.is_file() and not path.is_symlink():
            digest.update(path.relative_to(base).as_posix().encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()


def terminal_world():
    """Every row in a terminal state: RES-1 released, RES-2 released, RES-3 transferred, RES-4 retained (evidence-hold
    until this Assignment closes)."""
    w = world()
    evidence = copy.deepcopy(row(w, "RES-2")["release_evidence"])
    row(w, "RES-1").update(state="released", release_evidence=dict(evidence, method="filesystem_stat", summary="lstat ENOENT"))
    row(w, "RES-1")["release_evidence"].pop("executor_statement")
    row(w, "RES-3").update(state="transferred", receiver={"owner": "KOS-T-2/executor", "record_ref": "KOS-T-2", "accepted_at": "2026-10-01T11:00:00+08:00"})
    rows_of(w).append({"res_id": "RES-4", "kind": "capture", "host": "vm-1", "locator": "/srv/kos-t-1/capture.png", "owner_lane": "KOS-T-1/executor",
                       "owner": "KOS-T-1/executor", "created_at": "2026-10-01T08:30:00+08:00", "created_at_source": "executor_clock",
                       "baseline": None, "resolution_state": "unresolved",
                       "retention": {"class": "evidence-hold", "owner": "KOS-T-1/executor", "until": {"event": "assignment_closed", "ref": "KOS-T-1"}},
                       "release_trigger": "assignment_close", "state": "retained", "evidence_refs": ["docs/evidence/KOS-T-1.md#capture"]})
    row(w, "RES-4")["baseline"] = "none"
    row(w, "RES-4").pop("resolution_state")
    return w


def git(base, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git", "-C", str(base), *args], capture_output=True, text=True, check=True, env=env).stdout


class FixtureTests(unittest.TestCase):
    def test_fixture_world_is_schema_valid(self):
        """V-L01-1 / V-L01-25: the fixture Assignment ledger, its AUTH extension and the terminal variant are valid
        kos.resource-ledger values (schema and reference evaluator agree)."""
        schema = kw.load_schema("kos-resource-ledger-v1.schema.json")
        for value, form in ((WORLD["assignment"]["extensions"]["kos.resource-ledger"], "assignment_extension"),
                            (terminal_world()["assignment"]["extensions"]["kos.resource-ledger"], "assignment_extension"),
                            (WORLD["authorizations"][1]["extensions"]["kos.resource-ledger"], "branch_delete_authorization_extension")):
            self.assertEqual(kw.schema_errors(schema, value, form), [])
            self.assertEqual(kw.evaluate_resource_ledger(value, form), [])


class CloseoutTests(unittest.TestCase):
    def test_closeout_passes_when_every_row_is_terminal(self):
        """V-L01-1: released (with release_evidence), transferred (complete receiver) and retained inside this Assignment's
        lifecycle (evidence-hold until assignment_closed of this Assignment) pass the closeout gate with exit 0."""
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_cli(write_project(tmp, terminal_world()), "--closeout")
            self.assertEqual(code, 0, data)
            self.assertEqual([item["terminal"] for item in data["rows"]], [True, True, True, True])
            self.assertFalse(data["tool_result"]["non_authoritative"])

    def test_closeout_blocks_every_non_terminal_state(self):
        """V-L01-2: live, observed_absent, release-failed, an unresolved field, keep retention and evidence-hold for another
        gate each block the closeout with exit 1 (row_not_terminal / row_unresolved_field)."""
        evidence = {"released_by": "x", "observed_at": "2026-10-01T09:00:00+08:00", "method": "git_ls_remote", "evidence_ref": "docs/x.md"}
        cases = (
            ("live", lambda r: (r.update(state="live"), r.pop("release_evidence")), "row_not_terminal"),
            ("observed_absent", lambda r: r.update(state="observed_absent", release_evidence=evidence), "row_not_terminal"),
            ("release_failed", lambda r: r.update(state="release-failed", failure_reason="permission denied"), "row_not_terminal"),
            ("unresolved", lambda r: r.update(state="released", release_evidence=evidence, owner=None, resolution_state="unresolved"), "row_unresolved_field"),
            ("keep", lambda r: r.update(state="retained", retention={"class": "keep", "owner": "x", "reason": "y", "review_by": "2027-01-01T00:00:00+08:00"}), "row_not_terminal"),
            ("other_gate", lambda r: r.update(state="retained", evidence_refs=["docs/x.md"],
                                              retention={"class": "evidence-hold", "owner": "x", "until": {"event": "gate_closed", "ref": "G-1"}}), "row_not_terminal"),
            ("future_date", lambda r: r.update(state="retained", evidence_refs=["docs/x.md"],
                                               retention={"class": "evidence-hold", "owner": "x", "until": "2026-12-01T00:00:00+08:00"}), "row_not_terminal"),
        )
        for name, mutate, token in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                w = terminal_world()
                mutate(row(w, "RES-1"))
                base = write_project(tmp, w)
                before = tree_digest(base)
                code, data = run_cli(base, "--closeout")
                self.assertEqual(code, 1, data)
                self.assertIn(token, tokens_of(data))
                self.assertEqual({item["res_id"] for item in data["tool_result"]["diagnostics"]}, {"RES-1"})
                self.assertEqual(tree_digest(base), before)

    def test_closeout_24h_rule_and_exemption(self):
        """V-L01-23: a non-exempt row written within 24h blocks (recent_write_24h); an ephemeral derived_data / cache row
        without evidence_refs is exempt; a cache row with evidence_refs is not; a write later than as-of + 300 s is clock_skew."""
        recent = "2026-10-01T11:00:00+08:00"
        with tempfile.TemporaryDirectory() as tmp:
            w = terminal_world()
            base = write_project(tmp, w)
            code, data = run_cli(base, "--closeout", "--observations", write_json(tmp, "o.json", {"last_writes": {"RES-4": recent}}))
            self.assertEqual((code, tokens_of(data)), (1, ["recent_write_24h"]))
            code, data = run_cli(base, "--closeout", "--observations", write_json(tmp, "o.json", {"last_writes": {"RES-4": "2026-09-30T11:59:59+08:00"}}))
            self.assertEqual(code, 0)
            code, data = run_cli(base, "--closeout", "--observations", write_json(tmp, "o.json", {"last_writes": {"RES-4": "2026-10-01T12:05:01+08:00"}}))
            self.assertIn("clock_skew", tokens_of(data))
        for kind, refs, expected in (("cache", None, 0), ("derived_data", None, 0), ("cache", ["docs/x.md"], 1), ("worktree", None, 1)):
            with self.subTest(kind=kind, refs=refs), tempfile.TemporaryDirectory() as tmp:
                w = terminal_world()
                target = row(w, "RES-1")
                target.update(kind=kind, locator="/srv/kos-t-1/" + kind)
                if refs:
                    target["evidence_refs"] = refs
                code, data = run_cli(write_project(tmp, w), "--closeout", "--observations", write_json(tmp, "o.json", {"last_writes": {"RES-1": recent}}))
                self.assertEqual(code, expected, data)
                self.assertEqual(data["rows"][0]["closeout_24h_exempt"], expected == 0)


class ReconcileTests(unittest.TestCase):
    def observations(self, resources):
        return {"observer": "fixture observer", "observed_at": "2026-10-01T11:30:00+08:00", "method": "injected (fixture)", "resources": resources}

    def present_all(self, w):
        return [{"locator": item["locator"], "observed": "absent" if item["state"] == "released" else "present", "deleted_at": None} for item in rows_of(w)]

    def assertReport(self, data):
        report = data["reconcile_report"]
        self.assertEqual(kw.schema_errors(REPORTS, report), [], report)
        self.assertEqual(kw.evaluate_report(report), [])
        for item in report["rows"]:
            self.assertLessEqual({"res_id", "recorded_state", "observed", "drift", "observer", "observed_at", "method"}, set(item))
        return report

    def test_reconcile_reports_out_of_ledger_deletion(self):
        """V-L01-7: a live row observed absent -> ledger_drift (exit 1), suggested_state observed_absent (never released),
        deletion_time_unknown when the deletion time cannot be observed; the report validates against kos-workspace-reports-v1."""
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            base = write_project(tmp, w)
            code, data = run_cli(base, "--reconcile", "--observations", write_json(tmp, "o.json", self.observations(self.present_all(w))))
            self.assertEqual(code, 0, data)
            self.assertEqual({item["drift"] for item in self.assertReport(data)["rows"]}, {"none"})
            resources = self.present_all(w)
            resources[2]["observed"] = "absent"
            code, data = run_cli(base, "--reconcile", "--observations", write_json(tmp, "o.json", self.observations(resources)))
            self.assertEqual(code, 1)
            entry = next(item for item in self.assertReport(data)["rows"] if item["res_id"] == "RES-3")
            self.assertEqual((entry["drift"], entry["suggested_state"], entry["deleted_at"]), ("absent", "observed_absent", None))
            self.assertEqual(sorted(tokens_of(data)), ["deletion_time_unknown", "ledger_drift"])
            resources[2]["deleted_at"] = "2026-10-01T11:00:00+08:00"
            code, data = run_cli(base, "--reconcile", "--observations", write_json(tmp, "o.json", self.observations(resources)))
            self.assertEqual((code, tokens_of(data)), (1, ["ledger_drift"]))
            self.assertNotEqual(next(item for item in data["reconcile_report"]["rows"] if item["res_id"] == "RES-3").get("suggested_state"), "released")

    def test_reconcile_reports_unregistered_resource(self):
        """V-L01-21: a resource present but not in the ledger -> resource_unregistered (exit 1) with recorded_state null and
        drift unregistered; a released row whose locator is present again is reported the same way; an unobservable resource
        exits 2 (hosting_observation_unavailable), never 0."""
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            base = write_project(tmp, w)
            resources = self.present_all(w) + [{"locator": "origin:kos-t-1/stray", "observed": "present", "deleted_at": None}]
            code, data = run_cli(base, "--reconcile", "--observations", write_json(tmp, "o.json", self.observations(resources)))
            self.assertEqual((code, tokens_of(data)), (1, ["resource_unregistered"]))
            entry = next(item for item in self.assertReport(data)["rows"] if item["drift"] == "unregistered")
            self.assertEqual((entry["res_id"], entry["recorded_state"], entry["locator"]), (None, None, "origin:kos-t-1/stray"))
            resources = self.present_all(w)
            resources[1]["observed"] = "present"
            code, data = run_cli(base, "--reconcile", "--observations", write_json(tmp, "o.json", self.observations(resources)))
            self.assertEqual((code, tokens_of(data)), (1, ["resource_unregistered"]))
            resources = self.present_all(w)
            resources[0]["observed"] = "unobservable"
            code, data = run_cli(base, "--reconcile", "--observations", write_json(tmp, "o.json", self.observations(resources)))
            self.assertEqual((code, tokens_of(data)), (2, ["hosting_observation_unavailable"]))
            self.assertReport(data)

    def test_reconcile_rejects_malformed_observations(self):
        """V-L01-7 / S2-Q-03: observations without observer / observed_at / method, or with an unknown observed value, exit 2."""
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp)
            for value in ({"resources": []}, dict(self.observations([]), observed_at="yesterday"),
                          self.observations([{"locator": "origin:kos-t-1/s2", "observed": "gone"}])):
                with self.subTest(value=value):
                    code, data = run_cli(base, "--reconcile", "--observations", write_json(tmp, "o.json", value))
                    self.assertEqual(code, 2)
                    self.assertIn("observation_input_invalid", tokens_of(data))

    def test_live_reconcile_ls_remote_failure_exits_2(self):
        """V-L01-7 / S2-Q-03 (end to end): live observation with a remote that git ls-remote cannot reach is unobservable and
        exits 2 (hosting_observation_unavailable), not 0."""
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            for item in rows_of(w):
                item["locator"] = item["locator"].replace("origin:", "nosuchremote:") if item["kind"] == "branch" else item["locator"]
            row(w, "RES-1")["host"] = "another-host"
            base = write_project(tmp, w)
            git(base, "init", "-q")
            code, data = run_cli(base, "--reconcile")
            self.assertEqual(code, 2, data)
            self.assertIn("hosting_observation_unavailable", tokens_of(data))
            self.assertEqual({item["observed"] for item in data["reconcile_report"]["rows"]}, {"unobservable"})


class ConsistencyDigestSizeTests(unittest.TestCase):
    def test_consistency_table_versus_envelope(self):
        """V-L01-18: a table that matches the envelope (retention shown as retention.class, omitted columns declared) exits 0;
        a changed cell, a missing row or a non-null field neither shown nor declared omitted exits 1."""
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            code, data = run_cli(write_project(tmp, w), "--consistency")
            self.assertEqual(code, 0, data)
            self.assertEqual(data["declared_omitted"], sorted(WORLD["omitted_columns"]))
            changed = copy.deepcopy(rows_of(w))
            changed[2]["state"] = "released"
            code, data = run_cli(write_project(tmp, w, table_rows=changed), "--consistency")
            self.assertEqual((code, tokens_of(data)), (1, ["ledger_table_mismatch"]))
            code, data = run_cli(write_project(tmp, w, table_rows=rows_of(w)[:2]), "--consistency")
            self.assertEqual((code, tokens_of(data)), (1, ["ledger_table_mismatch"]))
            code, data = run_cli(write_project(tmp, w, omitted=["release_evidence", "pr_ref"]), "--consistency")
            self.assertEqual(code, 1)
            self.assertEqual([(item["token"], item["path"]) for item in data["tool_result"]["diagnostics"]],
                             [("ledger_column_undeclared", "## Resource Ledger.created_at_source")])

    def test_digest_reproduces_snapshot_and_is_canonical(self):
        """V-L01-17: --digest over the 2c19376 snapshot rows reproduces 16382c62…; key order and whitespace do not change the
        digest, a value change does; a "1.0-proposed" ledger needs --accept-proposed and is non_authoritative."""
        snapshot = CASES["digest_snapshot"]
        w = world()
        w["assignment"]["extensions"]["kos.resource-ledger"]["rows"] = copy.deepcopy(snapshot["rows"])
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp, w, columns=["res_id", "state"], omitted=[])
            code, data = run_cli(base, "--digest")
            self.assertEqual((code, data["digest"]["sha256"]), (0, snapshot["sha256"]))
            text = (base / "docs" / "assignments" / "KOS-T-1.md").read_text(encoding="utf-8")
            envelope = json.loads(re.search(r"```kos-record\n(.*?)\n```", text, re.S).group(1))
            envelope["extensions"]["kos.resource-ledger"]["rows"] = [dict(reversed(list(item.items()))) for item in envelope["extensions"]["kos.resource-ledger"]["rows"]]
            (base / "docs" / "assignments" / "KOS-T-1.md").write_text(text.replace(re.search(r"```kos-record\n(.*?)\n```", text, re.S).group(1),
                                                                                    json.dumps(envelope, separators=(",", ":"))), encoding="utf-8")
            self.assertEqual(run_cli(base, "--digest")[1]["digest"]["sha256"], snapshot["sha256"])
            w["assignment"]["extensions"]["kos.resource-ledger"]["rows"][0]["state"] = "released"
            self.assertNotEqual(run_cli(write_project(tmp, w, columns=["res_id"], omitted=[]), "--digest")[1]["digest"]["sha256"], snapshot["sha256"])
            w = world()
            w["assignment"]["extensions"]["kos.resource-ledger"]["version"] = "1.0-proposed"
            base = write_project(tmp, w)
            code, data = run_cli(base, "--digest")
            self.assertEqual((code, tokens_of(data)), (2, ["extension_version_unsupported"]))
            code, data = run_cli(base, "--digest", "--accept-proposed")
            self.assertEqual(code, 0)
            self.assertTrue(data["tool_result"]["non_authoritative"])

    def test_digest_at_commit_reads_git_history(self):
        """V-L01-17: --digest --at-commit reads the Assignment of that commit with git show (read-only)."""
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            base = write_project(tmp, w)
            git(base, "init", "-q")
            git(base, "add", "docs")
            git(base, "commit", "-q", "-m", "c1")
            first = git(base, "rev-parse", "HEAD").strip()
            expected = kw.rows_digest(rows_of(w))
            row(w, "RES-3")["state"] = "retained"
            write_project(tmp, w)
            code, data = run_cli(base, "--digest", "--at-commit", first, "--git-dir", str(base))
            self.assertEqual((code, data["digest"]["sha256"]), (0, expected))
            self.assertNotEqual(run_cli(base, "--digest")[1]["digest"]["sha256"], expected)

    def test_size_budget(self):
        """V-L01-19: an envelope at or above 75% of the Profile max_envelope_bytes -> envelope_size_budget (exit 1); below passes."""
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp)
            size = run_cli(base, "--size")[1]["size"]["envelope_bytes"]
            for limit, expected in ((size * 4 // 3 + 1, 0), (size * 4 // 3, 1), (size, 1)):
                with self.subTest(limit=limit):
                    profile = write_json(tmp, "profile.json", {"record_envelopes": {"mode": "optional", "limits": {"max_envelope_bytes": limit}}})
                    code, data = run_cli(base, "--size", "--profile", profile)
                    self.assertEqual(code, expected, data)
                    self.assertEqual(tokens_of(data), ["envelope_size_budget"] if expected else [])


class TimelinessTests(unittest.TestCase):
    def run_events(self, name, as_of=AS_OF):
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp)
            out = io.StringIO()
            code = klc.main(["--project-root", str(base), *ROOTS, "--as-of", as_of, "--timeliness", "--events",
                             write_json(tmp, "e.json", EVENTS[name]), "KOS-T-1"], stdout=out)
            return code, json.loads(out.getvalue())

    def test_t2_t3_deadlines(self):
        """V-L01-22: write-back exactly 24h after the deletion and a reconcile exactly 24h after the PR merge pass; one second
        later is carrier_writeback_overdue (T2) / reconcile_overdue (T3), exit 1."""
        code, data = self.run_events("on_time", "2026-10-03T00:00:00+08:00")
        self.assertEqual(code, 0, data)
        self.assertEqual({item["rule"] for item in data["timeliness"]}, {"T2", "T3"})
        code, data = self.run_events("late", "2026-10-03T00:00:00+08:00")
        self.assertEqual((code, sorted(tokens_of(data))), (1, ["carrier_writeback_overdue", "reconcile_overdue"]))

    def test_unknown_deletion_time(self):
        """V-L01-22: an out-of-ledger deletion whose time cannot be observed reports deletion_time_unknown and counts the T2
        deadline from the observation time; missing write-back past the deadline is overdue."""
        code, data = self.run_events("unknown_deletion_time", "2026-10-03T00:00:00+08:00")
        self.assertEqual((code, tokens_of(data)), (1, ["deletion_time_unknown"]))
        self.assertEqual(data["timeliness"][0]["from"], "2026-10-01T12:00:00+08:00")
        events = copy.deepcopy(EVENTS["unknown_deletion_time"])
        events["events"] = events["events"][:1]
        EVENTS["_tmp"] = events
        try:
            code, data = self.run_events("_tmp", "2026-10-02T12:00:01+08:00")
        finally:
            EVENTS.pop("_tmp")
        self.assertEqual(sorted(tokens_of(data)), ["carrier_writeback_overdue", "deletion_time_unknown"])


class RegistrationTests(unittest.TestCase):
    def commit(self, base, w, message):
        write_project(base, w)
        git(base, "add", "docs")
        git(base, "commit", "-q", "-m", message)

    def test_t0_first_commit_registration_and_immutable_created_at(self):
        """V-L01-26: a branch whose first commit after the merge-base lacks its row -> registered_late (exit 1); registered in the
        first commit -> pass; a later default-branch commit that changes created_at / created_at_source -> registration_rewritten."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            git(base, "init", "-q", "-b", "main")
            w = world()
            rows_of(w)[:] = rows_of(w)[:2]
            self.commit(base, w, "main 1")
            args = ("--registration", "--git-dir", str(base), "--remote", "origin")
            code, data = run_cli(base, *args)
            self.assertEqual(code, 0, data)
            git(base, "checkout", "-q", "-b", "kos-t-1/late")
            (base / "notes.txt").write_text("work\n", encoding="utf-8")
            git(base, "add", "notes.txt")
            git(base, "commit", "-q", "-m", "work first")
            late = copy.deepcopy(w)
            rows_of(late).append(dict(row(world(), "RES-3"), res_id="RES-9", locator="origin:kos-t-1/late"))
            self.commit(base, late, "register later")
            code, data = run_cli(base, *args, "--branch", "kos-t-1/late")
            self.assertEqual((code, tokens_of(data)), (1, ["registered_late"]))
            git(base, "checkout", "-q", "main")
            git(base, "checkout", "-q", "-b", "kos-t-1/s2")
            on_time = copy.deepcopy(w)
            rows_of(on_time).append(row(world(), "RES-3"))
            self.commit(base, on_time, "register first")
            code, data = run_cli(base, *args, "--branch", "kos-t-1/s2")
            self.assertEqual(code, 0, data)
            self.assertTrue(data["registered_in_first_commit"])
            git(base, "checkout", "-q", "main")
            rewritten = copy.deepcopy(w)
            row(rewritten, "RES-2")["created_at"] = "2026-10-01T08:11:00+08:00"
            self.commit(base, rewritten, "rewrite created_at")
            code, data = run_cli(base, *args)
            self.assertEqual((code, tokens_of(data)), (1, ["registration_rewritten"]))
            (base / "notes2.txt").write_text("x\n", encoding="utf-8")
            git(base, "add", "notes2.txt")
            git(base, "commit", "-q", "-m", "unrelated")
            code, data = run_cli(base, *args)
            self.assertEqual(tokens_of(data), ["registration_rewritten"])  # one diagnostic per change, not per later commit
            self.assertEqual([item["to"] for item in data["rewrites"]], ["2026-10-01T08:11:00+08:00"])
            git(base, "checkout", "-q", "-b", "kos-t-1/empty")
            code, data = run_cli(base, *args, "--branch", "kos-t-1/empty")
            self.assertIsNone(data["first_commit"])
            self.assertEqual(tokens_of(data), ["registration_rewritten"])  # nothing committed on the branch yet: T0 not due


class BranchDeleteCheckCliTests(unittest.TestCase):
    def run_check(self, observations=None, w=None, extra=()):
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp, w)
            obs = write_json(tmp, "obs.json", observations or OBS["positive"])
            code, data = run_cli(base, "--branch-delete-check", "RES-3", "--observations", obs, *extra(tmp) if callable(extra) else extra)
            receipt = data.get("branch_delete_receipt")
            if receipt is not None:
                self.assertEqual(kw.schema_errors(REPORTS, receipt), [], receipt)
                self.assertEqual(kw.evaluate_report(receipt), [])
                self.assertFalse(receipt["executed"])
                self.assertLessEqual(receipt["exit_code"], code)  # the receipt covers predicates 1-6; the activity check adds to the tool exit
            self.assertNotIn("remote_head_unverifiable", tokens_of(data))
            return code, data

    def observed3(self, data):
        return data["branch_delete_receipt"]["predicates"][2]

    def test_positive_receipt_keeps_full_bodies(self):
        """V-L01-25 (CLI) / R2S2-01: with a private User-owned repository the exact plan-unavailable 403 passes predicate 3; the
        receipt keeps the status codes and the complete response bodies, including documentation_url."""
        code, data = self.run_check()
        self.assertEqual(code, 0, data)
        observed = self.observed3(data)["observed"]
        self.assertEqual((observed["repository_private"], observed["repository_owner_type"], observed["n1_item3"]), (True, "User", "passed"))
        self.assertEqual(json.loads(observed["rules_body"]), OBS["positive"]["branch_rules"][1])
        self.assertIn("documentation_url", json.loads(observed["rules_body"]))
        self.assertEqual(json.loads(observed["repository_body"]), OBS["positive"]["repository"][1])
        self.assertEqual(json.loads(observed["branch_body"]), OBS["positive"]["branch"][1])

    def test_n1_item3_requires_private_user_repository(self):
        """V-L01-25 (CLI) / R2S2-01: the exact plan-unavailable 403 on a public repository, an Organization-owned repository, or a
        repository body without private / owner.type exits 2 (branch_rules_unverifiable)."""
        repo = OBS["positive"]["repository"][1]
        bodies = {
            "public": dict(repo, private=False, visibility="public"),
            "organization": dict(repo, owner={"login": "acme", "type": "Organization"}),
            "missing_private": {key: value for key, value in repo.items() if key not in ("private", "visibility")},
            "missing_owner": {key: value for key, value in repo.items() if key != "owner"},
            "missing_owner_type": dict(repo, owner={"login": "acme"}),
        }
        for name, body in bodies.items():
            with self.subTest(case=name):
                code, data = self.run_check(dict(OBS["positive"], repository=[200, body]))
                self.assertEqual(code, 2, data)
                self.assertEqual((self.observed3(data)["result"], self.observed3(data)["token"]), ("unknown", "branch_rules_unverifiable"))
                self.assertEqual(tokens_of(data), ["branch_rules_unverifiable"])

    def test_unverifiable_ruleset_and_failed_ls_remote_exit_2(self):
        """V-L01-25 (CLI) / S2-Q-03 (end to end): any other 403 / 404 / 5xx from the rules endpoint and a failed git ls-remote exit 2;
        the S3 tool never emits remote_head_unverifiable (KOS3527)."""
        for status, body in ((403, {"message": "Resource not accessible by integration"}), (404, {"message": "Not Found"}), (502, None)):
            with self.subTest(status=status):
                code, data = self.run_check(dict(OBS["positive"], branch_rules=[status, body]))
                self.assertEqual((code, tokens_of(data)), (2, ["branch_rules_unverifiable"]))
        code, data = self.run_check(dict(OBS["positive"], ls_remote=None))
        self.assertEqual((code, tokens_of(data)), (2, ["hosting_observation_unavailable"]))

    def test_s2q02_negatives_through_checked_evaluator(self):
        """V-L01-25 / V-X-2 / S2-Q-02: issuer_role differing only in case or surrounding whitespace -> exit 2; a supersedes
        predecessor that is active or revoked -> exit 2; a row host that differs from the AUTH repository host -> exit 1
        (predicate 2); predicate 3 protected null or missing -> exit 1; predicate 4 merged false although head and merge SHAs
        match -> exit 1."""
        def issuer(text):
            def mutate(w):
                w["authorizations"][1]["authorization"]["issuer_role"] = text
            return mutate

        def predecessor(status):
            def mutate(w):
                old = copy.deepcopy(w["authorizations"][1])
                old["record_id"], old["status"] = "AUTH-T-DEL-0", status
                w["authorizations"].append(old)
                w["authorizations"][1]["authorization"]["supersedes_ref"] = "AUTH-T-DEL-0"
            return mutate

        approver = WORLD["assignment"]["responsibilities"]["product_approver"]
        record_cases = (
            ("issuer_case", issuer(approver.lower()), 2, 6, "authorization_issuer_mismatch"),
            ("issuer_whitespace", issuer(f" {approver} "), 2, 6, "authorization_issuer_mismatch"),
            ("predecessor_active", predecessor("active"), 2, 6, "supersedes_chain_invalid"),
            ("predecessor_revoked", predecessor("revoked"), 2, 6, "supersedes_chain_invalid"),
            ("row_host", lambda w: row(w, "RES-3").update(host="gitlab.com"), 1, 2, "repo_mismatch"),
        )
        for name, mutate, exit_code, predicate, token in record_cases:
            with self.subTest(case=name):
                w = world()
                mutate(w)
                code, data = self.run_check(w=w)
                self.assertEqual(code, exit_code, data)
                self.assertEqual(data["branch_delete_receipt"]["predicates"][predicate - 1]["token"], token)
        branch = OBS["positive"]["branch"][1]
        pull = OBS["positive"]["pull"][1]
        observation_cases = (
            ("protected_null", dict(OBS["positive"], branch=[200, dict(branch, protected=None)]), 3, "default_or_protected_branch"),
            ("protected_missing", dict(OBS["positive"], branch=[200, {key: value for key, value in branch.items() if key != "protected"}]), 3, "default_or_protected_branch"),
            ("merged_false", dict(OBS["positive"], pull=[200, dict(pull, merged=False)]), 4, "pr_not_merged"),
        )
        for name, observations, predicate, token in observation_cases:
            with self.subTest(case=name):
                code, data = self.run_check(observations)
                self.assertEqual(code, 1, data)
                self.assertEqual(data["branch_delete_receipt"]["predicates"][predicate - 1]["token"], token)

    def test_activity_check_uses_earliest_record_at_or_after_deletion(self):
        """V-L01-25 (CLI) / R2S2-02 / S2-Q-04: with two deletions of the same ref the check takes the earliest branch_deletion
        record at or after the deletion start; an older record never counts; no record -> unverifiable, exit 2."""
        activity = OBS["activity"]
        ref = "refs/heads/kos-t-1/s2"
        check = kw.verify_deletion_activity_since(activity, ref, HEAD, kw.parse_datetime("2026-10-01T11:00:00+08:00"))
        self.assertEqual((check["status"], check["activity_id"]), ("verified", 202))
        check = kw.verify_deletion_activity_since(activity, ref, HEAD, kw.parse_datetime("2026-10-01T11:00:01+08:00"))
        self.assertEqual((check["status"], check["activity_id"]), ("verified", 202))
        check = kw.verify_deletion_activity_since(activity, ref, HEAD, kw.parse_datetime("2026-10-01T11:00:02+08:00"))
        self.assertEqual((check["status"], check["activity_id"]), ("mismatch", 303))
        self.assertEqual(kw.verify_deletion_activity_since(activity, ref, HEAD, kw.parse_datetime("2026-10-01T13:00:01+08:00"))["status"], "unverifiable")
        self.assertEqual(kw.verify_deletion_activity_since(activity, ref, HEAD, datetime(2026, 10, 1, 3))["status"], "unverifiable")
        self.assertEqual(kw.verify_deletion_activity(activity, ref, HEAD)["status"], "mismatch")  # S2 function: latest record (kept, not used by S3 tools)
        for deleted_at, expected_code, expected_tokens in (("2026-10-01T11:00:00+08:00", 0, []), ("2026-10-01T11:30:00+08:00", 1, ["remote_head_mismatch"]),
                                                            ("2026-10-01T13:30:00+08:00", 2, ["hosting_observation_unavailable"])):
            with self.subTest(deleted_at=deleted_at):
                code, data = self.run_check(extra=lambda tmp: ("--activity", write_json(tmp, "a.json", activity), "--deleted-at", deleted_at))
                self.assertEqual((code, tokens_of(data)), (expected_code, expected_tokens))

    def test_live_observer_parses_gh_include_and_reads_only(self):
        """V-L01-25 (CLI): the live observer issues only GET reads (gh api --include, git remote get-url, git ls-remote) and parses
        status and body; a non-zero ls-remote is None (unavailable) and an absent ref is ""."""
        calls = []
        responses = {
            "repos/acme/widget": "HTTP/2.0 200 OK\nContent-Type: application/json\n\n" + json.dumps(OBS["positive"]["repository"][1]),
            "repos/acme/widget/rules/branches/kos-t-1/s2": "HTTP/2.0 403 Forbidden\r\nX-A: b\r\n\r\n" + json.dumps(OBS["positive"]["branch_rules"][1]),
        }

        def runner(command, cwd):
            calls.append(command)
            if command[:2] == ["gh", "api"]:
                return 0, responses.get(command[-1], "garbage")
            if command[:3] == ["git", "remote", "get-url"]:
                return 0, "git@github.com:acme/widget.git\n"
            return (0, f"{HEAD}\trefs/heads/kos-t-1/s2\n") if command[-1].endswith("s2") else (2, "")

        observer = klc.LiveObserver(Path("."), runner)
        self.assertEqual(observer.repository("acme", "widget"), (200, OBS["positive"]["repository"][1]))
        self.assertEqual(observer.branch_rules("acme", "widget", "kos-t-1/s2"), (403, OBS["positive"]["branch_rules"][1]))
        self.assertEqual(observer.pull("acme", "widget", 7), (0, None))
        self.assertEqual(observer.remote_url("origin"), "git@github.com:acme/widget.git")
        self.assertEqual(observer.ls_remote("origin", "refs/heads/kos-t-1/s2"), HEAD)
        self.assertIsNone(observer.ls_remote("origin", "refs/heads/other"))
        for command in calls:
            self.assertNotIn("-X", command)
            self.assertNotIn("--method", command)
            self.assertFalse({"push", "delete", "--delete", "DELETE"} & set(command), command)

    def test_pulls_key_does_not_overwrite_repository_raw_sha(self):
        """G33-F K5 / A2: a fake runner drives LiveObserver through the predicate-3 raw-sha loop. The pulls key has more
        than two slashes and does not contain /branches/, so it does not overwrite repository_body_raw_sha256."""
        repo_body = json.dumps(OBS["positive"]["repository"][1])
        branch_body = json.dumps(OBS["positive"]["branch"][1])
        rules_body = json.dumps(OBS["positive"]["branch_rules"][1])
        pull_body = json.dumps(OBS["positive"]["pull"][1])

        def fake(command, cwd):
            if command[:2] == ["gh", "api"]:
                path = command[-1]
                if path.endswith("/pulls/7"):
                    body, status = pull_body, "200 OK"
                elif "/rules/" in path:
                    body, status = rules_body, "403 Forbidden"
                elif "/branches/" in path:
                    body, status = branch_body, "200 OK"
                elif path.count("/") == 2:
                    body, status = repo_body, "200 OK"
                else:
                    body, status = "{}", "404 Not Found"
                return 0, f"HTTP/2.0 {status}\n\n{body}"
            if command[:3] == ["git", "remote", "get-url"]:
                return 0, "https://github.com/acme/widget.git\n"
            if len(command) >= 2 and command[1] == "ls-remote":
                return 0, "1111111111111111111111111111111111111111\trefs/heads/kos-t-1/s2\n"
            return 1, ""

        seen = {}
        real = klc.LiveObserver

        class Driven(real):
            def __init__(self, cwd, runner=klc.run):
                super().__init__(cwd, fake)
                seen["observer"] = self

        klc.LiveObserver = Driven
        try:
            with tempfile.TemporaryDirectory() as tmp:
                code, data = run_cli(write_project(tmp), "--branch-delete-check", "RES-3")
        finally:
            klc.LiveObserver = real
        self.assertEqual(code, 0, data)
        pull_key = "repos/acme/widget/pulls/7"
        repo_key = "repos/acme/widget"
        self.assertIn(pull_key, seen["observer"].raw_sha256)
        self.assertGreater(pull_key.count("/"), 2)
        self.assertNotIn("/branches/", pull_key)
        observed = self.observed3(data)["observed"]
        self.assertEqual(observed["repository_body_raw_sha256"], hashlib.sha256(repo_body.encode("utf-8")).hexdigest())
        self.assertNotEqual(observed["repository_body_raw_sha256"], seen["observer"].raw_sha256[pull_key])
        self.assertEqual(seen["observer"].raw_sha256[repo_key], observed["repository_body_raw_sha256"])


class ReadyMigrationTests(unittest.TestCase):
    def test_ready_gate_reservation_policy(self):
        """V-L02-4: needs non-empty with env_policy none or null -> reservation_unresolved (exit 1); a resolved policy with a
        reservation per needed kind passes; an unresolved ledger field also blocks --ready."""
        reservation = {"version": "1.0", "needs": ["simulator"], "env_policy": "clone-per-task",
                       "reservations": [{"kind": "simulator", "allowed_ops": ["boot"], "release_trigger": "assignment_close", "base_env_id": "sim-base"}]}
        cases = (("resolved", reservation, 0, []),
                 ("policy_none", dict(reservation, env_policy="none", reservations=[]), 1, ["reservation_unresolved"]),
                 ("policy_null", dict(reservation, env_policy=None, resolution_state="unresolved", reservations=[]), 1, ["reservation_unresolved"]),
                 ("no_needs", {"version": "1.0", "needs": [], "env_policy": "none", "reservations": []}, 0, []))
        for name, value, expected, expected_tokens in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                w = world()
                w["assignment"]["extensions"]["kos.environment-reservation"] = value
                code, data = run_cli(write_project(tmp, w), "--ready")
                self.assertEqual((code, tokens_of(data)), (expected, expected_tokens))
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            row(w, "RES-1").update(baseline=None, resolution_state="unresolved")
            code, data = run_cli(write_project(tmp, w), "--ready")
            self.assertEqual((code, tokens_of(data)), (1, ["row_unresolved_field"]))

    def test_migration_combinations(self):
        """V-MIG-1: (1) an Assignment without any kos.* extension is skipped and noted, no diagnostics, exit 0; (2) one that adopts
        kos.* but has no ledger -> ledger_missing (exit 1); (3) a "1.0-proposed" ledger without --accept-proposed exits 2 and with it
        is non_authoritative; (4) an Assignment that was never migrated keeps its file unchanged; (5) a Profile with
        record_envelopes.mode required exits 2 (profile_mode_unsupported)."""
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            w["assignment"].pop("extensions")
            base = write_project(tmp, w, omitted=[])
            before = tree_digest(base)
            code, data = run_cli(base, "--closeout")
            self.assertEqual((code, tokens_of(data)), (0, []))
            self.assertIn("not adopted", data["skipped"]["reason"])
            self.assertEqual(tree_digest(base), before)
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            w["assignment"]["extensions"].pop("kos.resource-ledger")
            code, data = run_cli(write_project(tmp, w, omitted=[]), "--closeout")
            self.assertEqual((code, tokens_of(data)), (1, ["ledger_missing"]))
        with tempfile.TemporaryDirectory() as tmp:
            w = terminal_world()
            for name in ("kos.resource-ledger", "kos.environment-reservation"):
                w["assignment"]["extensions"][name]["version"] = "1.0-proposed"
            base = write_project(tmp, w)
            code, data = run_cli(base, "--closeout")
            self.assertEqual(code, 2)
            self.assertIn("extension_version_unsupported", tokens_of(data))
            code, data = run_cli(base, "--closeout", "--accept-proposed")
            self.assertEqual(code, 0, data)
            self.assertTrue(data["tool_result"]["non_authoritative"])
            self.assertIn("proposed_version_non_authoritative", tokens_of(data))
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp, terminal_world())
            profile = write_json(tmp, "profile.json", {"record_envelopes": {"mode": "required"}})
            code, data = run_cli(base, "--closeout", "--profile", profile)
            self.assertEqual((code, tokens_of(data)), (2, ["profile_mode_unsupported"]))
            profile = write_json(tmp, "profile.json", {"record_envelopes": {"mode": "optional", "record_roots": ["docs/assignments"]}})
            out = io.StringIO()
            code = klc.main(["--project-root", str(base), "--profile", profile, "--as-of", AS_OF, "--closeout", "KOS-T-1"], stdout=out)
            self.assertEqual(code, 0, out.getvalue())


class SafetyTests(unittest.TestCase):
    def test_every_mode_leaves_the_record_tree_unchanged(self):
        """V-X-5: every kos-ledger-check mode only reads; the record tree is byte-identical before and after each run."""
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp)
            git(base, "init", "-q", "-b", "main")
            git(base, "add", "docs")
            git(base, "commit", "-q", "-m", "c1")
            obs = write_json(tmp, "obs.json", OBS["positive"])
            events = write_json(tmp, "events.json", EVENTS["on_time"])
            before = tree_digest(base / "docs")
            for args in (("--closeout",), ("--ready",), ("--consistency",), ("--digest",), ("--size",), ("--timeliness", "--events", events),
                         ("--registration", "--git-dir", str(base)), ("--branch-delete-check", "RES-3", "--observations", obs),
                         ("--reconcile", "--observations", write_json(tmp, "r.json", {"observer": "o", "observed_at": AS_OF, "method": "m", "resources": []}))):
                with self.subTest(mode=args[0]):
                    code, _data = run_cli(base, *args)
                    self.assertIn(code, (0, 1, 2))
                    self.assertEqual(tree_digest(base / "docs"), before)
            self.assertEqual(git(base, "status", "--porcelain", "docs"), "")

    def test_symlinked_records_are_reported(self):
        """V-X-5 / R2S2-05: a symlinked record file or directory is not skipped silently: record_unreadable (exit 2) with KOS2107,
        or KOS2106 when the link resolves outside the project root."""
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            base = write_project(tmp)
            (Path(outside) / "x.md").write_text(render_record(WORLD["decision"]), encoding="utf-8")
            os.symlink(base / "docs" / "product-decisions" / "PD-T-1.md", base / "docs" / "product-decisions" / "PD-LINK.md")
            code, data = run_cli(base, "--closeout")
            self.assertEqual(code, 2)
            messages = [item["message"] for item in data["tool_result"]["diagnostics"] if item["token"] == "record_unreadable"]
            self.assertTrue(any(message.startswith("KOS2107") for message in messages), messages)
            os.remove(base / "docs" / "product-decisions" / "PD-LINK.md")
            os.symlink(Path(outside) / "x.md", base / "docs" / "product-decisions" / "PD-OUT.md")
            os.symlink(outside, base / "docs" / "authorizations" / "linked-dir")
            records, found = kw.load_records_checked(base, ["docs/assignments", "docs/authorizations", "docs/product-decisions"])
            messages = sorted(item.message for item in found)
            self.assertEqual([item.token for item in found], ["record_unreadable", "record_unreadable"])
            self.assertTrue(all(message.startswith("KOS2106") for message in messages), messages)
            self.assertEqual(kw.exit_code_for(found), 2)
            self.assertEqual(sorted(item["record_id"] for item in records), ["AUTH-T-DEL", "AUTH-T-PHASE", "KOS-T-1", "PD-T-1"])

    def test_usage_errors_exit_64(self):
        """V-L01-25 (CLI): no mode, two modes, an unknown option or a bad --as-of are usage errors (exit 64)."""
        with tempfile.TemporaryDirectory() as tmp:
            base = write_project(tmp)
            for args in ((), ("--closeout", "--ready"), ("--closeout", "--bogus"), ("--closeout", "--as-of", "noon")):
                with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(klc.main(["--project-root", str(base), *ROOTS, *args, "KOS-T-1"], stdout=io.StringIO()), 64)


class CodeTableTests(unittest.TestCase):
    def test_s3_codes_and_unverifiable_tokens(self):
        """V-L01-25 / S2-Q-03: the S3 codes are appended without collisions; no unverifiable / unavailable token maps to exit 0
        except the listed KOS3527 (carried to S7); the S3 tools never reference KOS3527 or the S2 functions they supersede."""
        for code, entry in kw.S3_CODES.items():
            self.assertEqual(kw.CODES[code], entry)
            self.assertEqual(kw.TOKEN_TO_CODE[entry[0]], code)
        self.assertEqual(len(kw.TOKEN_TO_CODE), len(kw.CODES))
        for code, (token, exit_code) in kw.CODES.items():
            if re.search(r"unverifiable|unavailable", token) and code not in kw.UNVERIFIABLE_EXIT0_EXCEPTIONS:
                with self.subTest(token=token):
                    self.assertNotEqual(exit_code, 0)
        # FIX-2 [S7R] (a): the KOS3527 exit-0 exception is removed (KOS3527 maps to 2); synced with the code table
        self.assertEqual(kw.UNVERIFIABLE_EXIT0_EXCEPTIONS, frozenset())
        self.assertEqual(kw.CODES["KOS3527"], ("remote_head_unverifiable", 2))
        source = (ROOT / "scripts" / "kos_ledger_check.py").read_text(encoding="utf-8")
        self.assertNotIn("KOS3527", source)
        self.assertNotIn("remote_head_unverifiable", source)
        tree = ast.parse(source)
        called = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "kw"}
        self.assertFalse(called & set(kw.SUPERSEDED_FOR_TOOLS), called & set(kw.SUPERSEDED_FOR_TOOLS))
        self.assertLessEqual({"evaluate_branch_delete_checked", "verify_deletion_activity_since", "load_records_checked"}, called)
        self.assertEqual(set(kw.SUPERSEDED_FOR_TOOLS.values()), {"evaluate_branch_delete_checked", "verify_deletion_activity_since", "load_records_checked"})

    def test_enums_match_schema_and_resolution_state_parity(self):
        """V-L01-24 / S2-Q-04: EVIDENCE_METHODS and CREATED_AT_SOURCES equal the schema enums; resolution_state "resolved" is
        rejected by both the schema and the reference evaluator."""
        schema = kw.load_schema("kos-resource-ledger-v1.schema.json")
        text = json.dumps(schema)
        values = [set(json.loads("[" + item + "]")) for item in re.findall(r'"enum": \[([^\]]*)\]', text)]
        self.assertIn(set(kw.EVIDENCE_METHODS), values)
        self.assertIn(set(kw.CREATED_AT_SOURCES), values)
        valid = next(case["value"] for case in CASES["cases"] if case["name"] == "row_null_owner_unresolved")
        resolved = dict(valid, resolution_state="resolved")
        self.assertEqual(kw.evaluate_ledger_row(valid), [])
        self.assertEqual(kw.schema_errors(schema, valid, "row"), [])
        self.assertNotEqual(kw.evaluate_ledger_row(resolved), [])
        self.assertNotEqual(kw.schema_errors(schema, resolved, "row"), [])

    def test_vrow_tests_contain_assertions(self):
        """V-COV-1 / S2-Q-05: every test method whose docstring cites a V-ID contains at least one assert* call."""
        vid = re.compile(r"(?<![A-Za-z0-9-])V-[A-Z0-9]+(?:-[0-9]+)?(?![A-Za-z0-9])")
        for path in sorted((ROOT / "tests").glob("test_*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name.startswith("test_") and vid.search(ast.get_docstring(node) or ""):
                    calls = {sub.func.attr for sub in ast.walk(node) if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)}
                    with self.subTest(test=f"{path.name}::{node.name}"):
                        self.assertTrue(any(name.startswith("assert") for name in calls), calls)


# --------------------------------------------------------------------------
# Appended in S4 under AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX (tests for the two scoped fixes only; nothing above is
# changed). Placed after the main guard because the file is append-only here; tests/run.sh uses unittest discovery.
# --------------------------------------------------------------------------
class LedgerFixS4Tests(unittest.TestCase):
    PATH = "docs/assignments/KOS-T-1.md"

    def commit(self, base, w, message):
        write_project(base, w)
        git(base, "add", "docs")
        git(base, "commit", "-q", "-m", message)
        return git(base, "rev-parse", "HEAD").strip()

    def test_registration_fails_closed_when_git_show_fails(self):
        """V-L01-26 / S3-Q-02 / R2S3-06: ledger_rows_at returns no rows only when git ls-tree proves the path is absent from the
        commit's tree; a commit whose Assignment blob cannot be read (object missing) or an unknown revision is unreadable, and
        --registration exits 2 with record_unreadable instead of silently passing; commits before the file existed still pass."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            git(base, "init", "-q", "-b", "main")
            git(base, "config", "gc.auto", "0")
            (base / "README").write_text("before the record\n", encoding="utf-8")
            git(base, "add", "README")
            git(base, "commit", "-q", "-m", "no record yet")
            before = git(base, "rev-parse", "HEAD").strip()
            w = world()
            rows_of(w)[:] = rows_of(w)[:2]
            first = self.commit(base, w, "record 1")
            w["assignment"]["title"] = "changed title, same rows"
            self.commit(base, w, "record 2")
            args = ("--registration", "--git-dir", str(base))
            code, data = run_cli(base, *args)
            self.assertEqual((code, tokens_of(data)), (0, []))
            self.assertEqual(klc.ledger_rows_at(base, before, self.PATH), {})
            self.assertIsNone(klc.ledger_rows_at(base, "0" * 40, self.PATH))
            blob = git(base, "rev-parse", f"{first}:{self.PATH}").strip()
            os.remove(base / ".git" / "objects" / blob[:2] / blob[2:])
            self.assertIsNone(klc.ledger_rows_at(base, first, self.PATH))
            code, data = run_cli(base, *args)
            self.assertEqual(code, 2, data)
            self.assertEqual(tokens_of(data), ["record_unreadable"])
            self.assertEqual(data["tool_result"]["diagnostics"][0]["path"], f"{first}:{self.PATH}")
            self.assertEqual(data["tool_result"]["diagnostics"][0]["code"], kw.TOKEN_TO_CODE["record_unreadable"])

    def test_live_observer_url_encodes_branch_names(self):
        """V-L01-25 (CLI) / R2S3-05: branch() and branch_rules() URL-encode the branch name (urllib.parse.quote, safe="/"), so a
        ref containing "#" or "%" is requested as itself; "/" separators and ordinary names are unchanged."""
        calls = []

        def runner(command, cwd):
            calls.append(command[-1])
            return 0, "HTTP/2.0 404 Not Found\n\n{}"

        observer = klc.LiveObserver(Path("."), runner)
        for name, encoded in (("kos-t-1/s2", "kos-t-1/s2"), ("a#b", "a%23b"), ("a%2Fb", "a%252Fb"), ("x/a b#c%d", "x/a%20b%23c%25d")):
            with self.subTest(name=name):
                calls.clear()
                observer.branch("acme", "widget", name)
                observer.branch_rules("acme", "widget", name)
                self.assertEqual(calls, [f"repos/acme/widget/branches/{encoded}", f"repos/acme/widget/rules/branches/{encoded}"])


# --------------------------------------------------------------------------
# Inserted in FIX-1 under AUTH-KOS-WORKSPACE-001-R2-E1-FIX ([E1] section 2.2). Nothing above is changed; the S4 tests
# after this block are unchanged and the main guard moves to the end of the file (R2S4-09 / S4-Q-07).
# --------------------------------------------------------------------------
class LedgerFixFix1Tests(unittest.TestCase):
    PATH = "docs/assignments/KOS-T-1.md"

    def repo(self, tmp):
        base = Path(tmp)
        git(base, "init", "-q", "-b", "main")
        git(base, "config", "gc.auto", "0")
        (base / "README").write_text("before the record\n", encoding="utf-8")
        git(base, "add", "README")
        git(base, "commit", "-q", "-m", "no record yet")
        return base, git(base, "rev-parse", "HEAD").strip()

    def commit(self, base, w, message):
        write_project(base, w)
        git(base, "add", "docs")
        git(base, "commit", "-q", "-m", message)
        return git(base, "rev-parse", "HEAD").strip()

    def commit_text(self, base, text, message):
        (base / self.PATH).parent.mkdir(parents=True, exist_ok=True)
        (base / self.PATH).write_text(text, encoding="utf-8")
        git(base, "add", "docs")
        git(base, "commit", "-q", "-m", message)
        return git(base, "rev-parse", "HEAD").strip()

    def small_world(self):
        w = world()
        rows_of(w)[:] = rows_of(w)[:2]
        return w

    def test_full_tree_absence_proof_from_a_subdirectory(self):
        """V-L01-26 / R2S4-01 / S4-Q-02: the absence proof uses git ls-tree --full-tree, so --git-dir pointing at a subdirectory
        gives the same answers as the top level: a commit before the file existed has no rows, a commit whose blob cannot be
        read is unreadable (it was "absent, 0 rows" with a cwd-relative ls-tree), and --registration from the subdirectory
        exits 2 instead of passing."""
        with tempfile.TemporaryDirectory() as tmp:
            base, before = self.repo(tmp)
            first = self.commit(base, self.small_world(), "record 1")
            sub = base / "docs"
            self.assertEqual(klc.ledger_rows_at(sub, before, self.PATH), {})
            self.assertEqual(sorted(klc.ledger_rows_at(sub, first, self.PATH)), ["RES-1", "RES-2"])
            self.assertIs(klc.path_in_tree(sub, first, self.PATH), True)
            self.assertIs(klc.path_in_tree(sub, before, self.PATH), False)
            code, data = run_cli(base, "--registration", "--git-dir", str(sub))
            self.assertEqual((code, tokens_of(data), data["rows_on_default"]), (0, [], 2))
            blob = git(base, "rev-parse", f"{first}:{self.PATH}").strip()
            os.remove(base / ".git" / "objects" / blob[:2] / blob[2:])
            self.assertIsNone(klc.ledger_rows_at(sub, first, self.PATH))
            code, data = run_cli(base, "--registration", "--git-dir", str(sub))
            self.assertEqual((code, tokens_of(data)), (2, ["record_unreadable"]))

    def test_path_absent_from_the_whole_history_is_unreadable(self):
        """V-L01-26 / R2S4-01: an --assignment-path that no default-branch commit contains is record_unreadable (exit 2), never
        "0 rows, exit 0"; the correct path still passes."""
        with tempfile.TemporaryDirectory() as tmp:
            base, _before = self.repo(tmp)
            self.commit(base, self.small_world(), "record 1")
            code, data = run_cli(base, "--registration", "--git-dir", str(base), "--assignment-path", "docs/assignments/NOPE.md")
            self.assertEqual((code, tokens_of(data)), (2, ["record_unreadable"]))
            self.assertEqual(data["rows_on_default"], 0)
            code, data = run_cli(base, "--registration", "--git-dir", str(base), "--assignment-path", self.PATH)
            self.assertEqual((code, tokens_of(data)), (0, []))

    def test_unclosed_repeated_missing_and_nested_envelopes_are_unreadable(self):
        """V-L01-26 / R2S4-05 (klc part): ledger_rows_at extracts the envelope with kos_validate.py's line-by-line extraction; a
        file that exists but whose kos-record fence is unclosed (truncated), repeated, missing, or only present inside another
        code block (nested) is unreadable (None, exit 2), never "no rows"; a well-formed blob still yields its rows."""
        good = render_assignment(self.small_world()["assignment"])
        fence = good.index("```kos-record")
        envelope_block = good[fence:good.index("\n```\n", fence) + 5]
        cases = {
            "truncated": good[:good.index("\n```\n", fence)] + "\n",
            "repeated": good + "\n" + envelope_block,
            "missing": good.replace(envelope_block, ""),
        }
        cases["nested"] = good[:fence] + "```text\n" + envelope_block.replace("\n```\n", "\n") + "```\n" + good[fence + len(envelope_block):]
        with tempfile.TemporaryDirectory() as tmp:
            base, _before = self.repo(tmp)
            ok = self.commit_text(base, good, "good")
            self.assertEqual(sorted(klc.ledger_rows_at(base, ok, self.PATH)), ["RES-1", "RES-2"])
            for name, text in cases.items():
                with self.subTest(case=name):
                    rev = self.commit_text(base, text, name)
                    self.assertIsNone(klc.ledger_rows_at(base, rev, self.PATH))
                    envelope, _codes = klc.envelope_from_text(text, name)
                    self.assertIsNone(envelope)
            write_project(base, self.small_world())  # readable working tree; the history keeps the four bad blobs
            code, data = run_cli(base, "--registration", "--git-dir", str(base))
            self.assertEqual(code, 2, data)
            self.assertEqual(set(tokens_of(data)), {"record_unreadable"})
            self.assertEqual(len(tokens_of(data)), len(cases))

    def test_branch_submode_treats_unreadable_as_unreadable(self):
        """V-L01-26 / R2S4-01: in the --branch sub-mode an unreadable envelope at the branch head or at its first commit is
        record_unreadable (exit 2), not "no rows" (which used to report registered_late, exit 1)."""
        with tempfile.TemporaryDirectory() as tmp:
            base, _before = self.repo(tmp)
            w = self.small_world()
            self.commit(base, w, "record 1")
            git(base, "checkout", "-q", "-b", "kos-t-1/s2")
            good = render_assignment(w["assignment"])
            self.commit_text(base, good[:good.index("\n```\n", good.index("```kos-record"))] + "\n", "truncated on the branch")
            git(base, "checkout", "-q", "main")
            code, data = run_cli(base, "--registration", "--git-dir", str(base), "--branch", "kos-t-1/s2")
            self.assertEqual(code, 2, data)
            self.assertEqual(tokens_of(data), ["record_unreadable", "record_unreadable"])
            self.assertIsNone(data["registered_in_first_commit"])
            self.assertNotIn("registered_late", tokens_of(data))

    def test_registration_without_git_is_unreadable(self):
        """V-L01-26 / R2S4-06 (klc part): with no git on PATH --registration reports tool_unavailable and record_unreadable and
        exits 2 (it used to exit 1); the KOS3517 exit mapping itself is unchanged (carried to FIX-2)."""
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as empty:
            base, _before = self.repo(tmp)
            self.commit(base, self.small_world(), "record 1")
            saved = os.environ.get("PATH")
            os.environ["PATH"] = empty
            try:
                code, data = run_cli(base, "--registration", "--git-dir", str(base))
            finally:
                os.environ["PATH"] = saved
            self.assertEqual(code, 2, data)
            self.assertEqual(sorted(tokens_of(data)), ["record_unreadable", "tool_unavailable"])
            self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["tool_unavailable"]][1], 1)
            # a branch whose merge-base / rev-list fails is unreadable as well (exit 2, not 1)
            code, data = run_cli(base, "--registration", "--git-dir", str(base), "--branch", "kos-t-1/none", "--branch-ref", "kos-t-1/none")
            self.assertEqual((code, sorted(tokens_of(data))), (2, ["record_unreadable", "tool_unavailable"]), data)

    def test_tool_unavailable_messages_carry_the_documented_prefix(self):
        """B16: the tool_unavailable (KOS3517) diagnostic message starts with the documented prefix
        'probe unavailable: ' (contract-registry KOS3517 row), so callers can recognise an unavailable
        probe without parsing prose; other tokens do not carry the prefix and the exit code is unchanged."""
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as empty:
            base, _before = self.repo(tmp)
            self.commit(base, self.small_world(), "record 1")
            saved = os.environ.get("PATH")
            os.environ["PATH"] = empty
            try:
                code, data = run_cli(base, "--registration", "--git-dir", str(base))
            finally:
                os.environ["PATH"] = saved
            self.assertEqual(code, 2, data)
            diagnostics = data["tool_result"]["diagnostics"]
            prefixed = [item for item in diagnostics if item["token"] == "tool_unavailable"]
            self.assertTrue(prefixed, data)
            for item in prefixed:
                self.assertTrue(item["message"].startswith(kw.PREFIX_TOOL_UNAVAILABLE), item["message"])
            for item in diagnostics:
                if item["token"] != "tool_unavailable":
                    self.assertFalse(item["message"].startswith(kw.PREFIX_TOOL_UNAVAILABLE), item["message"])
            # the exit code of KOS3517 itself is unchanged (1); only the marker was added
            self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["tool_unavailable"]][1], 1)

    def test_remote_tracking_branch_names_and_default_branch(self):
        """V-L01-26 / S5-Q-08 / S6-Q-05: --branch origin/<b> without --branch-ref derives the locator ref <b> (no false
        registered_late); a remote-tracking-looking name that does not resolve is a usage error (64). Without --default-branch
        the remote-tracking origin/main is used, so a local main that lags behind does not hide a later rewrite; an explicit
        local --default-branch main that differs from origin/main is a usage error (64)."""
        with tempfile.TemporaryDirectory() as tmp:
            base, _before = self.repo(tmp)
            w = self.small_world()
            self.commit(base, w, "record 1")
            git(base, "checkout", "-q", "-b", "kos-t-1/s2")
            on_time = copy.deepcopy(w)
            rows_of(on_time).append(row(world(), "RES-3"))
            branch_head = self.commit(base, on_time, "register first")
            git(base, "update-ref", "refs/remotes/origin/kos-t-1/s2", branch_head)
            git(base, "checkout", "-q", "main")
            args = ("--registration", "--git-dir", str(base), "--remote", "origin")
            code, data = run_cli(base, *args, "--branch", "origin/kos-t-1/s2")
            self.assertEqual((code, tokens_of(data)), (0, []), data)
            self.assertEqual((data["locator"], data["registered_in_first_commit"]), ("origin:kos-t-1/s2", True))
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(klc.main(["--project-root", str(base), *ROOTS, *args, "--branch", "origin/kos-t-1/none", "KOS-T-1"],
                                          stdout=io.StringIO()), 64)
            local_main = git(base, "rev-parse", "HEAD").strip()
            rewritten = copy.deepcopy(w)
            row(rewritten, "RES-2")["created_at"] = "2026-10-01T08:11:00+08:00"
            remote_main = self.commit(base, rewritten, "rewrite on the remote")
            git(base, "update-ref", "refs/remotes/origin/main", remote_main)
            git(base, "reset", "-q", "--hard", local_main)
            code, data = run_cli(base, *args)
            self.assertEqual((code, tokens_of(data), data["default_branch"]), (1, ["registration_rewritten"], "origin/main"))
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(klc.main(["--project-root", str(base), *ROOTS, *args, "--default-branch", "main", "KOS-T-1"],
                                          stdout=io.StringIO()), 64)
            code, data = run_cli(base, *args, "--default-branch", "origin/main")
            self.assertEqual((code, tokens_of(data)), (1, ["registration_rewritten"]))
            git(base, "update-ref", "refs/remotes/origin/main", local_main)
            code, data = run_cli(base, *args, "--default-branch", "main")
            self.assertEqual((code, tokens_of(data), data["default_branch"]), (0, [], "main"))

    def test_consistency_requires_pr_ref_on_live_pr_merge_branch_rows(self):
        """V-L01-18 / R2S5-03 / S5-Q-03 / R2S6-07 (tool part): --consistency reports row_unresolved_field (exit 1) for a
        non-terminal pr_merge branch row without pr_ref; a row with pr_ref.number passes; a released
        row is not re-checked."""
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_cli(write_project(tmp), "--consistency")
            self.assertEqual((code, tokens_of(data)), (0, []))
        for name, mutate in (("missing", lambda r: r.pop("pr_ref")),):  # null / non-integer values are already schema-invalid (exit 2)
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                w = world()
                mutate(row(w, "RES-3"))
                code, data = run_cli(write_project(tmp, w), "--consistency")
                self.assertEqual((code, tokens_of(data)), (1, ["row_unresolved_field"]), data)
                self.assertEqual(data["tool_result"]["diagnostics"][0]["res_id"], "RES-3")
        with tempfile.TemporaryDirectory() as tmp:
            w = world()
            row(w, "RES-2").pop("pr_ref")
            code, data = run_cli(write_project(tmp, w), "--consistency")
            self.assertEqual((code, tokens_of(data)), (0, []))

    def test_prior_predicate3_token_is_kept_at_the_call_site(self):
        """V-L01-25 (CLI) / S3-Q-04: a protected branch on a public repository with the exact plan-unavailable 403: predicate 3
        becomes branch_rules_unverifiable (exit 2) through N-1 item 3, and the call site keeps the original token in
        observed.prior_token (default_or_protected_branch) and as a diagnostic; the positive case has no prior_token."""
        cases = BranchDeleteCheckCliTests()
        repo = dict(OBS["positive"]["repository"][1], private=False, visibility="public")
        branch = dict(OBS["positive"]["branch"][1], protected=True)
        code, data = cases.run_check(dict(OBS["positive"], repository=[200, repo], branch=[200, branch]))
        predicate = data["branch_delete_receipt"]["predicates"][2]
        self.assertEqual((code, predicate["result"], predicate["token"]), (2, "unknown", "branch_rules_unverifiable"))
        self.assertEqual(predicate["observed"]["prior_token"], "default_or_protected_branch")
        self.assertEqual(sorted(tokens_of(data)), ["branch_rules_unverifiable", "default_or_protected_branch"])
        code, data = cases.run_check(dict(OBS["positive"], repository=[200, dict(repo, default_branch="kos-t-1/s2")]))
        self.assertEqual(data["branch_delete_receipt"]["predicates"][2]["observed"]["prior_token"], "default_or_protected_branch")
        code, data = cases.run_check(dict(OBS["positive"], repository=[200, repo]))
        self.assertNotIn("prior_token", data["branch_delete_receipt"]["predicates"][2]["observed"])
        self.assertEqual(tokens_of(data), ["branch_rules_unverifiable"])
        code, data = cases.run_check()
        self.assertEqual(code, 0, data)
        self.assertNotIn("prior_token", data["branch_delete_receipt"]["predicates"][2]["observed"])

    def test_live_observer_pull_path(self):
        """V-L01-25 (CLI) / S4-Q-04 U8: LiveObserver.pull requests repos/<owner>/<repo>/pulls/<number> through gh api --include
        with the GitHub JSON Accept header and parses the status and body."""
        calls = []

        def runner(command, cwd):
            calls.append(command)
            return 0, 'HTTP/2.0 200 OK\ncontent-type: application/json\n\n{"number": 7, "merged": true}'

        status, body = klc.LiveObserver(Path("."), runner).pull("acme", "widget", 7)
        self.assertEqual((status, body), (200, {"number": 7, "merged": True}))
        self.assertEqual(calls, [["gh", "api", "--include", "-H", "Accept: application/vnd.github+json", "repos/acme/widget/pulls/7"]])

    def test_main_guard_is_the_last_statement(self):
        """V-COV-1 / R2S4-09 / S4-Q-07: the main guard is the last top-level statement, so running the file directly runs every
        test class (the same set as unittest discovery)."""
        tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
        last = tree.body[-1]
        self.assertIsInstance(last, ast.If)
        self.assertEqual(ast.unparse(last.test), "__name__ == '__main__'")
        guards = [node for node in tree.body if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test)]
        self.assertEqual(len(guards), 1)
        classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]
        self.assertIn("LedgerFixS4Tests", classes)
        self.assertIn("LedgerFixFix1Tests", classes)


class LedgerFixFix2Tests(unittest.TestCase):
    """FIX-2 (AUTH-KOS-WORKSPACE-001-R2-FIX-2 section 2.5): KLC fixes and the FIX1-Q-01 mutant-killing tests. The repository
    helpers are borrowed from LedgerFixFix1Tests (not inherited, so its tests do not run twice)."""

    PATH = LedgerFixFix1Tests.PATH
    BRANCH = "kos-t-1/s2"
    repo = LedgerFixFix1Tests.repo
    commit = LedgerFixFix1Tests.commit
    commit_text = LedgerFixFix1Tests.commit_text
    small_world = LedgerFixFix1Tests.small_world

    def branch_history(self, tmp, *changes, first_source="executor_clock"):
        """main has RES-1/RES-2; the branch registers RES-3 (``first_source``) in its first commit, then applies each
        ``(res_id, created_at, created_at_source)`` change in its own commit."""
        base, _before = self.repo(tmp)
        w = self.small_world()
        self.commit(base, w, "record 1")
        git(base, "checkout", "-q", "-b", self.BRANCH)
        current = copy.deepcopy(w)
        rows_of(current).append(dict(row(world(), "RES-3"), created_at_source=first_source))
        self.commit(base, current, "register first")
        for number, (res_id, created_at, source) in enumerate(changes):
            current = copy.deepcopy(current)
            row(current, res_id).update(created_at=created_at, created_at_source=source)
            self.commit(base, current, f"change {number}")
        git(base, "checkout", "-q", "main")
        return base, run_cli(base, "--registration", "--git-dir", str(base), "--branch", self.BRANCH)

    def test_branch_rewrites_single_t0_correction(self):
        """V-L01-26 / FIX1-Q-07 / S7-Q-05 / S8-Q-02: --registration --branch reports an in-branch created_at /
        created_at_source change in branch_rewrites; one executor_clock -> platform_event change of a row registered in the
        branch is a t0_correction; it is reported only (no token, exit 0)."""
        with tempfile.TemporaryDirectory() as tmp:
            _base, (code, data) = self.branch_history(tmp, ("RES-3", "2026-10-01T09:31:07+08:00", "platform_event"))
            self.assertEqual((code, tokens_of(data)), (0, []), data)
            self.assertEqual([(item["res_id"], item["from"], item["to"], item["from_source"], item["to_source"], item["classification"])
                              for item in data["branch_rewrites"]],
                             [("RES-3", "2026-10-01T09:30:00+08:00", "2026-10-01T09:31:07+08:00", "executor_clock", "platform_event",
                               "t0_correction")])
        with tempfile.TemporaryDirectory() as tmp:
            _base, (code, data) = self.branch_history(tmp)
            self.assertEqual((code, tokens_of(data), data["branch_rewrites"]), (0, [], []))

    def test_branch_rewrites_two_corrections_are_rewrites(self):
        """V-L01-26 / FIX1-Q-07 / S7-Q-05: two created_at changes of the same row inside the branch are both rewrite (only a
        single T0 correction is allowed), still report-only."""
        with tempfile.TemporaryDirectory() as tmp:
            _base, (code, data) = self.branch_history(tmp, ("RES-3", "2026-10-01T09:31:07+08:00", "platform_event"),
                                                      ("RES-3", "2026-10-01T09:31:08+08:00", "platform_event"))
            self.assertEqual((code, tokens_of(data)), (0, []), data)
            self.assertEqual([item["classification"] for item in data["branch_rewrites"]], ["rewrite", "rewrite"])
            self.assertEqual([item["to"] for item in data["branch_rewrites"]], ["2026-10-01T09:31:07+08:00", "2026-10-01T09:31:08+08:00"])

    def test_branch_rewrites_reverse_direction_and_default_rows_are_rewrites(self):
        """V-L01-26 / FIX1-Q-07 / S8-Q-02: a platform_event -> executor_clock change is a rewrite (after a correction or on
        its own), so is a single change to any other source, and so is any in-branch change of a row that already exists on
        the merge-base."""
        with tempfile.TemporaryDirectory() as tmp:
            _base, (code, data) = self.branch_history(tmp, ("RES-3", "2026-10-01T09:31:07+08:00", "platform_event"),
                                                      ("RES-3", "2026-10-01T09:31:07+08:00", "executor_clock"))
            self.assertEqual([(item["from_source"], item["to_source"], item["classification"]) for item in data["branch_rewrites"]],
                             [("executor_clock", "platform_event", "rewrite"), ("platform_event", "executor_clock", "rewrite")])
        for first_source, to_source in (("platform_event", "executor_clock"), ("executor_clock", "pr_created")):
            with self.subTest(single=(first_source, to_source)), tempfile.TemporaryDirectory() as tmp:
                _base, (code, data) = self.branch_history(tmp, ("RES-3", "2026-10-01T09:31:07+08:00", to_source),
                                                          first_source=first_source)
                self.assertEqual((code, tokens_of(data)), (0, []), data)
                self.assertEqual([(item["from_source"], item["to_source"], item["classification"]) for item in data["branch_rewrites"]],
                                 [(first_source, to_source, "rewrite")])
        with tempfile.TemporaryDirectory() as tmp:
            _base, (code, data) = self.branch_history(tmp, ("RES-2", "2026-10-01T08:10:05+08:00", "platform_event"))
            self.assertEqual((code, tokens_of(data)), (0, []), data)
            self.assertEqual([(item["res_id"], item["classification"]) for item in data["branch_rewrites"]], [("RES-2", "rewrite")])

    def test_rows_that_are_not_a_list_are_unreadable(self):
        """V-L01-26 / FIX1-Q-01 QK12: a ledger whose rows is not a list is unreadable (None, record_unreadable, exit 2), never
        "no rows"."""
        w = self.small_world()
        w["assignment"]["extensions"]["kos.resource-ledger"]["rows"] = {"RES-1": "not a list"}
        with tempfile.TemporaryDirectory() as tmp:
            base, _before = self.repo(tmp)
            rev = self.commit_text(base, render_assignment(w["assignment"], table_rows=[]), "rows is an object")
            self.assertIsNone(klc.ledger_rows_at(base, rev, self.PATH))
            write_project(base, self.small_world())
            code, data = run_cli(base, "--registration", "--git-dir", str(base))
            self.assertEqual((code, tokens_of(data)), (2, ["record_unreadable"]), data)

    def test_unreadable_first_branch_commit_with_readable_head(self):
        """V-L01-26 / FIX1-Q-01 QK15: the branch head is readable but the branch's first commit is not -> record_unreadable,
        exit 2, registered_in_first_commit stays null (no crash, no registered_late)."""
        with tempfile.TemporaryDirectory() as tmp:
            base, _before = self.repo(tmp)
            w = self.small_world()
            self.commit(base, w, "record 1")
            git(base, "checkout", "-q", "-b", self.BRANCH)
            good = render_assignment(w["assignment"])
            self.commit_text(base, good[:good.index("\n```\n", good.index("```kos-record"))] + "\n", "truncated first")
            fixed = copy.deepcopy(w)
            rows_of(fixed).append(row(world(), "RES-3"))
            self.commit(base, fixed, "readable head")
            git(base, "checkout", "-q", "main")
            code, data = run_cli(base, "--registration", "--git-dir", str(base), "--branch", self.BRANCH)
            self.assertEqual((code, tokens_of(data)), (2, ["record_unreadable"]), data)
            self.assertIsNone(data["registered_in_first_commit"])

    def test_consistency_current_branch_missing_pr_ref_is_info(self):
        """G33-B: a live pr_merge branch row with the pr_ref key absent is pr_ref_awaiting_number (KOS3125, exit 0)
        only when --git-dir is a worktree whose HEAD equals that locator ref. Detached HEAD and another branch stay
        row_unresolved_field (exit 1). A bool is not a present number. The info does not lower an exit 1 or exit 2 aggregate."""
        self.assertFalse(klc.pr_ref_number_present({"pr_ref": {"number": True}}))
        self.assertFalse(klc.pr_ref_number_present({"pr_ref": {"number": False}}))
        self.assertFalse(klc.pr_ref_number_present({"pr_ref": {"number": None}}))
        self.assertFalse(klc.pr_ref_number_present({}))
        self.assertTrue(klc.pr_ref_number_present({"pr_ref": {"number": 7}}))
        self.assertEqual(kw.exit_code_for([kw.diag("pr_ref_awaiting_number", "$")]), 0)
        self.assertEqual(kw.exit_code_for([kw.diag("pr_ref_awaiting_number", "$"), kw.diag("row_unresolved_field", "$")]), 1)
        self.assertEqual(kw.exit_code_for([kw.diag("pr_ref_awaiting_number", "$"), kw.diag("record_unreadable", "$")]), 2)
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            git(base, "init", "-q", "-b", "main")
            git(base, "commit", "--allow-empty", "-q", "-m", "init")
            git(base, "checkout", "-q", "-b", "kos-t-1/s2")
            w = world()
            row(w, "RES-3").pop("pr_ref")
            write_project(base, w)
            code, data = run_cli(base, "--consistency", "--git-dir", str(base))
            self.assertEqual((code, tokens_of(data)), (0, ["pr_ref_awaiting_number"]), data)
            self.assertEqual(data["tool_result"]["diagnostics"][0]["code"], "KOS3125")
            git(base, "checkout", "-q", "--detach")
            code, data = run_cli(base, "--consistency", "--git-dir", str(base))
            self.assertEqual((code, tokens_of(data)), (1, ["row_unresolved_field"]), data)
            self.assertNotIn("pr_ref_awaiting_number", tokens_of(data))
            git(base, "checkout", "-q", "main")
            code, data = run_cli(base, "--consistency", "--git-dir", str(base))
            self.assertEqual((code, tokens_of(data)), (1, ["row_unresolved_field"]), data)
        for value in (True, False):
            with self.subTest(number=value), tempfile.TemporaryDirectory() as tmp:
                w = world()
                row(w, "RES-3")["pr_ref"] = dict(row(w, "RES-3")["pr_ref"], number=value)
                code, data = run_cli(write_project(tmp, w), "--consistency")
                self.assertEqual(code, 2, data)
                self.assertIn("extension_schema_invalid", tokens_of(data))
                self.assertNotIn("row_unresolved_field", tokens_of(data))
                self.assertNotIn("pr_ref_awaiting_number", tokens_of(data))

    def test_consistency_bare_repo_and_git_dir_are_not_checked_out(self):
        """G33-B / PR #37 Codex P2: a bare repository and a common .git directory keep a symbolic HEAD name, but
        nothing is checked out. Missing pr_ref stays row_unresolved_field (exit 1), not pr_ref_awaiting_number."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "wt"
            work.mkdir()
            git(work, "init", "-q", "-b", "main")
            git(work, "commit", "--allow-empty", "-q", "-m", "init")
            git(work, "checkout", "-q", "-b", "kos-t-1/s2")
            w = world()
            row(w, "RES-3").pop("pr_ref")
            write_project(work, w)
            self.assertEqual(klc.checked_out_branch(work), "kos-t-1/s2")
            git_dir = work / ".git"
            self.assertEqual(git(git_dir, "rev-parse", "--abbrev-ref", "HEAD").strip(), "kos-t-1/s2")
            self.assertIsNone(klc.checked_out_branch(git_dir))
            code, data = run_cli(work, "--consistency", "--git-dir", str(git_dir))
            self.assertEqual((code, tokens_of(data)), (1, ["row_unresolved_field"]), data)
            bare = root / "bare.git"
            git(work, "clone", "--bare", str(work), str(bare))
            self.assertEqual(git(bare, "rev-parse", "--abbrev-ref", "HEAD").strip(), "kos-t-1/s2")
            self.assertEqual(git(bare, "rev-parse", "--is-inside-work-tree").strip(), "false")
            self.assertIsNone(klc.checked_out_branch(bare))
            code, data = run_cli(work, "--consistency", "--git-dir", str(bare))
            self.assertEqual((code, tokens_of(data)), (1, ["row_unresolved_field"]), data)
            self.assertNotIn("pr_ref_awaiting_number", tokens_of(data))

    def test_consistency_pr_ref_number_must_be_an_integer(self):
        """V-L01-18 / FIX1-Q-01 QK14 (evaluated): a pr_ref whose number is not an integer never reaches the consistency
        check: the ledger schema rejects it first (extension_schema_invalid, exit 2), so the int check at the call site is
        defence in depth; a valid integer passes."""
        for value in (None, "7", 0):
            with self.subTest(number=value), tempfile.TemporaryDirectory() as tmp:
                w = world()
                row(w, "RES-3")["pr_ref"] = dict(row(w, "RES-3")["pr_ref"], number=value)
                code, data = run_cli(write_project(tmp, w), "--consistency")
                self.assertEqual(code, 2, data)
                self.assertIn("extension_schema_invalid", tokens_of(data))
                self.assertNotIn("row_unresolved_field", tokens_of(data))

    def test_prior_token_when_protected_is_unknown(self):
        """V-L01-25 / FIX1-Q-01 QK19: with N-1 item 3 failed and protected unknown (None), the prior predicate-3 token is
        default_or_protected_branch (fail closed); protected False on a non-default branch has no prior token."""
        observed = {"repository_status": 200, "default_branch": "main", "branch": "kos-t-1/s2", "branch_status": 200,
                    "protected": None, "n1_item3": "failed"}
        self.assertEqual(klc.predicate3_prior_token(observed), "default_or_protected_branch")
        self.assertIsNone(klc.predicate3_prior_token(dict(observed, protected=False)))

    def test_git_probes_ignore_inherited_git_environment(self):
        """V-L01-26 / R2F1-02 (klc part): run() drops every GIT_* variable, so an inherited GIT_DIR pointing at another
        repository does not change the answers of --registration."""
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other:
            base, _before = self.repo(tmp)
            self.commit(base, self.small_world(), "record 1")
            git(Path(other), "init", "-q", "-b", "main")
            saved = {key: os.environ.get(key) for key in ("GIT_DIR", "GIT_WORK_TREE")}
            os.environ.update(GIT_DIR=str(Path(other) / ".git"), GIT_WORK_TREE=other)
            try:
                self.assertFalse(any(key.startswith("GIT_") for key in klc.scrubbed_environment()))
                code, data = run_cli(base, "--registration", "--git-dir", str(base))
            finally:
                for key, value in saved.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value
            self.assertEqual((code, tokens_of(data), data["rows_on_default"]), (0, [], 2), data)

    def test_predicate3_raw_body_digests(self):
        """V-L01-25 (CLI) / FIX-2 [S7R] (b): with live observations predicate 3 keeps the sha256 of each raw response body
        (as returned by gh api --include) next to the normalised bodies; with injected observations the field says why it
        is unavailable."""
        bodies = {"repos/acme/widget": '{"default_branch": "main", "owner": {"login": "acme", "type": "User"}, "private": true}',
                  "repos/acme/widget/branches/kos-t-1/s2": '{"name":"kos-t-1/s2","protected":false,"commit":{"sha":"' + HEAD + '"}}',
                  "repos/acme/widget/rules/branches/kos-t-1/s2": '{"message": "Upgrade to GitHub Pro", "status": "403"}'}

        def runner(command, cwd):
            path = command[-1]
            status = "403 Forbidden" if "/rules/" in path else "200 OK"
            return 0, f"HTTP/2.0 {status}\ncontent-type: application/json\n\n{bodies.get(path, '{}')}"

        observer = klc.LiveObserver(Path("."), runner)
        observer.repository("acme", "widget")
        observer.branch("acme", "widget", "kos-t-1/s2")
        observer.branch_rules("acme", "widget", "kos-t-1/s2")
        for path, body in bodies.items():
            self.assertEqual(observer.raw_sha256[path], hashlib.sha256(body.encode("utf-8")).hexdigest())
        self.assertEqual(klc.raw_body_sha256("HTTP/2.0 200 OK\r\nx: y\r\n\r\n{ \"a\" : 1 }"),
                         hashlib.sha256(b'{ "a" : 1 }').hexdigest())
        self.assertEqual(klc.raw_body_sha256("no header block"), hashlib.sha256(b"").hexdigest())
        code, data = BranchDeleteCheckCliTests().run_check()
        observed = data["branch_delete_receipt"]["predicates"][2]["observed"]
        self.assertEqual(observed["raw_body_sha256"], klc.RAW_BODY_UNAVAILABLE)
        self.assertTrue(observed["raw_body_sha256"].startswith("unavailable: "))

    def test_branch_rewrites_single_change_from_another_source_to_platform_event_is_a_rewrite(self):
        """V-L01-26 / FIX1-Q-07 / S8-Q-02, relaxation guard: only executor_clock -> platform_event is the T0 correction; a
        single change from any other source to platform_event (here pr_created, and platform_event with a new created_at)
        is a rewrite, still report-only."""
        for first_source in ("pr_created", "platform_event"):
            with self.subTest(first_source=first_source), tempfile.TemporaryDirectory() as tmp:
                _base, (code, data) = self.branch_history(tmp, ("RES-3", "2026-10-01T09:31:07+08:00", "platform_event"),
                                                          first_source=first_source)
                self.assertEqual((code, tokens_of(data)), (0, []), data)
                self.assertEqual([(item["from_source"], item["to_source"], item["classification"]) for item in data["branch_rewrites"]],
                                 [(first_source, "platform_event", "rewrite")])

    def test_branch_rewrites_unreadable_intermediate_commit(self):
        """V-L01-26 / FIX1-Q-07, relaxation guard: when a commit between the branch's first commit and its readable head has
        an unreadable envelope, --registration --branch reports record_unreadable (exit 2) instead of skipping it silently."""
        with tempfile.TemporaryDirectory() as tmp:
            base, _before = self.repo(tmp)
            w = self.small_world()
            self.commit(base, w, "record 1")
            git(base, "checkout", "-q", "-b", self.BRANCH)
            current = copy.deepcopy(w)
            rows_of(current).append(row(world(), "RES-3"))
            self.commit(base, current, "register first")
            good = render_assignment(current["assignment"])
            self.commit_text(base, good[:good.index("\n```\n", good.index("```kos-record"))] + "\n", "truncated middle")
            self.commit(base, current, "readable head")
            git(base, "checkout", "-q", "main")
            code, data = run_cli(base, "--registration", "--git-dir", str(base), "--branch", self.BRANCH)
            self.assertEqual((code, tokens_of(data)), (2, ["record_unreadable"]), data)
            self.assertTrue(data["registered_in_first_commit"])

    def test_branch_rewrites_unreadable_merge_base_reports(self):
        """G33-F K3 / A3: calling branch_rewrites directly reports record_unreadable and returns no changes when the
        merge-base envelope cannot be read. An empty list without that diagnostic is not the current behavior."""

        class Stub:
            def __init__(self):
                self.diagnostics = []

            def limits(self):
                return {}

        stub = Stub()
        missing = "0" * 40
        with tempfile.TemporaryDirectory() as tmp:
            git(Path(tmp), "init", "-q")
            changes = klc.branch_rewrites(stub, Path(tmp), "docs/assignments/KOS-T-1.md", missing, [])
        self.assertEqual(changes, [])
        self.assertEqual([(item.token, item.path) for item in stub.diagnostics],
                         [("record_unreadable", f"{missing}:docs/assignments/KOS-T-1.md")])


if __name__ == "__main__":
    unittest.main()

"""KOS-WORKSPACE-001 R2 S4: kos-plan-check (scripts/kos_plan_check.py) and the S4 additions of kos_workspace.py.

V rows (phase doc section 6.1): V-F01-1, V-F01-2, V-F01-3, V-F01-4, V-F01-5, V-F01-6, V-F01-7, V-X-1, V-X-5, V-MIG-1.
It also carries the S3 post-merge verification dispositions that S4 can make inside its file column (disposition
section 6 追加 7): the tool-wide guards R2S3-01 / R2S3-02 (no S2 function superseded for the tools is used through any
import form, KOS3527 is never emitted), the S3-Q-01 test gaps of kos-ledger-check and the R2S3-04 cases of the
branch-delete predicate 3. Every test method names the V-ID(s) or finding IDs it covers in its docstring. Records are
rendered from tests/fixtures/kos_plan_world.json into a temporary directory; git is only used on throw-away local
repositories with a fixed committer date. Standard library only; no network.
"""

import ast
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
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import kos_ledger_check as klc  # noqa: E402
import kos_plan_check as kpc  # noqa: E402
import kos_workspace as kw  # noqa: E402
import test_kos_ledger_check as tlc  # noqa: E402  (fixture helpers only; its test classes are not re-exported)

FIXTURES = ROOT / "tests" / "fixtures"
PWORLD = json.loads((FIXTURES / "kos_plan_world.json").read_text(encoding="utf-8"))
ALLOWLIST = json.loads((FIXTURES / "kos_plan_r2_allowlist.json").read_text(encoding="utf-8"))
REPORTS = kw.load_schema("kos-workspace-reports-v1.schema.json")
AS_OF = "2026-10-01T12:00:00+08:00"
ROOTS = ["--records-root", "docs/assignments", "--records-root", "docs/authorizations", "--records-root", "docs/product-decisions"]
PLAN = "docs/plans/KOS-P-1/plan.md"
PHASE = "docs/plans/KOS-P-1/phase-P1.md"
COMMIT_DATE = "2026-10-01T12:00:00+08:00"
TEST_ALLOWLIST = copy.deepcopy(ALLOWLIST)
TEST_ALLOWLIST["w"].update(assignment_path="docs/assignments/KOS-P-1.md", evidence_path="docs/evidence/KOS-P-1.md",
                           append_only_paths=["docs/evidence/KOS-P-1.md"])


def pworld():
    return copy.deepcopy(PWORLD)


def auth(w, record_id):
    return next(item for item in w["authorizations"] if item["record_id"] == record_id)


def decision(w, record_id):
    return next(item for item in w["decisions"] if item["record_id"] == record_id)


def planning(w):
    return w["assignment"]["extensions"]["kos.planning"]


def render_assignment(envelope, history="- fixture\n", status="| Lifecycle | active |\n", extra=""):
    return (f"# {envelope['record_id']}\n\n```kos-record\n{json.dumps(envelope, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## Current Status\n\n| Field | Value |\n|---|---|\n{status}\n## Stage dependencies (optional)\n\n| Phase | State |\n|---|---|\n"
            f"| P1 Fixture | active |\n| R2 Mirror | active |\n{extra}\n## History\n\n{history}")


def write_plan_project(base, w=None, **render):
    w = w or pworld()
    base = Path(base)
    for sub in ("assignments", "authorizations", "product-decisions", "evidence"):
        (base / "docs" / sub).mkdir(parents=True, exist_ok=True)
    for path, text in w["files"].items():
        (base / path).parent.mkdir(parents=True, exist_ok=True)
        (base / path).write_text(text, encoding="utf-8")
    (base / "docs" / "assignments" / "KOS-P-1.md").write_text(render_assignment(w["assignment"], **render), encoding="utf-8")
    for item in w["authorizations"]:
        (base / "docs" / "authorizations" / f"{item['record_id']}.md").write_text(tlc.render_record(item), encoding="utf-8")
    for item in w["decisions"]:
        (base / "docs" / "product-decisions" / f"{item['record_id']}.md").write_text(tlc.render_record(item), encoding="utf-8")
    evidence = base / "docs" / "evidence" / "KOS-P-1.md"
    if not evidence.exists():
        evidence.write_text("# Evidence KOS-P-1\n\n## P1\n\n- fixture\n", encoding="utf-8")
    return base


def run_plan(base, *args, assignment="KOS-P-1", as_of=AS_OF):
    out = io.StringIO()
    with contextlib.redirect_stderr(io.StringIO()):
        code = kpc.main(["--project-root", str(base), *ROOTS, "--as-of", as_of, *args, assignment], stdout=out)
    data = json.loads(out.getvalue()) if out.getvalue() else None
    if data is not None:
        assert data["tool_result"]["exit_code"] == code
        assert data["tool_result"]["tool"] == "kos-plan-check"
        assert kw.schema_errors(REPORTS, data["tool_result"]) == [], data["tool_result"]
        assert kw.evaluate_report(data["tool_result"]) == []
        assert "remote_head_unverifiable" not in tokens_of(data)  # R2S3-02: never emitted
    return code, data


def tokens_of(data):
    return [item["token"] for item in data["tool_result"]["diagnostics"]]


def blocking(data):
    return sorted(item["token"] for item in data["tool_result"]["diagnostics"] if item["code"] != "KOS3418")


def git(base, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_DATE=COMMIT_DATE, GIT_COMMITTER_DATE=COMMIT_DATE)
    return subprocess.run(["git", "-C", str(base), *args], capture_output=True, text=True, check=True, env=env).stdout


def init_repo(base, *extra):
    """A throw-away repository that never starts background maintenance (no auto gc / maintenance after commits)."""
    git(base, "init", "-q", *extra)
    git(base, "config", "gc.auto", "0")
    git(base, "config", "maintenance.auto", "false")


def remove_tree(path, attempts=5):
    """rmtree with a short retry: a hosted runner can report ENOTEMPTY for .git while a just-finished git process is
    still releasing files (observed once on tests (3.10), run 36817586876)."""
    for attempt in range(attempts):
        try:
            shutil.rmtree(path)
            return
        except FileNotFoundError:
            return
        except OSError:
            if attempt == attempts - 1:
                raise
            time.sleep(0.2 * (attempt + 1))


@contextlib.contextmanager
def scratch_dir():
    path = tempfile.mkdtemp()
    try:
        yield path
    finally:
        remove_tree(path)


def commit_all(base, message):
    git(base, "add", "-A", "--", ".")
    git(base, "commit", "-q", "--allow-empty", "-m", message)
    return git(base, "rev-parse", "HEAD").strip()


class FixtureTests(unittest.TestCase):
    def test_fixture_digests_and_planning_extension(self):
        """V-F01-2 / V-F01-5: the fixture's plan and phase doc digests equal the bytes written; kos.planning on the Assignment and
        on the Profile is schema-valid; the complete world passes --lifecycle with exit 0 and both bindings classified bound."""
        w = pworld()
        for path, text in w["files"].items():
            data = text.encode("utf-8")
            bound = [planning(w)["plan_sha256"]] if path == PLAN else [planning(w)["phase_docs"][0]["sha256"]]
            self.assertEqual(hashlib.sha256(data).hexdigest(), bound[0])
            self.assertEqual(kw.git_blob_sha(data), subprocess.run(["git", "hash-object", "--stdin"], input=data, capture_output=True, check=True).stdout.decode().strip())
        schema = kw.load_schema("kos-planning-v1.schema.json")
        self.assertEqual(kw.schema_errors(schema, planning(w), "assignment_extension"), [])
        self.assertEqual(kw.schema_errors(schema, w["profile"]["extensions"]["kos.planning"], "profile_extension"), [])
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp), "--lifecycle")
            self.assertEqual(code, 0, data)
            self.assertEqual({item["path"]: item["classification"] for item in data["lifecycle"]["bindings"]}, {PHASE: "bound", PLAN: "bound"})
            self.assertTrue(data["lifecycle"]["plan_approval"]["approved"])
            self.assertFalse(data["tool_result"]["non_authoritative"])


class LifecycleTests(unittest.TestCase):
    def pre_approval(self):
        w = pworld()
        planning(w)["plan_ref"] = "PD-P-DRAFT"
        planning(w)["plan_approval_state"] = "proposed"
        planning(w).pop("phase_docs")
        w["assignment"].update(authorization_action="plan_only", authorization_refs=["AUTH-P-PLAN"])
        auth(w, "AUTH-P-PLAN").update(status="active")
        auth(w, "AUTH-P-PLAN")["authorization"]["consumption_state"] = "unconsumed"
        w["authorizations"] = [auth(w, "AUTH-P-PLAN")]
        return w

    def test_before_plan_approval_only_plan_only_and_source_change_excluded(self):
        """V-F01-1: before Plan Approval (plan_ref not an accepted Decision) an action other than plan_only -> exit 1
        pre_approval_action_not_plan_only; an AUTH without the source_change exclusion -> exit 1 source_change_exclusion_missing;
        plan_only with source_change excluded -> exit 0; after approval a plan_only AUTH still has to exclude source_change."""
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, self.pre_approval()), "--lifecycle")
            self.assertEqual(code, 0, data)
            self.assertFalse(data["lifecycle"]["plan_approval"]["approved"])
        w = self.pre_approval()
        w["assignment"]["authorization_action"] = "phase_execution"
        auth(w, "AUTH-P-PLAN")["authorization"]["action"] = "phase_execution"
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual(code, 1, data)
            self.assertEqual(blocking(data), ["pre_approval_action_not_plan_only"])
        w = self.pre_approval()
        auth(w, "AUTH-P-PLAN")["authorization"]["exclusions"].remove("source_change")
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual((code, blocking(data)), (1, ["source_change_exclusion_missing"]))
        w = pworld()
        auth(w, "AUTH-P-PLAN")["authorization"]["exclusions"].remove("source_change")
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual((code, blocking(data)), (1, ["source_change_exclusion_missing"]))
        w = pworld()
        w["assignment"]["extensions"].pop("kos.planning")
        w["assignment"]["extensions"]["kos.resource-ledger"] = tlc.world()["assignment"]["extensions"]["kos.resource-ledger"]
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertIn("pre_approval_action_not_plan_only", blocking(data), data)

    def test_binding_mismatch_is_unknown(self):
        """V-F01-2: the phase doc entry, the approving Decision's scope, the AUTH sha256 binding and the file bytes must agree;
        a Decision scope naming another digest, an AUTH binding another digest, a decision_source that approves no listed phase
        doc, a missing bound file, or a git blob that disagrees with an unchanged SHA-256 -> exit 2 artifact_binding_mismatch."""
        other = "0" * 64
        cases = {
            "decision_scope": lambda w: decision(w, "PD-P-PHASE1")["decision"].update(scope=f"Phase doc P1: {PHASE}, sha256 {other}"),
            "auth_binding": lambda w: auth(w, "AUTH-P-PHASE1")["authorization"]["artifact_bindings"][0].update(sha256=other),
            "no_phase_entry": lambda w: planning(w)["phase_docs"][0].update(decision_ref="PD-P-PLAN"),
            "missing_file": lambda w: w["files"].pop(PHASE),
            "blob_only": lambda w: planning(w)["phase_docs"][0].update(git_blob="f" * 40),
            "approval_state": lambda w: planning(w)["phase_docs"][0].update(approval_state="proposed"),
        }
        for name, mutate in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                w = pworld()
                mutate(w)
                base = write_plan_project(tmp, w)
                before = tlc.tree_digest(base)
                code, data = run_plan(base, "--lifecycle")
                self.assertEqual(code, 2, data)
                self.assertIn("artifact_binding_mismatch", blocking(data))
                self.assertEqual(tlc.tree_digest(base), before)
        with tempfile.TemporaryDirectory() as tmp:
            w = pworld()
            auth(w, "AUTH-P-PHASE1")["authorization"]["artifact_bindings"] = []
            base = write_plan_project(tmp, w)
            before = tlc.tree_digest(base)
            code, data = run_plan(base, "--lifecycle")
            self.assertEqual(code, 2)
            self.assertIn("authorization_bindings_empty", tokens_of(data))
            self.assertEqual(tlc.tree_digest(base), before)

    def test_unconfirmed_revision_is_substantive(self):
        """V-F01-3: phase doc bytes that differ from the binding are treated as substantive (exit 2 revision_treated_substantive)
        even when the Revision log labels the change editorial; only a confirmation appended to the approving Decision that names
        the path, the new SHA-256 and the new git blob makes it editorial_confirmed (exit 0); a confirmation without the blob is not enough."""
        w = pworld()
        w["files"][PHASE] += "| 2 | 2026-10-01 | typo | editorial: fix a typo | P1 | (editorial, unconfirmed) | 1 |\n"
        data_bytes = w["files"][PHASE].encode("utf-8")
        new_sha, new_blob = hashlib.sha256(data_bytes).hexdigest(), kw.git_blob_sha(data_bytes)
        with tempfile.TemporaryDirectory() as tmp:
            base = write_plan_project(tmp, w)
            code, data = run_plan(base, "--lifecycle")
            self.assertEqual(code, 2, data)
            self.assertEqual(sorted(set(blocking(data))), ["revision_treated_substantive"])
            path = base / "docs" / "product-decisions" / "PD-P-PHASE1.md"
            original = path.read_text(encoding="utf-8")
            path.write_text(original + f"\n## Editorial confirmation\n\n- {PHASE} sha256 {new_sha} (confirmed by reviewer)\n", encoding="utf-8")
            code, data = run_plan(base, "--lifecycle")
            self.assertEqual(code, 2, data)
            path.write_text(original + f"\n## Editorial confirmation\n\n- {PHASE} sha256 {new_sha} git blob {new_blob} (confirmed by reviewer)\n", encoding="utf-8")
            code, data = run_plan(base, "--lifecycle")
            self.assertEqual(code, 0, data)
            phase = next(item for item in data["lifecycle"]["bindings"] if item["path"] == PHASE and item["where"].startswith("$assignment"))
            self.assertEqual(phase["classification"], "editorial_confirmed")

    def test_cross_action_supersedes(self):
        """V-F01-4: an AUTH whose supersedes_ref names an AUTH with another action -> exit 1 cross_action_supersedes (reported
        as the blocking token, not as an UNKNOWN chain); a same-action chain to a superseded AUTH passes."""
        w = pworld()
        auth(w, "AUTH-P-PLAN")["status"] = "superseded"
        auth(w, "AUTH-P-PHASE1")["authorization"]["supersedes_ref"] = "AUTH-P-PLAN"
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual((code, blocking(data)), (1, ["cross_action_supersedes"]))
        w = pworld()
        old = copy.deepcopy(auth(w, "AUTH-P-PHASE1"))
        old.update(record_id="AUTH-P-PHASE0", status="superseded")
        w["authorizations"].append(old)
        auth(w, "AUTH-P-PHASE1")["authorization"]["supersedes_ref"] = "AUTH-P-PHASE0"
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual(code, 0, data)
            self.assertEqual(data["lifecycle"]["authorizations"][0]["chain"], ["AUTH-P-PHASE0"])

    def test_decision_source_must_be_accepted(self):
        """V-F01-5: an AUTH whose authorization.decision_source does not exist or is not an accepted Decision -> exit 2
        decision_source_unresolved."""
        for source in ("PD-P-MISSING", "PD-P-DRAFT"):
            with self.subTest(source=source), tempfile.TemporaryDirectory() as tmp:
                w = pworld()
                auth(w, "AUTH-P-PHASE1")["authorization"]["decision_source"] = source
                code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
                self.assertEqual(code, 2, data)
                self.assertIn("decision_source_unresolved", tokens_of(data))

    def test_unknown_extension_on_authorization_is_unknown(self):
        """V-X-1: an Authorization carrying an unknown kos.* namespace, or a known namespace with an unknown version -> exit 2."""
        for extensions, token in (({"kos.unknown": {"version": "1.0"}}, "extension_namespace_unknown"),
                                  ({"kos.resource-ledger": {"version": "2.0"}}, "extension_version_unsupported")):
            with self.subTest(token=token), tempfile.TemporaryDirectory() as tmp:
                w = pworld()
                auth(w, "AUTH-P-PHASE1")["extensions"] = extensions
                code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
                self.assertEqual(code, 2, data)
                self.assertIn(token, tokens_of(data))


class FastPathTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.base = write_plan_project(self.tmp)
        self.profile = tlc.write_json(self.base, "profile.json", PWORLD["profile"])
        (self.base / "docs" / "guides").mkdir(parents=True)
        (self.base / "docs" / "guides" / "howto.md").write_text("# How to\n", encoding="utf-8")
        (self.base / "docs" / "guides" / "decision.md").write_text(tlc.render_record(decision(PWORLD, "PD-P-PLAN")), encoding="utf-8")
        (self.base / "docs" / "notes").mkdir(parents=True)
        (self.base / "docs" / "notes" / "n.md").write_text("note\n", encoding="utf-8")
        (self.base / "README.md").write_text("readme\n", encoding="utf-8")

    def tearDown(self):
        remove_tree(self.tmp)

    def fast(self, *paths, profile=True):
        args = ["--fast-path", *(["--profile", self.profile] if profile else [])]
        for path in paths:
            args += ["--path", path]
        return run_plan(self.base, *args)

    def test_fast_path_paths(self):
        """V-F01-6: docs-only paths from the fixture Profile pass; a path outside docs_only_paths, an authority-bearing path
        (scripts/, tests/, schemas/, templates/, .github/ ...) or an Authorization / Decision / Gate record anywhere -> exit 1
        fast_path_path_out_of_bounds; a glob does not cross directories."""
        code, data = self.fast("docs/guides/howto.md", "README.md", "docs/notes/n.md")
        self.assertEqual(code, 0, data)
        self.assertEqual({item["verdict"] for item in data["fast_path"]["paths"]}, {"docs_only"})
        guide = self.base / "docs" / "guides"
        for name, record_type in (("authorization.md", "authorization"), ("gate.md", "gate")):
            (guide / name).write_text("```kos-record\n{\"record_type\": \"" + record_type + "\"}\n```\n", encoding="utf-8")
        for path, verdict in (("core/a.py", "authority_bearing_path"), ("ops/contract.md", "authority_bearing_path"),
                              ("schemas/x.json", "authority_bearing_path"), ("scripts/x.py", "authority_bearing_path"),
                              ("tests/test_x.py", "authority_bearing_path"), (".github/workflows/tests.yml", "authority_bearing_path"),
                              ("templates/docs/a.md", "authority_bearing_path"),
                              ("docs/guides/decision.md", "authority_bearing_record"),
                              ("docs/guides/authorization.md", "authority_bearing_record"),
                              ("docs/guides/gate.md", "authority_bearing_record"),
                              ("docs/plans/KOS-P-1/plan.md", "outside_docs_only_paths")):
            with self.subTest(path=path):
                code, data = self.fast("docs/guides/howto.md", path)
                self.assertEqual((code, blocking(data)), (1, ["fast_path_path_out_of_bounds"]))
                self.assertEqual(data["fast_path"]["paths"][1]["verdict"], verdict)
        (self.base / "docs" / "notes" / "deep").mkdir()
        (self.base / "docs" / "notes" / "deep" / "n.md").write_text("x\n", encoding="utf-8")
        before = tlc.tree_digest(self.base)
        code, data = self.fast("docs/notes/deep/n.md")
        self.assertEqual((code, blocking(data)), (1, ["fast_path_path_out_of_bounds"]))
        self.assertEqual(tlc.tree_digest(self.base), before)

    def test_fast_path_needs_profile_and_readable_git(self):
        """V-F01-6: without a Profile kos.planning.docs_only_paths the fast path is UNKNOWN (exit 2 docs_only_paths_unresolved); in
        git mode the changed paths come from git diff base..head, and an unreadable revision is exit 2 (record_unreadable), never 0."""
        before = tlc.tree_digest(self.base)
        code, data = self.fast("README.md", profile=False)
        self.assertEqual((code, blocking(data)), (2, ["docs_only_paths_unresolved"]))
        self.assertEqual(tlc.tree_digest(self.base), before)
        init_repo(self.base, "-b", "main")
        base_sha = commit_all(self.base, "base")
        (self.base / "docs" / "guides" / "howto.md").write_text("# How to\n\nmore\n", encoding="utf-8")
        commit_all(self.base, "docs only")
        code, data = run_plan(self.base, "--fast-path", "--profile", self.profile, "--base", base_sha, "--head", "HEAD", "--git-dir", str(self.base))
        self.assertEqual(code, 0, data)
        self.assertEqual([item["path"] for item in data["fast_path"]["paths"]], ["docs/guides/howto.md"])
        before = tlc.tree_digest(self.base)
        code, data = run_plan(self.base, "--fast-path", "--profile", self.profile, "--base", "0" * 40, "--git-dir", str(self.base))
        self.assertEqual((code, blocking(data)), (2, ["record_unreadable"]))
        self.assertEqual(tlc.tree_digest(self.base), before)

    def test_fast_path_malformed_or_unclosed_record_is_unreadable(self):
        """G33-E: on a docs_only path, malformed JSON (KOS2114) and an unclosed fence (KOS2111) are record_unreadable
        (KOS3419, exit 2), not docs_only. No fence stays docs_only."""
        guide = self.base / "docs" / "guides"
        cases = {
            "malformed": "```kos-record\n{not json\n```\n",
            "unclosed": "```kos-record\n{\"a\": 1}\n",
        }
        for name, body in cases.items():
            with self.subTest(case=name):
                (guide / "bad.md").write_text("# bad\n\n" + body, encoding="utf-8")
                code, data = self.fast("docs/guides/bad.md")
                self.assertEqual((code, blocking(data)), (2, ["record_unreadable"]), data)
                self.assertEqual(data["fast_path"]["paths"][0]["verdict"], "unreadable")
                self.assertIn(("KOS3419", "record_unreadable"), [(item["code"], item["token"]) for item in data["tool_result"]["diagnostics"]])
        (guide / "howto.md").write_text("# How to\n", encoding="utf-8")
        code, data = self.fast("docs/guides/howto.md")
        self.assertEqual((code, data["fast_path"]["paths"][0]["verdict"], blocking(data)), (0, "docs_only", []), data)

    def test_fast_path_other_extraction_failures_are_unreadable(self):
        """G33-J: multiple fences (KOS2112), an oversized envelope (KOS2113), a non-object (KOS2115) and a too-deep
        object (KOS2116) are record_unreadable. A kos-record line nested in a generic fence is also unreadable
        (B22: the extractor reports no envelope, and the fast path must not treat that as docs_only). A missing
        fence, and a readable object that is not an authority record, stay docs_only."""
        guide = self.base / "docs" / "guides"
        failures = {
            "array": "```kos-record\n[]\n```\n",
            "null": "```kos-record\nnull\n```\n",
            "multiple": "```kos-record\n{}\n```\n\n```kos-record\n{}\n```\n",
            "too-big": "```kos-record\n{\"k\":\"" + ("x" * 65537) + "\"}\n```\n",
            "too-deep": "```kos-record\n" + ('{"a":' * 30) + "0" + ("}" * 30) + "\n```\n",
        }
        for name, body in failures.items():
            with self.subTest(case=name):
                (guide / "later.md").write_text(body, encoding="utf-8")
                code, data = self.fast("docs/guides/later.md")
                self.assertEqual((code, blocking(data)), (2, ["record_unreadable"]), data)
                self.assertEqual(data["fast_path"]["paths"][0]["verdict"], "unreadable")
                self.assertIn(("KOS3419", "record_unreadable"), [(item["code"], item["token"]) for item in data["tool_result"]["diagnostics"]])
        # B22: a nested fence used to come back as "no record" and take the fast path.
        (guide / "later.md").write_text("```text\n```kos-record\n{\"record_type\": \"decision\"}\n```\n```\n", encoding="utf-8")
        code, data = self.fast("docs/guides/later.md")
        self.assertEqual((code, data["fast_path"]["paths"][0]["verdict"], blocking(data)), (2, "unreadable", ["record_unreadable"]), data)
        readable = {
            "no-fence": "# How to\n",
            "object": "```kos-record\n{}\n```\n",
        }
        for name, body in readable.items():
            with self.subTest(case=name):
                (guide / "later.md").write_text(body, encoding="utf-8")
                code, data = self.fast("docs/guides/later.md")
                self.assertEqual((code, data["fast_path"]["paths"][0]["verdict"], blocking(data)), (0, "docs_only", []), data)
                self.assertNotIn("record_unreadable", tokens_of(data))
        outside = self.base / "docs" / "plans"
        outside.mkdir(parents=True, exist_ok=True)
        (outside / "big.md").write_text("```kos-record\n[]\n```\n", encoding="utf-8")
        code, data = self.fast("docs/plans/big.md")
        self.assertEqual(data["fast_path"]["paths"][0]["verdict"], "outside_docs_only_paths")
        self.assertEqual(blocking(data), ["fast_path_path_out_of_bounds", "record_unreadable"])
        self.assertEqual(code, 2, data)


class AssignmentDiffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.base = write_plan_project(self.tmp)
        self.allowlist = self._write_allowlist()
        init_repo(self.base, "-b", "main")
        self.base_sha = commit_all(self.base, "base")

    def _write_allowlist(self):
        path = Path(self.tmp + "-allowlist.json")
        path.write_text(json.dumps(TEST_ALLOWLIST), encoding="utf-8")
        self.addCleanup(path.unlink)
        return str(path)

    def tearDown(self):
        remove_tree(self.tmp)

    def diff(self, step="S4", *extra):
        return run_plan(self.base, "--assignment-diff", "--step", step, "--allowlist", self.allowlist, "--base", self.base_sha,
                        "--head", "HEAD", "--git-dir", str(self.base), *extra)

    def change(self, mutate=None, history="- fixture\n", status="| Lifecycle | active |\n", extra="", files=None, message="change"):
        w = pworld()
        if mutate:
            mutate(w)
        write_plan_project(self.base, w, history=history, status=status, extra=extra)
        for path, text in (files or {}).items():
            (self.base / path).parent.mkdir(parents=True, exist_ok=True)
            (self.base / path).write_text(text, encoding="utf-8")
        return commit_all(self.base, message)

    def test_changes_inside_w_and_the_step_pass(self):
        """V-F01-7: an S4 head that changes only W (updated_at, History appended, Current Status mirror, evidence appended) and
        S4-listed paths passes (exit 0); every path and change is reported with the rule that allows it."""
        self.change(lambda w: w["assignment"].update(updated_at="2026-10-01T11:00:00+08:00"), history="- fixture\n- S4 entry\n",
                    status="| Lifecycle | active |\n| Note | S4 |\n",
                    files={"scripts/kos_plan_check.py": "# x\n", "tests/fixtures/kos_plan_x.json": "{}\n",
                           "docs/evidence/KOS-P-1.md": "# Evidence KOS-P-1\n\n## P1\n\n- fixture\n\n## S4\n\n- more\n"})
        code, data = self.diff()
        self.assertEqual(code, 0, data)
        report = data["assignment_diff"]
        self.assertEqual({item["path"]: item["rule"] for item in report["paths"]},
                         {"docs/assignments/KOS-P-1.md": "W.assignment", "docs/evidence/KOS-P-1.md": "W.evidence",
                          "scripts/kos_plan_check.py": "S4.paths", "tests/fixtures/kos_plan_x.json": "S4.paths"})
        self.assertEqual(report["envelope_fields"], [{"field": "updated_at", "rule": "W"}])
        self.assertEqual({item["heading"] for item in report["sections"]}, {"## Current Status", "## History"})

    def test_out_of_bounds_changes_block(self):
        """V-F01-7: a path outside the step allowlist and W -> exit 1 path_outside_allowlist; a lifecycle change outside S0b / S1 /
        S10 (or another transition than the step lists), current_phase without the SUPP-1 supplement, or a section outside W ->
        exit 1 assignment_change_out_of_bounds; a rewritten History or evidence file -> exit 1 append_only_violation."""
        cases = {
            "path": (dict(files={"scripts/kos_cleanup.py": "# no\n"}), "S4", (), ["path_outside_allowlist"]),
            "lifecycle_s4": (dict(mutate=lambda w: w["assignment"].update(lifecycle="closed")), "S4", (), ["assignment_change_out_of_bounds"]),
            "lifecycle_s1_wrong": (dict(mutate=lambda w: w["assignment"].update(lifecycle="closed")), "S1", (), ["assignment_change_out_of_bounds"]),
            "current_phase": (dict(mutate=lambda w: w["assignment"].update(current_phase="P1 done")), "S4", (), ["assignment_change_out_of_bounds"]),
            "authorization_refs": (dict(mutate=lambda w: w["assignment"].update(authorization_refs=[])), "S4", (), ["assignment_change_out_of_bounds"]),
            "section": (dict(extra="| P2 Next | planned |\n"), "S4", (), ["assignment_change_out_of_bounds"]),
            "history": (dict(history="- rewritten\n"), "S4", (), ["append_only_violation"]),
            "evidence": (dict(files={"docs/evidence/KOS-P-1.md": "# Evidence KOS-P-1\n\nreplaced\n"}), "S4", (), ["append_only_violation"]),
            "kos_workspace_rewrite": (dict(files={"scripts/kos_workspace.py": "# replaced\n"}), "S4", (), []),
        }
        (self.base / "scripts").mkdir(exist_ok=True)
        (self.base / "scripts" / "kos_workspace.py").write_text("# library\n", encoding="utf-8")
        self.base_sha = commit_all(self.base, "base with library")
        for name, (change, step, extra, expected) in cases.items():
            with self.subTest(case=name):
                git(self.base, "reset", "-q", "--hard", self.base_sha)
                self.change(**change)
                code, data = self.diff(step, *extra)
                if name == "kos_workspace_rewrite":
                    self.assertEqual((code, blocking(data)), (1, ["append_only_violation"]))
                    continue
                self.assertEqual((code, blocking(data)), (1, expected), data)
        git(self.base, "reset", "-q", "--hard", self.base_sha)
        self.change(files={"scripts/kos_workspace.py": "# library\n# appended\n"})
        self.assertEqual(self.diff()[0], 0)

    def test_lifecycle_and_supplement_rules(self):
        """V-F01-7: S1 may change lifecycle only ready -> active; with --supplement SUPP-1 an S1-S9 step may sync current_phase and the
        R2 row of Stage dependencies (any other row stays out of bounds) and add verbatim records under docs/reviews/ and
        docs/product-decisions/human-seen/ (new files only); an unknown --step or --supplement is a usage error (exit 64)."""
        w = pworld()
        w["assignment"]["lifecycle"] = "ready"
        write_plan_project(self.base, w)
        self.base_sha = commit_all(self.base, "ready")
        self.change()
        self.assertEqual(self.diff("S1")[0], 0)
        self.assertEqual(self.diff("S4")[0], 1)
        git(self.base, "reset", "-q", "--hard", self.base_sha)
        self.change(lambda w: w["assignment"].update(lifecycle="ready", current_phase="P1 S4 in progress"),
                    extra="", files={"docs/reviews/R-1.md": "review\n", "docs/product-decisions/human-seen/h.md": "seen\n"})
        path = self.base / "docs" / "assignments" / "KOS-P-1.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| R2 Mirror | active |", "| R2 Mirror | S4 in progress |"), encoding="utf-8")
        commit_all(self.base, "sync")
        code, data = self.diff("S4")
        self.assertEqual((code, sorted(set(blocking(data)))), (1, ["assignment_change_out_of_bounds", "path_outside_allowlist"]))
        self.assertEqual(git(self.base, "status", "--porcelain"), "")
        code, data = self.diff("S4", "--supplement", "SUPP-1")
        self.assertEqual(code, 0, data)
        path.write_text(path.read_text(encoding="utf-8").replace("| P1 Fixture | active |", "| P1 Fixture | done |"), encoding="utf-8")
        commit_all(self.base, "other row")
        code, data = self.diff("S4", "--supplement", "SUPP-1")
        self.assertEqual((code, blocking(data)), (1, ["assignment_change_out_of_bounds"]))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(kpc.main(["--project-root", str(self.base), *ROOTS, "--assignment-diff", "--allowlist", self.allowlist,
                                       "--base", self.base_sha, "--step", "S99", "KOS-P-1"], stdout=io.StringIO()), 64)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(kpc.main(["--project-root", str(self.base), *ROOTS, "--assignment-diff", "--allowlist", self.allowlist, "--step", "S4",
                                       "--supplement", "SUPP-9", "--base", self.base_sha, "KOS-P-1"], stdout=io.StringIO()), 64)

    def test_paths_added_by_a_separate_authorization(self):
        """V-F01-7: a path added to a step by a separate AUTH (steps.<S>.authorized_paths) is allowed with a rule that names the
        AUTH id; an append_only entry may only be appended; the same path is out of bounds for another step; an entry without
        an AUTH- authorization_ref makes the allowlist invalid (exit 2)."""
        (self.base / "scripts").mkdir(exist_ok=True)
        (self.base / "tests").mkdir(exist_ok=True)
        (self.base / "scripts" / "kos_ledger_check.py").write_text("# tool\n", encoding="utf-8")
        (self.base / "tests" / "test_kos_ledger_check.py").write_text("# tests\n", encoding="utf-8")
        self.base_sha = commit_all(self.base, "base with S3 files")
        self.change(files={"scripts/kos_ledger_check.py": "# tool, fixed\n", "tests/test_kos_ledger_check.py": "# tests\n# appended\n"})
        code, data = self.diff()
        self.assertEqual(code, 0, data)
        rules = {item["path"]: item["rule"] for item in data["assignment_diff"]["paths"]}
        self.assertEqual(rules["scripts/kos_ledger_check.py"], "S4.paths (AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX)")
        self.assertEqual(rules["tests/test_kos_ledger_check.py"], "S4.paths (AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX)")
        self.assertEqual((self.diff("S5")[0], blocking(self.diff("S5")[1])), (1, ["path_outside_allowlist", "path_outside_allowlist"]))
        git(self.base, "reset", "-q", "--hard", self.base_sha)
        self.change(files={"tests/test_kos_ledger_check.py": "# rewritten\n"})
        code, data = self.diff()
        self.assertEqual((code, blocking(data)), (1, ["append_only_violation"]))
        bad = copy.deepcopy(TEST_ALLOWLIST)
        bad["steps"]["S4"]["authorized_paths"] = [{"path": "scripts/kos_ledger_check.py", "authorization_ref": "PD-X"}]
        path = Path(self.tmp) / "bad-auth.json"
        path.write_text(json.dumps(bad), encoding="utf-8")
        code, data = run_plan(self.base, "--assignment-diff", "--step", "S4", "--allowlist", str(path), "--base", self.base_sha, "--git-dir", str(self.base))
        self.assertEqual((code, blocking(data)), (2, ["allowlist_invalid"]))

    def test_updated_at_git_failures_and_bad_allowlist(self):
        """V-F01-7 / R2S3-07: an updated_at later than the head commit time -> exit 1 updated_at_after_commit; an unreadable base
        revision -> exit 2 record_unreadable; an allowlist that is not valid JSON or lacks the W paths -> exit 2 allowlist_invalid."""
        self.change(lambda w: w["assignment"].update(updated_at="2026-10-01T12:00:01+08:00"))
        code, data = self.diff()
        self.assertEqual((code, blocking(data)), (1, ["updated_at_after_commit"]))
        git(self.base, "reset", "-q", "--hard", self.base_sha)
        self.change(lambda w: w["assignment"].update(updated_at=COMMIT_DATE))
        self.assertEqual(self.diff()[0], 0)
        code, data = run_plan(self.base, "--assignment-diff", "--step", "S4", "--allowlist", self.allowlist, "--base", "0" * 40, "--git-dir", str(self.base))
        self.assertEqual((code, blocking(data)), (2, ["record_unreadable"]))
        for content in ("not json", json.dumps({"version": 1, "w": {}, "steps": {"S4": {"paths": []}}})):
            with self.subTest(content=content[:10]):
                bad = Path(self.tmp) / "bad.json"
                bad.write_text(content, encoding="utf-8")
                code, data = run_plan(self.base, "--assignment-diff", "--step", "S4", "--allowlist", str(bad), "--base", self.base_sha, "--git-dir", str(self.base))
                self.assertEqual((code, blocking(data)), (2, ["allowlist_invalid"]))


class AllowlistFixtureTests(unittest.TestCase):
    def test_allowlist_mirrors_phase_doc_section_3_2(self):
        """V-F01-7: tests/fixtures/kos_plan_r2_allowlist.json mirrors the phase doc section 3.2 file column of S0b-S10 (every
        backticked path of the row, with the Assignment itself under W), W of section 3.1 (Assignment fields and sections, the
        append-only evidence record) and the narrower S1 rule (lifecycle ready -> active only, R2A-26); SUPP-1 is separate."""
        text = (ROOT / "docs" / "design" / "kos-workspace-001-phase-R2.md").read_text(encoding="utf-8")
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), ALLOWLIST["source"]["sha256"])
        rows = {}
        for line in text.split("\n"):
            match = re.match(r"^\| (S\d+[a-z]?) \| (.*)$", line)
            if match:
                cells = line.split(" | ")
                tokens = re.findall(r"`([^`]+)`", cells[2])
                # a backticked token is a path when it has a known extension and either a directory part or exists at the
                # repository root (README.md, CHANGELOG.md); mentions such as `Unreleased`, `v0.10.0` or a file named inside
                # a glob of the same cell (`kos_plan_r2_allowlist.json`) are prose.
                rows[match.group(1)] = {token for token in tokens if re.search(r"\.(py|md|json|yml|yaml)$|/$", token)
                                        and ("/" in token or (ROOT / token).is_file())}
        for step in ("S0b", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"):
            with self.subTest(step=step):
                expected = rows[step] - {ALLOWLIST["w"]["assignment_path"]}
                self.assertEqual(set(ALLOWLIST["steps"][step]["paths"]), expected)
        self.assertEqual(ALLOWLIST["steps"]["S1"]["lifecycle"], [["ready", "active"]])
        self.assertEqual(ALLOWLIST["steps"]["S-REC"]["paths"], [])
        self.assertEqual(ALLOWLIST["w"]["envelope_fields"], ["extensions.kos.resource-ledger", "updated_at"])
        self.assertEqual(ALLOWLIST["w"]["append_only_paths"], [ALLOWLIST["w"]["evidence_path"]])
        for step in ("S3", "S4", "S5", "S6"):
            self.assertIn("scripts/kos_workspace.py", ALLOWLIST["steps"][step]["append_only_paths"])
        self.assertEqual([item["item"] for item in ALLOWLIST["supplements"]["SUPP-1"]], [5, 6])
        # AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX scope (3): the S4 row lists exactly the two paths, annotated with that AUTH id
        auth = "AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX"
        self.assertEqual([(item["path"], item["authorization_ref"], item.get("append_only", False)) for item in ALLOWLIST["steps"]["S4"]["authorized_paths"]],
                         [("scripts/kos_ledger_check.py", auth, False), ("tests/test_kos_ledger_check.py", auth, True)])
        self.assertEqual([step for step, spec in ALLOWLIST["steps"].items() if "authorized_paths" in spec], ["S4"])
        self.assertEqual(ALLOWLIST["supplements"][auth][0]["steps"], ["S4"])


class SafetyMigrationTests(unittest.TestCase):
    def test_every_mode_leaves_the_record_tree_unchanged(self):
        """V-X-5: --lifecycle, --fast-path and --assignment-diff leave the records tree and the git index unchanged."""
        with scratch_dir() as tmp:
            base = write_plan_project(tmp)
            init_repo(base, "-b", "main")
            head = commit_all(base, "base")
            profile = tlc.write_json(base, "profile.json", PWORLD["profile"])
            allow = tlc.write_json(base, "allow.json", TEST_ALLOWLIST)
            git(base, "add", "profile.json", "allow.json")
            git(base, "commit", "-q", "-m", "inputs")
            before = tlc.tree_digest(base / "docs")
            for args in (("--lifecycle",), ("--fast-path", "--profile", profile, "--base", head, "--git-dir", str(base)),
                         ("--assignment-diff", "--step", "S4", "--allowlist", allow, "--base", head, "--git-dir", str(base))):
                with self.subTest(mode=args[0]):
                    code, _data = run_plan(base, *args)
                    self.assertIn(code, (0, 1, 2))
                    self.assertEqual(tlc.tree_digest(base / "docs"), before)
            self.assertEqual(git(base, "status", "--porcelain"), "")

    def test_migration_combinations(self):
        """V-MIG-1: legacy Assignment (no kos.*) with an advisory Profile -> skipped, exit 0, no diagnostics; adopted and complete
        -> exit 0; adopted with planning missing -> reported and blocked (exit 1); adopted with an uninterpretable kos.planning ->
        exit 2; an Active Assignment without a migration Decision is skipped and noted; a required Profile -> exit 2."""
        with tempfile.TemporaryDirectory() as tmp:
            w = pworld()
            w["assignment"].pop("extensions")
            base = write_plan_project(tmp, w)
            profile = tlc.write_json(base, "p.json", {"record_envelopes": {"mode": "advisory"}})
            code, data = run_plan(base, "--lifecycle", "--profile", profile)
            self.assertEqual((code, tokens_of(data)), (0, []))
            self.assertIn("not migrated automatically", data["skipped"]["reason"])
            profile = tlc.write_json(base, "p.json", {"record_envelopes": {"mode": "required"}})
            code, data = run_plan(base, "--lifecycle", "--profile", profile)
            self.assertEqual((code, tokens_of(data)), (2, ["profile_mode_unsupported"]))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_plan(write_plan_project(tmp), "--lifecycle")[0], 0)
        with tempfile.TemporaryDirectory() as tmp:
            w = pworld()
            planning(w).pop("plan_sha256")
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual((code, tokens_of(data)), (2, ["extension_schema_invalid"]))
        with tempfile.TemporaryDirectory() as tmp:
            w = pworld()
            planning(w)["version"] = "1.0-proposed"
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual((code, tokens_of(data)), (2, ["extension_version_unsupported"]))
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle", "--accept-proposed")
            self.assertEqual((code, tokens_of(data)), (0, ["proposed_version_non_authoritative"]))
            self.assertTrue(data["tool_result"]["non_authoritative"])


# --------------------------------------------------------------------------
# R2S3-01 / R2S3-02: tool-wide guards (disposition section 6 追加 7, Architecture C-2)
# --------------------------------------------------------------------------
def superseded_uses(source, module="kos_workspace"):
    """Names of SUPERSEDED_FOR_TOOLS functions used by ``source`` through any import form: ``import kos_workspace [as X]``
    then ``X.name``; ``from kos_workspace import name [as y]``; ``getattr(X, "name")`` or any string literal naming it."""
    names = set(kw.SUPERSEDED_FOR_TOOLS)
    tree = ast.parse(source)
    aliases, used = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            aliases.update(item.asname or item.name for item in node.names if item.name == module)
        elif isinstance(node, ast.ImportFrom) and node.module == module:
            used.update(item.name for item in node.names if item.name in names or item.name == "*")
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in aliases and node.attr in names:
            used.add(node.attr)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in names:
            used.add(node.value)
    return used


class ToolGuardTests(unittest.TestCase):
    TOOLS = ("scripts/kos_plan_check.py", "scripts/kos_ledger_check.py")

    def test_scanner_sees_every_import_form(self):
        """R2S3-01: the guard recognises kw.<name>, an aliased module import, from-import (with and without alias, and *),
        and getattr with a string; a local function of the same name in another module object is not confused with it."""
        samples = {
            "import kos_workspace as kw\nkw.load_records(1)\n": {"load_records"},
            "import kos_workspace\nkos_workspace.evaluate_branch_delete(1)\n": {"evaluate_branch_delete"},
            "from kos_workspace import verify_deletion_activity as v\nv()\n": {"verify_deletion_activity"},
            "from kos_workspace import *\n": {"*"},
            "import kos_workspace as k\ngetattr(k, 'load_records')()\n": {"load_records"},
            "import other as kw\nkw.load_records_checked(1)\n": set(),
        }
        for source, expected in samples.items():
            with self.subTest(source=source):
                self.assertEqual(superseded_uses(source), expected)

    def test_tools_never_use_superseded_s2_functions_or_kos3527(self):
        """R2S3-01 / R2S3-02 (C-2): neither kos-plan-check nor kos-ledger-check uses evaluate_branch_delete,
        verify_deletion_activity or load_records through any import form, and neither names KOS3527 /
        remote_head_unverifiable; the S4 codes are appended without collisions and no S4 token that reports an unresolved
        binding, input or path set maps to exit 0."""
        for relative in self.TOOLS:
            with self.subTest(tool=relative):
                source = (ROOT / relative).read_text(encoding="utf-8")
                self.assertEqual(superseded_uses(source), set())
                self.assertNotIn("KOS3527", source)
                self.assertNotIn("remote_head_unverifiable", source)
        for code, (token, exit_code) in kw.S4_CODES.items():
            self.assertRegex(code, r"^KOS33[0-9]{2}$")
            self.assertEqual(kw.CODES[code], (token, exit_code))
            self.assertIn(exit_code, (1, 2))
        for token in ("artifact_binding_mismatch", "revision_treated_substantive", "docs_only_paths_unresolved", "allowlist_invalid"):
            self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE[token]][1], 2)
        self.assertEqual(len(kw.CODES), len(kw.TOKEN_TO_CODE))
        # FIX-2 [S7R] (a): the KOS3527 exit-0 exception is removed (KOS3527 maps to 2); synced with the code table
        self.assertEqual(kw.UNVERIFIABLE_EXIT0_EXCEPTIONS, frozenset())
        self.assertEqual(kw.CODES["KOS3527"], ("remote_head_unverifiable", 2))


# --------------------------------------------------------------------------
# S3-Q-01: kos-ledger-check test gaps (surviving mutants of the S3 Quality verification)
# --------------------------------------------------------------------------
class LedgerCheckGapTests(unittest.TestCase):
    def test_registration_reports_created_at_source_only_change(self):
        """V-L01-26 / S3-Q-01 ①: a default-branch commit that changes only created_at_source -> registration_rewritten (exit 1)."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            tlc.git(base, "init", "-q", "-b", "main")
            w = tlc.world()
            tlc.rows_of(w)[:] = tlc.rows_of(w)[:2]
            tlc.write_project(base, w)
            tlc.git(base, "add", "docs")
            tlc.git(base, "commit", "-q", "-m", "one")
            tlc.row(w, "RES-2")["created_at_source"] = "platform_event"
            tlc.write_project(base, w)
            tlc.git(base, "add", "docs")
            tlc.git(base, "commit", "-q", "-m", "source only")
            code, data = tlc.run_cli(base, "--registration", "--git-dir", str(base))
            self.assertEqual((code, tlc.tokens_of(data)), (1, ["registration_rewritten"]))

    def test_size_budget_exact_75_percent(self):
        """V-L01-19 / S3-Q-01 ②: an envelope of exactly 75% of max_envelope_bytes -> envelope_size_budget (exit 1)."""
        with tempfile.TemporaryDirectory() as tmp:
            w = tlc.world()
            base = tlc.write_project(tmp, w)
            size = tlc.run_cli(base, "--size")[1]["size"]["envelope_bytes"]
            w["assignment"]["title"] = "x" * ((3 - size % 3) % 3 + 3)
            base = tlc.write_project(tmp, w)
            size = tlc.run_cli(base, "--size")[1]["size"]["envelope_bytes"]
            self.assertEqual(size % 3, 0)
            profile = tlc.write_json(tmp, "p.json", {"record_envelopes": {"mode": "optional", "limits": {"max_envelope_bytes": size * 4 // 3}}})
            code, data = tlc.run_cli(base, "--size", "--profile", profile)
            self.assertEqual((code, tlc.tokens_of(data)), (1, ["envelope_size_budget"]))
            profile = tlc.write_json(tmp, "p.json", {"record_envelopes": {"mode": "optional", "limits": {"max_envelope_bytes": size * 4 // 3 + 1}}})
            self.assertEqual(tlc.run_cli(base, "--size", "--profile", profile)[0], 0)

    def run_events(self, events, as_of):
        with tempfile.TemporaryDirectory() as tmp:
            base = tlc.write_project(tmp)
            out = io.StringIO()
            code = klc.main(["--project-root", str(base), *tlc.ROOTS, "--as-of", as_of, "--timeliness", "--events",
                             tlc.write_json(tmp, "e.json", {"events": events}), "KOS-T-1"], stdout=out)
            return code, json.loads(out.getvalue())

    def test_timeliness_missing_reconcile_and_early_writeback(self):
        """V-L01-22 / S3-Q-01 ③ ⑨: a merge never followed by a reconcile is reconcile_overdue once as-of passes merge + 24h; a
        write-back earlier than the deletion does not count, so the deletion is carrier_writeback_overdue after its deadline."""
        merge = {"kind": "pr_merge", "pr": 7, "at": "2026-10-01T10:00:00+08:00"}
        code, data = self.run_events([merge], "2026-10-02T10:00:00+08:00")
        self.assertEqual((code, tlc.tokens_of(data)), (0, []))
        code, data = self.run_events([merge], "2026-10-02T10:00:01+08:00")
        self.assertEqual((code, tlc.tokens_of(data)), (1, ["reconcile_overdue"]))
        events = [{"kind": "writeback_merge", "res_id": "RES-3", "at": "2026-10-01T10:00:00+08:00"},
                  {"kind": "deletion", "res_id": "RES-3", "at": "2026-10-01T10:30:00+08:00"}]
        code, data = self.run_events(events, "2026-10-02T10:30:01+08:00")
        self.assertEqual((code, tlc.tokens_of(data)), (1, ["carrier_writeback_overdue"]))
        self.assertIsNone(data["timeliness"][0]["done"])

    def test_closeout_unresolved_state_and_24h_boundary(self):
        """V-L01-2 / V-L01-23 / S3-Q-01 ④ ⑧: a row whose only unresolved marker is resolution_state "unresolved" -> row_unresolved_field;
        a last write exactly 24h before as-of is no longer "within 24h" (exit 0)."""
        with tempfile.TemporaryDirectory() as tmp:
            w = tlc.terminal_world()
            tlc.row(w, "RES-1")["resolution_state"] = "unresolved"
            code, data = tlc.run_cli(tlc.write_project(tmp, w), "--closeout")
            self.assertEqual((code, tlc.tokens_of(data)), (1, ["row_unresolved_field"]))
        with tempfile.TemporaryDirectory() as tmp:
            base = tlc.write_project(tmp, tlc.terminal_world())
            code, data = tlc.run_cli(base, "--closeout", "--observations", tlc.write_json(tmp, "o.json", {"last_writes": {"RES-4": "2026-09-30T12:00:00+08:00"}}))
            self.assertEqual((code, tlc.tokens_of(data)), (0, []))

    def test_discover_failure_and_symlinked_records_root_exit_2(self):
        """V-L01-21 / R2S2-05 / S3-Q-01 ⑤ ⑥: a live --reconcile --discover-remote against a remote git cannot list -> exit 2
        hosting_observation_unavailable (unregistered resources are never reported as none); a records root that is itself a
        symlink -> exit 2 record_unreadable (KOS2107 inside the project root, KOS2106 when it resolves outside)."""
        with tempfile.TemporaryDirectory() as tmp:
            w = tlc.world()
            obs = {"observer": "o", "observed_at": "2026-10-01T11:30:00+08:00", "method": "m",
                   "resources": [{"locator": item["locator"], "observed": "absent" if item["state"] == "released" else "present", "deleted_at": None} for item in tlc.rows_of(w)]}
            base = tlc.write_project(tmp, w)
            tlc.git(base, "init", "-q")
            self.assertTrue(obs["resources"])
            code, data = tlc.run_cli(base, "--reconcile", "--discover-remote", "nosuchremote", "--discover-prefix", "kos-t-1/")
            self.assertEqual(code, 2, data)
            discover = [item for item in data["tool_result"]["diagnostics"] if item["path"] == "$discover"]
            self.assertEqual([item["token"] for item in discover], ["hosting_observation_unavailable"])
        for inside, prefix in ((True, "KOS2107"), (False, "KOS2106")):
            with self.subTest(inside=inside), tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as real:
                base = tlc.write_project(tmp)
                target = (base / "real-pd") if inside else (Path(real) / "pd")
                os.rename(base / "docs" / "product-decisions", target)
                os.symlink(target, base / "docs" / "product-decisions")
                code, data = tlc.run_cli(base, "--closeout")
                self.assertEqual(code, 2)
                messages = [item["message"] for item in data["tool_result"]["diagnostics"] if item["token"] == "record_unreadable"]
                self.assertTrue(any(message.startswith(prefix) for message in messages), messages)

    def test_receipt_exit_code_and_activity_usage(self):
        """V-L01-25 (CLI) / S3-Q-01 ⑦ ⑩: an N-1 negative receipt carries exit_code 2 itself (not only the tool result); --activity
        without --deleted-at is a usage error (exit 64)."""
        repo = tlc.OBS["positive"]["repository"][1]
        with tempfile.TemporaryDirectory() as tmp:
            base = tlc.write_project(tmp)
            obs = tlc.write_json(tmp, "o.json", dict(tlc.OBS["positive"], repository=[200, dict(repo, private=False)]))
            code, data = tlc.run_cli(base, "--branch-delete-check", "RES-3", "--observations", obs)
            self.assertEqual((code, data["branch_delete_receipt"]["exit_code"]), (2, 2))
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(klc.main(["--project-root", str(base), *tlc.ROOTS, "--branch-delete-check", "RES-3", "--observations", obs,
                                           "--activity", tlc.write_json(tmp, "a.json", []), "KOS-T-1"], stdout=io.StringIO()), 64)


# --------------------------------------------------------------------------
# R2S3-04 (disposition must-fix 5) and S3-Q-04: further predicate 3 cases through the checked evaluator
# --------------------------------------------------------------------------
class PredicateThreeCaseTests(unittest.TestCase):
    def check(self, observations):
        with tempfile.TemporaryDirectory() as tmp:
            base = tlc.write_project(tmp)
            code, data = tlc.run_cli(base, "--branch-delete-check", "RES-3", "--observations", tlc.write_json(tmp, "o.json", observations))
            self.assertNotIn("remote_head_unverifiable", tlc.tokens_of(data))
            return code, data

    def test_typed_visibility_owner_case_and_failed_repository_get(self):
        """V-L01-25 (CLI) / R2S3-04: with the exact plan-unavailable 403, private as the string "true", owner.type "user" or "USER",
        and a repository GET that is not 200 (404, 500, 0) each exit 2 (branch_rules_unverifiable or hosting_observation_unavailable)."""
        positive = tlc.OBS["positive"]
        repo = positive["repository"][1]
        cases = {
            "private_string": dict(positive, repository=[200, dict(repo, private="true")]),
            "owner_lower": dict(positive, repository=[200, dict(repo, owner={"login": "acme", "type": "user"})]),
            "owner_upper": dict(positive, repository=[200, dict(repo, owner={"login": "acme", "type": "USER"})]),
            "repo_404": dict(positive, repository=[404, {"message": "Not Found"}]),
            "repo_500": dict(positive, repository=[500, None]),
            "repo_0": dict(positive, repository=[0, None]),
        }
        for name, observations in cases.items():
            with self.subTest(case=name):
                code, data = self.check(observations)
                self.assertEqual(code, 2, data)
                self.assertEqual(data["branch_delete_receipt"]["exit_code"], 2)
                self.assertTrue(set(tlc.tokens_of(data)) & {"branch_rules_unverifiable", "hosting_observation_unavailable"}, data)

    def test_message_variants_through_checked_path(self):
        """V-L01-25 (CLI) / R2S3-04: a 403 whose message is a substring, has a suffix, differs in case, or has surrounding
        whitespace -> exit 2 branch_rules_unverifiable, even for a private User-owned repository."""
        positive = tlc.OBS["positive"]
        body = positive["branch_rules"][1]
        message = body["message"]
        for variant in (message[:-1], message + " ", " " + message, message.lower(), message + " Thanks."):
            with self.subTest(variant=variant):
                code, data = self.check(dict(positive, branch_rules=[403, dict(body, message=variant)]))
                self.assertEqual((code, tlc.tokens_of(data)), (2, ["branch_rules_unverifiable"]))

    def test_protected_public_and_exact_403_still_blocks(self):
        """V-L01-25 (CLI) / S3-Q-04: a protected branch in a public repository with the exact 403 is still blocked (exit 2); the
        predicate 3 override masks default_or_protected_branch as branch_rules_unverifiable (prior-token preservation is carried
        to S7 because it changes an S3 function)."""
        positive = tlc.OBS["positive"]
        repo = positive["repository"][1]
        code, data = self.check(dict(positive, repository=[200, dict(repo, private=False, visibility="public")],
                                     branch=[200, dict(positive["branch"][1], protected=True)]))
        self.assertEqual(code, 2, data)
        self.assertIn("branch_rules_unverifiable", tlc.tokens_of(data))


# --- FIX-1 (AUTH-KOS-WORKSPACE-001-R2-E1-FIX): appended tests for S4-Q-04 P4 and P5 ------------------------------------------
class SupplementFix1Tests(unittest.TestCase):
    """S4-Q-04 P4 / P5 (surviving mutants of kos_plan_check.collect_rules / mode_assignment_diff); kos_plan_check.py unchanged.
    Reuses the AssignmentDiffTests world without re-running its tests."""

    setUp = AssignmentDiffTests.setUp
    tearDown = AssignmentDiffTests.tearDown
    _write_allowlist = AssignmentDiffTests._write_allowlist
    diff = AssignmentDiffTests.diff
    change = AssignmentDiffTests.change

    def test_fix1_p4_supplement_steps_filter(self):
        """S4-Q-04 P4: a supplement item limited to some steps applies to those steps only: the S4-only LEDGER-FIX record
        placement admits its new files under --step S4 and not under --step S5."""
        name = "AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX"
        new = "docs/authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md"
        self.change(files={new: "record\n"})
        code, data = self.diff("S4", "--supplement", name)
        self.assertEqual(code, 0, data)
        self.assertEqual({item["path"]: item["rule"] for item in data["assignment_diff"]["paths"]}[new], f"{name} item 3")
        code, data = self.diff("S5", "--supplement", name)
        self.assertEqual((code, blocking(data)), (1, ["path_outside_allowlist"]), data)

    def test_fix1_p5_new_file_prefixes_admit_new_files_only(self):
        """S4-Q-04 P5: SUPP-1 item 6 new_file_prefixes admit new files only; modifying an existing verbatim human-seen text or
        review report under those prefixes is path_outside_allowlist."""
        for path in ("docs/product-decisions/human-seen/h.md", "docs/reviews/R-1.md"):
            with self.subTest(path=path):
                git(self.base, "reset", "-q", "--hard", self.base_sha)
                (self.base / path).parent.mkdir(parents=True, exist_ok=True)
                (self.base / path).write_text("verbatim\n", encoding="utf-8")
                base = commit_all(self.base, "verbatim text")
                self.change(files={path: "verbatim, edited\n"})
                code, data = run_plan(self.base, "--assignment-diff", "--step", "S4", "--allowlist", self.allowlist, "--base", base,
                                      "--head", "HEAD", "--git-dir", str(self.base), "--supplement", "SUPP-1")
                self.assertEqual((code, blocking(data)), (1, ["path_outside_allowlist"]), data)
                self.assertEqual([item["rule"] for item in data["assignment_diff"]["paths"] if item["path"] == path], [None])



class AllowlistAuthorizationFix2Tests(unittest.TestCase):
    """FIX-2 R2S4-04 / S4-Q-03: supplement de-duplication and A-01 resolution of every allowlist authorization_ref; the
    supplement renaming is stopped (known limitation, see the FIX-2 evidence). Reuses the AssignmentDiffTests world."""

    setUp = AssignmentDiffTests.setUp
    tearDown = AssignmentDiffTests.tearDown
    _write_allowlist = AssignmentDiffTests._write_allowlist
    diff = AssignmentDiffTests.diff
    change = AssignmentDiffTests.change
    LEDGER_FIX = "AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX"

    def _allowlist(self, mutate):
        data = copy.deepcopy(TEST_ALLOWLIST)
        mutate(data)
        path = Path(self.tmp + "-fix2-allowlist.json")
        path.write_text(json.dumps(data), encoding="utf-8")
        self.addCleanup(lambda: path.unlink(missing_ok=True))
        return str(path)

    def _run(self, allowlist, step="S4", *extra):
        return run_plan(self.base, "--assignment-diff", "--step", step, "--allowlist", allowlist, "--base", self.base_sha,
                        "--head", "HEAD", "--git-dir", str(self.base), *extra)

    def test_fix2_supplement_prefixes_are_not_duplicated(self):
        """De-duplication: no new_file_prefixes entry of a supplement is already covered by another supplement item that
        applies to the same step; the S4 verbatim confirmation text is admitted by SUPP-1 item 6 only."""
        items = [(name, item) for name, rows in ALLOWLIST["supplements"].items() for item in rows]
        for name, item in items:
            for prefix in item.get("new_file_prefixes", []):
                for other_name, other in items:
                    if other is item:
                        continue
                    steps, other_steps = item.get("steps"), other.get("steps")
                    shared = steps == "all" or other_steps == "all" or set(steps or []) & set(other_steps or [])
                    covered = [p for p in other.get("new_file_prefixes", []) if prefix.startswith(p)]
                    with self.subTest(prefix=prefix, other=f"{other_name} item {other.get('item')}"):
                        self.assertFalse(shared and covered, covered)
        text = "docs/product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md"
        self.assertNotIn(text, [p for item in ALLOWLIST["supplements"][self.LEDGER_FIX] for p in item["new_file_prefixes"]])
        self.change(files={text: "verbatim\n"})
        code, data = self.diff("S4", "--supplement", "SUPP-1", "--supplement", self.LEDGER_FIX)
        self.assertEqual(code, 0, data)
        self.assertEqual({item["path"]: item["rule"] for item in data["assignment_diff"]["paths"]}[text], "SUPP-1 item 6")
        code, data = self.diff("S4", "--supplement", self.LEDGER_FIX)
        self.assertEqual((code, blocking(data)), (1, ["path_outside_allowlist"]), data)

    def test_fix2_valid_references_resolve(self):
        """A-01: the S4 authorized_paths references and the AUTH-named supplement resolve against an active, unconsumed,
        unexpired AUTH of the Assignment's action, target and issuer with an accepted decision_source (exit 0)."""
        code, data = self.diff("S4", "--supplement", self.LEDGER_FIX)
        self.assertEqual(code, 0, data)
        self.assertEqual(blocking(data), [])

    def test_fix2_invalid_references_exit_2(self):
        """A-01: a reference that is missing, not active, consumed, expired, of another target, issuer or action, or whose
        decision_source is not accepted -> exit 2 with the resolver's authorization_* / decision_source_unresolved token at
        the allowlist path of the reference; nothing is reported as allowed by it silently."""
        record = self.base / "docs" / "authorizations" / f"{self.LEDGER_FIX}.md"
        cases = {
            "not_active": (lambda a: a.update(status="superseded"), "authorization_not_active"),
            "consumed": (lambda a: (a.update(status="consumed"), a["authorization"].update(consumption_state="consumed")), "authorization_not_active"),
            "consumption": (lambda a: a["authorization"].update(consumption_state="consumed"), "authorization_consumption_invalid"),
            "expired": (lambda a: a["authorization"].update(expires_at="2026-10-01T11:59:59+08:00"), "authorization_expired"),
            "target": (lambda a: a["authorization"].update(target="KOS-OTHER-1"), "authorization_target_mismatch"),
            "issuer": (lambda a: a["authorization"].update(issuer_role="Someone else"), "authorization_issuer_mismatch"),
            "action": (lambda a: a["authorization"].update(action="plan_only"), "authorization_action_mismatch"),
            "decision": (lambda a: a["authorization"].update(decision_source="PD-P-DRAFT"), "decision_source_unresolved"),
        }
        paths = [f"$allowlist.steps.S4.authorized_paths[{i}].authorization_ref" for i in range(len(TEST_ALLOWLIST["steps"]["S4"]["authorized_paths"]))]
        self.assertEqual(len(paths), 2)
        for name, (mutate, token) in cases.items():
            with self.subTest(case=name):
                w = pworld()
                mutate(auth(w, self.LEDGER_FIX))
                record.write_text(tlc.render_record(auth(w, self.LEDGER_FIX)), encoding="utf-8")
                code, data = self.diff("S4", "--supplement", self.LEDGER_FIX)
                self.assertEqual(code, 2, data)
                found = [(item["token"], item["path"]) for item in data["tool_result"]["diagnostics"] if item["code"] != "KOS3418"]
                self.assertEqual(found, [(token, path) for path in paths] + [(token, f"$allowlist.supplements.{self.LEDGER_FIX}")])
        record.write_text(tlc.render_record(auth(pworld(), self.LEDGER_FIX)), encoding="utf-8")
        self.assertEqual(self.diff("S4")[0], 0)
        record.unlink()
        code, data = self.diff("S4")
        self.assertEqual((code, blocking(data)), (2, ["authorization_missing", "authorization_missing"]))

    def test_fix2_row_level_and_named_supplement_references(self):
        """A-01 also covers a step row's own authorization_ref (FIX-1 / FIX-2 rows) and a supplement whose name is an AUTH id;
        a reference that is not an AUTH id or names no record -> exit 2 authorization_missing; a SUPP-* supplement name is not
        an authorization reference; steps without references are unaffected."""
        code, data = self.diff("FIX-1")
        self.assertEqual(code, 2, data)
        self.assertEqual([(item["token"], item["path"]) for item in data["tool_result"]["diagnostics"] if item["code"] != "KOS3418"],
                         [("authorization_missing", "$allowlist.steps.FIX-1.authorization_ref")])
        self.assertEqual(ALLOWLIST["steps"]["FIX-2"]["authorization_ref"], "AUTH-KOS-WORKSPACE-001-R2-FIX-2")
        code, data = self.diff("FIX-2", "--supplement", "SUPP-1")
        self.assertEqual((code, blocking(data)), (2, ["authorization_missing"]), data)
        allowlist = self._allowlist(lambda d: (d["supplements"].update({"AUTH-NOPE": [{"item": 1, "source": "x", "steps": "all"}]}),
                                               d["steps"]["S5"].update(authorization_ref="PD-NOT-AN-AUTH")))
        code, data = self._run(allowlist, "S5", "--supplement", "AUTH-NOPE", "--supplement", "SUPP-1")
        self.assertEqual(code, 2, data)
        self.assertEqual(sorted((item["token"], item["path"]) for item in data["tool_result"]["diagnostics"] if item["code"] != "KOS3418"),
                         [("authorization_missing", "$allowlist.steps.S5.authorization_ref"), ("authorization_missing", "$allowlist.supplements.AUTH-NOPE")])
        self.assertEqual(self.diff("S5", "--supplement", "SUPP-1")[0], 0)
        self.assertEqual(kpc.allowlist_authorization_refs(ALLOWLIST, "S5", ["SUPP-1"]), [])

    def test_fix2_qp4c_supplement_item_without_steps_applies_to_no_step(self):
        """QP4c: a supplement item without 'steps' applies to no step (an empty list is already allowlist_invalid); only 'all'
        or a listing names a step."""
        new = "docs/notes/fix2-qp4c.md"
        for steps in (None,):
            with self.subTest(steps=steps):
                def mutate(d, steps=steps):
                    item = {"item": 9, "source": "QP4c", "new_file_prefixes": ["docs/notes/"]}
                    if steps is not None:
                        item["steps"] = steps
                    d["supplements"]["SUPP-QP4C"] = [item]
                allowlist = self._allowlist(mutate)
                git(self.base, "reset", "-q", "--hard", self.base_sha)
                self.change(files={new: "note\n"})
                for step in ("S1", "S4", "S9"):
                    code, data = self._run(allowlist, step, "--supplement", "SUPP-QP4C")
                    self.assertEqual((code, blocking(data)), (1, ["path_outside_allowlist"]), (step, data))
        allowlist = self._allowlist(lambda d: d["supplements"].update(
            {"SUPP-QP4C": [{"item": 9, "source": "QP4c", "steps": "all", "new_file_prefixes": ["docs/notes/"]}]}))
        code, data = self._run(allowlist, "S1", "--supplement", "SUPP-QP4C")
        self.assertEqual(code, 0, data)


def auth_document(envelope, status_rows=None, tail=""):
    rows = status_rows if status_rows is not None else [f"| Status | {envelope['status']} |",
                                                         f"| Consumption state | {envelope['authorization']['consumption_state']} |"]
    return (f"# {envelope['record_id']}\n\n```kos-record\n{json.dumps(envelope, indent=2, ensure_ascii=False)}\n```\n\n"
            "## Current Status\n\n| Field | Value |\n|---|---|\n" + "\n".join(rows) + "\n\n## Scope\n\nFixture scope text.\n" + tail)


class AuthLifecycleFix2Tests(unittest.TestCase):
    """FIX-2 R2S5-08: an AUTH record changed outside the step allowlist is allowed only as a field-level lifecycle
    transition (ops/planning-lifecycle.md section 5); anything else stays path_outside_allowlist (exit 1)."""

    tearDown = AssignmentDiffTests.tearDown
    _write_allowlist = AssignmentDiffTests._write_allowlist
    RECORD = "docs/authorizations/AUTH-P-LIFE.md"

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.base = write_plan_project(self.tmp)
        self.allowlist = self._write_allowlist()
        self.envelope = copy.deepcopy(auth(pworld(), "AUTH-P-PHASE1"))
        self.envelope.update(record_id="AUTH-P-LIFE", updated_at="2026-10-01T07:00:00+08:00")
        (self.base / self.RECORD).write_text(auth_document(self.envelope), encoding="utf-8")
        init_repo(self.base, "-b", "main")
        self.base_sha = commit_all(self.base, "base")

    def _diff_after(self, text):
        git(self.base, "reset", "-q", "--hard", self.base_sha)
        (self.base / self.RECORD).write_text(text, encoding="utf-8")
        commit_all(self.base, "lifecycle")
        return run_plan(self.base, "--assignment-diff", "--step", "S5", "--allowlist", self.allowlist, "--base", self.base_sha,
                        "--head", "HEAD", "--git-dir", str(self.base))

    def _env(self, status="consumed", consumption="consumed", updated_at="2026-10-01T11:00:00+08:00", **changes):
        env = copy.deepcopy(self.envelope)
        env.update(status=status, updated_at=updated_at)
        env["authorization"]["consumption_state"] = consumption
        for key, value in changes.items():
            if key.startswith("auth_"):
                env["authorization"][key[5:]] = value
            else:
                env[key] = value
        return env

    def test_fix2_allowed_transitions(self):
        """active -> consumed (unconsumed -> consumed) and active -> superseded, with updated_at, the Current Status mirror rows
        and an appended note: exit 0, reported with the PL section 5 rule."""
        for status, consumption in (("consumed", "consumed"), ("superseded", "unconsumed")):
            with self.subTest(status=status):
                env = self._env(status, consumption)
                code, data = self._diff_after(auth_document(env, tail="\n- 2026-10-01 11:00 marked " + status + " in the record PR.\n"))
                self.assertEqual(code, 0, data)
                self.assertEqual({item["path"]: item["rule"] for item in data["assignment_diff"]["paths"]}[self.RECORD],
                                 kpc.AUTH_LIFECYCLE_RULE)
        code, data = self._diff_after(auth_document(self._env(), status_rows=[f"| Status | active |", "| Consumption state | unconsumed |"]))
        self.assertEqual(code, 0, data)

    def test_fix2_disallowed_changes_stay_outside(self):
        """Any other change of an AUTH record -> exit 1 path_outside_allowlist naming the reason: scope or bindings edited,
        another envelope field, a reversed or invalid transition, updated_at backwards, a rewritten body line, a body line
        inserted in the middle, another record type."""
        cases = {
            "scope": auth_document(self._env(auth_scope="widened")),
            "bindings": auth_document(self._env(auth_artifact_bindings=[])),
            "expires_at": auth_document(self._env(auth_expires_at="2027-12-31T23:59:59+08:00")),
            "title": auth_document(self._env(title="renamed")),
            "reverse": auth_document(self._env("active", "unconsumed")),
            "superseded_consumed": auth_document(self._env("superseded", "consumed")),
            "consumed_unconsumed": auth_document(self._env("consumed", "unconsumed")),
            "backwards": auth_document(self._env(updated_at="2026-10-01T06:00:00+08:00")),
            "no_updated_at": auth_document({k: v for k, v in self._env().items() if k != "updated_at"}),
            "body_rewrite": auth_document(self._env()).replace("Fixture scope text.", "Other scope text."),
            "body_insert": auth_document(self._env()).replace("## Scope\n", "## Scope\n\nInserted line.\n"),
            "mirror_other_row": auth_document(self._env(), status_rows=["| Status | consumed |", "| Scope | widened |"]),
            "record_id": auth_document(self._env(record_id="AUTH-P-OTHER")),
            "not_auth": auth_document(self._env(record_type="product_decision")),
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                code, data = self._diff_after(text)
                self.assertEqual((code, blocking(data)), (1, ["path_outside_allowlist"]), data)
                message = next(item["message"] for item in data["tool_result"]["diagnostics"] if item["token"] == "path_outside_allowlist")
                self.assertIn("AUTH lifecycle check:", message)
        self.assertIsNone(kpc.auth_lifecycle_change(auth_document(self.envelope), auth_document(self._env())))
        self.assertIsNotNone(kpc.auth_lifecycle_change(None, auth_document(self._env())))
        self.assertIsNotNone(kpc.auth_lifecycle_change("no record\n", "no record either\n"))

    def test_fix2_rejected_transitions_and_record_id_reason(self):
        """G33-F P3 / P7 / A1 / P2: the allowed set stays the two current tuples. consumed to active, consumed to
        unconsumed, and active to revoked are rejected. A record_id change reports that reason and nothing else."""
        self.assertEqual(kpc.AUTH_LIFECYCLE_TRANSITIONS, frozenset({
            ("active", "consumed", "unconsumed", "consumed"),
            ("active", "superseded", "unconsumed", "unconsumed"),
        }))
        later = "2026-10-01T12:00:00+08:00"
        rejected = {
            "consumed_to_active": (self._env("consumed", "consumed"), self._env("active", "unconsumed", updated_at=later)),
            "consumed_to_unconsumed": (self._env("consumed", "consumed"), self._env("consumed", "unconsumed", updated_at=later)),
            "active_to_revoked": (self.envelope, self._env("revoked", "unconsumed", updated_at=later)),
        }
        for name, (before, after) in rejected.items():
            with self.subTest(case=name):
                reason = kpc.auth_lifecycle_change(auth_document(before), auth_document(after))
                self.assertIsNotNone(reason)
                self.assertIn("is not an allowed lifecycle transition", reason)
        self.assertEqual(
            kpc.auth_lifecycle_change(auth_document(self.envelope), auth_document(self._env(record_id="AUTH-P-OTHER"))),
            "record_id changed",
        )

    def test_resolve_allowlist_ref_returns_false_for_an_unresolvable_id(self):
        """G33-F P5: resolve_allowlist_ref returns False for a missing id, a non-AUTH id, and an AUTH id with no
        Assignment. The caller still discards the return value; this test reads it directly."""

        class Ctx:
            assignment = None

            def add(self, token, path, message="", res_id=None):
                self.last = (token, path)

        ctx = Ctx()
        self.assertIs(kpc.resolve_allowlist_ref(ctx, "$allowlist", None, None), False)
        self.assertIs(kpc.resolve_allowlist_ref(ctx, "$allowlist", "not-an-auth", None), False)
        self.assertIs(kpc.resolve_allowlist_ref(ctx, "$allowlist", "AUTH-MISSING", None), False)
        self.assertEqual(ctx.last[0], "authorization_missing")


class AuthorizationHistoryCoverageTests(unittest.TestCase):
    """B18: authorization_history reachability.

    Every AUTH declared in authorization_history is explicitly checked via --lifecycle.
    Missing records → KOS3313 exit 2 (fail-closed, not silently skipped).
    Status/action mismatch → KOS3313 exit 2.
    Live-slot AUTHs (in top-level authorization_refs) are reported as coverage="live_slot", not re-verified.
    Unregistered AUTHs (targeting the Assignment but in no envelope slot) are listed as
      reachable_via="record_scan_only" with no blocking diagnostic.
    """

    def _cov(self, data):
        """Return the authorization_history_coverage section from the lifecycle report."""
        return data["lifecycle"]["authorization_history_coverage"]

    def test_declared_history_entries_appear_in_coverage(self):
        """Every AUTH ref declared in authorization_history appears in declared_entries."""
        w = pworld()
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            cov = self._cov(data)
            refs = {e["auth_ref"] for e in cov["declared_entries"]}
            # The fixture has one history entry: AUTH-P-PLAN
            self.assertIn("AUTH-P-PLAN", refs)

    def test_live_slot_entry_reported_as_live_slot(self):
        """An AUTH that is both in authorization_history and in top-level authorization_refs
        is reported with coverage='live_slot' and checked_by='a01_resolver'."""
        w = pworld()
        # Put the live AUTH also in authorization_history
        planning(w).setdefault("authorization_history", [])
        planning(w)["authorization_history"].append({
            "auth_ref": "AUTH-P-PHASE1",
            "action": "phase_execution",
            "state": "active",
        })
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            cov = self._cov(data)
            live_entries = [e for e in cov["declared_entries"] if e["auth_ref"] == "AUTH-P-PHASE1"]
            self.assertEqual(len(live_entries), 1)
            self.assertEqual(live_entries[0]["coverage"], "live_slot")
            self.assertEqual(live_entries[0]["checked_by"], "a01_resolver")

    def test_missing_history_auth_record_is_exit2_not_skipped(self):
        """A history entry whose AUTH record is absent → KOS3313 exit 2, not silently skipped (fail-closed)."""
        w = pworld()
        planning(w).setdefault("authorization_history", [])
        planning(w)["authorization_history"].append({
            "auth_ref": "AUTH-P-MISSING",
            "action": "plan_only",
            "state": "consumed",
        })
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual(code, 2)
            self.assertIn("authorization_history_unverifiable", tokens_of(data))
            cov = self._cov(data)
            entry = next(e for e in cov["declared_entries"] if e["auth_ref"] == "AUTH-P-MISSING")
            self.assertFalse(entry["found"])
            self.assertEqual(entry["failure"], "record_missing")

    def test_action_mismatch_in_history_is_exit2(self):
        """A history entry where the AUTH record's action differs from declared action → KOS3313 exit 2."""
        w = pworld()
        auth(w, "AUTH-P-PLAN")["authorization"]["action"] = "phase_execution"  # declared: plan_only
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual(code, 2)
            self.assertIn("authorization_history_unverifiable", tokens_of(data))
            cov = self._cov(data)
            entry = next(e for e in cov["declared_entries"] if e["auth_ref"] == "AUTH-P-PLAN")
            self.assertEqual(entry["failure"], "action_mismatch")

    def test_consumed_declared_state_accepts_superseded_record_status(self):
        """declared_state='consumed' is compatible with record status 'superseded' — AUTH may be superseded
        after the successor was issued; this must NOT raise KOS3313."""
        w = pworld()
        # AUTH-P-PLAN in the fixture is declared state="consumed"; flip its record status to "superseded"
        auth(w, "AUTH-P-PLAN")["status"] = "superseded"
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            cov = self._cov(data)
            entry = next(e for e in cov["declared_entries"] if e["auth_ref"] == "AUTH-P-PLAN")
            self.assertNotEqual(entry.get("failure"), "status_mismatch",
                                "superseded is compatible with declared consumed; must not raise status_mismatch")
            self.assertNotIn("authorization_history_unverifiable", tokens_of(data))

    def test_unregistered_auth_listed_in_report_no_blocking_diagnostic(self):
        """An AUTH that targets the Assignment but is in no envelope slot appears in unregistered_auths
        with reachable_via='record_scan_only' and raises NO blocking diagnostic (report-only)."""
        w = pworld()
        # AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX in the real pilot is unregistered;
        # simulate by adding a fresh AUTH targeting KOS-P-1 in no envelope slot.
        w["authorizations"].append({
            "record_id": "AUTH-P-UNREG",
            "record_type": "authorization",
            "status": "consumed",
            "authorization": {
                "action": "phase_execution",
                "target": "KOS-P-1",  # mode_lifecycle filters by authorization.target
                "consumption_state": "consumed",
            },
        })
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            cov = self._cov(data)
            unreg = [e for e in cov["unregistered_auths"] if e["auth_ref"] == "AUTH-P-UNREG"]
            self.assertEqual(len(unreg), 1, "unregistered AUTH must appear in unregistered_auths")
            self.assertEqual(unreg[0]["reachable_via"], "record_scan_only")
            self.assertNotIn("authorization_history_unverifiable", tokens_of(data))

    def test_status_mismatch_in_history_is_exit2(self):
        """A history entry whose AUTH record status is incompatible with the declared state → KOS3313 exit 2."""
        w = pworld()
        # AUTH-P-PLAN is declared state="consumed"; a revoked record is neither consumed nor superseded.
        auth(w, "AUTH-P-PLAN")["status"] = "revoked"
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual(code, 2)
            self.assertIn("authorization_history_unverifiable", tokens_of(data))
            cov = self._cov(data)
            entry = next(e for e in cov["declared_entries"] if e["auth_ref"] == "AUTH-P-PLAN")
            self.assertEqual(entry["failure"], "status_mismatch")
            self.assertEqual(entry["coverage"], "unverifiable")

    def test_consumption_state_mismatch_in_history_is_exit2(self):
        """A history entry whose AUTH consumption_state disagrees with the declared state → KOS3313 exit 2."""
        w = pworld()
        # Declared state="consumed" requires consumption_state="consumed".
        auth(w, "AUTH-P-PLAN")["authorization"]["consumption_state"] = "unconsumed"
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            self.assertEqual(code, 2)
            self.assertIn("authorization_history_unverifiable", tokens_of(data))
            cov = self._cov(data)
            entry = next(e for e in cov["declared_entries"] if e["auth_ref"] == "AUTH-P-PLAN")
            self.assertEqual(entry["failure"], "consumption_mismatch")

    def test_coverage_summary_counts_match_declared_entries(self):
        """The summary section in authorization_history_coverage is internally consistent."""
        w = pworld()
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_plan(write_plan_project(tmp, w), "--lifecycle")
            cov = self._cov(data)
            s = cov["summary"]
            self.assertEqual(s["declared_total"], len(cov["declared_entries"]))
            self.assertEqual(s["verified"] + s["unverifiable"] + s["live_slot"], s["declared_total"])


if __name__ == "__main__":
    unittest.main()

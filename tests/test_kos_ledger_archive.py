"""KOS-WORKSPACE-001 R5 S1 c3: ledger archive recompute and profile-limit plumbing.

Each test method names its V-ARC id. Records are rendered into a temporary directory.
Git mutations run only in those directories. V-ARC-12 may run a read-only
``merge-base --is-ancestor`` in this repository when the pinned commit object is present.
Standard library only; no network.
"""

import argparse
import ast
import contextlib
import copy
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kos_cleanup as kc  # noqa: E402
import kos_ledger_check as klc  # noqa: E402
import kos_plan_check as kpc  # noqa: E402
import kos_workspace as kw  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
WORLD = json.loads((FIXTURES / "kos_ledger_world.json").read_text(encoding="utf-8"))
PROFILE_E1 = json.loads((FIXTURES / "kos_ledger_archive_profile_e1.json").read_text(encoding="utf-8"))
PROFILE_E2 = json.loads((FIXTURES / "kos_ledger_archive_profile_e2.json").read_text(encoding="utf-8"))
AS_OF = "2026-10-09T12:00:00+08:00"
PIN = "717d06eb40416abd714e2a26f68cf6f0834718c8"
STRING_DIGEST = "e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a"
NUMERIC_DIGEST = "e9c5dc5ad37e41bfc4c43ddb7b4feb25719505313bffc63d147c8864e2f59cab"
EVIDENCE = "hold/archive-batch.md"
HEAD40 = "1" * 40


def git(base, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git", "-C", str(base), *args], capture_output=True, text=True, check=True, env=env).stdout


def init_repo(base):
    git(base, "init", "-q")
    git(base, "commit", "-q", "--allow-empty", "-m", "root")
    return git(base, "rev-parse", "HEAD").strip()


def render_assignment(envelope):
    columns = WORLD["columns"]
    omitted = WORLD["omitted_columns"]
    rows = envelope.get("extensions", {}).get("kos.resource-ledger", {}).get("rows", [])
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        cells = []
        for column in columns:
            value = row.get(column)
            if value is None:
                cells.append("null")
            elif column == "retention":
                cells.append(value["class"])
            elif isinstance(value, (dict, list)):
                cells.append(kw.compact_json(value))
            else:
                cells.append(str(value))
        lines.append("| " + " | ".join(cells) + " |")
    declared = "、".join(f"`{name}`" for name in omitted)
    prose = f"本节是 envelope 的派生视图。省略的列：{declared}（完整值见 envelope）。\n\n"
    body = json.dumps(envelope, indent=2, ensure_ascii=False)
    return (f"# {envelope['record_id']}\n\n```kos-record\n{body}\n```\n\n## Resource Ledger\n\n{prose}"
            + "\n".join(lines) + "\n\n## History\n\n- fixture\n")


def render_record(envelope):
    return f"# {envelope['record_id']}\n\n```kos-record\n{json.dumps(envelope, indent=2, ensure_ascii=False)}\n```\n"


def write_project(base, w):
    base = Path(base)
    for sub in ("assignments", "authorizations", "product-decisions"):
        (base / "docs" / sub).mkdir(parents=True, exist_ok=True)
    (base / "docs" / "assignments" / f"{w['assignment']['record_id']}.md").write_text(
        render_assignment(w["assignment"]), encoding="utf-8")
    for auth in w["authorizations"]:
        (base / "docs" / "authorizations" / f"{auth['record_id']}.md").write_text(render_record(auth), encoding="utf-8")
    (base / "docs" / "product-decisions" / "PD-T-1.md").write_text(render_record(w["decision"]), encoding="utf-8")
    return base


def consume_delete_auth(w):
    auth = next(item for item in w["authorizations"] if item["record_id"] == "AUTH-T-DEL")
    auth["status"] = "consumed"
    auth["authorization"]["consumption_state"] = "consumed"
    return w


def released_row(res_id, merge):
    source = next(item for item in WORLD["assignment"]["extensions"]["kos.resource-ledger"]["rows"] if item["res_id"] == "RES-2")
    row = copy.deepcopy(source)
    row["res_id"] = res_id
    row["state"] = "released"
    row["pr_ref"] = {"number": 8, "head_sha": HEAD40, "merge_commit": merge, "merge_authorization_ref": "PD-T-1#M-1"}
    return row


def evidence_text(rows, digest):
    envelope = {"schema_version": {"major": 1, "minor": 0}, "record_id": "EV-ARC-1", "record_type": "evidence",
                "evidence": {"rows_sha256": digest}}
    body = json.dumps(rows, ensure_ascii=False, indent=2)
    return (f"# EV-ARC-1\n\n```kos-record\n{json.dumps(envelope, indent=2, ensure_ascii=False)}\n```\n\n"
            f"```json\n{body}\n```\n")


def write_evidence(base, rows, digest, relative=EVIDENCE):
    path = Path(base) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(evidence_text(rows, digest), encoding="utf-8")
    return relative


def archive_batch(rows, evidence_ref=EVIDENCE, **overrides):
    digest = kw.rows_digest(rows)
    batch = {"seq": 1, "count": len(rows), "res_ids": sorted((row["res_id"] for row in rows), key=str),
             "rows_sha256": digest, "evidence_ref": evidence_ref, "archived_at": "2026-10-09T12:00:00+08:00"}
    batch.update(overrides)
    return batch, digest


def install_archive(w, rows, merge_prepared=True):
    batch, digest = archive_batch(rows)
    ledger = w["assignment"]["extensions"]["kos.resource-ledger"]
    ledger["archive"] = [batch]
    archived_ids = {row["res_id"] for row in rows}
    if merge_prepared:
        ledger["rows"] = [row for row in ledger["rows"] if row["res_id"] not in archived_ids]
    return batch, digest


def run_ledger(base, *args, assignment="KOS-T-1"):
    out = io.StringIO()
    with contextlib.redirect_stderr(io.StringIO()):
        code = klc.main(["--project-root", str(base), "--records-root", "docs", "--as-of", AS_OF, *args, assignment], stdout=out)
    data = json.loads(out.getvalue()) if out.getvalue() else {}
    return code, data


def tokens_of(data):
    return [item["token"] for item in data["tool_result"]["diagnostics"]]


def prepared_world(merge):
    w = consume_delete_auth(copy.deepcopy(WORLD))
    row = released_row("RES-9", merge)
    _batch, digest = install_archive(w, [row])
    return w, row, digest


def payload_of_size(size):
    prefix = '{"record_id":"BOUNDARY","pad":"'
    suffix = '"}'
    pad = size - len(prefix) - len(suffix)
    if pad < 0:
        raise ValueError(size)
    text = prefix + ("a" * pad) + suffix
    if len(text.encode()) != size:
        raise AssertionError(len(text.encode()))
    return text


def large_markdown(record_id, record_type, extra=None):
    envelope = {"schema_version": {"major": 1, "minor": 0}, "record_id": record_id, "record_type": record_type,
                "status": "accepted", "updated_at": "2020-01-01T00:00:00+00:00", "pad": ""}
    if extra:
        envelope.update(extra)
    payload = json.dumps(envelope, ensure_ascii=False)
    while len(payload.encode()) < 1024:
        envelope["pad"] += "p" * 64
        payload = json.dumps(envelope, ensure_ascii=False)
    text = f"# {record_id}\n\n```kos-record\n{payload}\n```\n"
    if len(text.encode()) < 8192:
        text += "d" * (8192 - len(text.encode()))
    return text


def small_markdown(record_id):
    envelope = {"schema_version": {"major": 1, "minor": 0}, "record_id": record_id, "record_type": "decision", "status": "accepted"}
    text = f"# {record_id}\n\n```kos-record\n{json.dumps(envelope)}\n```\n"
    if len(json.dumps(envelope).encode()) >= 512 or len(text.encode()) >= 4096:
        raise AssertionError("small fixture is too large")
    return text


def write_profile(base, profile):
    path = Path(base) / ".kos"
    path.mkdir(parents=True, exist_ok=True)
    (path / "project.json").write_text(json.dumps(profile), encoding="utf-8")


def permissive_profile():
    profile = copy.deepcopy(PROFILE_E1)
    profile["record_envelopes"]["limits"]["max_envelope_bytes"] = 65536
    profile["record_envelopes"]["limits"]["max_document_bytes"] = 1048576
    return profile


def messages(diagnostics):
    return " ".join(item.message for item in diagnostics)


class ArchiveSchemaTests(unittest.TestCase):
    def test_v_arc_01_schema(self):
        """V-ARC-1: the ledger schema and the structural evaluator accept archive and reject an unknown key.
        count is not required to equal len(res_ids)."""
        schema = kw.load_schema("kos-resource-ledger-v1.schema.json")
        ledger = copy.deepcopy(WORLD["assignment"]["extensions"]["kos.resource-ledger"])
        batch, _digest = archive_batch([released_row("RES-9", HEAD40)])
        ledger["archive"] = [batch]
        self.assertEqual(kw.schema_errors(schema, ledger, "assignment_extension"), [])
        self.assertEqual(kw.evaluate_resource_ledger(ledger, "assignment_extension"), [])
        mismatched = copy.deepcopy(ledger)
        mismatched["archive"][0]["count"] = 5
        self.assertEqual(kw.schema_errors(schema, mismatched, "assignment_extension"), [])
        self.assertEqual(kw.evaluate_resource_ledger(mismatched, "assignment_extension"), [])
        unknown = copy.deepcopy(ledger)
        unknown["archive"][0]["extra"] = True
        self.assertTrue(kw.schema_errors(schema, unknown, "assignment_extension"))
        self.assertTrue(kw.evaluate_resource_ledger(unknown, "assignment_extension"))

    def test_r5_allowlist_fixture_matches_phase_section(self):
        """The c3 allowlist fixture is semantically the phase doc section 3.6 object."""
        text = (ROOT / "docs/design/kos-workspace-001-phase-R5.md").read_text(encoding="utf-8")
        fence = text.split("### 3.6 ", 1)[1].split("```json\n", 1)[1].split("\n```", 1)[0]
        self.assertEqual(json.loads((FIXTURES / "kos_plan_r5_allowlist.json").read_text(encoding="utf-8")), json.loads(fence))


class ArchiveDigestTests(unittest.TestCase):
    def original_rows(self):
        """RES-8..22 as they were at 717d06e. The fixture is the source so a depth-1 checkout still runs.

        When that commit object is present, the fixture must match ``git show`` of the assignment.
        """
        rows = json.loads((FIXTURES / "kos_ledger_archive_res8_22_717d06e.json").read_text(encoding="utf-8"))
        probe = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{PIN}^{{commit}}"], capture_output=True)
        if probe.returncode == 0:
            shown = subprocess.run(["git", "-C", str(ROOT), "show", f"{PIN}:docs/assignments/KOS-WORKSPACE-001.md"],
                                   capture_output=True, text=True, check=True).stdout
            envelope = kw.record_envelope_text(shown)
            wanted = {f"RES-{number}" for number in range(8, 23)}
            live = [row for row in envelope["extensions"]["kos.resource-ledger"]["rows"] if row["res_id"] in wanted]
            self.assertEqual(live, rows)
        return rows

    def test_v_arc_02_digest(self):
        """V-ARC-2: RES-8..22 at 717d06e hash in res_id string order; numeric order is rejected."""
        rows = self.original_rows()
        self.assertEqual(len(rows), 15)
        self.assertEqual(kw.rows_digest(rows), STRING_DIGEST)
        numeric = sorted(rows, key=lambda row: int(row["res_id"].split("-", 1)[1]))
        raw = json.dumps(numeric, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), NUMERIC_DIGEST)
        self.assertNotEqual(STRING_DIGEST, NUMERIC_DIGEST)
        with tempfile.TemporaryDirectory() as tmp:
            w = copy.deepcopy(WORLD)
            batch, digest = archive_batch(rows)
            self.assertEqual(digest, STRING_DIGEST)
            batch["rows_sha256"] = NUMERIC_DIGEST
            w["assignment"]["extensions"]["kos.resource-ledger"]["archive"] = [batch]
            w["assignment"]["extensions"]["kos.resource-ledger"]["rows"] = [
                row for row in w["assignment"]["extensions"]["kos.resource-ledger"]["rows"] if row["res_id"] not in {item["res_id"] for item in rows}]
            write_project(tmp, w)
            write_evidence(tmp, rows, STRING_DIGEST)
            code, data = run_ledger(tmp, "--consistency")
            self.assertEqual(code, 1, data)
            self.assertIn("archive_digest_mismatch", tokens_of(data))
            self.assertNotIn("extension_schema_invalid", tokens_of(data))

    def test_v_arc_03_tamper(self):
        """V-ARC-3: tampering count, res_ids or the digest is archive_digest_mismatch, and the object stays schema-valid."""
        schema = kw.load_schema("kos-resource-ledger-v1.schema.json")
        cases = (
            ("count", {"count": 2}),
            ("res_ids", {"res_ids": ["RES-OTHER"]}),
            ("digest", {"rows_sha256": NUMERIC_DIGEST}),
        )
        for name, overrides in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                merge = init_repo(tmp)
                w, row, digest = prepared_world(merge)
                batch, _true = archive_batch([row], **overrides)
                w["assignment"]["extensions"]["kos.resource-ledger"]["archive"] = [batch]
                self.assertEqual(kw.schema_errors(schema, w["assignment"]["extensions"]["kos.resource-ledger"], "assignment_extension"), [])
                write_project(tmp, w)
                write_evidence(tmp, [row], digest)
                code, data = run_ledger(tmp, "--consistency")
                self.assertEqual(code, 1, data)
                self.assertEqual([item for item in tokens_of(data) if item.startswith("archive_")], ["archive_digest_mismatch"])
                self.assertNotIn("extension_schema_invalid", tokens_of(data))

    def test_v_arc_04_evidence(self):
        """V-ARC-4: a missing, escaping, absolute, symlinked, unclosed or repeated evidence file is archive_evidence_unreadable."""
        cases = ("missing", "escape", "absolute", "symlink", "unclosed", "repeated")
        for name in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                merge = init_repo(tmp)
                w, row, digest = prepared_world(merge)
                ref = EVIDENCE
                if name == "missing":
                    ref = "docs/evidence/missing.md"
                elif name == "escape":
                    ref = "../outside.md"
                elif name == "absolute":
                    ref = "/tmp/kos-archive-not-relative.md"
                write_project(tmp, w)
                if name == "symlink":
                    target = Path(tmp) / "hold" / "real.md"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(evidence_text([row], digest), encoding="utf-8")
                    link = Path(tmp) / EVIDENCE
                    link.symlink_to(target)
                elif name == "unclosed":
                    path = Path(tmp) / EVIDENCE
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("# x\n\n```kos-record\n{\"record_type\": \"evidence\"}\n", encoding="utf-8")
                elif name == "repeated":
                    path = Path(tmp) / EVIDENCE
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(evidence_text([row], digest) + "\n```json\n[]\n```\n", encoding="utf-8")
                elif name not in ("missing", "escape", "absolute"):
                    write_evidence(tmp, [row], digest)
                ledger = w["assignment"]["extensions"]["kos.resource-ledger"]
                ledger["archive"][0]["evidence_ref"] = ref
                write_project(tmp, w)
                code, data = run_ledger(tmp, "--consistency")
                self.assertEqual(code, 1, data)
                self.assertIn("archive_evidence_unreadable", tokens_of(data))
                self.assertNotIn("archive_digest_mismatch", tokens_of(data))

    def test_v_arc_05_reuse(self):
        """V-ARC-5: an archived res_id that is still in rows, or listed by two batches, is archive_res_id_reused."""
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            w["assignment"]["extensions"]["kos.resource-ledger"]["rows"].append(copy.deepcopy(row))
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            code, data = run_ledger(tmp, "--consistency")
            self.assertEqual(code, 1, data)
            self.assertEqual([item for item in tokens_of(data) if item.startswith("archive_")], ["archive_res_id_reused"])
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            second, second_digest = archive_batch([row], "hold/archive-batch-2.md", seq=2)
            w["assignment"]["extensions"]["kos.resource-ledger"]["archive"].append(second)
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            write_evidence(tmp, [row], second_digest, "hold/archive-batch-2.md")
            code, data = run_ledger(tmp, "--consistency")
            self.assertEqual(code, 1, data)
            self.assertIn("archive_res_id_reused", tokens_of(data))

    def test_v_arc_06_append_only(self):
        """V-ARC-6: an archived_at edit, a deleted archive key, or an unreadable base envelope is archive_not_append_only.

        Appending a later batch, or a first batch against a readable base with no archive key, is not.
        A missing archive key without --archive-base still produces no archive diagnostic.
        """
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            git(tmp, "add", "docs")
            git(tmp, "commit", "-q", "-m", "archive")
            base = git(tmp, "rev-parse", "HEAD").strip()
            path = Path(tmp) / "docs" / "assignments" / "KOS-T-1.md"
            path.write_text(path.read_text(encoding="utf-8").replace("2026-10-09T12:00:00+08:00", "2026-10-09T13:00:00+08:00"), encoding="utf-8")
            code, data = run_ledger(tmp, "--consistency", "--archive-base", base)
            self.assertEqual(code, 1, data)
            self.assertEqual([item for item in tokens_of(data) if item.startswith("archive_")], ["archive_not_append_only"])
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            git(tmp, "add", "docs")
            git(tmp, "commit", "-q", "-m", "archive")
            base = git(tmp, "rev-parse", "HEAD").strip()
            extra = released_row("RES-10", merge)
            batch, extra_digest = archive_batch([extra], "hold/archive-batch-2.md", seq=2)
            w["assignment"]["extensions"]["kos.resource-ledger"]["archive"].append(batch)
            write_project(tmp, w)
            write_evidence(tmp, [extra], extra_digest, "hold/archive-batch-2.md")
            code, data = run_ledger(tmp, "--consistency", "--archive-base", base)
            self.assertNotIn("archive_not_append_only", tokens_of(data))
            self.assertFalse([item for item in tokens_of(data) if item.startswith("archive_")], data)
        with self.subTest(case="deleted_key"):
            with tempfile.TemporaryDirectory() as tmp:
                merge = init_repo(tmp)
                w, row, digest = prepared_world(merge)
                write_project(tmp, w)
                write_evidence(tmp, [row], digest)
                git(tmp, "add", "docs")
                git(tmp, "commit", "-q", "-m", "archive")
                base = git(tmp, "rev-parse", "HEAD").strip()
                w["assignment"]["extensions"]["kos.resource-ledger"].pop("archive")
                write_project(tmp, w)
                code, data = run_ledger(tmp, "--consistency", "--archive-base", base)
                self.assertEqual(code, 1, data)
                self.assertEqual([item for item in tokens_of(data) if item.startswith("archive_")], ["archive_not_append_only"])
        with self.subTest(case="unreadable_base"):
            with tempfile.TemporaryDirectory() as tmp:
                merge = init_repo(tmp)
                path = Path(tmp) / "docs" / "assignments" / "KOS-T-1.md"
                path.parent.mkdir(parents=True)
                path.write_text("# KOS-T-1\n\nno kos-record fence\n", encoding="utf-8")
                git(tmp, "add", "docs")
                git(tmp, "commit", "-q", "-m", "unreadable")
                base = git(tmp, "rev-parse", "HEAD").strip()
                w, row, digest = prepared_world(merge)
                write_project(tmp, w)
                write_evidence(tmp, [row], digest)
                code, data = run_ledger(tmp, "--consistency", "--archive-base", base)
                self.assertEqual(code, 1, data)
                self.assertEqual([item for item in tokens_of(data) if item.startswith("archive_")], ["archive_not_append_only"])
        with self.subTest(case="first_batch_on_empty_base"):
            with tempfile.TemporaryDirectory() as tmp:
                merge = init_repo(tmp)
                w = consume_delete_auth(copy.deepcopy(WORLD))
                row = released_row("RES-9", merge)
                write_project(tmp, w)
                git(tmp, "add", "docs")
                git(tmp, "commit", "-q", "-m", "before archive")
                base = git(tmp, "rev-parse", "HEAD").strip()
                _batch, digest = install_archive(w, [row])
                write_project(tmp, w)
                write_evidence(tmp, [row], digest)
                code, data = run_ledger(tmp, "--consistency", "--archive-base", base)
                self.assertFalse([item for item in tokens_of(data) if item.startswith("archive_")], data)
                self.assertNotEqual(code, 2, data)
        with self.subTest(case="missing_key_without_base"):
            with tempfile.TemporaryDirectory() as tmp:
                merge = init_repo(tmp)
                w, row, digest = prepared_world(merge)
                w["assignment"]["extensions"]["kos.resource-ledger"].pop("archive")
                write_project(tmp, w)
                write_evidence(tmp, [row], digest)
                _code, data = run_ledger(tmp, "--consistency")
                self.assertFalse([item for item in tokens_of(data) if item.startswith("archive_")], data)


class ArchiveEligibilityTests(unittest.TestCase):
    def test_v_arc_07_ineligible(self):
        """V-ARC-7: a live row, a row without pr_ref, an unconsumed AUTH name or class, or an open finding is archive_row_ineligible.
        A consumed AUTH does not block."""
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            code, data = run_ledger(tmp, "--consistency")
            self.assertFalse([item for item in tokens_of(data) if item.startswith("archive_")], data)
        structural = (
            ("live", lambda row: row.update(state="live")),
            ("no_pr_ref", lambda row: row.pop("pr_ref")),
        )
        for name, mutate in structural:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                w = consume_delete_auth(copy.deepcopy(WORLD))
                row = released_row("RES-9", HEAD40)
                mutate(row)
                _batch, digest = install_archive(w, [row])
                write_project(tmp, w)
                write_evidence(tmp, [row], digest)
                code, data = run_ledger(tmp, "--consistency")
                self.assertEqual(code, 1, data)
                self.assertIn("archive_row_ineligible", tokens_of(data))
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            auth = copy.deepcopy(next(item for item in w["authorizations"] if item["record_id"] == "AUTH-T-DEL"))
            auth["record_id"] = "AUTH-T-NAME"
            auth["status"] = "active"
            auth["authorization"]["consumption_state"] = "unconsumed"
            auth["extensions"]["kos.resource-ledger"]["res_id_whitelist"] = ["RES-9"]
            auth["extensions"]["kos.resource-ledger"].pop("bounded_class")
            w["authorizations"].append(auth)
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            code, data = run_ledger(tmp, "--consistency")
            self.assertIn("archive_row_ineligible", tokens_of(data))
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            auth = next(item for item in w["authorizations"] if item["record_id"] == "AUTH-T-DEL")
            auth["status"] = "active"
            auth["authorization"]["consumption_state"] = "unconsumed"
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            code, data = run_ledger(tmp, "--consistency")
            self.assertIn("archive_row_ineligible", tokens_of(data))
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            review = {"schema_version": {"major": 1, "minor": 0}, "record_id": "RV-ARC-1", "record_type": "review",
                      "review": {"findings": [{"id": "F-1", "summary": "still names RES-9"}]}}
            write_project(tmp, w)
            (Path(tmp) / "docs" / "product-decisions" / "RV-ARC-1.md").write_text(render_record(review), encoding="utf-8")
            write_evidence(tmp, [row], digest)
            code, data = run_ledger(tmp, "--consistency")
            self.assertIn("archive_row_ineligible", tokens_of(data))

    def test_v_arc_08_cleanup_auth(self):
        """V-ARC-8: an unconsumed cleanup_task_resources AUTH bound to the current rows digest blocks the archive."""
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            live_digest = kw.rows_digest(w["assignment"]["extensions"]["kos.resource-ledger"]["rows"])
            auth = {"schema_version": {"major": 1, "minor": 0}, "record_id": "AUTH-T-CLEAN", "record_type": "authorization",
                    "status": "active", "authorization": {"action": "cleanup_task_resources", "consumption_state": "unconsumed"},
                    "extensions": {"kos.resource-ledger": {"version": "1.0", "snapshot_sha256": live_digest}}}
            w["authorizations"].append(auth)
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            code, data = run_ledger(tmp, "--consistency")
            self.assertEqual(code, 1, data)
            self.assertEqual([item for item in tokens_of(data) if item.startswith("archive_")], ["archive_blocked_by_cleanup_auth"])

    def test_v_arc_09_bounded_class_counts_archived_rows(self):
        """V-ARC-9: rows already archived still count toward the bounded class, so predicate 1 is row_outside_snapshot_or_bounds."""
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w = copy.deepcopy(WORLD)
            auth = next(item for item in w["authorizations"] if item["record_id"] == "AUTH-T-DEL")
            auth["status"] = "consumed"
            auth["authorization"]["consumption_state"] = "consumed"
            auth["extensions"]["kos.resource-ledger"]["bounded_class"]["max_rows"] = 2
            row = released_row("RES-9", merge)
            _batch, digest = install_archive(w, [row])
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            observations = {"remote_url": "https://github.com/acme/widget.git",
                            "repository": [200, {"default_branch": "main", "private": True, "owner": {"type": "User"}}],
                            "branch": [200, {"protected": False}], "branch_rules": [403, {"message": "Upgrade to GitHub Pro or make this repository public to enable this feature."}],
                            "pull": [200, {"merged": True, "merge_commit_sha": "2" * 40, "head": {"sha": HEAD40}, "number": 7}],
                            "ls_remote": HEAD40}
            obs = Path(tmp) / "obs.json"
            obs.write_text(json.dumps(observations), encoding="utf-8")
            code, data = run_ledger(tmp, "--branch-delete-check", "RES-3", "--observations", str(obs))
            predicate = data["branch_delete_receipt"]["predicates"][0]
            self.assertEqual((predicate["result"], predicate["token"]), ("fail", "row_outside_snapshot_or_bounds"))
            self.assertGreater(predicate["observed"]["bounded_class_rows"], 2)
            self.assertFalse([item for item in tokens_of(data) if str(item).startswith("archive_")], data)


class ArchiveLimitTests(unittest.TestCase):
    def test_v_arc_10_limits(self):
        """V-ARC-10: KC, KPC and KLC pass profile limits, and e1/e2 reject the large record on the documented entries."""
        profile_schema = json.loads((ROOT / "schemas" / "project-profile-v2.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(kw.schema_errors(profile_schema, PROFILE_E1), [])
        self.assertEqual(kw.schema_errors(profile_schema, PROFILE_E2), [])
        failures = []
        value_calls = {"record_envelope_text", "load_records_checked", "extract_kos_record"}
        param_calls = {"record_files", "auth_lifecycle_change", "kw_record_path", "find_record_file", "envelope_from_text", "ledger_rows_at"}
        for name in ("kos_cleanup.py", "kos_plan_check.py", "kos_ledger_check.py"):
            tree = ast.parse((ROOT / "scripts" / name).read_text(encoding="utf-8"))

            def visit(node, class_name, function_name):
                if isinstance(node, ast.ClassDef):
                    for child in node.body:
                        visit(child, node.name, function_name)
                    return
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for child in node.body:
                        visit(child, class_name, node.name)
                    return
                if isinstance(node, ast.Call):
                    callee = node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else ""
                    keyword = next((item.value for item in node.keywords if item.arg == "limits"), None)
                    if callee in value_calls or callee in param_calls:
                        if keyword is None:
                            failures.append(f"{name}:{node.lineno} {callee} missing limits=")
                        elif isinstance(keyword, ast.Constant) and keyword.value is None:
                            failures.append(f"{name}:{node.lineno} {callee} limits=None")
                        elif callee in value_calls and not (name == "kos_ledger_check.py" and function_name == "mode_size" and callee == "extract_kos_record"):
                            ok = isinstance(keyword, ast.Name) and keyword.id == "limits"
                            ok = ok or (isinstance(keyword, ast.Attribute) and keyword.attr == "limits" and isinstance(keyword.value, ast.Name) and keyword.value.id in ("self", "ctx"))
                            call_ok = isinstance(keyword, ast.Call) and isinstance(keyword.func, ast.Attribute) and keyword.func.attr == "limits" and not keyword.args and not keyword.keywords and isinstance(keyword.func.value, ast.Name)
                            if call_ok and keyword.func.value.id == "ctx":
                                ok = True
                            if call_ok and keyword.func.value.id == "self" and name == "kos_ledger_check.py" and class_name == "Context":
                                ok = True
                            if not ok:
                                failures.append(f"{name}:{node.lineno} {callee} limits value")
                for child in ast.iter_child_nodes(node):
                    if not isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                        visit(child, class_name, function_name)

            visit(tree, None, None)
        self.assertEqual(failures, [])
        self.assertEqual(kw.profile_limits(None), {})
        self.assertEqual(kw.profile_limits({"record_envelopes": {"limits": {"max_envelope_bytes": True, "max_json_depth": 7}}}), {"max_json_depth": 7})
        self.assertEqual(kw.DEFAULT_LIMITS["max_envelope_bytes"], 65536)
        self.assertEqual(kw.DEFAULT_LIMITS["max_json_depth"], 24)
        self.assertIsNotNone(kw.extract_kos_record("```kos-record\n" + payload_of_size(65536) + "\n```\n").envelope)
        self.assertIsNone(kw.extract_kos_record("```kos-record\n" + payload_of_size(65537) + "\n```\n").envelope)

        def nest(depth):
            node = 1
            for _index in range(depth - 1):
                node = {"a": node}
            return node

        self.assertEqual(kw.json_depth(nest(24)), 24)
        deep = kw.extract_kos_record("```kos-record\n" + json.dumps(nest(25)) + "\n```\n")
        self.assertEqual(deep.code, "KOS2116")
        shallow = kw.extract_kos_record("```kos-record\n" + json.dumps(nest(24)) + "\n```\n")
        self.assertIsNone(shallow.code)

        ledger_row = {"res_id": "RES-1", "kind": "clone", "host": "vm-1", "locator": "/tmp/clone", "owner_lane": "KOS-T-1/executor",
                      "owner": "KOS-T-1/executor", "created_at": "2020-01-01T00:00:00+00:00", "created_at_source": "executor_clock",
                      "baseline": HEAD40, "retention": {"class": "ephemeral"}, "release_trigger": "assignment_close", "state": "live"}
        big_assignment = large_markdown("KOS-BIG", "assignment", {"extensions": {"kos.resource-ledger": {"version": "1.0", "rows": [ledger_row]}}})
        big_decision = large_markdown("PD-BIG", "decision")
        self.assertGreaterEqual(len(big_assignment.encode()), 8192)
        self.assertGreaterEqual(len(json.loads(big_assignment.split("```kos-record\n", 1)[1].split("\n```", 1)[0]).encode() if False else big_assignment.split("```kos-record\n", 1)[1].split("\n```", 1)[0].encode()), 1024)

        def plant(base, profile):
            docs = Path(base) / "docs"
            docs.mkdir(parents=True, exist_ok=True)
            (docs / "small.md").write_text(small_markdown("PD-SMALL"), encoding="utf-8")
            (docs / "big.md").write_text(big_assignment, encoding="utf-8")
            if profile is not None:
                write_profile(base, profile)

        with tempfile.TemporaryDirectory() as tmp:
            plant(tmp, None)
            options = kc.Options(assignment_id="KOS-BIG", task_root=tmp, records_roots=["docs"], project_root=tmp, as_of=datetime(2026, 10, 9, tzinfo=timezone.utc))
            cleanup = kc.Cleanup(options, kc.Probes(), kc.run)
            loaded = cleanup.load_working_tree()
            self.assertIn("KOS-BIG", [item.get("record_id") for item in loaded])
            self.assertNotIn("record_unreadable", [item.token for item in cleanup.diagnostics])
        for label, profile, code in (("e1", PROFILE_E1, "KOS2113"), ("e2", PROFILE_E2, "KOS2108")):
            with self.subTest(entry="load_working_tree", label=label), tempfile.TemporaryDirectory() as tmp:
                plant(tmp, profile)
                options = kc.Options(assignment_id="KOS-BIG", task_root=tmp, records_roots=["docs"], project_root=tmp, as_of=datetime(2026, 10, 9, tzinfo=timezone.utc))
                cleanup = kc.Cleanup(options, kc.Probes(), kc.run)
                loaded = cleanup.load_working_tree()
                self.assertNotIn("KOS-BIG", [item.get("record_id") for item in loaded])
                self.assertIn("PD-SMALL", [item.get("record_id") for item in loaded])
                self.assertIn(code, messages(cleanup.diagnostics))
                self.assertIn("record_unreadable", [item.token for item in cleanup.diagnostics])
        with tempfile.TemporaryDirectory() as tmp:
            plant(tmp, None)
            git(tmp, "init", "-q")
            git(tmp, "add", "docs")
            git(tmp, "commit", "-q", "-m", "records")
            sha = git(tmp, "rev-parse", "HEAD").strip()
            options = kc.Options(assignment_id="KOS-BIG", task_root=tmp, records_roots=["docs"], project_root=tmp, as_of=datetime(2026, 10, 9, tzinfo=timezone.utc))
            cleanup = kc.Cleanup(options, kc.Probes(), kc.run)
            cleanup.repo = tmp
            loaded, blobs = cleanup.load_at_commit(sha)
            self.assertIn("KOS-BIG", [item.get("record_id") for item in loaded])
            self.assertIn("KOS-BIG", blobs)
        for label, profile, code in (("e1", PROFILE_E1, "KOS2113"), ("e2", PROFILE_E2, "KOS2108")):
            with self.subTest(entry="load_at_commit", label=label), tempfile.TemporaryDirectory() as tmp:
                plant(tmp, profile)
                git(tmp, "init", "-q")
                git(tmp, "add", "docs")
                git(tmp, "commit", "-q", "-m", "records")
                sha = git(tmp, "rev-parse", "HEAD").strip()
                options = kc.Options(assignment_id="KOS-BIG", task_root=tmp, records_roots=["docs"], project_root=tmp, as_of=datetime(2026, 10, 9, tzinfo=timezone.utc))
                cleanup = kc.Cleanup(options, kc.Probes(), kc.run)
                cleanup.repo = tmp
                loaded, blobs = cleanup.load_at_commit(sha)
                self.assertNotIn("KOS-BIG", [item.get("record_id") for item in loaded])
                if label == "e1":
                    self.assertNotIn("KOS-BIG", blobs)
                self.assertIn(code, messages(cleanup.diagnostics))
        with tempfile.TemporaryDirectory() as tmp:
            plant(tmp, None)
            self.assertIsNotNone(kc.kw_record_path(Path(tmp), ["docs"], "KOS-BIG", limits={}))
            write_profile(tmp, PROFILE_E1)
            limited = kc.Cleanup(kc.Options(assignment_id="KOS-BIG", task_root=tmp, records_roots=["docs"], project_root=tmp), kc.Probes(), kc.run)
            self.assertIsNone(kc.kw_record_path(Path(tmp), ["docs"], "KOS-BIG", limits=limited.limits))
            self.assertIsNotNone(klc.find_record_file(Path(tmp), ["docs"], "KOS-BIG", limits={}))
            self.assertIsNone(klc.find_record_file(Path(tmp), ["docs"], "KOS-BIG", limits=kw.profile_limits(PROFILE_E1)))
            self.assertIn("KOS-BIG", kpc.record_files(Path(tmp), ["docs"], limits={}))
            self.assertNotIn("KOS-BIG", kpc.record_files(Path(tmp), ["docs"], limits=kw.profile_limits(PROFILE_E1)))
        with tempfile.TemporaryDirectory() as tmp:
            notes = Path(tmp) / "notes"
            notes.mkdir()
            (notes / "decision.md").write_text(big_decision, encoding="utf-8")
            (Path(tmp) / "docs").mkdir()
            (Path(tmp) / "docs" / "small.md").write_text(small_markdown("PD-SMALL"), encoding="utf-8")
            control = permissive_profile()
            control_path = Path(tmp) / "control-profile.json"
            control_path.write_text(json.dumps(control), encoding="utf-8")
            args = argparse.Namespace(project_root=tmp, profile=str(control_path), records_root=["docs"], accept_proposed=False,
                                      assignment_id="PD-SMALL", path=["notes/decision.md"], base=None, head="HEAD", git_dir=None)
            ctx = kpc.Context(args)
            found = kpc.mode_fast_path(ctx, datetime(2026, 10, 9, tzinfo=timezone.utc))
            self.assertEqual(found["fast_path"]["paths"][0]["verdict"], "authority_bearing_record")
            write_profile(tmp, PROFILE_E1)
            args.profile = None
            ctx = kpc.Context(args)
            found = kpc.mode_fast_path(ctx, datetime(2026, 10, 9, tzinfo=timezone.utc))
            self.assertEqual(found["fast_path"]["paths"][0]["verdict"], "outside_docs_only_paths")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "docs" / "assignments"
            path.mkdir(parents=True)
            text = big_assignment.replace("KOS-BIG", "KOS-T-1")
            (path / "KOS-T-1.md").write_text(text, encoding="utf-8")
            git(tmp, "init", "-q")
            git(tmp, "add", "docs")
            git(tmp, "commit", "-q", "-m", "base")
            base = git(tmp, "rev-parse", "HEAD").strip()
            git(tmp, "commit", "-q", "--allow-empty", "-m", "head")
            head = git(tmp, "rev-parse", "HEAD").strip()
            rules = {"envelope_fields": {}, "sections": [], "append_only_sections": [], "lifecycle": [], "row_prefixes": {}}
            args = argparse.Namespace(project_root=tmp, profile=None, records_root=["docs/assignments"], accept_proposed=False,
                                      assignment_id="KOS-T-1", path=[], base=base, head=head, git_dir=tmp, step="S1")
            ctx = kpc.Context(args)
            kpc.check_assignment(ctx, rules, "docs/assignments/KOS-T-1.md", "M", {})
            self.assertNotIn("record_unreadable", [item.token for item in ctx.diagnostics])
            write_profile(tmp, PROFILE_E1)
            args.profile = None
            ctx = kpc.Context(argparse.Namespace(**vars(args)))
            kpc.check_assignment(ctx, rules, "docs/assignments/KOS-T-1.md", "M", {})
            self.assertIn("kos-record envelope not readable at base or head", messages(ctx.diagnostics))
        before = render_record({"schema_version": {"major": 1, "minor": 0}, "record_id": "AUTH-PAD", "record_type": "authorization",
                                "status": "active", "updated_at": "2020-01-01T00:00:00+00:00",
                                "authorization": {"consumption_state": "unconsumed", "pad": "p" * 1200}})
        after = before.replace('"status": "active"', '"status": "consumed"').replace('"consumption_state": "unconsumed"', '"consumption_state": "consumed"').replace("2020-01-01T00:00:00+00:00", "2020-01-02T00:00:00+00:00")
        self.assertGreaterEqual(len(json.dumps(json.loads(before.split("```kos-record\n", 1)[1].split("\n```", 1)[0])).encode()), 1024)
        self.assertIsNone(kpc.auth_lifecycle_change(before, after, limits={}))
        self.assertEqual(kpc.auth_lifecycle_change(before, after, limits={"max_envelope_bytes": 512}), "not an authorization record at base and head")
        with tempfile.TemporaryDirectory() as tmp:
            git(tmp, "init", "-q")
            path = Path(tmp) / "docs" / "assignments"
            path.mkdir(parents=True)
            (path / "KOS-BIG.md").write_text(big_assignment, encoding="utf-8")
            git(tmp, "add", "docs")
            git(tmp, "commit", "-q", "-m", "big")
            sha = git(tmp, "rev-parse", "HEAD").strip()
            text = (path / "KOS-BIG.md").read_text(encoding="utf-8")
            self.assertEqual(klc.envelope_from_text(text, "big", limits={})[1], [])
            self.assertEqual(klc.envelope_from_text(text, "big", limits=kw.profile_limits(PROFILE_E1))[1], ["KOS2113"])
            self.assertEqual(klc.envelope_from_text(text, "big", limits=kw.profile_limits(PROFILE_E2))[1], ["KOS2108"])
            self.assertIn("RES-1", klc.ledger_rows_at(Path(tmp), sha, "docs/assignments/KOS-BIG.md", limits={}))
            self.assertIsNone(klc.ledger_rows_at(Path(tmp), sha, "docs/assignments/KOS-BIG.md", limits=kw.profile_limits(PROFILE_E1)))
            self.assertIsNone(klc.ledger_rows_at(Path(tmp), sha, "docs/assignments/KOS-BIG.md", limits=kw.profile_limits(PROFILE_E2)))
        with tempfile.TemporaryDirectory() as tmp:
            plant(tmp, PROFILE_E1)
            permissive = Path(tmp) / "permissive.json"
            permissive.write_text(json.dumps(permissive_profile()), encoding="utf-8")
            bare = argparse.Namespace(project_root=tmp, profile=None, records_root=["docs"], accept_proposed=False, assignment_id="KOS-BIG",
                                      path=[], base=None, head="HEAD", git_dir=None)
            covered = argparse.Namespace(**{**vars(bare), "profile": str(permissive)})
            self.assertNotIn("KOS-BIG", [item.get("record_id") for item in klc.Context(bare).records])
            self.assertIn("KOS-BIG", [item.get("record_id") for item in klc.Context(covered).records])
            self.assertNotIn("KOS-BIG", [item.get("record_id") for item in kpc.Context(bare).records])
            self.assertIn("KOS-BIG", [item.get("record_id") for item in kpc.Context(covered).records])
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "docs").mkdir()
            (Path(tmp) / "docs" / "small.md").write_text(small_markdown("PD-SMALL"), encoding="utf-8")
            write_profile(tmp, PROFILE_E1)
            (Path(tmp) / ".kos" / "project.json").write_text("{", encoding="utf-8")

            class Flag(kc.Probes):
                def __init__(self):
                    super().__init__()
                    self.called = False

                def now(self):
                    self.called = True
                    return super().now()

            flag = Flag()
            options = kc.Options(assignment_id="PD-SMALL", task_root=tmp, records_roots=["docs"], project_root=tmp, as_of=datetime(2026, 10, 9, tzinfo=timezone.utc))
            result = kc.Cleanup(options, flag, kc.run).execute()
            self.assertFalse(flag.called)
            self.assertIn("observation_input_invalid", [item["token"] for item in result["tool_result"]["diagnostics"]])
            out = io.StringIO()
            with contextlib.redirect_stderr(io.StringIO()):
                code = klc.main(["--project-root", tmp, "--records-root", "docs", "--as-of", AS_OF, "--size", "PD-SMALL"], stdout=out)
            data = json.loads(out.getvalue())
            self.assertEqual(code, 2)
            self.assertIn("observation_input_invalid", tokens_of(data))

    def test_v_arc_11_boundary(self):
        """V-ARC-11: an envelope of exactly the limit passes, and one byte more returns no envelope, for the default and a Profile limit."""
        self.assertIsNotNone(kw.record_envelope_text("```kos-record\n" + payload_of_size(65536) + "\n```\n", limits={}))
        self.assertIsNone(kw.record_envelope_text("```kos-record\n" + payload_of_size(65537) + "\n```\n", limits={}))
        limits = {"max_envelope_bytes": 512}
        self.assertIsNotNone(kw.record_envelope_text("```kos-record\n" + payload_of_size(512) + "\n```\n", limits=limits))
        self.assertIsNone(kw.record_envelope_text("```kos-record\n" + payload_of_size(513) + "\n```\n", limits=limits))


# KOS-WORKSPACE-002 W-DOC S1 (phase doc section 5): V-ARC-12 derives its expected KOS3101 set from the envelope of the
# Assignment under test instead of a hard-coded RES list. The subset guard keeps the strength for added or revived live
# rows: the derived set must be non-empty and inside the 17 ids live when the list was last pinned (after RES-25).
V_ARC_12_ORIGINAL_LIVE = frozenset(["RES-1"] + [f"RES-{number}" for number in range(26, 42)])


def live_res_ids_from_envelope(path):
    """The ``state == "live"`` res_ids of the single kos-record fence of ``path``, parsed here (line by line and
    ``json.loads``) without the parsing code of the tools under test."""
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    starts = [index for index, line in enumerate(lines) if line.startswith("```kos-record")]
    if len(starts) != 1:
        raise AssertionError(f"{path}: expected one kos-record fence, found {len(starts)}")
    end = next(index for index in range(starts[0] + 1, len(lines)) if lines[index].startswith("```"))
    envelope = json.loads("\n".join(lines[starts[0] + 1:end]))
    rows = envelope["extensions"]["kos.resource-ledger"]["rows"]
    return sorted((row["res_id"] for row in rows if row.get("state") == "live"), key=lambda item: int(item.split("-")[1]))


def v_arc_12_check(test, docs_source):
    """The V-ARC-12 assertions for a docs tree (parameterized entry; V-WDOC-9 passes a mutated copy). Raises
    AssertionError through ``test`` when an expectation fails; returns the derived live ids it checked."""
    wanted = {f"RES-{number}" for number in range(8, 23)}
    live = live_res_ids_from_envelope(Path(docs_source) / "assignments" / "KOS-WORKSPACE-001.md")
    test.assertTrue(live, "subset guard: the derived live set must be non-empty")
    test.assertTrue(set(live) <= V_ARC_12_ORIGINAL_LIVE, f"subset guard: live ids outside the original 17: {sorted(set(live) - V_ARC_12_ORIGINAL_LIVE)}")
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(docs_source, Path(tmp) / "docs")
        probe = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{PIN}^{{commit}}"], capture_output=True)
        git_args = ["--git-dir", str(ROOT), "--default-branch", PIN] if probe.returncode == 0 else []
        code, data = run_ledger(tmp, "--consistency", "--accept-proposed", *git_args, assignment="KOS-WORKSPACE-001")
        test.assertEqual(code, 0 if probe.returncode == 0 else 1, data)
        codes = sorted((item["code"], item.get("res_id")) for item in data["tool_result"]["diagnostics"])
        known = [("KOS3418", None), ("KOS3418", None), ("KOS3418", None)]
        if probe.returncode == 0:
            test.assertEqual(codes, known)
        else:
            test.assertEqual(codes, sorted(known + [("KOS3123", res_id) for res_id in wanted]))
        code, data = run_ledger(tmp, "--closeout", "--accept-proposed", *git_args, assignment="KOS-WORKSPACE-001")
        test.assertEqual(code, 1, data)
        codes = sorted((item["code"], item.get("res_id")) for item in data["tool_result"]["diagnostics"])
        base = [("KOS3101", res_id) for res_id in live] + known
        test.assertEqual(sum(1 for code, _res in codes if code == "KOS3418"), 3)
        if probe.returncode == 0:
            test.assertEqual(codes, sorted(base))
        else:
            test.assertEqual(codes, sorted(base + [("KOS3123", res_id) for res_id in wanted]))
    return live


class ArchiveLiveTreeTests(unittest.TestCase):
    def test_v_arc_12_known_remainder(self):
        """V-ARC-12: live docs meet the section 3.4 (3) pass definition when git can prove write-back.

        ``--git-dir`` is this repository and ``--default-branch`` is ``717d06e`` when that commit object is present.
        Every RES-8..22 ``merge_commit`` is an ancestor of it, so archive diagnostics stay empty.
        The expected ``--closeout`` KOS3101 set is the ``state == "live"`` rows of the KOS-WORKSPACE-001 envelope, parsed by
        the test itself (KOS-WORKSPACE-002 W-DOC section 5), plus three KOS3418; a subset guard requires that set to be
        non-empty and inside the 17 ids RES-1 and RES-26..RES-41 that were live when the list was last pinned (after the
        RES-25 release). ``--consistency`` stays exactly three KOS3418 once every live pr_merge row has ``pr_ref.number``.
        A depth-1 checkout has no such object. The same check then fails closed with ``archive_row_ineligible``
        for those fifteen ids, because ``merge-base --is-ancestor`` cannot succeed. Both results are asserted.
        """
        live = v_arc_12_check(self, ROOT / "docs")
        self.assertTrue(live and set(live) <= V_ARC_12_ORIGINAL_LIVE, live)

    def test_v_arc_13_timeliness_keeps_archived_ids(self):
        """V-ARC-13: a deletion and its write-back for a res_id that exists only in archive evidence are not dropped."""
        events = {"events": [
            {"kind": "deletion", "res_id": "RES-9", "at": "2026-10-01T00:00:00+08:00"},
            {"kind": "writeback_merge", "res_id": "RES-9", "at": "2026-10-01T01:00:00+08:00"},
        ]}
        with tempfile.TemporaryDirectory() as tmp:
            merge = init_repo(tmp)
            w, row, digest = prepared_world(merge)
            write_project(tmp, w)
            write_evidence(tmp, [row], digest)
            path = Path(tmp) / "events.json"
            path.write_text(json.dumps(events), encoding="utf-8")
            code, data = run_ledger(tmp, "--timeliness", "--events", str(path))
            self.assertEqual(code, 0, data)
            self.assertEqual([item["res_id"] for item in data["timeliness"]], ["RES-9"])
            self.assertEqual(data["archive_res_ids"], ["RES-9"])
            self.assertFalse([item for item in tokens_of(data) if item.startswith("archive_")])
        with tempfile.TemporaryDirectory() as tmp:
            write_project(tmp, copy.deepcopy(WORLD))
            path = Path(tmp) / "events.json"
            path.write_text(json.dumps(events), encoding="utf-8")
            _code, data = run_ledger(tmp, "--timeliness", "--events", str(path))
            self.assertEqual([item["res_id"] for item in data["timeliness"]], ["RES-9"])
            self.assertNotIn("archive_res_ids", data)

    def test_v_arc_14_res23_form(self):
        """V-ARC-14: the c2 RES-23 branch-delete form stays predicate 4 unknown and adds no archive diagnostic."""
        fixture = json.loads((FIXTURES / "kos_ledger_archive_res23_c2.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative, text in fixture["records"].items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            observations = root / "observations.json"
            observations.write_text(json.dumps(fixture["observations"]), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stderr(io.StringIO()):
                code = klc.main(["--project-root", tmp, "--records-root", "docs", "--branch-delete-check", "RES-23",
                                 "--observations", str(observations), "--as-of", "2026-10-09T12:00:00+08:00",
                                 "--accept-proposed", "KOS-WORKSPACE-001"], stdout=out)
            data = json.loads(out.getvalue())
            self.assertEqual(code, 2, data)
            predicates = {item["predicate"]: item for item in data["branch_delete_receipt"]["predicates"]}
            for number in (1, 2, 3, 5, 6):
                self.assertEqual(predicates[number]["result"], "pass", predicates[number])
            self.assertEqual((predicates[4]["result"], predicates[4]["token"]), ("unknown", "merge_authorization_unresolved"))
            found = {(item["code"], item["path"], item["res_id"]) for item in data["tool_result"]["diagnostics"]}
            self.assertEqual(found, {
                ("KOS3415", "$.predicates[4]", "RES-23"),
                ("KOS3418", "$assignment.extensions['kos.resource-ledger'].version", None),
                ("KOS3418", "$assignment.extensions['kos.environment-reservation'].version", None),
                ("KOS3418", "$assignment.extensions['kos.planning'].version", None),
            })


if __name__ == "__main__":
    unittest.main()

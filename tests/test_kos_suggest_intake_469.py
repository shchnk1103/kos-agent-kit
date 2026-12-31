#!/usr/bin/env python3
"""Tests for KOS-KIT-SUGGEST-469 mock-r2 bilingual suggestion intake.

Covers:
- English/Chinese heading spellings, plain and ATX, repeated sections
- lists, continuations, nested subheadings, peer/plain boundaries, handoff,
  release, NEXT-HANDOFF, blockquotes, backtick/tilde fences and resume
- positives adjacent to negative/status-only/nonactionable observations,
  meaningful negation, ambiguous review candidates, no automatic decisions
- read-only missed-source preview: bounded paths, missing/malformed ledger,
  stable source identity, digests, location, matched/unmatched reasons,
  totals, unchanged ledger/source files, real downstream CLI before/after,
  reruns do not duplicate or inflate counts, identical filenames under
  different tasks, repeated mentions, changed bytes
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import kos_suggest  # noqa: E402

SUGGEST = SCRIPTS / "kos_suggest.py"


def write(path, text):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def run_cli(root, *args):
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, "-B", str(SUGGEST), "--root", str(root)] + list(args),
        capture_output=True, text=True, env=env,
    )


def tree_snapshot(path):
    snap = {}
    for p in sorted(Path(path).rglob("*")):
        if p.is_file():
            st = p.stat()
            snap[str(p.relative_to(path))] = (hashlib.sha256(p.read_bytes()).hexdigest(), st.st_mtime_ns)
    return snap


class HeadingAndSectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="kos-suggest-469-head-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)

    def _items(self, text, name="r.md"):
        p = write(self.base / name, text)
        return kos_suggest.parse_report(str(p))

    def test_bilingual_heading_variants(self):
        variants = [
            "## Observations & Suggestions\n- Keep refused previews read-only.\n",
            "## Observations and Suggestions\n- Keep refused previews read-only.\n",
            "### Observations & Suggestions:\n- Keep refused previews read-only.\n",
            "Observations & Suggestions:\n- Keep refused previews read-only.\n",
            "Observations & Suggestions\n- Keep refused previews read-only.\n",
            "## 观察与改进意见\n- Keep refused previews read-only.\n",
            "观察与改进意见：\n- Keep refused previews read-only.\n",
            "**Observations & Suggestions**\n- Keep refused previews read-only.\n",
        ]
        for i, text in enumerate(variants):
            with self.subTest(i=i):
                parsed = self._items(text, "v%d.md" % i)
                self.assertEqual([x["text"] for x in parsed["items"]],
                                 ["Keep refused previews read-only."])

    def test_inline_mention_is_not_a_heading(self):
        text = ("The report says see Observations & Suggestions for details.\n"
                "- Keep refused previews read-only.\n")
        self.assertEqual(self._items(text)["status"], "missing")
        # Inline mention in prose before a real section is not consumed.
        text2 = ("We mention 观察与改进意见 inline only.\n"
                 "## Observations & Suggestions\n- Keep refused previews read-only.\n")
        self.assertEqual([x["text"] for x in self._items(text2, "r2.md")["items"]],
                         ["Keep refused previews read-only."])

    def test_repeated_sections_are_all_collected(self):
        text = ("## Observations & Suggestions\n- Add one regression test.\n"
                "## Other\nnoise\n"
                "## Observations & Suggestions\n- Document the exit code.\n")
        parsed = self._items(text)
        self.assertEqual([x["text"] for x in parsed["items"]],
                         ["Add one regression test.", "Document the exit code."])

    def test_nested_subheading_does_not_stop_but_peer_does(self):
        text = ("## Observations & Suggestions\n- Add one regression test.\n"
                "### Detail\n- Document the exit code.\n"
                "## Handoff to Jack\n- Keep this out of suggestions.\n")
        parsed = self._items(text)
        self.assertEqual([x["text"] for x in parsed["items"]],
                         ["Add one regression test.", "Document the exit code."])

    def test_plain_next_section_and_handoff_release_stop(self):
        for boundary in ("Handoff to Jack (PM):", "Handoff to Jack (PM)",
                         "Release command: do things", "Personal badge release command:",
                         "NEXT-HANDOFF: next_role=PM"):
            text = ("Observations & Suggestions\n- Add one regression test.\n"
                    + boundary + "\n- Keep this out.\n")
            with self.subTest(boundary=boundary):
                parsed = self._items(text, "b.md")
                self.assertEqual([x["text"] for x in parsed["items"]],
                                 ["Add one regression test."])

    def test_plain_heading_nested_subheading_continues_and_peer_stops(self):
        for idx, heading in enumerate(("Observations & Suggestions:",
                                       "Observations & Suggestions")):
            for peer_idx, peer in enumerate(("## Other Section", "# Other Section")):
                text = (heading + "\n- Add one regression test.\n"
                        "### Detail\n- Document the exit code.\n"
                        + peer + "\n- Keep this out of suggestions.\n")
                with self.subTest(heading=heading, peer=peer):
                    parsed = self._items(text, "plain-%d-%d.md" % (idx, peer_idx))
                    self.assertEqual([x["text"] for x in parsed["items"]],
                                     ["Add one regression test.",
                                      "Document the exit code."])

    def test_plain_heading_boundary_subheadings_still_stop(self):
        for idx, boundary in enumerate((
                "### Handoff to Jack", "### Release command: do things",
                "### NEXT-HANDOFF: next_role=PM", "### 交回：Cole")):
            text = ("Observations & Suggestions:\n- Add one regression test.\n"
                    + boundary + "\n- Keep this out of suggestions.\n")
            with self.subTest(boundary=boundary):
                parsed = self._items(text, "plain-boundary-%d.md" % idx)
                self.assertEqual([x["text"] for x in parsed["items"]],
                                 ["Add one regression test."])

    def test_chinese_legacy_items_stay_actionable_with_explicit_none_excluded(self):
        text = ("DONE\n身份行\n\n## 观察与改进意见\n"
                "- 建议甲\n- 建议乙\n- 不要删除原报告\n"
                "- 无\n- 没有更多\n- 全部通过\n")
        p = write(self.base / "chinese.md", text)
        parsed = kos_suggest.parse_report(str(p))
        self.assertEqual([x["text"] for x in parsed["items"]],
                         ["建议甲", "建议乙", "不要删除原报告"])
        self.assertTrue(all(x["classification"] == "actionable"
                            for x in parsed["items"]))
        self.assertEqual(parsed["excluded"].get("negative_or_status_only"), 3)
        root = self.base / "root"
        write(root / "SUGGESTIONS.json", '{"topics": {}}')
        proc = run_cli(root, "pending", str(p))
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        for text_item in ("建议甲", "建议乙", "不要删除原报告"):
            self.assertIn(text_item, proc.stdout)
        self.assertNotIn("没有更多", proc.stdout)

    def test_lists_continuations_and_unrelated_prose(self):
        text = ("## Observations & Suggestions\n"
                "This intro paragraph is unrelated prose.\n"
                "- Add one regression test\n"
                "  with an indented continuation.\n"
                "- Document the exit code\n"
                "  and the next lazy line\n"
                "* Pin the action reference.\n"
                "+ Verify the rollback.\n"
                "1. Clarify the count wording.\n"
                "2) Schedule a visible gate.\n"
                "\nA trailing paragraph is not part of any bullet.\n")
        parsed = self._items(text)
        self.assertEqual([x["text"] for x in parsed["items"]], [
            "Add one regression test with an indented continuation.",
            "Document the exit code and the next lazy line",
            "Pin the action reference.",
            "Verify the rollback.",
            "Clarify the count wording.",
            "Schedule a visible gate.",
        ])

    def test_blockquote_fences_lint_and_code_ignored_then_resume(self):
        text = ("## Observations & Suggestions\n"
                "> - Keep a quoted example out.\n"
                "- Add one regression test.\n"
                "```markdown\n## Observations & Suggestions\n- Keep fenced backtick out.\n```\n"
                "~~~\n- Keep fenced tilde out.\nObservations & Suggestions:\n- Keep heading in tilde out.\n~~~\n"
                "报告格式检查: run python3 kos-report-lint.py\n"
                "- Document the exit code.\n"
                "## Next Section\n- Keep peer section out.\n")
        parsed = self._items(text)
        self.assertEqual([x["text"] for x in parsed["items"]],
                         ["Add one regression test.", "Document the exit code."])

    def test_positive_negative_status_nonactionable_negation_review(self):
        text = ("## Observations & Suggestions\n"
                "- Keep refused previews read-only.\n"
                "- None\n"
                "- N/A\n"
                "- 无\n"
                "- 没有更多\n"
                "- full_status=PASS; blockers=0; skips=0\n"
                "- All tests passed.\n"
                "- No blockers.\n"
                "- The build finished in 12 s.\n"
                "- Do not weaken existing checks.\n"
                "- Never auto-close suggestions.\n"
                "- The wording might be clearer.\n")
        parsed = self._items(text)
        texts = [x["text"] for x in parsed["items"]]
        classes = {x["text"]: x["classification"] for x in parsed["items"]}
        self.assertEqual(texts, [
            "Keep refused previews read-only.",
            "Do not weaken existing checks.",
            "Never auto-close suggestions.",
            "The wording might be clearer.",
        ])
        self.assertEqual(classes["Keep refused previews read-only."], "actionable")
        self.assertEqual(classes["Do not weaken existing checks."], "actionable")
        self.assertEqual(classes["The wording might be clearer."], "review")
        self.assertEqual(parsed["excluded"].get("negative_or_status_only"), 5)
        self.assertGreaterEqual(parsed["excluded"].get("observation_without_action_cue", 0), 1)


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="kos-suggest-469-preview-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.reports = self.base / "copies"
        self.state = self.base / "state"
        self.state.mkdir()
        self.ledger = write(self.state / "SUGGESTIONS.json", '{"topics": {}}')

    def _report(self, task, name, text):
        return write(self.reports / task / "reports" / name, text)

    def test_missing_ledger_is_error_not_empty(self):
        self.ledger.unlink()
        p = self._report("T-1", "r.md", "## Observations & Suggestions\n- Add one test.\n")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(r.returncode, 2)
        self.assertIn("LEDGER_MISSING", r.stdout)
        self.assertEqual(p.read_text(), "## Observations & Suggestions\n- Add one test.\n")

    def test_malformed_ledger_and_malformed_report_rejected(self):
        self.ledger.write_text("{not json", encoding="utf-8")
        self._report("T-1", "r.md", "## Observations & Suggestions\n- Add one test.\n")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(r.returncode, 2)
        self.assertIn("LEDGER_MALFORMED", r.stdout)
        self.ledger.write_text('{"topics": []}', encoding="utf-8")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(r.returncode, 2)
        self.ledger.write_text('{"topics": {}}', encoding="utf-8")
        bad = self.reports / "T-1" / "reports" / "bad.md"
        bad.write_bytes(b"\xff\xfe\x00")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(r.returncode, 2)
        self.assertIn("MALFORMED_EVIDENCE", r.stdout)

    def test_invalid_paths_and_symlink_rejected(self):
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.base / "nope"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("INVALID_PATH", r.stdout)
        target = self.base / "outside.md"
        target.write_text("## Observations & Suggestions\n- Add one test.\n", encoding="utf-8")
        link_dir = self.reports / "T-1" / "reports"
        link_dir.mkdir(parents=True)
        os.symlink(target, link_dir / "r.md")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(r.returncode, 2)
        self.assertIn("INVALID_PATH", r.stdout)

    def test_read_only_preview_reports_identity_and_reasons(self):
        p1 = self._report("T-1", "r.md", "## Observations & Suggestions\n- Add one test.\n"
                                          "- Keep refused previews read-only.\n")
        p2 = self._report("T-2", "r.md", "## Observations & Suggestions\n- Document the exit code.\n")
        before = tree_snapshot(self.base)
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(r.returncode, 1)  # unmatched candidates are reported, not hidden
        self.assertEqual(before, tree_snapshot(self.base))
        data = json.loads(r.stdout)
        self.assertTrue(data["read_only"])
        self.assertEqual(data["totals"]["reports_scanned"], 2)
        self.assertEqual(data["totals"]["candidates"], 3)
        self.assertEqual(data["totals"]["unmatched"], 3)
        ids = [e["source_id"] for e in data["entries"]]
        self.assertEqual(ids, ["T-1/reports/r.md", "T-1/reports/r.md", "T-2/reports/r.md"])
        e = data["entries"][0]
        self.assertEqual(e["report_sha256"], hashlib.sha256(p1.read_bytes()).hexdigest())
        self.assertEqual(e["report_rsha"], e["report_sha256"][:8])
        self.assertEqual(e["location"], {"heading_line": 1, "line": 2})
        self.assertEqual(e["reason"], "report_digest_not_registered")
        self.assertFalse(e["matched"])
        # identical filenames under different tasks keep distinct stable identities
        self.assertNotEqual(data["entries"][0]["source_id"], data["entries"][2]["source_id"])
        self.assertEqual(data["entries"][2]["path"], str(p2.resolve()))

    def test_cli_before_after_registration_and_no_inflation(self):
        p = self._report("T-1", "r.md",
                         "## Observations & Suggestions\n- Add one test.\n"
                         "- Keep refused previews read-only.\n")
        before_pending = run_cli(self.state, "pending", str(p))
        self.assertEqual(before_pending.returncode, 1)
        self.assertIn("2 条意见", before_pending.stdout)
        r = run_cli(self.state, "add", "--task", "T-1", "--report", str(p),
                    "--text", "Add one test.", "--topic", "add-one-test")
        self.assertEqual(r.returncode, 0, r.stderr)
        mid_pending = run_cli(self.state, "pending", str(p))
        self.assertEqual(mid_pending.returncode, 1)
        self.assertIn("已登记 1 条", mid_pending.stdout)
        r = run_cli(self.state, "add", "--task", "T-1", "--report", str(p),
                    "--text", "Keep refused previews read-only.", "--topic", "keep-read-only")
        self.assertEqual(r.returncode, 0, r.stderr)
        after_pending = run_cli(self.state, "pending", str(p))
        self.assertEqual(after_pending.returncode, 0)
        self.assertIn("均已登记", after_pending.stdout)
        db_before = json.loads(self.ledger.read_text())
        snaps = tree_snapshot(self.base)
        matched = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(matched.returncode, 0, matched.stdout)
        self.assertEqual(snaps, tree_snapshot(self.base))
        data = json.loads(matched.stdout)
        self.assertEqual(data["totals"]["matched"], 2)
        self.assertEqual(data["totals"]["unmatched"], 0)
        self.assertTrue(all(e["reason"] == "registered_for_report_digest" for e in data["entries"]))
        # rerun same add: no duplicate, no count inflation, ledger unchanged
        rerun = run_cli(self.state, "add", "--task", "T-1", "--report", str(p),
                        "--text", "Add one test.", "--topic", "add-one-test")
        self.assertEqual(rerun.returncode, 0)
        self.assertIn("已登记过", rerun.stderr + rerun.stdout)
        self.assertEqual(db_before, json.loads(self.ledger.read_text()))
        self.assertEqual(tree_snapshot(self.state), tree_snapshot(self.state))

    def test_repeated_mention_same_task_does_not_inflate_count(self):
        p1 = self._report("T-1", "a.md", "## Observations & Suggestions\n- Add one test.\n"
                                          "- Add one test.\n")
        p2 = self._report("T-1", "b.md", "## Observations & Suggestions\n- Add one test.\n")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        data = json.loads(r.stdout)
        self.assertEqual(data["totals"]["candidates"], 2)
        self.assertEqual(data["totals"]["duplicates_suppressed"], 1)
        run_cli(self.state, "add", "--task", "T-1", "--report", str(p1),
                "--text", "Add one test.", "--topic", "add-one-test")
        run_cli(self.state, "add", "--task", "T-1", "--report", str(p2),
                "--text", "Add one test.", "--topic", "add-one-test")
        db = json.loads(self.ledger.read_text())
        self.assertEqual(db["topics"]["add-one-test"]["count"], 1)
        self.assertEqual(len(db["topics"]["add-one-test"]["sources"]), 2)

    def test_identical_filename_other_task_and_changed_bytes(self):
        p1 = self._report("T-1", "audit.md", "## Observations & Suggestions\n- Add one test.\n")
        p2 = self._report("T-2", "audit.md", "## Observations & Suggestions\n- Document the exit code.\n")
        run_cli(self.state, "add", "--task", "T-1", "--report", str(p1),
                "--text", "Add one test.", "--topic", "add-one-test")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        self.assertEqual(r.returncode, 1)
        data = json.loads(r.stdout)
        by_id = {e["source_id"]: e for e in data["entries"]}
        self.assertTrue(by_id["T-1/reports/audit.md"]["matched"])
        self.assertFalse(by_id["T-2/reports/audit.md"]["matched"])
        self.assertEqual(by_id["T-2/reports/audit.md"]["reason"], "report_digest_not_registered")
        # changed bytes in the registered report: same text, new rsha -> unmatched
        p1.write_text("## Observations & Suggestions\n- Add one test.\n\n", encoding="utf-8")
        r = run_cli(self.state, "preview-missed", "--reports-root", str(self.reports))
        data = json.loads(r.stdout)
        e = [x for x in data["entries"] if x["source_id"] == "T-1/reports/audit.md"][0]
        self.assertFalse(e["matched"])
        self.assertEqual(e["reason"], "changed_report_bytes_previous_digest")

    def test_check_task_reports_english_section_and_exit_codes(self):
        p = self._report("T-1", "r.md", "## Observations & Suggestions\n- Add one test.\n")
        r = run_cli(self.state, "check-task", str(self.reports / "T-1"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("1 条未登记意见", r.stdout)
        run_cli(self.state, "add", "--task", "T-1", "--report", str(p),
                "--text", "Add one test.", "--topic", "add-one-test")
        r = run_cli(self.state, "check-task", str(self.reports / "T-1"))
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "")


if __name__ == "__main__":
    unittest.main()

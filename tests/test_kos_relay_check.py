#!/usr/bin/env python3
"""Tests for F07 relay routing decision (A-02 matrix).

Covers: four-tier example profile and a non-four-tier custom profile both
running through the same tool, alias-group exclusion, cross-group identity
conflict, zero candidates, multi-candidate forbid, unmapped status word,
attested identity missing/mismatched/ok, missing tier (profile_incomplete),
missing required roles, fail/blocked report status, and path safety reuse
of kos_path_safety (no hand-written OS magic numbers).
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPOSITORY / "scripts"
DOCS_RELAY_DIR = REPOSITORY / "docs" / "relay"
sys.path.insert(0, str(SCRIPTS_DIR))

import kos_relay_check as krc  # noqa: E402


def write_roots(path: Path, roots: dict[str, str]) -> None:
    path.write_text(json.dumps({"version": 1, "roots": roots}), encoding="utf-8")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def make_report(
    path: Path,
    first_line: str = "DONE",
    second_line: str = "Alice（Executor-code）；runtime identity example, host user example-user",
) -> None:
    path.write_text(f"{first_line}\n{second_line}\n", encoding="utf-8")


FOUR_TIER_PROFILE = {
    "version": 1,
    "tiers": {
        "spec": {"allowed_next": ["builder"], "require_roles": []},
        "build": {"allowed_next": ["reviewer"], "require_roles": ["builder"]},
        "verify": {"allowed_next": ["publisher"], "require_roles": ["builder", "reviewer"]},
        "ship": {"allowed_next": [], "require_roles": ["publisher"]},
    },
    "status_map": {
        "DONE": "pass",
        "FAIL": "fail",
        "STOPPED": "blocked",
        "UNKNOWN": "unknown",
    },
    "identity_source": "declared-only",
    "exclusion_policy": {
        "aliases": {
            "builder": ["B"],
            "reviewer": ["R"],
            "publisher": ["P"],
        }
    },
    "selection": "forbid",
    "unknown_exit": 1,
    "participants": ["spec-author", "B"],
}

CUSTOM_PROFILE = {
    "version": 1,
    "tiers": {
        "author": {"allowed_next": ["check-1", "check-2", "check-3"], "require_roles": []},
        "audit": {"allowed_next": ["fixer"], "require_roles": ["author"]},
    },
    "status_map": {
        "OK": "pass",
        "BAD": "fail",
        "HALT": "blocked",
        "HUH": "unknown",
    },
    "identity_source": "declared-only",
    "exclusion_policy": {
        "aliases": {
            "alpha": ["X"],
            "beta": ["X"],
        }
    },
    "selection": "deterministic-order",
    "unknown_exit": 2,
    "participants": ["writer"],
}


class RelayCheckTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.work = self.base / "work"
        self.work.mkdir()
        self.roots_file = self.base / "roots.json"
        write_roots(self.roots_file, {"work": str(self.work)})
        self.outside = self.base / "outside"
        self.outside.mkdir()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    # -- helpers -----------------------------------------------------------

    def run_tool(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_relay_check.py"), *args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def out_json(self, proc: subprocess.CompletedProcess) -> dict:
        self.assertTrue(proc.stdout.strip(), f"no stdout JSON: {proc.stderr}")
        return json.loads(proc.stdout)

    def snapshot(self, root: Path) -> set[str]:
        return {
            str(p.relative_to(root))
            for p in root.rglob("*")
            if p.is_file() or p.is_symlink()
        }

    def setup_profile(self, profile: dict, name: str = "relay-profile.json") -> Path:
        p = self.work / name
        write_json(p, profile)
        return p

    # -- happy paths -------------------------------------------------------

    def test_four_tier_profile_single_candidate_pass(self) -> None:
        """A-02 N+: four-tier docs-style profile, pass status, one candidate."""
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.work / "report.md"
        make_report(report_path, "DONE", "B（Builder）；self-declared example")
        before = self.snapshot(self.work)
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["version"], 1)
        self.assertEqual(data["status"], "PASS")
        result = data["result"]
        self.assertEqual(result["report_status"], "pass")
        self.assertEqual(result["suggestion"], "reviewer")
        self.assertIn("交回：reviewer", result["handoff"])
        # alias "B" resolves into the "builder" group and is excluded
        self.assertNotIn("builder", result["candidates"])
        self.assertEqual(self.snapshot(self.work), before, "tool must be read-only")

    def test_custom_profile_deterministic_order(self) -> None:
        """A-02 N+: non-four-tier custom profile, deterministic-order selection."""
        profile_path = self.setup_profile(CUSTOM_PROFILE, "custom-profile.json")
        report_path = self.work / "report.md"
        make_report(report_path, "OK", "Writer（Author）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "PASS")
        self.assertEqual(data["result"]["suggestion"], "check-1")
        self.assertNotIn("writer", data["result"]["candidates"])

    def test_alias_group_exclusion_expands_whole_group(self) -> None:
        """A-02: a participant declared by alias excludes the whole alias group."""
        profile = dict(FOUR_TIER_PROFILE)
        profile["participants"] = ["spec-author", "R"]  # alias of reviewer group
        profile_path = self.setup_profile(profile)
        report_path = self.work / "report.md"
        make_report(report_path, "DONE", "B（Builder）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "verify",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        result = data["result"]
        # group "reviewer" excluded via alias "R"; "builder" is the actor group
        self.assertEqual(result["candidates"], ["publisher"])
        self.assertEqual(result["suggestion"], "publisher")

    def test_declared_only_identity_flagged_as_self_declared(self) -> None:
        """A-02: declared-only output must declare the identity is self-reported."""
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.work / "report.md"
        make_report(report_path, "DONE", "B（Builder）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 0)
        data = self.out_json(proc)
        identity = data["result"]["identity"]
        self.assertEqual(identity["source"], "self-declared")
        self.assertIn("self-declared", json.dumps(data["non_claims"]))

    # -- identity layering -------------------------------------------------

    def test_cross_group_conflict_ambiguous_identity_not_pass(self) -> None:
        """A-02: same name in two alias groups -> ambiguous_identity, not PASS."""
        profile_path = self.setup_profile(CUSTOM_PROFILE, "custom-profile.json")
        report_path = self.work / "report.md"
        # "X" is an alias of both "alpha" and "beta" groups
        make_report(report_path, "OK", "X（Checker）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "FAIL")
        self.assertIn("ambiguous_identity", data["result"]["reasons"])
        self.assertIsNone(data["result"]["suggestion"])

    def test_attested_missing_is_unknown(self) -> None:
        """A-02: identity_source=attested without attestation -> unknown."""
        profile = dict(CUSTOM_PROFILE)
        profile["identity_source"] = "attested"
        profile_path = self.setup_profile(profile, "attested-profile.json")
        report_path = self.work / "report.md"
        make_report(report_path, "OK", "Writer（Author）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "UNKNOWN")
        self.assertIn("attested_missing", data["result"]["reasons"])
        self.assertIsNone(data["result"]["suggestion"])

    def test_attested_binding_ok_passes(self) -> None:
        profile = dict(CUSTOM_PROFILE)
        profile["identity_source"] = "attested"
        profile_path = self.setup_profile(profile, "attested-profile.json")
        report_path = self.work / "report.md"
        make_report(report_path, "OK", "Writer（Author）；self-declared example")
        att = self.work / "attestation.json"
        write_json(att, {
            "version": 1,
            "kind": "identity-attestation",
            "report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
            "actor": "Writer",
            "attested_by": "trustee",
            "method": "human-attested",
        })
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
            "--attestation", str(att),
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "PASS")
        self.assertTrue(data["result"]["identity"]["attested"])

    def test_attested_actor_mismatch_fails(self) -> None:
        profile = dict(CUSTOM_PROFILE)
        profile["identity_source"] = "attested"
        profile_path = self.setup_profile(profile, "attested-profile.json")
        report_path = self.work / "report.md"
        make_report(report_path, "OK", "Writer（Author）；self-declared example")
        att = self.work / "attestation.json"
        write_json(att, {
            "version": 1,
            "kind": "identity-attestation",
            "report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
            "actor": "SomeoneElse",
            "attested_by": "trustee",
            "method": "human-attested",
        })
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
            "--attestation", str(att),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "FAIL")
        self.assertIn("attestation_mismatch", data["result"]["reasons"])

    def test_attested_report_hash_mismatch_fails(self) -> None:
        profile = dict(CUSTOM_PROFILE)
        profile["identity_source"] = "attested"
        profile_path = self.setup_profile(profile, "attested-profile.json")
        report_path = self.work / "report.md"
        make_report(report_path, "OK", "Writer（Author）；self-declared example")
        att = self.work / "attestation.json"
        write_json(att, {
            "version": 1,
            "kind": "identity-attestation",
            "report_sha256": "0" * 64,
            "actor": "Writer",
            "attested_by": "trustee",
            "method": "human-attested",
        })
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
            "--attestation", str(att),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertIn("attestation_mismatch", data["result"]["reasons"])

    # -- selection edge cases ----------------------------------------------

    def test_zero_candidates_fails(self) -> None:
        """A-02: all candidates excluded -> no_candidate, exit 1."""
        profile = dict(FOUR_TIER_PROFILE)
        profile["participants"] = ["spec-author", "B", "reviewer", "publisher"]
        profile_path = self.setup_profile(profile)
        report_path = self.work / "report.md"
        make_report(report_path, "DONE", "B（Builder）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "FAIL")
        self.assertIn("no_candidate", data["result"]["reasons"])

    def test_multi_candidate_forbid_fails(self) -> None:
        """A-02: selection=forbid with more than one candidate -> exit 1."""
        profile = dict(CUSTOM_PROFILE)
        profile["selection"] = "forbid"
        profile["identity_source"] = "declared-only"
        profile_path = self.setup_profile(profile, "forbid-profile.json")
        report_path = self.work / "report.md"
        make_report(report_path, "OK", "Writer（Author）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertIn("multi_candidate_forbid", data["result"]["reasons"])

    # -- status machine ----------------------------------------------------

    def test_unmapped_status_word_is_unknown(self) -> None:
        """A-02: status word not in status_map -> unknown, never guessed."""
        profile_path = self.setup_profile(CUSTOM_PROFILE, "custom-profile.json")
        report_path = self.work / "report.md"
        make_report(report_path, "SHIPPED", "Writer（Author）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "author",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "UNKNOWN")
        self.assertEqual(data["result"]["report_status"], "unmapped")
        self.assertIn("unmapped_status", data["result"]["reasons"])
        self.assertIsNone(data["result"]["suggestion"])

    def test_fail_status_does_not_select(self) -> None:
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.work / "report.md"
        make_report(report_path, "FAIL", "B（Builder）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "FAIL")
        self.assertIsNone(data["result"]["suggestion"])
        self.assertIsNone(data["result"]["handoff"])

    def test_blocked_status_does_not_select(self) -> None:
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.work / "report.md"
        make_report(report_path, "STOPPED", "B（Builder）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "FAIL")
        self.assertIsNone(data["result"]["suggestion"])

    # -- profile completeness ----------------------------------------------

    def test_unknown_tier_profile_incomplete_exit_64(self) -> None:
        """A-02: tier not present in profile -> profile_incomplete, exit 64."""
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.work / "report.md"
        make_report(report_path, "DONE", "B（Builder）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "nonexistent",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 64, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "ERROR")
        self.assertIn("profile_incomplete", data["result"]["reasons"])

    def test_profile_schema_violation_exit_64(self) -> None:
        profile = dict(FOUR_TIER_PROFILE)
        profile["status_map"] = {"DONE": "fine"}
        profile_path = self.setup_profile(profile)
        report_path = self.work / "report.md"
        make_report(report_path)
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 64, proc.stdout + proc.stderr)

    def test_unknown_profile_key_rejected_exit_64(self) -> None:
        profile = dict(FOUR_TIER_PROFILE)
        profile["free_form"] = "not allowed"
        profile_path = self.setup_profile(profile)
        report_path = self.work / "report.md"
        make_report(report_path)
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 64, proc.stdout + proc.stderr)

    def test_required_role_missing_fails(self) -> None:
        profile = dict(FOUR_TIER_PROFILE)
        profile["participants"] = ["spec-author"]  # builder never participated
        profile_path = self.setup_profile(profile)
        report_path = self.work / "report.md"
        make_report(report_path, "DONE", "Demo（Role）；self-declared example")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertIn("missing_required_role", data["result"]["reasons"])

    # -- path safety -------------------------------------------------------

    def test_path_safety_report_outside_roots(self) -> None:
        """Path safety: report not under any trusted root must fail closed."""
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.outside / "report.md"
        make_report(report_path)
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "ERROR")

    def test_path_safety_symlink_report_rejected(self) -> None:
        """Path safety: symlink leaf is rejected via kos_path_safety O_NOFOLLOW."""
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        outside_report = self.outside / "report.md"
        make_report(outside_report)
        link = self.work / "report-link.md"
        os.symlink(outside_report, link)
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(link),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "ERROR")

    def test_path_safety_relative_args_rejected(self) -> None:
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.work / "report.md"
        make_report(report_path)
        proc = self.run_tool(
            "--profile", "relay-profile.json",
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

    def test_empty_report_is_unknown(self) -> None:
        profile_path = self.setup_profile(FOUR_TIER_PROFILE)
        report_path = self.work / "report.md"
        report_path.write_text("\n\n", encoding="utf-8")
        proc = self.run_tool(
            "--profile", str(profile_path),
            "--report", str(report_path),
            "--tier", "build",
            "--roots", str(self.roots_file),
        )
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        data = self.out_json(proc)
        self.assertEqual(data["status"], "UNKNOWN")

    def test_docs_example_profiles_are_valid(self) -> None:
        """The docs/ relay example profiles parse and route with the tool."""
        self.assertTrue(DOCS_RELAY_DIR.is_dir(), "docs/relay must exist")
        combined_roots = self.base / "roots-docs.json"
        write_roots(combined_roots, {"work": str(self.work), "docs": str(DOCS_RELAY_DIR)})
        found = 0
        for profile_path in sorted(DOCS_RELAY_DIR.glob("*.json")):
            report_path = self.work / f"report-{profile_path.stem}.md"
            pass_word = None
            with open(profile_path, encoding="utf-8") as fh:
                prof = json.load(fh)
            for word, mapped in prof["status_map"].items():
                if mapped == "pass":
                    pass_word = word
                    break
            self.assertIsNotNone(pass_word, f"{profile_path.name} must map a pass word")
            make_report(report_path, pass_word, "Demo（Role）；self-declared example")
            tier = None
            for name, spec in prof["tiers"].items():
                if spec["allowed_next"]:
                    tier = name
                    break
            if tier is None:
                continue
            extra_args: list[str] = []
            if prof["identity_source"] == "attested":
                att = self.work / f"attestation-{profile_path.stem}.json"
                write_json(att, {
                    "version": 1,
                    "kind": "identity-attestation",
                    "report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
                    "actor": "Demo",
                    "attested_by": "trustee",
                    "method": "human-attested",
                })
                extra_args = ["--attestation", str(att)]
            proc = self.run_tool(
                "--profile", str(profile_path),
                "--report", str(report_path),
                "--tier", tier,
                "--roots", str(combined_roots),
                *extra_args,
            )
            self.assertEqual(
                proc.returncode, 0,
                f"docs example {profile_path.name} must route: {proc.stdout}{proc.stderr}",
            )
            found += 1
        self.assertGreaterEqual(found, 2, "at least two docs example profiles must route")


class TestAliasNormalization(unittest.TestCase):
    """Unit-level checks for the machine matching layer (string/alias only)."""

    def test_normalize(self) -> None:
        self.assertEqual(krc.normalize("  Ember "), "ember")

    def test_extract_actor(self) -> None:
        self.assertEqual(
            krc.extract_actor("DONE\nCasey（Executor）；identity\nthird"),
            "Casey",
        )
        self.assertEqual(krc.extract_actor("OK\nPlain Name; rest"), "Plain Name")
        self.assertEqual(krc.extract_actor("OK\n\n"), "")

    def test_extract_status_word(self) -> None:
        self.assertEqual(krc.extract_status_word("  DONE  \nline2"), "DONE")
        self.assertEqual(krc.extract_status_word("\n\nFAIL\nx"), "FAIL")
        self.assertEqual(krc.extract_status_word("\n\n"), "")


if __name__ == "__main__":
    unittest.main()

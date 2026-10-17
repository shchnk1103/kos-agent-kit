#!/usr/bin/env python3
"""Parity, relationship, determinism, and read-only tests for KOS 2.2."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = REPOSITORY / "scripts" / "kos_validate.py"
WRAPPER_PATH = REPOSITORY / "scripts" / "validate-kos.sh"

spec = importlib.util.spec_from_file_location("kos_validate", VALIDATOR_PATH)
assert spec and spec.loader
kos_validate = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = kos_validate
spec.loader.exec_module(kos_validate)


def tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def envelope_markdown(envelope: dict, mirrors: dict[str, str] | None = None) -> str:
    content = ["# Record", "", "```kos-record", json.dumps(envelope, ensure_ascii=False, indent=2), "```", ""]
    if mirrors is not None:
        content.extend([
            "## Current Status",
            "",
            "| Field | Value |",
            "|---|---|",
        ])
        if "Lifecycle" in mirrors:
            content.extend([
                f"| Lifecycle | {mirrors['Lifecycle']} |",
                f"| Current Phase | {mirrors['Current Phase']} |",
            ])
        else:
            content.append(f"| Status | {mirrors['Status']} |")
        content.append("")
    return "\n".join(content)


class ProjectFixture:
    def __init__(self, root: Path, mode: str = "required"):
        self.root = root
        (root / ".kos").mkdir(parents=True)
        (root / "docs" / "records").mkdir(parents=True)
        self.profile = {
            "version": 2,
            "project": {"name": "Fixture", "repository": "example/fixture"},
            "record_envelopes": {
                "mode": mode,
                "supported_schema": {"major": 1, "minor": 0},
                "record_roots": ["docs/records"],
                "include": ["**/*.md"],
                "exclude": [],
                "legacy_yaml_policy": "absent",
                "intra_record_mirrors": "required",
                "cross_document_mirrors": "off",
                "limits": {
                    "max_files": 100,
                    "max_records": 100,
                    "max_document_bytes": 1048576,
                    "max_envelope_bytes": 65536,
                    "max_json_depth": 24,
                },
            },
            "claims": [{"id": "CLAIM.TESTS_GREEN", "description": "Tests passed", "owner": "Quality"}],
            "environments": [{"id": "ENV.STABLE_CI", "class": "ci", "description": "Stable CI"}],
            "gate_policies": [
                {
                    "id": "GATE_POLICY.QUALITY",
                    "class": "quality",
                    "owner": "Quality",
                    "risk_acceptance": "explicit",
                    "substitution": "explicit",
                }
            ],
            "legacy_exemptions": [],
            "extensions": {},
        }
        self.write_profile()

    def write_profile(self) -> None:
        (self.root / ".kos" / "project.json").write_text(json.dumps(self.profile, indent=2) + "\n")

    def add(self, name: str, envelope: dict, mirrors: dict[str, str] | None = None) -> Path:
        path = self.root / "docs" / "records" / name
        if mirrors is None and envelope.get("record_type") != "assignment" and "status" in envelope:
            mirrors = {"Status": str(envelope["status"])}
        path.write_text(envelope_markdown(envelope, mirrors))
        return path

    @staticmethod
    def base(record_id: str, record_type: str, status: str) -> dict:
        return {
            "schema_version": {"major": 1, "minor": 0},
            "record_id": record_id,
            "record_type": record_type,
            "title": record_id,
            "status": status,
            "updated_at": "2026-08-25T10:00:00+08:00",
            "revalidation_triggers": ["input_changed"],
        }

    def populate_valid(self) -> None:
        authorization = self.base("AUTH.TEST", "authorization", "active")
        authorization["authorization"] = {
            "action": "implementation",
            "target": "ASSIGN.TEST",
            "scope": "bounded implementation",
            "exclusions": ["merge", "release"],
            "issuer_role": "Product Lead",
            "decision_source": "human decision",
            "issued_at": "2026-08-25T10:00:00+08:00",
            "expires_at": "2026-09-25T10:00:00+08:00",
            "consumption_state": "unconsumed",
        }
        self.add("authorization.md", authorization)

        assignment = {
            "schema_version": {"major": 1, "minor": 0},
            "record_id": "ASSIGN.TEST",
            "record_type": "assignment",
            "title": "Test Assignment",
            "lifecycle": "active",
            "current_phase": "Run stable validation",
            "authorization_action": "implementation",
            "updated_at": "2026-08-25T10:00:00+08:00",
            "revalidation_triggers": ["scope_changed"],
            "authorization_refs": ["AUTH.TEST"],
            "responsibilities": {
                "domain_owner": "Architecture",
                "executor": "Executor",
                "environment_executor": "Executor",
                "human_dependency": "Product Lead",
                "architecture_reviewer": "Architect",
                "quality_reviewer": "Quality",
                "product_approver": "Product Lead",
            },
        }
        self.add("assignment.md", assignment, {"Lifecycle": "active", "Current Phase": "Run stable validation"})

        evidence = self.base("EVIDENCE.TEST", "evidence", "current")
        evidence["evidence"] = {
            "provenance": "quality_reverified",
            "environment_id": "ENV.STABLE_CI",
            "assignment_ref": "ASSIGN.TEST",
            "reviewer_ref": "Quality",
            "coverage": "suite",
            "observed_at": "2026-08-25T11:00:00+08:00",
            "valid_until": "2026-09-25T11:00:00+08:00",
            "artifact_bindings": [{"kind": "commit", "identity": "abc123"}],
            "permits_claim_ids": ["CLAIM.TESTS_GREEN"],
            "prohibits_claim_ids": [],
        }
        self.add("evidence.md", evidence)

        decision = self.base("DECISION.CLOSE", "decision", "recorded")
        decision["decision"] = {
            "authority_role": "Quality",
            "decision_source": "quality review",
            "scope": "GATE.QUALITY",
            "outcome": "close",
            "expires_at": None,
        }
        self.add("decision.md", decision)

        gate = self.base("GATE.QUALITY", "gate", "closed")
        gate["gate"] = {
            "class": "quality",
            "owner": "Quality",
            "evidence_reviewer": "Quality",
            "close_authority": "Quality",
            "risk_acceptance_authority": "Product Lead",
            "required_evidence_refs": ["EVIDENCE.TEST"],
            "required_environment_ids": ["ENV.STABLE_CI"],
            "required_artifact_bindings": [{"kind": "commit", "identity": "abc123"}],
            "required_claim_ids": ["CLAIM.TESTS_GREEN"],
            "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
            "closure_decision_ref": "DECISION.CLOSE",
            "substitution": {"mode": "none", "profile_policy_ref": None},
        }
        self.add("gate.md", gate)


class ValidatorTests(unittest.TestCase):
    as_of = "2026-08-26T00:00:00+08:00"

    def run_validator(self, root: Path, output_format: str = "text") -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", str(VALIDATOR_PATH), str(root), "--as-of", self.as_of, "--format", output_format],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_valid_required_project_passes_and_is_read_only(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            before = tree_digest(root)
            result = self.run_validator(root)
            after = tree_digest(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("结构满足已配置规则", result.stdout)
            self.assertEqual(before, after)

    def test_ready_assignment_with_unknown_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            path = root / "docs" / "records" / "assignment.md"
            content = path.read_text().replace('"executor": "Executor"', '"executor": "UNKNOWN"').replace('"lifecycle": "active"', '"lifecycle": "ready"').replace("| Lifecycle | active |", "| Lifecycle | ready |")
            path.write_text(content)
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2219", result.stdout)

    def test_duplicate_id_and_parent_cycle_fail_in_stable_order(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            first = fixture.base("PROGRAM.A", "program", "active")
            first["parent_refs"] = ["PROGRAM.B"]
            second = fixture.base("PROGRAM.B", "program", "active")
            second["parent_refs"] = ["PROGRAM.A"]
            fixture.add("program-a.md", first)
            fixture.add("program-b.md", second)
            fixture.add("duplicate.md", first)
            result = self.run_validator(root, "json")
            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            codes = [item["code"] for item in payload["diagnostics"]]
            self.assertIn("KOS2201", codes)
            self.assertIn("KOS2410", codes)
            self.assertEqual(payload["diagnostics"], sorted(payload["diagnostics"], key=lambda item: (item["path"], item["code"], item["message"])))

    def test_expired_evidence_and_closed_gate_without_decision_fail(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            evidence_path = root / "docs" / "records" / "evidence.md"
            evidence_path.write_text(evidence_path.read_text().replace("2026-09-25T11:00:00+08:00", "2026-08-25T12:00:00+08:00"))
            gate_path = root / "docs" / "records" / "gate.md"
            gate_data = gate_path.read_text().replace('    "closure_decision_ref": "DECISION.CLOSE",\n', "")
            gate_path.write_text(gate_data)
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2276", result.stdout)
            self.assertIn("KOS2256", result.stdout)

    def test_advisory_reports_record_defects_without_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root, mode="advisory")
            (root / "docs" / "records" / "legacy.md").write_text("# No envelope\n")
            result = self.run_validator(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("WARNING KOS2103", result.stdout)

    def test_profile_minor_and_legacy_policy_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.profile["record_envelopes"]["supported_schema"]["minor"] = 1
            fixture.profile["record_envelopes"]["legacy_yaml_policy"] = "absent"
            fixture.write_profile()
            (root / ".kos" / "project.yaml").write_text("version: 1\n")
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2015", result.stdout)
            self.assertIn("KOS2019", result.stdout)

    def test_gate_closure_authority_must_match_decision(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            decision_path = root / "docs" / "records" / "decision.md"
            decision_path.write_text(decision_path.read_text().replace('"authority_role": "Quality"', '"authority_role": "Executor"'))
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2411", result.stdout)

    def test_review_must_bind_assignment_and_remain_independent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            review = fixture.base("REVIEW.TEST", "review", "pass")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Executor",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "pass",
                "findings": [],
            }
            fixture.add("review.md", review)
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2416", result.stdout)
            self.assertIn("KOS2417", result.stdout)

    def test_path_escape_and_duplicate_envelope_fail(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.profile["record_envelopes"]["record_roots"] = ["../outside"]
            fixture.write_profile()
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2101", result.stdout)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            assignment_path = root / "docs" / "records" / "assignment.md"
            assignment_path.write_text(assignment_path.read_text() + assignment_path.read_text())
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2112", result.stdout)

    def test_symlinked_record_cannot_escape_or_be_trusted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "project"
            fixture = ProjectFixture(root, mode="advisory")
            outside = base / "outside.md"
            outside.write_text("# External record\n")
            (root / "docs" / "records" / "external.md").symlink_to(outside)

            result = self.run_validator(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("KOS2106", result.stdout)
            self.assertNotIn("KOS2103", result.stdout)

    def test_closed_gate_rejects_invalidated_evidence_and_rejected_decision(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            evidence_path = root / "docs" / "records" / "evidence.md"
            evidence_path.write_text(
                evidence_path.read_text()
                .replace('"status": "current"', '"status": "invalidated"')
                .replace("| Status | current |", "| Status | invalidated |")
            )
            decision_path = root / "docs" / "records" / "decision.md"
            decision_path.write_text(
                decision_path.read_text()
                .replace('"status": "recorded"', '"status": "rejected"')
                .replace("| Status | recorded |", "| Status | rejected |")
            )

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2425", result.stdout)
            self.assertIn("KOS2418", result.stdout)

    def test_gate_rejects_conflicting_claim_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            evidence_path = root / "docs" / "records" / "evidence.md"
            evidence_path.write_text(
                evidence_path.read_text().replace(
                    '"prohibits_claim_ids": []',
                    '"prohibits_claim_ids": ["CLAIM.TESTS_GREEN"]',
                )
            )

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2282", result.stdout)
            self.assertIn("KOS2430", result.stdout)
            self.assertIn("KOS2431", result.stdout)

    def test_closed_gate_requirements_cannot_be_empty(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            gate_path = root / "docs" / "records" / "gate.md"
            content = gate_path.read_text()
            content = content.replace('"required_environment_ids": [\n      "ENV.STABLE_CI"\n    ]', '"required_environment_ids": []')
            content = content.replace('"required_artifact_bindings": [\n      {\n        "kind": "commit",\n        "identity": "abc123"\n      }\n    ]', '"required_artifact_bindings": []')
            content = content.replace('"required_claim_ids": [\n      "CLAIM.TESTS_GREEN"\n    ]', '"required_claim_ids": []')
            content = content.replace('"frozen_inputs": [\n      {\n        "kind": "commit",\n        "identity": "abc123"\n      }\n    ]', '"frozen_inputs": []')
            gate_path.write_text(content)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertGreaterEqual(result.stdout.count("KOS2261"), 4)

    def test_review_only_cannot_satisfy_gate_evidence_dimensions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            review = fixture.base("REVIEW.SUPPORT", "review", "pass")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "pass",
                "findings": [],
            }
            fixture.add("review-support.md", review)
            gate_path = root / "docs" / "records" / "gate.md"
            gate_path.write_text(gate_path.read_text().replace('"EVIDENCE.TEST"', '"REVIEW.SUPPORT"'))

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2431", result.stdout)

    def test_p0_risk_acceptance_requires_evidence_authority_and_independence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            risk = fixture.base("DECISION.RISK", "decision", "accepted")
            risk["decision"] = {
                "authority_role": "Executor",
                "decision_source": "risk review",
                "scope": "FINDING.P0",
                "outcome": "accept_risk",
                "expires_at": "2026-09-25T10:00:00+08:00",
            }
            fixture.add("risk.md", risk)
            review = fixture.base("REVIEW.RISK", "review", "pass_with_conditions")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "pass_with_conditions",
                "findings": [{
                    "id": "FINDING.P0",
                    "severity": "P0",
                    "owner": "Product Lead",
                    "disposition": "accept",
                    "evidence_ref": "EVIDENCE.MISSING",
                    "risk_decision_ref": "DECISION.RISK",
                }],
            }
            fixture.add("risk-review.md", review)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2420", result.stdout)
            self.assertIn("KOS2423", result.stdout)
            self.assertIn("KOS2424", result.stdout)

    def test_malformed_parent_refs_is_diagnostic_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            gate_path = root / "docs" / "records" / "gate.md"
            gate_path.write_text(gate_path.read_text().replace('"record_type": "gate",', '"record_type": "gate",\n  "parent_refs": 1,'))

            result = self.run_validator(root, "json")

            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            self.assertIn("KOS2221", {item["code"] for item in payload["diagnostics"]})

    def test_malformed_profile_config_is_diagnostic_not_crash(self) -> None:
        for malformed in ([], None, "invalid"):
            with self.subTest(malformed=malformed), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                fixture = ProjectFixture(root)
                fixture.profile["record_envelopes"] = malformed
                fixture.write_profile()

                result = self.run_validator(root, "json")

                self.assertNotEqual(result.returncode, 0)
                payload = json.loads(result.stdout)
                self.assertIn("KOS2011", {item["code"] for item in payload["diagnostics"]})

    def test_boolean_schema_major_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.profile["record_envelopes"]["supported_schema"]["major"] = True
            fixture.write_profile()
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2019", result.stdout)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            gate_path = root / "docs" / "records" / "gate.md"
            gate_path.write_text(gate_path.read_text().replace('"major": 1', '"major": true'))
            result = self.run_validator(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2213", result.stdout)

    def test_future_evidence_cannot_close_current_gate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            evidence_path = root / "docs" / "records" / "evidence.md"
            evidence_path.write_text(
                evidence_path.read_text().replace(
                    "2026-08-25T11:00:00+08:00",
                    "2027-08-25T11:00:00+08:00",
                )
            )

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2283", result.stdout)
            self.assertIn("KOS2425", result.stdout)
            self.assertIn("KOS2431", result.stdout)

    def test_profile_symlink_is_rejected_before_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "project"
            fixture = ProjectFixture(root)
            outside = base / "profile.json"
            outside.write_text(json.dumps(fixture.profile))
            profile_path = root / ".kos" / "project.json"
            profile_path.unlink()
            profile_path.symlink_to(outside)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2002", result.stdout)

    def test_finding_support_must_match_assignment_and_frozen_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            review = fixture.base("REVIEW.FINDING", "review", "fail")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "different"}],
                "conclusion": "fail",
                "findings": [{
                    "id": "FINDING.FIX",
                    "severity": "P1",
                    "owner": "Executor",
                    "disposition": "fix",
                    "evidence_ref": "EVIDENCE.TEST",
                    "fix_commit": "different",
                    "rereview_status": "closed",
                }],
            }
            fixture.add("finding-review.md", review)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2434", result.stdout)

    def test_fix_finding_commit_and_identity_are_review_bound(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            finding = {
                "id": "FINDING.FIX",
                "severity": "P1",
                "owner": "Executor",
                "disposition": "fix",
                "evidence_ref": "EVIDENCE.TEST",
                "fix_commit": "not-reviewed-commit",
                "rereview_ref": "REVIEW.MISSING",
                "rereview_status": "closed",
            }
            review = fixture.base("REVIEW.FALSE.FIX", "review", "pass")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "pass",
                "findings": [finding, dict(finding)],
            }
            fixture.add("false-fix-review.md", review)
            gate_path = root / "docs" / "records" / "gate.md"
            gate_path.write_text(
                gate_path.read_text().replace(
                    '"EVIDENCE.TEST"',
                    '"EVIDENCE.TEST",\n      "REVIEW.FALSE.FIX"',
                )
            )

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2313", result.stdout)
            self.assertIn("KOS2314", result.stdout)

    def test_valid_fix_finding_requires_independent_commit_rereview(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            rereview = fixture.base("REVIEW.REREVIEW", "review", "pass")
            rereview["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "pass",
                "findings": [],
            }
            fixture.add("rereview.md", rereview)
            review = fixture.base("REVIEW.FIXED", "review", "pass")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "pass",
                "findings": [{
                    "id": "FINDING.FIXED",
                    "severity": "P1",
                    "owner": "Executor",
                    "disposition": "fix",
                    "evidence_ref": "EVIDENCE.TEST",
                    "fix_commit": "abc123",
                    "rereview_ref": "REVIEW.REREVIEW",
                    "rereview_status": "closed",
                }],
            }
            fixture.add("fixed-review.md", review)

            result = self.run_validator(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_rereview_records_cannot_cyclically_attest_each_other(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            for record_id, rereview_ref in (("REVIEW.CYCLE.A", "REVIEW.CYCLE.B"), ("REVIEW.CYCLE.B", "REVIEW.CYCLE.A")):
                review = fixture.base(record_id, "review", "pass")
                review["review"] = {
                    "assignment_ref": "ASSIGN.TEST",
                    "reviewer_ref": "Quality",
                    "risk_acceptance_authority": "Product Lead",
                    "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                    "conclusion": "pass",
                    "findings": [{
                        "id": f"FINDING.{record_id.removeprefix('REVIEW.')}",
                        "severity": "P1",
                        "owner": "Executor",
                        "disposition": "fix",
                        "evidence_ref": "EVIDENCE.TEST",
                        "fix_commit": "abc123",
                        "rereview_ref": rereview_ref,
                        "rereview_status": "closed",
                    }],
                }
                fixture.add(f"{record_id.lower()}.md", review)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2441", result.stdout)

    def test_three_record_rereview_cycle_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            edges = (
                ("REVIEW.CYCLE3.A", "REVIEW.CYCLE3.B"),
                ("REVIEW.CYCLE3.B", "REVIEW.CYCLE3.C"),
                ("REVIEW.CYCLE3.C", "REVIEW.CYCLE3.A"),
            )
            for record_id, rereview_ref in edges:
                review = fixture.base(record_id, "review", "pass")
                review["review"] = {
                    "assignment_ref": "ASSIGN.TEST",
                    "reviewer_ref": "Quality",
                    "risk_acceptance_authority": "Product Lead",
                    "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                    "conclusion": "pass",
                    "findings": [{
                        "id": f"FINDING.{record_id.removeprefix('REVIEW.')}",
                        "severity": "P1",
                        "owner": "Executor",
                        "disposition": "fix",
                        "evidence_ref": "EVIDENCE.TEST",
                        "fix_commit": "abc123",
                        "rereview_ref": rereview_ref,
                        "rereview_status": "closed",
                    }],
                }
                fixture.add(f"{record_id.lower()}.md", review)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2441", result.stdout)

    def test_long_rereview_graph_is_iterative_and_stable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.profile["record_envelopes"]["limits"]["max_files"] = 2000
            fixture.profile["record_envelopes"]["limits"]["max_records"] = 2000
            fixture.write_profile()
            fixture.populate_valid()
            count = 1100

            def add_review(index: int, next_ref: str | None) -> None:
                record_id = f"REVIEW.LONG.{index:04d}"
                review = fixture.base(record_id, "review", "pass")
                findings = []
                if next_ref is not None:
                    findings.append({
                        "id": f"FINDING.LONG.{index:04d}",
                        "severity": "P1",
                        "owner": "Executor",
                        "disposition": "fix",
                        "evidence_ref": "EVIDENCE.TEST",
                        "fix_commit": "abc123",
                        "rereview_ref": next_ref,
                        "rereview_status": "closed",
                    })
                review["review"] = {
                    "assignment_ref": "ASSIGN.TEST",
                    "reviewer_ref": "Quality",
                    "risk_acceptance_authority": "Product Lead",
                    "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                    "conclusion": "pass",
                    "findings": findings,
                }
                fixture.add(f"review-long-{index:04d}.md", review)

            for index in range(count):
                next_ref = f"REVIEW.LONG.{index + 1:04d}" if index + 1 < count else None
                add_review(index, next_ref)

            acyclic = self.run_validator(root, "json")
            self.assertEqual(acyclic.returncode, 0, acyclic.stdout + acyclic.stderr)

            add_review(count - 1, "REVIEW.LONG.0000")
            cyclic = self.run_validator(root, "json")
            self.assertNotEqual(cyclic.returncode, 0)
            payload = json.loads(cyclic.stdout)
            self.assertIn("KOS2441", {item["code"] for item in payload["diagnostics"]})

    def test_long_parent_graph_is_iterative_and_stable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.profile["record_envelopes"]["limits"]["max_files"] = 2000
            fixture.profile["record_envelopes"]["limits"]["max_records"] = 2000
            fixture.write_profile()
            fixture.populate_valid()
            count = 1100

            def add_program(index: int, parent_ref: str | None) -> None:
                program = fixture.base(f"PROGRAM.LONG.{index:04d}", "program", "active")
                if parent_ref is not None:
                    program["parent_refs"] = [parent_ref]
                fixture.add(f"program-long-{index:04d}.md", program)

            for index in range(count):
                parent_ref = f"PROGRAM.LONG.{index + 1:04d}" if index + 1 < count else None
                add_program(index, parent_ref)

            acyclic = self.run_validator(root, "json")
            self.assertEqual(acyclic.returncode, 0, acyclic.stdout + acyclic.stderr)

            add_program(count - 1, "PROGRAM.LONG.0000")
            cyclic = self.run_validator(root, "json")
            self.assertNotEqual(cyclic.returncode, 0)
            payload = json.loads(cyclic.stdout)
            self.assertIn("KOS2410", {item["code"] for item in payload["diagnostics"]})

    def test_profile_extensions_obey_json_depth_limit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            nested: dict[str, object] = {}
            cursor = nested
            for _ in range(500):
                child: dict[str, object] = {}
                cursor["nested"] = child
                cursor = child
            fixture.profile["extensions"] = nested
            fixture.write_profile()

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2024", result.stdout)

    def test_deep_record_extensions_are_stable_diagnostics(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            gate_path = root / "docs" / "records" / "gate.md"
            content = gate_path.read_text()
            marker = '\n  "status": "closed",'
            nested: dict[str, object] = {}
            cursor = nested
            for _ in range(500):
                child: dict[str, object] = {}
                cursor["nested"] = child
                cursor = child
            content = content.replace(marker, f'\n  "extensions": {json.dumps(nested)},' + marker)
            gate_path.write_text(content)

            result = self.run_validator(root, "json")

            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            self.assertIn("KOS2116", {item["code"] for item in payload["diagnostics"]})

    def test_debt_supersession_and_substitution_refs_are_semantic(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            fixture.profile["gate_policies"][0]["substitution"] = "explicit"
            fixture.write_profile()

            debt = fixture.base("DEBT.CLOSED", "tech_debt", "resolved")
            fixture.add("debt.md", debt)
            review = fixture.base("REVIEW.DEBT", "review", "pass_with_conditions")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "pass_with_conditions",
                "findings": [{
                    "id": "FINDING.DEBT",
                    "severity": "P2",
                    "owner": "Executor",
                    "disposition": "tech_debt:DEBT.CLOSED",
                    "evidence_ref": "EVIDENCE.TEST",
                }],
            }
            fixture.add("debt-review.md", review)

            authorization_path = root / "docs" / "records" / "authorization.md"
            authorization_path.write_text(
                authorization_path.read_text()
                .replace('"consumption_state": "unconsumed"', '"supersedes_ref": "AUTH.MISSING",\n    "consumption_state": "unconsumed"')
            )
            gate_path = root / "docs" / "records" / "gate.md"
            gate_path.write_text(
                gate_path.read_text().replace(
                    '"substitution": {\n      "mode": "none",\n      "profile_policy_ref": null\n    }',
                    '"substitution": {\n      "mode": "authorized",\n      "authorization_ref": "AUTH.TEST",\n      "profile_policy_ref": "GATE_POLICY.QUALITY"\n    }',
                )
            )

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2433", result.stdout)
            self.assertIn("KOS2435", result.stdout)
            self.assertIn("KOS2432", result.stdout)

    def test_authorization_supersession_cycle_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            for record_id, supersedes_ref in (("AUTH.CYCLE.A", "AUTH.CYCLE.B"), ("AUTH.CYCLE.B", "AUTH.CYCLE.A")):
                authorization = fixture.base(record_id, "authorization", "superseded")
                authorization["authorization"] = {
                    "action": "documentation",
                    "target": "ASSIGN.OTHER",
                    "scope": "bounded documentation",
                    "exclusions": ["merge", "release"],
                    "issuer_role": "Product Lead",
                    "decision_source": "human decision",
                    "issued_at": "2026-08-25T10:00:00+08:00",
                    "expires_at": None,
                    "supersedes_ref": supersedes_ref,
                    "consumption_state": "consumed",
                }
                fixture.add(f"{record_id.lower()}.md", authorization)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2438", result.stdout)

    def test_empty_supersession_and_record_id_are_stable_diagnostics(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            malformed = fixture.base("", "authorization", "superseded")
            malformed["authorization"] = {
                "action": "documentation",
                "target": "ASSIGN.OTHER",
                "scope": "bounded documentation",
                "exclusions": ["merge"],
                "issuer_role": "Product Lead",
                "decision_source": "human decision",
                "issued_at": "2026-08-25T10:00:00+08:00",
                "expires_at": None,
                "supersedes_ref": "",
                "consumption_state": "consumed",
            }
            fixture.add("malformed-authorization.md", malformed)

            result = self.run_validator(root, "json")

            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            codes = {item["code"] for item in payload["diagnostics"]}
            self.assertIn("KOS2214", codes)
            self.assertIn("KOS2297", codes)

    def test_valid_substitution_authorization_is_bounded(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            fixture.profile["gate_policies"][0]["substitution"] = "explicit"
            fixture.write_profile()
            authorization = fixture.base("AUTH.SUBSTITUTE", "authorization", "active")
            authorization["authorization"] = {
                "action": "substitute",
                "target": "GATE.QUALITY",
                "artifact_bindings": [{"kind": "commit", "identity": "abc123"}],
                "scope": "quality gate evidence substitution",
                "exclusions": ["merge", "release"],
                "issuer_role": "Quality",
                "decision_source": "quality decision",
                "issued_at": "2026-08-25T10:00:00+08:00",
                "expires_at": "2026-09-25T10:00:00+08:00",
                "consumption_state": "unconsumed",
            }
            fixture.add("substitution-authorization.md", authorization)
            gate_path = root / "docs" / "records" / "gate.md"
            gate_path.write_text(
                gate_path.read_text().replace(
                    '"substitution": {\n      "mode": "none",\n      "profile_policy_ref": null\n    }',
                    '"substitution": {\n      "mode": "authorized",\n      "authorization_ref": "AUTH.SUBSTITUTE",\n      "profile_policy_ref": "GATE_POLICY.QUALITY"\n    }',
                )
            )

            result = self.run_validator(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_assignment_authorization_must_match_action_target_and_issuer(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            authorization_path = root / "docs" / "records" / "authorization.md"
            authorization_path.write_text(
                authorization_path.read_text()
                .replace('"action": "implementation"', '"action": "substitute"')
                .replace('"target": "ASSIGN.TEST"', '"target": "GATE.QUALITY"')
            )

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2437", result.stdout)

    def run_assignment_authorization_case(
        self,
        lifecycle: str,
        status: str,
        consumption_state: str,
        authorization_overrides: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()

            def read_envelope(name: str) -> dict:
                text = (root / "docs" / "records" / name).read_text()
                return json.loads(text.split("```kos-record\n", 1)[1].split("\n```", 1)[0])

            authorization = read_envelope("authorization.md")
            authorization["status"] = status
            authorization["authorization"]["consumption_state"] = consumption_state
            authorization["authorization"].update(authorization_overrides or {})
            fixture.add("authorization.md", authorization)
            assignment = read_envelope("assignment.md")
            assignment["lifecycle"] = lifecycle
            fixture.add(
                "assignment.md",
                assignment,
                {"Lifecycle": lifecycle, "Current Phase": assignment["current_phase"]},
            )
            return self.run_validator(root)

    def test_closed_assignment_accepts_consumed_authorization_as_historical_reference(self) -> None:
        result = self.run_assignment_authorization_case("closed", "consumed", "consumed")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("KOS2437", result.stdout)

    def test_active_assignment_rejects_consumed_authorization(self) -> None:
        result = self.run_assignment_authorization_case("active", "consumed", "consumed")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_reviewed_assignment_rejects_consumed_authorization(self) -> None:
        result = self.run_assignment_authorization_case("reviewed", "consumed", "consumed")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_completed_assignment_rejects_consumed_authorization(self) -> None:
        result = self.run_assignment_authorization_case("completed", "consumed", "consumed")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_closed_assignment_rejects_consumed_status_with_unconsumed_state(self) -> None:
        result = self.run_assignment_authorization_case("closed", "consumed", "unconsumed")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_closed_assignment_rejects_superseded_authorization(self) -> None:
        result = self.run_assignment_authorization_case("closed", "superseded", "consumed")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_closed_assignment_rejects_revoked_authorization(self) -> None:
        result = self.run_assignment_authorization_case("closed", "revoked", "consumed")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_closed_assignment_rejects_expired_authorization(self) -> None:
        result = self.run_assignment_authorization_case("closed", "expired", "consumed")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_closed_assignment_consumed_authorization_must_match_action(self) -> None:
        result = self.run_assignment_authorization_case(
            "closed", "consumed", "consumed", {"action": "substitute"}
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_closed_assignment_consumed_authorization_must_match_target(self) -> None:
        result = self.run_assignment_authorization_case(
            "closed", "consumed", "consumed", {"target": "GATE.QUALITY"}
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_closed_assignment_consumed_authorization_must_match_issuer(self) -> None:
        result = self.run_assignment_authorization_case(
            "closed", "consumed", "consumed", {"issuer_role": "Quality"}
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("KOS2437", result.stdout)

    def test_non_assignment_status_mirror_is_mandatory_and_exact(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            evidence_path = root / "docs" / "records" / "evidence.md"
            evidence_path.write_text(evidence_path.read_text().replace("| Status | current |", "| Status | expired |"))

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2243", result.stdout)

    def test_empty_artifact_binding_and_review_conclusion_mismatch_fail(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            evidence_path = root / "docs" / "records" / "evidence.md"
            evidence_path.write_text(
                evidence_path.read_text().replace(
                    '{\n        "kind": "commit",\n        "identity": "abc123"\n      }',
                    "{}",
                )
            )
            review = fixture.base("REVIEW.CONCLUSION", "review", "pass")
            review["review"] = {
                "assignment_ref": "ASSIGN.TEST",
                "reviewer_ref": "Quality",
                "risk_acceptance_authority": "Product Lead",
                "frozen_inputs": [{"kind": "commit", "identity": "abc123"}],
                "conclusion": "fail",
                "findings": [],
            }
            fixture.add("review-conclusion.md", review)

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2277", result.stdout)
            self.assertIn("KOS2309", result.stdout)

    def test_off_mode_skips_record_scanning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root, mode="off")
            (root / "docs" / "records" / "malformed.md").write_text("# No envelope\n")

            result = self.run_validator(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("KOS2103", result.stdout)

    def test_file_limit_is_enforced_before_unbounded_scan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.profile["record_envelopes"]["limits"]["max_files"] = 1
            fixture.write_profile()
            fixture.populate_valid()

            result = self.run_validator(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("KOS2105", result.stdout)

    def test_quoted_and_nested_examples_are_not_canonical_envelopes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root, mode="advisory")
            path = root / "docs" / "records" / "examples.md"
            path.write_text(
                "> ```kos-record\n> {\"record_id\": \"FAKE\"}\n> ```\n\n"
                "```markdown\n```kos-record\n{\"record_id\": \"NESTED\"}\n```\n```\n"
            )
            result = self.run_validator(root)
            self.assertEqual(result.returncode, 0)
            self.assertIn("KOS2103", result.stdout)

    def test_json_schema_parity_for_enums_and_top_level_fields(self) -> None:
        record_schema = json.loads((REPOSITORY / "schemas" / "kos-record-v1.schema.json").read_text())
        profile_schema = json.loads((REPOSITORY / "schemas" / "project-profile-v2.schema.json").read_text())
        self.assertEqual(set(record_schema["properties"]), kos_validate.ENVELOPE_KEYS)
        self.assertEqual(set(record_schema["properties"]["record_type"]["enum"]), kos_validate.RECORD_TYPES)
        self.assertEqual(set(profile_schema["properties"]), kos_validate.PROFILE_KEYS)
        self.assertEqual(set(record_schema["$defs"]["gate"]["properties"]), kos_validate.GATE_KEYS)
        self.assertEqual(set(record_schema["$defs"]["evidence"]["properties"]), kos_validate.EVIDENCE_KEYS)
        self.assertEqual(set(record_schema["$defs"]["authorization"]["properties"]), kos_validate.AUTHORIZATION_KEYS)
        self.assertEqual(set(record_schema["$defs"]["review"]["properties"]), kos_validate.REVIEW_KEYS)
        self.assertEqual(set(record_schema["$defs"]["finding"]["properties"]), kos_validate.FINDING_KEYS)
        self.assertEqual(set(record_schema["$defs"]["decision"]["properties"]), kos_validate.DECISION_KEYS)
        self.assertEqual(set(record_schema["$defs"]["assignment_lifecycle"]["enum"]), kos_validate.ASSIGNMENT_LIFECYCLES)
        for record_type, statuses in kos_validate.STATUS_BY_TYPE.items():
            self.assertEqual(set(record_schema["$defs"][f"{record_type}_status"]["enum"]), statuses)
        conditioned_types = {
            clause["if"]["properties"]["record_type"]["const"]
            for clause in record_schema["allOf"]
            if clause.get("if", {}).get("properties", {}).get("record_type", {}).get("const")
        }
        self.assertTrue(kos_validate.RECORD_TYPES.issubset(conditioned_types))
        self.assertEqual(record_schema["properties"]["schema_version"]["properties"]["minor"]["const"], kos_validate.SUPPORTED_SCHEMA_MINOR)
        self.assertEqual(profile_schema["properties"]["record_envelopes"]["properties"]["supported_schema"]["properties"]["minor"]["maximum"], kos_validate.SUPPORTED_SCHEMA_MINOR)

    def test_template_profile_includes_complete_record_roots(self) -> None:
        profile = json.loads((REPOSITORY / "templates" / ".kos" / "project.json").read_text())
        roots = set(profile["record_envelopes"]["record_roots"])
        self.assertIn("docs/authorizations", roots)
        self.assertTrue({"docs/assignments", "docs/decisions", "docs/gates", "docs/evidence", "docs/reviews"}.issubset(roots))

    def test_legacy_wrapper_routes_without_v2_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in (
                "AGENTS.md", ".kos/project.yaml", "docs/KNOWLEDGE_INDEX.md",
                "docs/READING_MAPS.md", "docs/ACTIVE_WORK.md",
                "docs/VIRTUAL_ENGINEERING_TEAM.md", "docs/DOCUMENTATION_GOVERNANCE.md",
                "docs/kos/UPGRADE_STATUS.md",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                if relative == ".kos/project.yaml":
                    path.write_text("upstream_repository: example/kit\nadopted_version: v1\nupdate_owner: Owner\nlast_checked_at: 2026-08-25\nnotification_mode: manual\n")
                else:
                    path.write_text("# Fixture\n")
            (root / "docs" / "assignments").mkdir()
            environment = os.environ.copy()
            environment.pop("KOS_AS_OF", None)
            result = subprocess.run(["bash", str(WRAPPER_PATH), str(root)], text=True, capture_output=True, env=environment, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("KOS_AS_OF is required", result.stdout + result.stderr)

    def test_v2_wrapper_routes_to_strict_validator(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            for relative in (
                "AGENTS.md", "docs/KNOWLEDGE_INDEX.md", "docs/READING_MAPS.md",
                "docs/ACTIVE_WORK.md", "docs/VIRTUAL_ENGINEERING_TEAM.md",
                "docs/DOCUMENTATION_GOVERNANCE.md", "docs/kos/UPGRADE_STATUS.md",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("# Fixture\n")
            (root / "docs" / "assignments").mkdir(exist_ok=True)
            environment = os.environ.copy()
            environment["KOS_AS_OF"] = self.as_of
            result = subprocess.run(["bash", str(WRAPPER_PATH), str(root)], text=True, capture_output=True, env=environment, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("KOS2000", result.stdout)

    def test_v2_wrapper_does_not_read_ignored_legacy_yaml(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = ProjectFixture(root)
            fixture.populate_valid()
            fixture.profile["record_envelopes"]["legacy_yaml_policy"] = "ignored"
            fixture.write_profile()
            (root / ".kos" / "project.yaml").write_text("legacy_value: UNKNOWN\n")
            for relative in (
                "AGENTS.md", "docs/KNOWLEDGE_INDEX.md", "docs/READING_MAPS.md",
                "docs/ACTIVE_WORK.md", "docs/VIRTUAL_ENGINEERING_TEAM.md",
                "docs/DOCUMENTATION_GOVERNANCE.md", "docs/kos/UPGRADE_STATUS.md",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("# Fixture\n")
            (root / "docs" / "assignments").mkdir(exist_ok=True)
            environment = os.environ.copy()
            environment["KOS_AS_OF"] = self.as_of
            result = subprocess.run(
                ["bash", str(WRAPPER_PATH), str(root)],
                text=True,
                capture_output=True,
                env=environment,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("KOS2000", result.stdout)


if __name__ == "__main__":
    unittest.main()

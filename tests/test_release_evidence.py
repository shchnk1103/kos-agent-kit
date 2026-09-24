import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "scripts" / "validate_release_evidence.py"
SPEC = importlib.util.spec_from_file_location("validate_release_evidence", SCRIPT_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("unable to load release evidence evaluator")
evaluator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = evaluator
SPEC.loader.exec_module(evaluator)


class ReleaseEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        fixture_path = ROOT / "tests" / "fixtures" / "release_evidence_cases.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

    def payload_for(self, case: dict) -> dict:
        payload = copy.deepcopy(self.fixture["base"])
        observations = payload["observations"]
        if "all_observation_artifact_identity" in case:
            for observation in observations:
                observation["artifact_identity"] = copy.deepcopy(case["all_observation_artifact_identity"])
        if "all_observation_context_identity" in case:
            for observation in observations:
                observation["context_identity"] = copy.deepcopy(case["all_observation_context_identity"])
        if "all_observation_candidate_id" in case:
            for observation in observations:
                observation["candidate_id"] = case["all_observation_candidate_id"]
        if "all_observation_coverage_ref" in case:
            for observation in observations:
                observation["coverage_ref"] = case["all_observation_coverage_ref"]
        if "all_observation_time" in case:
            for observation in observations:
                observation["observed_at"] = case["all_observation_time"]
                observation["freshness"]["observed_at"] = case["all_observation_time"]
        if "extra_observation" in case:
            observations.append(copy.deepcopy(case["extra_observation"]))
        if "candidate_context_identity" in case:
            payload["candidate"]["context_identity"] = copy.deepcopy(case["candidate_context_identity"])
        if "candidate_id" in case:
            payload["candidate"]["candidate_id"] = case["candidate_id"]
        if "delivery_relation" in case:
            payload["delivery"]["relation"] = case["delivery_relation"]
        if "delivery_heads" in case:
            payload["delivery"].update(case["delivery_heads"])
        if "final_tree_digest" in case:
            payload["final_validation"]["final_tree_digest"] = case["final_tree_digest"]
        if "promotion" in case:
            payload["promotion"] = copy.deepcopy(case["promotion"])
        return payload

    def test_fixture_classifications(self) -> None:
        for case in self.fixture["cases"]:
            with self.subTest(case=case["name"]):
                result = evaluator.evaluate(self.payload_for(case), self.fixture["as_of"])
                self.assertEqual(result.derived_status, case["expected"])

    def test_current_proof_output_is_derived_only(self) -> None:
        result = evaluator.evaluate(self.fixture["base"], self.fixture["as_of"])
        output = result.as_dict()
        self.assertEqual(output["derived_status"], "current-proof")
        self.assertEqual(output["matched_observation_ids"], ["OBS-CORE-2", "OBS-DIAG-2"])
        self.assertNotIn("authorized", output)
        self.assertNotIn("gate", output)
        self.assertNotIn("release", output)

    def test_missing_required_claim_is_not_current_proof(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["observations"] = [payload["observations"][0]]
        result = evaluator.evaluate(payload, self.fixture["as_of"])
        self.assertEqual(result.derived_status, "none")
        self.assertEqual(result.claim_status["CLAIM-DIAGNOSTICS"], "missing")

    def test_not_run_may_use_unknown_evidence_but_cannot_pass(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        observation = payload["observations"][0]
        observation["observation_outcome"] = "not-run"
        observation["evidence_ref"] = "UNKNOWN"
        result = evaluator.evaluate(payload, self.fixture["as_of"])
        self.assertEqual(result.derived_status, "none")
        self.assertEqual(result.claim_status["CLAIM-CORE"], "blocked")

    def test_unknown_observation_reference_cannot_support_current_proof(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["observations"][0]["environment_ref"] = "UNKNOWN"
        result = evaluator.evaluate(payload, self.fixture["as_of"])
        self.assertEqual(result.derived_status, "none")
        self.assertEqual(result.claim_status["CLAIM-CORE"], "non-comparable")

    def test_all_unknown_sentinel_variants_are_fail_closed(self) -> None:
        candidate_fields = (
            "candidate_id",
            "artifact_or_input_ref",
            "environment_ref",
            "comparison_basis",
            "profile_ref",
            "final_tree_digest",
            "candidate_head",
        )
        for sentinel in ("UNKNOWN", "TODO", "TBD", " TODO "):
            for field in candidate_fields:
                with self.subTest(sentinel=sentinel, field=field):
                    payload = copy.deepcopy(self.fixture["base"])
                    payload["candidate"][field] = sentinel
                    self.assertNotEqual(
                        evaluator.evaluate(payload, self.fixture["as_of"]).derived_status,
                        "current-proof",
                    )

            for field in ("environment_ref", "artifact_or_input_ref", "coverage_ref", "comparison_basis", "candidate_id"):
                with self.subTest(sentinel=sentinel, observation_field=field):
                    payload = copy.deepcopy(self.fixture["base"])
                    payload["observations"][0][field] = sentinel
                    self.assertNotEqual(
                        evaluator.evaluate(payload, self.fixture["as_of"]).derived_status,
                        "current-proof",
                    )

    def test_current_proof_requires_delivery_and_final_validation_binding(self) -> None:
        for field, expected in (("relation", "ahead"), ("hosted_ci_result", "fail")):
            with self.subTest(field=field):
                payload = copy.deepcopy(self.fixture["base"])
                payload["delivery"][field] = expected
                result = evaluator.evaluate(payload, self.fixture["as_of"])
                self.assertEqual(result.derived_status, "none")

        payload = copy.deepcopy(self.fixture["base"])
        payload["final_validation"]["candidate_id"] = "CAND-1"
        result = evaluator.evaluate(payload, self.fixture["as_of"])
        self.assertEqual(result.derived_status, "none")

    def test_promotion_stage_unknown_is_not_current_proof(self) -> None:
        case = next(case for case in self.fixture["cases"] if case["name"] == "first-target-with-bound-baseline")
        payload = self.payload_for(case)
        payload["promotion"]["source_stage"] = "UNKNOWN"
        payload["promotion"]["baseline"]["source_stage"] = "UNKNOWN"
        result = evaluator.evaluate(payload, self.fixture["as_of"])
        self.assertEqual(result.derived_status, "none")

    def test_identity_key_limit_is_shared_by_schema_and_evaluator(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["policy"]["previous_receipt_identity_keys"] = ["x" * 65]
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        schema_path = ROOT / "schemas" / "release-evidence-v1.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        key_schema = schema["$defs"]["policy"]["properties"]["previous_receipt_identity_keys"]["items"]
        self.assertEqual(key_schema["maxLength"], evaluator.MAX_IDENTITY_KEY_LENGTH)

        payload = copy.deepcopy(self.fixture["base"])
        payload["policy"]["previous_receipt_identity_keys"] = ["not a key"]
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

    def test_promotion_pending_reports_all_missing_blockers(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["promotion"] = {
            "source_stage": "daily_beta",
            "target_stage": "external",
            "target_sequence": "first",
            "target_binding": None,
            "baseline": None,
            "previous_target_receipt": None,
        }
        result = evaluator.evaluate(payload, self.fixture["as_of"])
        self.assertEqual(result.derived_status, "pending")
        self.assertTrue(any("target binding" in reason for reason in result.reasons))
        self.assertTrue(any("verified baseline" in reason for reason in result.reasons))

    def test_unknown_or_missing_top_level_contract_is_invalid(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        del payload["provenance"]
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

    def test_non_not_run_unknown_evidence_is_invalid(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["observations"][0]["evidence_ref"] = "UNKNOWN"
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

    def test_duplicate_observation_and_claim_ids_are_invalid(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["observations"].append(copy.deepcopy(payload["observations"][0]))
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        payload = copy.deepcopy(self.fixture["base"])
        payload["policy"]["required_claim_bindings"].append(
            {"claim_ref": "CLAIM-CORE", "coverage_ref": "coverage://other"}
        )
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

    def test_boolean_version_and_exit_code_are_not_integers(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["contract_version"]["major"] = True
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        payload = copy.deepcopy(self.fixture["base"])
        payload["final_validation"]["exit_code"] = False
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

    def test_enum_values_with_wrong_types_are_invalid_and_cli_returns_two(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["observations"][0]["observation_outcome"] = []
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        payload = copy.deepcopy(self.fixture["base"])
        payload["delivery"]["hosted_ci_result"] = {}
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        with tempfile.TemporaryDirectory() as directory:
            envelope_path = Path(directory) / "invalid-enum.json"
            envelope_path.write_text(json.dumps({**self.fixture["base"], "observations": [
                {**self.fixture["base"]["observations"][0], "observation_outcome": []},
                self.fixture["base"]["observations"][1],
            ]}), encoding="utf-8")
            invalid = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(envelope_path), "--as-of", self.fixture["as_of"]],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(invalid.returncode, 2)
            self.assertNotIn("Traceback", invalid.stderr)

    def test_resource_bounds_are_fail_closed(self) -> None:
        payload = copy.deepcopy(self.fixture["base"])
        payload["observations"] = [
            copy.deepcopy(payload["observations"][0]) for _ in range(evaluator.MAX_OBSERVATIONS + 1)
        ]
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        payload = copy.deepcopy(self.fixture["base"])
        payload["candidate"]["artifact_identity"] = {
            f"key{index}": "value" for index in range(evaluator.MAX_IDENTITY_PROPERTIES + 1)
        }
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        payload = copy.deepcopy(self.fixture["base"])
        payload["policy"]["required_claim_bindings"] = [
            {"claim_ref": f"CLAIM-{index}", "coverage_ref": f"coverage://{index}"}
            for index in range(evaluator.MAX_CLAIMS + 1)
        ]
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        payload = copy.deepcopy(self.fixture["base"])
        payload["candidate"]["profile_ref"] = "x" * (evaluator.MAX_STRING_LENGTH + 1)
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

        payload = copy.deepcopy(self.fixture["base"])
        payload["unexpected"] = True
        with self.assertRaises(evaluator.ContractValidationError):
            evaluator.validate_payload(payload)

    def test_schema_is_standalone_and_semantic_fields_are_explicit(self) -> None:
        schema_path = ROOT / "schemas" / "release-evidence-v1.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["contract"]["type"], "string")
        self.assertEqual(schema["$defs"]["contract_version"]["properties"]["major"]["type"], "integer")
        self.assertEqual(schema["$defs"]["final_validation"]["properties"]["exit_code"]["type"], "integer")
        self.assertIn("delivery", schema["required"])
        self.assertIn("final_validation", schema["required"])
        self.assertIn("target_binding", schema["$defs"]["promotion"]["required"])
        self.assertEqual(schema["properties"]["observations"]["maxItems"], evaluator.MAX_OBSERVATIONS)
        self.assertEqual(schema["$defs"]["identity_map"]["maxProperties"], evaluator.MAX_IDENTITY_PROPERTIES)
        schema_text = json.dumps(schema)
        self.assertNotIn("kos-record-v1", schema_text)

    def test_cli_rejects_duplicate_keys_and_unsafe_paths(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            envelope_path = root / "envelope.json"
            envelope_path.write_text(json.dumps(self.fixture["base"]), encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(envelope_path), "--as-of", self.fixture["as_of"]],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0)
            self.assertEqual(json.loads(completed.stdout)["derived_status"], "current-proof")

            envelope_path.write_text('{"contract":"kos.release-evidence","contract":"other"}', encoding="utf-8")
            duplicate = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(envelope_path), "--as-of", self.fixture["as_of"]],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(duplicate.returncode, 2)

            envelope_path.write_text("{}", encoding="utf-8")
            symlink_path = root / "envelope-link.json"
            symlink_path.symlink_to(envelope_path)
            symlink = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(symlink_path), "--as-of", self.fixture["as_of"]],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(symlink.returncode, 2)

            parent_link = root / "parent-link"
            parent_link.symlink_to(root, target_is_directory=True)
            parent_envelope = parent_link / "envelope.json"
            parent_envelope.write_text("{}", encoding="utf-8")
            parent_result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(parent_envelope), "--as-of", self.fixture["as_of"]],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(parent_result.returncode, 2)

    def test_cli_rejects_fifo_and_oversized_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            exact_path = root / "exact-limit.json"
            exact_path.write_bytes(b"x" * evaluator.MAX_INPUT_BYTES)
            self.assertEqual(len(evaluator._read_bounded_file(exact_path)), evaluator.MAX_INPUT_BYTES)

            fifo_path = root / "envelope.fifo"
            try:
                os.mkfifo(fifo_path)
            except (AttributeError, OSError):
                self.skipTest("named pipes are not available")
            fifo_result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(fifo_path), "--as-of", self.fixture["as_of"]],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
            self.assertEqual(fifo_result.returncode, 2)

            oversized_path = root / "oversized.json"
            oversized_path.write_bytes(b"{" + b"x" * evaluator.MAX_INPUT_BYTES + b"}")
            oversized_result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(oversized_path), "--as-of", self.fixture["as_of"]],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(oversized_result.returncode, 2)

    def test_invalid_as_of_is_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            envelope_path = Path(directory) / "envelope.json"
            envelope_path.write_text(json.dumps(self.fixture["base"]), encoding="utf-8")
            invalid = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(envelope_path), "--as-of", "not-a-date"],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(invalid.returncode, 2)


if __name__ == "__main__":
    unittest.main()

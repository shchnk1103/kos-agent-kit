import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PortableOpsContractTests(unittest.TestCase):
    def read(self, relative: str) -> str:
        return (ROOT / relative).read_text(encoding="utf-8")

    def cases(self) -> dict:
        return json.loads(self.read("tests/fixtures/portable_ops_contract_cases.json"))

    def test_evidence_owner_and_template_keep_required_observation_fields(self) -> None:
        owner = self.read("ops/kos-2.1-operational-maturity.md")
        template = self.read("templates/docs/evidence/_template.md")
        for field in ("observation_id", "claim_ref", "coverage_ref", "freshness"):
            self.assertIn(field, owner)
        self.assertIn("Observation statement", template)
        self.assertIn("inconclusive", template)

    def test_authorization_presentation_fails_closed_in_owner_and_templates(self) -> None:
        owner = self.read("ops/kos-2.1-operational-maturity.md")
        assignment = self.read("templates/docs/assignments/_template.md")
        authorization = self.read("templates/docs/authorizations/_template.md")
        self.assertIn("accepted", owner)
        self.assertIn("UNKNOWN", owner)
        self.assertIn("Authorization frontier", assignment)
        self.assertIn("accepted` Decision", authorization)

    def test_handoff_template_binds_candidate_and_final_documentation_receipts(self) -> None:
        handoff = self.read("templates/docs/HANDOFF.md")
        for field in ("local_head", "published_head", "hosted_ci_head", "same-head"):
            self.assertIn(field, handoff)
        self.assertIn("Final documentation validation", handoff)
        self.assertIn("final commit/tree digest", handoff)

    def test_approval_briefing_cannot_create_authority(self) -> None:
        execution = self.read("ops/agent-execution.md")
        self.assertIn("B-01", execution)
        self.assertIn("不创建 Gate", execution)
        self.assertIn("不替代权威记录", execution)

    def test_e01_fixture_cases(self) -> None:
        def outcome(rows: list[list[str]]) -> str:
            if any(row[0] == "UNKNOWN" for row in rows):
                return "inconclusive"
            comparable = [row for row in rows if row[1] == "same"]
            if not comparable:
                return "non-comparable"
            values = {row[2] for row in comparable}
            if {"pass", "fail"} <= values:
                return "inconclusive"
            return next(iter(values), "inconclusive")

        for case in self.cases()["e01"]:
            self.assertEqual(outcome(case["rows"]), case["expected"], case["name"])

    def test_a01_and_p01_fixture_cases(self) -> None:
        required_fields = {"action", "authority", "issuer", "source", "target", "scope", "exclusions", "time", "supersession", "consumption"}
        def authorized(case: dict) -> str:
            fields = case.get("fields", {})
            return "authorized" if case.get("decision") == "accepted" and case.get("receipt") == "active" and not case.get("future") and not case.get("external") and set(fields) == required_fields and all(fields.values()) else "UNKNOWN"

        def ci_state(local: str | None, published: str | None, hosted: str | None, descendant: bool | None) -> str:
            if not local or not published or not hosted or descendant is None:
                return "unknown"
            if local == published == hosted:
                return "same-head"
            if hosted == published and descendant:
                return "ahead"
            return "divergent"

        for case in self.cases()["a01"]:
            self.assertEqual(authorized(case), case["expected"], case["name"])
        for case in self.cases()["p01"]:
            self.assertEqual(ci_state(case["local"], case["published"], case["hosted"], case["descendant"]), case["expected"], case["name"])

    def test_d01_requires_receipt_for_final_content(self) -> None:
        def receipt_is_passing(tree: str, checked_tree: str, exit_code: int, output: str | None) -> bool:
            return tree == checked_tree and exit_code == 0 and bool(output)

        for case in self.cases()["d01"]:
            complete = all((case.get("command"), case["version"], case["scope"], case["time"], case.get("result") == "pass"))
            self.assertEqual(receipt_is_passing(case["tree"], case["checked_tree"], case["exit"], case["output"]) and complete, case["expected"], case["name"])

    def test_b01_fixture_requires_all_briefing_fields(self) -> None:
        for case in self.cases()["b01"]:
            complete = all(case[key] for key in ("action", "scope", "effect", "source", "exclusions"))
            self.assertEqual(complete, case["expected"], case["name"])


if __name__ == "__main__":
    unittest.main()

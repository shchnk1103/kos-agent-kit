from __future__ import annotations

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



# S8 (phase doc section 3.2 S8 row, append-only): WorkspaceTemplateTests is defined here, before the
# `if __name__ == "__main__"` guard at the end of this file. The class is not inside that guard.
# tests/run.sh and CI collect it through unittest discovery.
class WorkspaceTemplateTests(unittest.TestCase):
    """KOS-WORKSPACE-001 R2 S8: template fields for the optional L-01 / L-02 / F-01 contracts (phase doc section 3.2 S8 row)."""

    LEDGER_SCHEMA = "schemas/kos-resource-ledger-v1.schema.json"

    def read(self, relative: str) -> str:
        return (ROOT / relative).read_text(encoding="utf-8")

    def json_blocks(self, relative: str) -> list:
        import re

        return [json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", self.read(relative), re.S)]

    def snapshot_line(self, label: str) -> str:
        lines = [line for line in self.read("templates/docs/kos/HANDOFF_SNAPSHOT.md").splitlines() if line.lstrip("- ").startswith(label)]
        self.assertEqual(len(lines), 1, label)
        return lines[0]

    def ledger_states(self) -> set:
        schema = json.loads(self.read(self.LEDGER_SCHEMA))
        return set(schema["$defs"]["row"]["properties"]["state"]["enum"])

    def test_handoff_snapshot_has_ledger_pointer_and_per_state_counts(self) -> None:
        """V-X-4: Environment state carries a ledger pointer and per-state counts, without copying rows."""
        import re

        snapshot = self.read("templates/docs/kos/HANDOFF_SNAPSHOT.md").splitlines()
        env = snapshot.index("- Environment state:")
        ledger = self.snapshot_line("Resource ledger")
        self.assertEqual(snapshot[env + 1], ledger)
        self.assertTrue(ledger.startswith("  - "))
        self.assertIn('extensions["kos.resource-ledger"]', ledger)
        self.assertIn("计数", ledger)
        self.assertIn("不复制行", ledger)
        counted = set(re.findall(r"`([a-z_-]+)`", ledger.split("计数", 1)[1]))
        self.assertEqual(counted, self.ledger_states())

    def test_handoff_snapshot_lists_extension_referenced_authorizations(self) -> None:
        """V-X-4: one row per AUTH referenced from extensions["kos.resource-ledger"].authorization_refs, pointer only, UNKNOWN when unresolvable."""
        line = self.snapshot_line("Extension-referenced authorizations")
        for field in ('extensions["kos.resource-ledger"].authorization_refs', "AUTH ID", "action", "status", "consumption_state", "expires_at", "UNKNOWN", "不产生授权"):
            self.assertIn(field, line)
        self.assertIn("本 Snapshot 是可恢复交接索引，不创建 Assignment、授权或 Gate 结论。", self.read("templates/docs/kos/HANDOFF_SNAPSHOT.md"))

    def test_authorization_template_examples_carry_the_fixed_exclusion_floors(self) -> None:
        """Authorization template: the cleanup example has the 18-token floor plus tag (D-10 (a)); the branch-delete example has the 11-token floor."""
        import sys

        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import kos_workspace
        finally:
            sys.path.pop(0)
        examples = {block["authorization"]["action"]: block for block in self.json_blocks("templates/docs/authorizations/_template.md")}
        self.assertEqual(set(examples), {"cleanup_task_resources", "delete_task_remote_branch"})
        cleanup = examples["cleanup_task_resources"]["authorization"]["exclusions"]
        self.assertEqual(len(cleanup), len(set(cleanup)))
        self.assertEqual(set(cleanup), set(kos_workspace.CLEANUP_FLOOR) | {"tag"})
        self.assertEqual(len(kos_workspace.CLEANUP_FLOOR), 18)
        delete = examples["delete_task_remote_branch"]["authorization"]["exclusions"]
        self.assertEqual(sorted(delete), sorted(kos_workspace.DELETE_FLOOR))
        self.assertEqual(len(delete), 11)
        for action, keys in (("cleanup_task_resources", {"version", "hosts", "snapshot_sha256", "res_ids"}), ("delete_task_remote_branch", {"version", "repository", "res_id_whitelist", "merge_authorizations"})):
            ext = examples[action]["extensions"]["kos.resource-ledger"]
            self.assertLessEqual(keys, set(ext), action)
            self.assertEqual(ext["version"], "1.0")
        authorization = self.read("templates/docs/authorizations/_template.md")
        self.assertIn("**不进入**顶层 `authorization_refs`", authorization)

    def test_assignment_template_extension_skeletons(self) -> None:
        """Assignment template: L-02 / L-01 / F-01 extension skeletons carry the schema-required keys, version 1.0 and no unknown/todo literal."""
        required = [
            ("kos-environment-reservation-v1", None),
            ("kos-resource-ledger-v1", "assignment_extension"),
            ("kos-planning-v1", "assignment_extension"),
        ]
        blocks = self.json_blocks("templates/docs/assignments/_template.md")
        self.assertEqual(len(blocks), 3)

        def strings(value):
            if isinstance(value, dict):
                for item in value.values():
                    yield from strings(item)
            elif isinstance(value, list):
                for item in value:
                    yield from strings(item)
            elif isinstance(value, str):
                yield value

        for block, (name, definition) in zip(blocks, required):
            schema = json.loads(self.read(f"schemas/{name}.schema.json"))
            keys = schema["required"] if definition is None else schema["$defs"][definition]["required"]
            self.assertLessEqual(set(keys), set(block), name)
            self.assertEqual(block["version"], "1.0", name)
            for text in strings(block):
                self.assertNotIn(text.strip().lower().replace("-", "_").replace(" ", "_"), {"unknown", "todo"}, name)
        row = blocks[1]["rows"][0]
        self.assertLessEqual(set(json.loads(self.read(self.LEDGER_SCHEMA))["$defs"]["row"]["required"]), set(row))
        self.assertIn(row["state"], self.ledger_states())

    def test_plan_and_phase_templates_have_revision_log_and_no_status_header(self) -> None:
        """Plan / phase templates: Revision log columns per ops/planning-lifecycle.md 4.2, no mutable status header, verdict mapping declared in the plan."""
        header = "| Rev | Date | Trigger | Change | Affected phases | Approval ref | Supersedes |"
        for relative in ("templates/docs/plans/_plan_template.md", "templates/docs/plans/_phase_template.md"):
            text = self.read(relative)
            self.assertIn("## Revision log\n\n" + header, text, relative)
            self.assertIn("不写可变状态头", text, relative)
            self.assertNotIn("**Status:**", text, relative)
        plan = self.read("templates/docs/plans/_plan_template.md")
        for field in ("Entry（可测）", "Exit（可测）", "Environment reservation（L-02）", "Expected resources（L-01 预登记）", "Reviewer", "verdict", "plan_only", "source_change"):
            self.assertIn(field, plan)


class TemplateFix2Tests(unittest.TestCase):
    """FIX-2 (AUTH-KOS-WORKSPACE-001-R2-FIX-2 section 2.7): R2S8-01 skeleton validity and R2S8-04 (1) handoff lease line."""

    PLACEHOLDERS = {
        "<hosting-domain>": "github.com", "<remote>:<branch>": "origin:task-1/s1", "<TASK-ID>": "TASK-1",
        "<ISO-8601 with timezone>": "2026-10-01T08:00:00+08:00", "<40-hex commit>": "a" * 40, "<40-hex>": "b" * 40,
        "<64-hex>": "c" * 64, "<Decision ID>#<clause>": "PD-TASK-1#M-1", "<Plan Approval Decision ID>": "PD-TASK-1-PLAN",
        "<Phase Decision ID>": "PD-TASK-1-P1", "<AUTH ID>": "AUTH-TASK-1", "<Decision ID>": "PD-TASK-1",
    }

    def read(self, relative: str) -> str:
        return (ROOT / relative).read_text(encoding="utf-8")

    def skeletons(self) -> list:
        import re

        blocks = []
        for block in re.findall(r"```json\n(.*?)\n```", self.read("templates/docs/assignments/_template.md"), re.S):
            for placeholder, value in self.PLACEHOLDERS.items():
                block = block.replace(placeholder, value)
            self.assertNotRegex(block, r"<[^<>\n]+>")
            blocks.append(json.loads(block))
        return blocks

    def test_assignment_skeletons_pass_the_shared_library_evaluators(self) -> None:
        """V-TPL-1 / V-X-4 / R2S8-01: with the placeholders replaced, the L-02 / L-01 / F-01 skeletons of the Assignment template
        have no diagnostics from evaluate_environment_reservation / evaluate_resource_ledger / evaluate_planning; pr_ref.number
        is an integer placeholder (null is schema-invalid)."""
        import sys

        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import kos_workspace
        finally:
            sys.path.pop(0)
        reservation, ledger, planning = self.skeletons()
        self.assertEqual(kos_workspace.evaluate_environment_reservation(reservation), [])
        self.assertEqual(kos_workspace.evaluate_resource_ledger(ledger, "assignment_extension"), [])
        self.assertEqual(kos_workspace.evaluate_planning(planning, "assignment_extension"), [])
        number = ledger["rows"][0]["pr_ref"]["number"]
        self.assertIsInstance(number, int)
        self.assertGreaterEqual(number, 1)
        broken = json.loads(json.dumps(ledger))
        broken["rows"][0]["pr_ref"]["number"] = None
        self.assertNotEqual(kos_workspace.evaluate_resource_ledger(broken, "assignment_extension"), [])
        template = self.read("templates/docs/assignments/_template.md")
        self.assertIn("`head_sha` / `merge_commit` 合并前为 `null`", template)
        self.assertIn("`number` 在 PR 创建后填写", template)

    def test_handoff_lease_line_is_a_pointer_and_a_count(self) -> None:
        """V-X-4 / R2S8-04 (1): the Environment leases line of the handoff snapshot gives a lease pointer and the number held,
        with the details left to the lease files / reservation (no per-lease copy)."""
        lines = [line for line in self.read("templates/docs/kos/HANDOFF_SNAPSHOT.md").splitlines() if "Environment leases" in line]
        self.assertEqual(len(lines), 1)
        line = lines[0]
        for field in ("指针", "持有数", "明细见 lease 文件 / reservation", "不复制", 'extensions["kos.environment-reservation"]'):
            self.assertIn(field, line)
        for detail in ("expires_at", "lease_id", "resource_id"):
            self.assertNotIn(detail, line)


if __name__ == "__main__":
    unittest.main()

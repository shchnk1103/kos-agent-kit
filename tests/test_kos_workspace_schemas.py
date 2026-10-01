"""KOS-WORKSPACE-001 R2 S2: schemas and shared library (scripts/kos_workspace.py).

V rows (phase doc section 6.1): V-L01-24, V-L01-25 (evaluator part), V-L01-27, V-X-1, V-X-2, V-X-3,
V-F01-5, V-SCH-1, V-SCH-2. Every test method names the V-ID(s) it covers in its docstring; V-COV-1
(tests/test_kos_vrow_coverage.py) checks that each ID listed in tests/fixtures/kos_workspace_vrows.json
is referenced. Standard library only; fake observers, no network, no git writes.
"""

import copy
import json
import re
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kos_workspace as kw  # noqa: E402

CASES = json.loads((ROOT / "tests" / "fixtures" / "kos_workspace_cases.json").read_text(encoding="utf-8"))
AS_OF = datetime(2026, 10, 1, 4, 0, 0, tzinfo=timezone.utc)
HEAD = "1111111111111111111111111111111111111111"
MERGE = "2222222222222222222222222222222222222222"
DIGEST = "3" * 64
REPO = "github.com/acme/widget"
MERGE_REF = "PD-T-1#M-1"
APPROVER = "Human Product Owner T acting as Product Lead"


def _auth(record_id, action, exclusions, extensions=None, **overrides):
    body = {
        "action": action, "target": "KOS-T-1",
        "artifact_bindings": [{"kind": "sha256", "identity": "rows", "sha256": DIGEST}],
        "scope": f"{action} for KOS-T-1", "exclusions": list(exclusions), "issuer_role": APPROVER,
        "decision_source": "PD-T-1", "issued_at": "2026-10-01T09:00:00+08:00", "expires_at": "2026-12-31T23:59:59+08:00",
        "supersedes_ref": None, "consumption_state": "unconsumed",
    }
    body.update(overrides)
    record = {"record_id": record_id, "record_type": "authorization", "status": "active", "authorization": body}
    if extensions is not None:
        record["extensions"] = extensions
    return record


def world():
    """A minimal, fully resolvable record set (all extensions at version 1.0)."""
    row = {
        "res_id": "RES-B", "kind": "branch", "host": "github.com", "locator": "origin:kos-t-1/s1",
        "owner_lane": "KOS-T-1/executor", "owner": "KOS-T-1/executor", "created_at": "2026-10-01T09:30:00+08:00",
        "created_at_source": "executor_clock", "baseline": MERGE, "retention": {"class": "ephemeral"},
        "release_trigger": "pr_merge", "state": "live",
        "pr_ref": {"number": 7, "head_sha": HEAD, "merge_commit": MERGE, "merge_authorization_ref": MERGE_REF},
    }
    assignment = {
        "record_id": "KOS-T-1", "record_type": "assignment", "authorization_action": "phase_execution",
        "responsibilities": {"product_approver": APPROVER},
        "authorization_refs": ["AUTH-T-PHASE"],
        "extensions": {"kos.resource-ledger": {"version": "1.0", "rows": [row], "authorization_refs": ["AUTH-T-DEL", "AUTH-T-CLEAN"]}},
    }
    decision = {"record_id": "PD-T-1", "record_type": "decision", "status": "accepted"}
    phase = _auth("AUTH-T-PHASE", "phase_execution", ["merge", "tag", "release"])
    delete = _auth("AUTH-T-DEL", "delete_task_remote_branch", kw.DELETE_FLOOR, {"kos.resource-ledger": {
        "version": "1.0", "repository": REPO, "res_id_whitelist": [],
        "bounded_class": {"kind": "branch", "release_trigger": "pr_merge", "owner": "KOS-T-1/executor", "ref_prefix": "kos-t-1/", "max_rows": 5},
        "merge_authorizations": [MERGE_REF]}})
    cleanup = _auth("AUTH-T-CLEAN", "cleanup_task_resources", kw.CLEANUP_FLOOR, {"kos.resource-ledger": {
        "version": "1.0", "hosts": ["vm-1"], "snapshot_sha256": DIGEST, "res_ids": ["RES-B"]}})
    return {"assignment": assignment, "records": [assignment, decision, phase, delete, cleanup]}


def records_of(w):
    return w["records"]


def find(w, record_id):
    return next(item for item in w["records"] if item["record_id"] == record_id)


class FakeObserver(kw.Observer):
    def __init__(self, **overrides):
        self.values = {
            "remote_url": "git@github.com:acme/widget.git",
            "repository": (200, {"default_branch": "main"}),
            "branch": (200, {"protected": False}),
            "branch_rules": (200, []),
            "pull": (200, {"merged": True, "head": {"sha": HEAD}, "merge_commit_sha": MERGE}),
            "ls_remote": HEAD,
        }
        self.values.update(overrides)

    def remote_url(self, remote):
        return self.values["remote_url"]

    def repository(self, owner, repo):
        return self.values["repository"]

    def branch(self, owner, repo, branch):
        return self.values["branch"]

    def branch_rules(self, owner, repo, branch):
        return self.values["branch_rules"]

    def pull(self, owner, repo, number):
        return self.values["pull"]

    def ls_remote(self, remote, ref):
        return self.values["ls_remote"]


def tokens(diagnostics):
    return [item.token for item in diagnostics]


class SchemaFileTests(unittest.TestCase):
    def test_schema_files_use_supported_keywords_and_local_refs(self):
        """V-SCH-1 / V-SCH-2: every schema loads, is draft 2020-12, has a stable $id and only uses keywords the interpreter implements."""
        for name in kw.SCHEMA_FILES:
            with self.subTest(schema=name):
                schema = kw.load_schema(name)
                self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
                self.assertTrue(schema["$id"].endswith("/schemas/" + name))
                kw.schema_keywords_supported(schema)
                text = (kw.SCHEMA_DIR / name).read_text(encoding="utf-8")
                for ref in re.findall(r'"\$ref":\s*"([^"]+)"', text):
                    self.assertTrue(ref.startswith("#/$defs/"), ref)

    def test_interpreter_rejects_unknown_keywords(self):
        """V-SCH-1: a schema relying on an unimplemented keyword fails loudly instead of passing silently."""
        with self.assertRaises(kw.SchemaError):
            kw.schema_errors({"type": "string", "format": "email"}, "x")
        with self.assertRaises(kw.SchemaError):
            kw.schema_keywords_supported({"properties": {"a": {"patternProperties": {}}}})

    def test_schema_evaluator_parity(self):
        """V-SCH-1 / V-SCH-2: each fixture case gets the same verdict from the schema and from the independent reference evaluator
        (keep without owner / review_by, required fields by kind and state, reservation fields by policy, unknown / todo literals,
        created_at_source enum, release_evidence.method enum, executor_statement without command or stated_by)."""
        names = set()
        for case in CASES["cases"]:
            with self.subTest(case=case["name"]):
                self.assertNotIn(case["name"], names)
                names.add(case["name"])
                schema_result = kw.schema_errors(kw.load_schema(case["schema"]), case["value"], case["def"])
                evaluator_result = kw.EVALUATORS[(case["schema"], case["def"])](case["value"])
                self.assertEqual(not schema_result, case["valid"], schema_result)
                self.assertEqual(not evaluator_result, case["valid"], evaluator_result)

    def test_parity_cases_cover_both_verdicts_for_each_vrow(self):
        """V-SCH-1 / V-SCH-2: the fixture holds both accepted and rejected cases for each schema V row."""
        for vrow in ("V-SCH-1", "V-SCH-2"):
            verdicts = {case["valid"] for case in CASES["cases"] if vrow in case["vrows"]}
            self.assertEqual(verdicts, {True, False}, vrow)

    def test_lease_file_semantic_rules(self):
        """V-SCH-1: lease-file cross-field rules (expires_at = heartbeat_at + ttl_seconds; heartbeat_at >= acquired_at) are evaluator-only."""
        lease = copy.deepcopy(next(case["value"] for case in CASES["cases"] if case["name"] == "lease_file_valid"))
        self.assertEqual(kw.evaluate_lease_file(lease), [])
        shifted = dict(lease, expires_at="2026-10-01T10:21:00+08:00")
        self.assertEqual(kw.schema_errors(kw.load_schema("kos-lease-file-v1.schema.json"), shifted), [])
        self.assertTrue(kw.evaluate_lease_file(shifted))
        self.assertTrue(kw.evaluate_lease_file(dict(lease, heartbeat_at="2026-10-01T09:55:00+08:00", expires_at="2026-10-01T10:10:00+08:00")))

    def test_reservation_readiness(self):
        """V-SCH-1: non-empty needs with env_policy null / none, or a needed kind without a reservation, is reservation_unresolved."""
        ready = next(case["value"] for case in CASES["cases"] if case["name"] == "reservation_valid_clone")
        self.assertEqual(kw.reservation_readiness(ready), [])
        self.assertEqual(tokens(kw.reservation_readiness(dict(ready, env_policy="none"))), ["reservation_unresolved"])
        self.assertEqual(tokens(kw.reservation_readiness(dict(ready, env_policy=None))), ["reservation_unresolved"])
        self.assertEqual(tokens(kw.reservation_readiness(dict(ready, needs=["simulator", "device"]))), ["reservation_unresolved"])


class DigestAndCodeTableTests(unittest.TestCase):
    def test_snapshot_digest_matches_authorization_binding(self):
        """Section 3.3 item 1 (S2 library; the --digest CLI row belongs to S3): the canonical digest of the 2c19376 ledger rows equals the AUTH artifact binding."""
        snapshot = CASES["digest_snapshot"]
        self.assertEqual(kw.rows_digest(snapshot["rows"]), snapshot["sha256"])
        self.assertEqual(snapshot["sha256"], "16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e")

    def test_digest_is_order_invariant_and_value_sensitive(self):
        """Section 3.3 item 1 (S2 library): row order and key order do not change the digest; any value change does; floats are rejected."""
        rows = CASES["digest_snapshot"]["rows"]
        reordered = [dict(reversed(list(row.items()))) for row in reversed(rows)]
        self.assertEqual(kw.rows_digest(reordered), kw.rows_digest(rows))
        changed = copy.deepcopy(rows)
        changed[0]["locator"] = changed[0]["locator"] + " "
        self.assertNotEqual(kw.rows_digest(changed), kw.rows_digest(rows))
        with self.assertRaises(ValueError):
            kw.rows_digest([{"res_id": "A", "n": 1.0}])

    def test_code_table_is_well_formed(self):
        """Section 3.3 code table: codes are KOS31xx-KOS35xx, tokens are unique snake_case, and the section 3.3 minimum tokens exist."""
        self.assertEqual(len(kw.TOKEN_TO_CODE), len(kw.CODES))
        for code, (token, exit_code) in kw.CODES.items():
            self.assertRegex(code, r"^KOS3[1-5][0-9]{2}$")
            self.assertRegex(token, r"^[a-z][a-z0-9_]*$")
            self.assertIn(exit_code, (0, 1, 2))
        minimum = {"clock_skew", "inventory_changed", "tool_unavailable", "orphan_reported", "branch_checked_out", "registered_late",
                   "carrier_writeback_overdue", "reconcile_overdue", "assignment_change_out_of_bounds", "default_or_protected_branch",
                   "pr_not_merged", "remote_head_mismatch", "repo_mismatch", "merge_authorization_unresolved", "envelope_size_budget",
                   "row_not_terminal", "row_unresolved_field", "reservation_unresolved", "cross_action_supersedes",
                   "deletion_time_unknown", "delete_auth_floor_missing", "branch_rules_present"}
        exclusion_tokens = set(kw.CLEANUP_FLOOR) | (set(kw.DELETE_FLOOR) - {"cleanup_task_resources"})
        self.assertLessEqual(minimum | exclusion_tokens, set(kw.TOKEN_TO_CODE))
        self.assertEqual(len(kw.CLEANUP_FLOOR), 18)
        self.assertEqual(len(kw.DELETE_FLOOR), 11)
        self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["merge_authorization_unresolved"]][1], 2)
        self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["pr_not_merged"]][1], 1)


class ExclusionFloorTests(unittest.TestCase):
    def _check(self, action, floor, token):
        base = _auth("AUTH-F", action, floor)
        self.assertEqual(kw.check_exclusion_floor(base, action), [])
        for missing in floor:
            with self.subTest(missing=missing):
                auth = _auth("AUTH-F", action, [item for item in floor if item != missing])
                found = kw.check_exclusion_floor(auth, action)
                self.assertEqual(tokens(found), [token])
                self.assertEqual(kw.exit_code_for(found), 2)
        extra = _auth("AUTH-F", action, list(floor) + ["tag", "acme_extra"])
        self.assertEqual(kw.check_exclusion_floor(extra, action), [])

    def test_cleanup_floor(self):
        """V-L01-24: a cleanup AUTH missing any one of the 18 fixed-floor tokens exits 2; exactly 18 passes; adding tag passes."""
        self.assertEqual(len(set(kw.CLEANUP_FLOOR)), 18)
        self._check("cleanup_task_resources", kw.CLEANUP_FLOOR, "cleanup_auth_floor_missing")
        self.assertNotIn("tag", kw.CLEANUP_FLOOR)

    def test_delete_floor(self):
        """V-L01-27: a branch-delete AUTH missing any one of the 11 fixed-floor tokens exits 2 with delete_auth_floor_missing;
        exactly 11 passes; an additional token passes."""
        self.assertEqual(len(set(kw.DELETE_FLOOR)), 11)
        self._check("delete_task_remote_branch", kw.DELETE_FLOOR, "delete_auth_floor_missing")

    def test_floor_applies_through_resolution(self):
        """V-L01-24 / V-L01-27: the resolved cleanup and delete AUTHs of the fixture world satisfy their floors."""
        w = world()
        for auth_id, action in (("AUTH-T-CLEAN", "cleanup_task_resources"), ("AUTH-T-DEL", "delete_task_remote_branch")):
            result = kw.resolve_authorization(records_of(w), w["assignment"], auth_id, slot="kos.resource-ledger", as_of=AS_OF, required_action=action)
            self.assertTrue(result.ok, [item.as_dict() for item in result.diagnostics])
            self.assertEqual(kw.check_exclusion_floor(result.authorization, action), [])


class ResolutionTests(unittest.TestCase):
    def resolve(self, w, auth_id="AUTH-T-DEL", slot="kos.resource-ledger", action="delete_task_remote_branch", **kwargs):
        return kw.resolve_authorization(records_of(w), w["assignment"], auth_id, slot=slot, as_of=kwargs.pop("as_of", AS_OF), required_action=action, **kwargs)

    def assertUnknown(self, result, token):
        self.assertEqual(result.exit_code, 2, [item.as_dict() for item in result.diagnostics])
        self.assertIn(token, tokens(result.diagnostics))

    def test_positive_resolution_top_and_extension_slots(self):
        """V-X-2: a complete AUTH resolves in the top slot and in the kos.resource-ledger slot (exit 0)."""
        w = world()
        self.assertTrue(kw.resolve_authorization(records_of(w), w["assignment"], "AUTH-T-PHASE", slot="top", as_of=AS_OF).ok)
        self.assertTrue(self.resolve(w).ok)
        self.assertTrue(self.resolve(w, "AUTH-T-CLEAN", action="cleanup_task_resources").ok)

    def test_each_resolution_failure_is_unknown(self):
        """V-X-2: missing / not active / action not matching the slot / target / issuer (not verbatim responsibilities.product_approver) /
        decision_source not accepted /
        empty bindings / expired each exit 2 with their own token."""
        mutations = [
            ("missing", lambda w: w["records"].remove(find(w, "AUTH-T-DEL")), "authorization_missing"),
            ("not_active", lambda w: find(w, "AUTH-T-DEL").update(status="consumed"), "authorization_not_active"),
            ("consumed_state", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(consumption_state="consumed"), "authorization_consumption_invalid"),
            ("action_mismatch", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(action="cleanup_task_resources"), "authorization_action_mismatch"),
            ("target_mismatch", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(target="KOS-OTHER"), "authorization_target_mismatch"),
            ("issuer_mismatch", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(issuer_role="Product Lead"), "authorization_issuer_mismatch"),
            ("issuer_literal_role_name", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(issuer_role="product_approver"), "authorization_issuer_mismatch"),
            ("approver_missing", lambda w: w["assignment"].pop("responsibilities"), "authorization_issuer_mismatch"),
            ("decision_not_accepted", lambda w: find(w, "PD-T-1").update(status="proposed"), "decision_source_unresolved"),
            ("bindings_empty", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(artifact_bindings=[]), "authorization_bindings_empty"),
            ("expired", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(expires_at="2026-10-01T11:59:59+08:00"), "authorization_expired"),
            ("expiry_required", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(expires_at=None), "authorization_expired"),
            ("not_listed", lambda w: w["assignment"]["extensions"]["kos.resource-ledger"].update(authorization_refs=["AUTH-T-CLEAN"]), "authorization_slot_mismatch"),
            ("supersedes_missing", lambda w: find(w, "AUTH-T-DEL")["authorization"].update(supersedes_ref="AUTH-GONE"), "supersedes_chain_invalid"),
        ]
        for name, mutate, token in mutations:
            with self.subTest(case=name):
                w = world()
                mutate(w)
                self.assertUnknown(self.resolve(w), token)

    def test_expiry_boundary(self):
        """V-X-2: as_of equal to expires_at is expired; one second earlier resolves."""
        w = world()
        find(w, "AUTH-T-DEL")["authorization"]["expires_at"] = "2026-10-01T12:00:00+08:00"
        self.assertUnknown(self.resolve(w), "authorization_expired")
        self.assertTrue(self.resolve(w, as_of=datetime(2026, 10, 1, 3, 59, 59, tzinfo=timezone.utc)).ok)

    def test_extension_slot_requires_extension_action(self):
        """V-X-2: the kos.resource-ledger slot only carries cleanup_task_resources or delete_task_remote_branch."""
        w = world()
        self.assertUnknown(self.resolve(w, "AUTH-T-PHASE", action="phase_execution"), "authorization_action_mismatch")

    def test_supersedes_chain(self):
        """V-X-2: a same-action superseded predecessor is a valid chain; a cross-action or cyclic chain is UNKNOWN."""
        w = world()
        old = _auth("AUTH-T-DEL-OLD", "delete_task_remote_branch", kw.DELETE_FLOOR)
        old["status"] = "superseded"
        w["records"].append(old)
        find(w, "AUTH-T-DEL")["authorization"]["supersedes_ref"] = "AUTH-T-DEL-OLD"
        result = self.resolve(w)
        self.assertTrue(result.ok)
        self.assertEqual(result.chain, ["AUTH-T-DEL-OLD"])
        old["authorization"]["action"] = "cleanup_task_resources"
        self.assertUnknown(self.resolve(w), "supersedes_chain_invalid")
        old["authorization"]["action"] = "delete_task_remote_branch"
        old["authorization"]["supersedes_ref"] = "AUTH-T-DEL"
        self.assertUnknown(self.resolve(w), "supersedes_chain_invalid")

    def test_decision_source_resolution(self):
        """V-F01-5: authorization.decision_source that does not exist, is not a Decision, or is not accepted exits 2."""
        for name, mutate in (
            ("absent", lambda w: [find(w, auth)["authorization"].update(decision_source="PD-NOPE") for auth in ("AUTH-T-DEL", "AUTH-T-PHASE")]),
            ("not_decision", lambda w: [find(w, auth)["authorization"].update(decision_source="AUTH-T-CLEAN") for auth in ("AUTH-T-DEL", "AUTH-T-PHASE")]),
            ("recorded", lambda w: find(w, "PD-T-1").update(status="recorded")),
            ("superseded", lambda w: find(w, "PD-T-1").update(status="superseded")),
        ):
            with self.subTest(case=name):
                w = world()
                mutate(w)
                self.assertUnknown(self.resolve(w), "decision_source_unresolved")
                top = kw.resolve_authorization(records_of(w), w["assignment"], "AUTH-T-PHASE", slot="top", as_of=AS_OF)
                self.assertUnknown(top, "decision_source_unresolved")

    def test_unknown_namespace_or_version_on_authorization(self):
        """V-X-1: an Authorization carrying an unknown kos.* namespace or version exits 2; adopter namespaces are ignored."""
        cases = [
            ("unknown_namespace", lambda e: e.update({"kos.future": {"version": "1.0"}}), "extension_namespace_unknown"),
            ("wrong_record_type", lambda e: e.update({"kos.planning": {"version": "1.0", "docs_only_paths": []}}), "extension_namespace_unknown"),
            ("unknown_version", lambda e: e["kos.resource-ledger"].update(version="1.1"), "extension_version_unsupported"),
            ("proposed_without_flag", lambda e: e["kos.resource-ledger"].update(version="1.0-proposed"), "extension_version_unsupported"),
            ("schema_invalid", lambda e: e["kos.resource-ledger"].update(merge_authorizations=[]), "extension_schema_invalid"),
        ]
        for name, mutate, token in cases:
            with self.subTest(case=name):
                w = world()
                mutate(find(w, "AUTH-T-DEL")["extensions"])
                self.assertUnknown(self.resolve(w), token)
        w = world()
        find(w, "AUTH-T-DEL")["extensions"]["acme.notes"] = {"anything": True}
        self.assertTrue(self.resolve(w).ok)

    def test_uninterpretable_assignment_extension(self):
        """V-X-3: a kos.* extension on the Assignment that takes part in resolution and cannot be interpreted exits 2."""
        cases = [
            ("bad_row", lambda e: e["kos.resource-ledger"]["rows"][0].update(state="gone"), "extension_schema_invalid"),
            ("bad_version", lambda e: e["kos.resource-ledger"].update(version="0.9"), "extension_version_unsupported"),
            ("bad_planning", lambda e: e.update({"kos.planning": {"version": "1.0"}}), "extension_schema_invalid"),
            ("lease_on_assignment", lambda e: e.update({"kos.environment-lease": {"version": "1.0", "leases": []}}), "extension_namespace_unknown"),
        ]
        for name, mutate, token in cases:
            with self.subTest(case=name):
                w = world()
                mutate(w["assignment"]["extensions"])
                self.assertUnknown(self.resolve(w), token)
                top = kw.resolve_authorization(records_of(w), w["assignment"], "AUTH-T-PHASE", slot="top", as_of=AS_OF)
                self.assertEqual(top.exit_code, 2)

    def test_proposed_version_is_non_authoritative(self):
        """V-X-1 / V-X-3: "1.0-proposed" is read only with accept_proposed, as an info token, and marks the result non_authoritative."""
        w = world()
        w["assignment"]["extensions"]["kos.resource-ledger"]["version"] = "1.0-proposed"
        self.assertUnknown(self.resolve(w), "extension_version_unsupported")
        result = self.resolve(w, accept_proposed=True)
        self.assertEqual(result.exit_code, 0)
        self.assertTrue(result.non_authoritative)
        self.assertIn("proposed_version_non_authoritative", tokens(result.diagnostics))


class BranchDeletePredicateTests(unittest.TestCase):
    REPORTS = kw.load_schema("kos-workspace-reports-v1.schema.json")

    def evaluate(self, w=None, observer=None, **kwargs):
        w = w or world()
        return kw.evaluate_branch_delete(records_of(w), w["assignment"], "AUTH-T-DEL", kwargs.pop("res_id", "RES-B"),
                                         observer or FakeObserver(), as_of=AS_OF, **kwargs)

    def assertReceipt(self, receipt, exit_code, predicate=None, token=None):
        self.assertEqual(kw.schema_errors(self.REPORTS, receipt), [], receipt)
        self.assertEqual(kw.evaluate_report(receipt), [])
        self.assertEqual(receipt["exit_code"], exit_code, receipt["predicates"])
        self.assertFalse(receipt["executed"])
        self.assertEqual([item["predicate"] for item in receipt["predicates"]], [1, 2, 3, 4, 5, 6])
        if predicate is not None:
            entry = receipt["predicates"][predicate - 1]
            self.assertEqual(entry["token"], token, receipt["predicates"])
            self.assertEqual(entry["result"], "unknown" if exit_code == 2 else "fail")

    def row(self, w):
        return w["assignment"]["extensions"]["kos.resource-ledger"]["rows"][0]

    def test_positive_receipt(self):
        """V-L01-25: all predicates pass -> exit 0 and the receipt validates against kos-workspace-reports-v1."""
        receipt = self.evaluate()
        self.assertReceipt(receipt, 0)
        self.assertEqual({item["result"] for item in receipt["predicates"]}, {"pass"})
        self.assertEqual(receipt["ref"], "refs/heads/kos-t-1/s1")
        self.assertEqual(receipt["repository"], REPO)
        self.assertFalse(receipt["non_authoritative"])

    def test_predicate_1_counterexamples(self):
        """V-L01-25: predicate 1 -> path_not_in_ledger / other_task / row_outside_snapshot_or_bounds, exit 1."""
        self.assertReceipt(self.evaluate(res_id="RES-NONE"), 1, 1, "path_not_in_ledger")
        for name, mutate, token in (
            ("other_task", lambda r: r.update(owner="KOS-OTHER/executor", owner_lane="KOS-OTHER/executor"), "other_task"),
            ("not_live", lambda r: r.update(state="retained"), "row_outside_snapshot_or_bounds"),
            ("not_branch", lambda r: r.update(kind="worktree"), "row_outside_snapshot_or_bounds"),
            ("trigger", lambda r: r.update(release_trigger="phase_exit"), "row_outside_snapshot_or_bounds"),
            ("outside_prefix", lambda r: r.update(locator="origin:feature/x"), "row_outside_snapshot_or_bounds"),
        ):
            with self.subTest(case=name):
                w = world()
                mutate(self.row(w))
                receipt = self.evaluate(w)
                self.assertEqual(receipt["exit_code"], 1)
                self.assertIn(token, [item["token"] for item in receipt["predicates"] if item["predicate"] == 1])
        w = world()
        find(w, "AUTH-T-DEL")["extensions"]["kos.resource-ledger"]["bounded_class"]["max_rows"] = 1
        extra = dict(self.row(w), res_id="RES-C", locator="origin:kos-t-1/s2")
        w["assignment"]["extensions"]["kos.resource-ledger"]["rows"].append(extra)
        self.assertReceipt(self.evaluate(w), 1, 1, "row_outside_snapshot_or_bounds")
        w = world()
        ext = find(w, "AUTH-T-DEL")["extensions"]["kos.resource-ledger"]
        ext.pop("bounded_class")
        ext["res_id_whitelist"] = ["RES-B"]
        self.assertReceipt(self.evaluate(w), 0)

    def test_predicate_2_repo_mismatch(self):
        """V-L01-25: predicate 2 -> repo_mismatch (exit 1) for another remote URL or a ref that differs from the locator."""
        self.assertReceipt(self.evaluate(observer=FakeObserver(remote_url="https://github.com/acme/other.git")), 1, 2, "repo_mismatch")
        self.assertReceipt(self.evaluate(ref="kos-t-1/s2"), 1, 2, "repo_mismatch")
        for url in ("https://github.com/acme/widget", "ssh://git@github.com/acme/widget.git", "git@github.com:acme/widget.git"):
            self.assertEqual(kw.normalize_remote_url(url), REPO)

    def test_predicate_3_default_protected_and_rules(self):
        """V-L01-25: predicate 3 -> default_or_protected_branch / branch_rules_present exit 1; the exact plan-unavailable 403 passes
        with the message in the receipt; any other 403 or a 5xx exits 2."""
        self.assertReceipt(self.evaluate(observer=FakeObserver(repository=(200, {"default_branch": "kos-t-1/s1"}))), 1, 3, "default_or_protected_branch")
        self.assertReceipt(self.evaluate(observer=FakeObserver(branch=(200, {"protected": True}))), 1, 3, "default_or_protected_branch")
        self.assertReceipt(self.evaluate(observer=FakeObserver(branch_rules=(200, [{"type": "deletion"}]))), 1, 3, "branch_rules_present")
        receipt = self.evaluate(observer=FakeObserver(branch_rules=(403, {"message": kw.RULESET_UNAVAILABLE_MESSAGE})))
        self.assertReceipt(receipt, 0)
        self.assertEqual(receipt["predicates"][2]["observed"]["rules_status"], 403)
        self.assertEqual(receipt["predicates"][2]["observed"]["rules_message"], kw.RULESET_UNAVAILABLE_MESSAGE)
        for status, body in ((403, {"message": "Resource not accessible by integration"}), (403, {"message": kw.RULESET_UNAVAILABLE_MESSAGE + " "}),
                             (404, {"message": "Not Found"}), (500, {"message": "Server Error"}), (502, None)):
            with self.subTest(status=status, body=body):
                self.assertReceipt(self.evaluate(observer=FakeObserver(branch_rules=(status, body))), 2, 3, "branch_rules_unverifiable")
        self.assertReceipt(self.evaluate(observer=FakeObserver(branch=(503, None))), 2, 3, "hosting_observation_unavailable")

    def test_predicate_4_pr_and_merge_authorization(self):
        """V-L01-25: predicate 4 -> pr_not_merged exit 1 (not merged, head or merge commit differ); merge_authorization_unresolved exit 2;
        an unresolved pr_ref field is row_unresolved_field."""
        for body in ({"merged": False, "head": {"sha": HEAD}, "merge_commit_sha": None},
                     {"merged": True, "head": {"sha": MERGE}, "merge_commit_sha": MERGE},
                     {"merged": True, "head": {"sha": HEAD}, "merge_commit_sha": HEAD}):
            with self.subTest(body=body):
                self.assertReceipt(self.evaluate(observer=FakeObserver(pull=(200, body))), 1, 4, "pr_not_merged")
        w = world()
        self.row(w)["pr_ref"]["merge_authorization_ref"] = "PD-T-1#M-9"
        self.assertReceipt(self.evaluate(w), 2, 4, "merge_authorization_unresolved")
        w = world()
        find(w, "PD-T-1")["status"] = "proposed"
        receipt = self.evaluate(w)
        self.assertEqual(receipt["exit_code"], 2)
        self.assertEqual(receipt["predicates"][3]["token"], "merge_authorization_unresolved")
        w = world()
        self.row(w)["pr_ref"]["head_sha"] = None
        receipt = self.evaluate(w)
        self.assertEqual(receipt["predicates"][3]["token"], "row_unresolved_field")
        self.assertEqual(receipt["exit_code"], 1)

    def test_predicate_5_remote_head(self):
        """V-L01-25: predicate 5 -> remote_head_mismatch exit 1 when ls-remote differs or the ref is gone; a failed ls-remote exits 2."""
        self.assertReceipt(self.evaluate(observer=FakeObserver(ls_remote=MERGE)), 1, 5, "remote_head_mismatch")
        self.assertReceipt(self.evaluate(observer=FakeObserver(ls_remote="")), 1, 5, "remote_head_mismatch")
        self.assertReceipt(self.evaluate(observer=FakeObserver(ls_remote=None)), 2, 5, "hosting_observation_unavailable")

    def test_predicate_6_resolution_and_floor(self):
        """V-L01-25 / V-L01-27: predicate 6 -> A-01 failure or a missing floor token exits 2 (delete_auth_floor_missing)."""
        w = world()
        find(w, "AUTH-T-DEL")["authorization"]["exclusions"] = list(kw.DELETE_FLOOR[:-1])
        self.assertReceipt(self.evaluate(w), 2, 6, "delete_auth_floor_missing")
        w = world()
        find(w, "AUTH-T-DEL")["status"] = "revoked"
        self.assertReceipt(self.evaluate(w), 2, 6, "authorization_not_active")

    def test_proposed_records_are_non_authoritative(self):
        """V-L01-25: with "1.0-proposed" records the evaluation needs accept_proposed and is marked non_authoritative."""
        w = world()
        w["assignment"]["extensions"]["kos.resource-ledger"]["version"] = "1.0-proposed"
        find(w, "AUTH-T-DEL")["extensions"]["kos.resource-ledger"]["version"] = "1.0-proposed"
        self.assertEqual(self.evaluate(w)["exit_code"], 2)
        receipt = self.evaluate(w, accept_proposed=True)
        self.assertReceipt(receipt, 0)
        self.assertTrue(receipt["non_authoritative"])

    def test_evaluator_reads_only(self):
        """V-L01-25: evaluation leaves the input records unchanged (the evaluator never deletes or writes)."""
        w = world()
        before = json.dumps(w, sort_keys=True)
        self.evaluate(w)
        self.assertEqual(json.dumps(w, sort_keys=True), before)

    def test_deletion_activity_check(self):
        """V-L01-25: the post-delete activity record's before must equal head_sha; absent records are unverifiable."""
        ref = "refs/heads/kos-t-1/s1"
        items = [{"id": 5, "activity_type": "branch_deletion", "ref": ref, "before": HEAD, "timestamp": "2026-10-01T03:00:00Z"}]
        self.assertEqual(kw.verify_deletion_activity(items, ref, HEAD)["status"], "verified")
        self.assertEqual(kw.verify_deletion_activity(items, ref, MERGE)["status"], "mismatch")
        self.assertEqual(kw.verify_deletion_activity([], ref, HEAD)["status"], "unverifiable")
        self.assertEqual(kw.verify_deletion_activity(None, ref, HEAD)["status"], "unverifiable")


class RecordLoadingTests(unittest.TestCase):
    def test_load_records_reuses_validator_extraction(self):
        """V-X-3: records are read through kos_validate's kos-record fence extraction; an unreadable envelope is reported (exit 2)."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "a.md").write_text("# A\n\n```kos-record\n{\"record_id\": \"KOS-T-1\", \"record_type\": \"assignment\"}\n```\n", encoding="utf-8")
            (root / "docs" / "b.md").write_text("# B\n\n```kos-record\n{not json}\n```\n", encoding="utf-8")
            records, diagnostics = kw.load_records(root, ["docs"])
            self.assertEqual([item["record_id"] for item in records], ["KOS-T-1"])
            self.assertEqual(tokens(diagnostics), ["record_unreadable"])
            self.assertEqual(kw.exit_code_for(diagnostics), 2)
            _records, missing = kw.load_records(root, ["nope"])
            self.assertEqual(tokens(missing), ["record_unreadable"])


if __name__ == "__main__":
    unittest.main()

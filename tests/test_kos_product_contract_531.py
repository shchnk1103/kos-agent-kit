#!/usr/bin/env python3
"""KOS-KIT-MIGRATION-531 focused tests: product-contract adapter, N1-N12, fixtures.

No live state, no network, no simulator.  Temp dirs only.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
MODULE_PATH = KIT / "scripts" / "kos_product_contract.py"
FIXTURE_DIR = HERE / "fixtures" / "migration_531"


def load_module():
    spec = importlib.util.spec_from_file_location("kos_product_contract_531", MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PC = load_module()


def expect_refusal(testcase, reason, code, fn, *args, **kwargs):
    with testcase.assertRaises(PC.Refusal) as ctx:
        fn(*args, **kwargs)
    testcase.assertEqual(ctx.exception.reason, reason)
    testcase.assertEqual(ctx.exception.code, code)
    return ctx.exception


class OptInAndRootTests(unittest.TestCase):
    def test_capture_refuses_without_opt_in_and_creates_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            work = os.path.join(td, "work")
            out = os.path.join(td, "out")
            buf = io.StringIO()
            old = os.environ.pop(PC.OPT_IN_ENV, None)
            try:
                with redirect_stdout(buf):
                    rc = PC.main(["capture", "--product-scripts", os.path.join(td, "src"),
                                  "--out", out, "--work-dir", work])
            finally:
                if old is not None:
                    os.environ[PC.OPT_IN_ENV] = old
            self.assertEqual(rc, 2)
            self.assertEqual(json.loads(buf.getvalue())["reason"], "adapter_disabled")
            self.assertFalse(os.path.exists(work))
            self.assertFalse(os.path.exists(out))

    def test_wrong_opt_in_values_refused(self):
        for value in ("0", "true", "yes", "", "2"):
            expect_refusal(self, "adapter_disabled", 2, PC.guard_opt_in, {PC.OPT_IN_ENV: value})
        PC.guard_opt_in({PC.OPT_IN_ENV: "1"})

    def test_no_subcommand_refused(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = PC.main([])
        self.assertEqual(rc, 2)

    def test_wrong_root_relative_missing_parent_and_live(self):
        expect_refusal(self, "wrong_root", 12, PC.guard_explicit_root, "relative/path", "root")
        expect_refusal(self, "wrong_root", 12, PC.guard_explicit_root, "/nonexistent-531-root/x", "root")
        expect_refusal(self, "wrong_root", 12, PC.guard_explicit_root, "/tmp/../tmp", "root")
        for live in PC.FORBIDDEN_LIVE_ROOTS:
            expect_refusal(self, "wrong_root", 12, PC.guard_explicit_root, live, "root")

    def test_explicit_existing_root_returns_realpath(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(PC.guard_explicit_root(td, "root"), os.path.realpath(td))

    def test_capture_with_relative_root_after_opt_in_refuses(self):
        old = os.environ.get(PC.OPT_IN_ENV)
        os.environ[PC.OPT_IN_ENV] = "1"
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = PC.main(["capture", "--product-scripts", "relative", "--out", "/tmp/o",
                              "--work-dir", "/tmp/w"])
            self.assertEqual(rc, 12)
            self.assertEqual(json.loads(buf.getvalue())["reason"], "wrong_root")
        finally:
            if old is None:
                os.environ.pop(PC.OPT_IN_ENV, None)
            else:
                os.environ[PC.OPT_IN_ENV] = old


class NGuardTests(unittest.TestCase):
    def test_n2_missing_kit(self):
        with tempfile.TemporaryDirectory() as td:
            expect_refusal(self, "missing_kit", 13, PC.guard_missing_kit, td, ("kos_board.py",))
            Path(td, "kos_board.py").write_text("", encoding="utf-8")
            PC.guard_missing_kit(td, ("kos_board.py",))

    def test_n3_stale_revision(self):
        cur = {"revision": 3}
        expect_refusal(self, "stale_revision", 3, PC.guard_stale_revision, cur, 2)
        before = dict(cur)
        PC.guard_stale_revision(cur, 3)
        self.assertEqual(cur, before)

    def test_n4_forged_identity(self):
        cur = {"schema": 2, "state": "CLAIMED", "claimed_by": "Ada", "badge_claimed_by": "Ada"}
        expect_refusal(self, "forged_identity", 4, PC.guard_identity, cur, "Bea")
        expect_refusal(self, "forged_identity", 4, PC.guard_identity, cur, "Ada", "Bea")
        PC.guard_identity(cur, "Ada", "Ada")
        expect_refusal(self, "forged_identity", 4, PC.guard_identity,
                       {"schema": 2, "state": "CLAIMED", "claimed_by": None}, "Ada")

    def test_n5_digest_mismatch(self):
        expect_refusal(self, "digest_mismatch", 8, PC.guard_digest, "a" * 64, "b" * 64)
        expect_refusal(self, "digest_mismatch", 8, PC.guard_digest, "", "b" * 64)
        PC.guard_digest("a" * 64, "a" * 64)

    def test_n6_legacy_schema(self):
        self.assertEqual(PC.guard_legacy_schema({"schema": 2, "state": "CLAIMED"}),
                         "legacy_schema_read_only")
        self.assertEqual(PC.guard_legacy_schema(
            {"schema": 3, "state": "CLAIMED", "claimed_by": "Ada", "claim_id": "x"}), "schema3")
        self.assertEqual(PC.guard_legacy_schema(
            {"schema": 3, "state": "COMPLETED", "report_path": "r", "report_sha256": "s",
             "updated_by": "Ada"}), "schema3")
        expect_refusal(self, "legacy_schema", 14, PC.guard_legacy_schema,
                       {"schema": 3, "state": "CLAIMED", "claimed_by": "Ada"})
        expect_refusal(self, "legacy_schema", 14, PC.guard_legacy_schema,
                       {"schema": 3, "state": "COMPLETED", "report_path": "r"})
        expect_refusal(self, "legacy_schema", 14, PC.guard_legacy_schema, {"schema": 1, "state": "X"})

    def test_n7_duplicate_claim(self):
        rows = [["Ada", "工作中", "SYN-001"], ["Bea", "空闲", "", ""]]
        expect_refusal(self, "duplicate_claim", 10, PC.guard_duplicate_claim, rows, "SYN-001", "Bea")
        PC.guard_duplicate_claim(rows, "SYN-001", "Ada")
        PC.guard_duplicate_claim([["Ada", "空闲", "SYN-001"]], "SYN-001", "Bea")

    def test_n8_missing_frozen_inputs(self):
        with tempfile.TemporaryDirectory() as td:
            present = os.path.join(td, "pkg.md")
            Path(present).write_text("x", encoding="utf-8")
            expect_refusal(self, "missing_frozen_inputs", 15, PC.guard_frozen_inputs,
                           {"pkg": present, "params": os.path.join(td, "nope")})
            PC.guard_frozen_inputs({"pkg": present})

    def test_n9_same_dir_reuse(self):
        cur = {"state": "COMPLETED", "revision": 3, "report_sha256": "s" * 64}
        res = PC.guard_same_dir_reuse(cur, "mock-r2", "s" * 64)
        self.assertTrue(res["allowed"])
        self.assertEqual(res["next_revision"], 4)
        self.assertTrue(res["stale_report_rejected"])
        self.assertFalse(PC.guard_same_dir_reuse(cur, "mock-r2", "t" * 64)["stale_report_rejected"])
        expect_refusal(self, "same_dir_reuse_denied", 16, PC.guard_same_dir_reuse,
                       {"state": "CLAIMED", "revision": 2}, "mock-r2")

    def test_n10_interrupted_handoff(self):
        expect_refusal(self, "interrupted_handoff", 5, PC.guard_interrupted_handoff,
                       {"state": "CLAIMED"})
        PC.guard_interrupted_handoff({"state": "COMPLETED"})

    def test_n11_zero_exit_unsafe_preview_json(self):
        good = {"schema": "kos.close_preview.v2", "refusal_reasons": [], "unknowns": [],
                "cleanup_eligible": False, "deleted_bytes": 0, "deleted_count": 0}
        PC.guard_preview_json(good, 0)
        for patch in ({"refusal_reasons": ["no_independent_authority"]}, {"unknowns": ["x"]},
                      {"cleanup_eligible": True}, {"cleanup_eligible": None},
                      {"deleted_bytes": 1}, {"deleted_count": 2}):
            bad = dict(good)
            bad.update(patch)
            expect_refusal(self, "unsafe_preview_json", 16, PC.guard_preview_json, bad, 0)
        expect_refusal(self, "unsafe_preview_json", 16, PC.guard_preview_json, good, 1)
        expect_refusal(self, "unsafe_preview_json", 16, PC.guard_preview_json,
                       {"schema": "other"}, 0)

    def test_n12_review_misuse(self):
        for action in ("delete", "MOVE", "cleanup", "execute", "apply", "run"):
            expect_refusal(self, "review_misuse", 17, PC.guard_review_misuse, action)
        PC.guard_review_misuse("review")
        PC.guard_review_misuse("show", {"deletion_authorized": False, "application_candidates": []})
        expect_refusal(self, "review_misuse", 17, PC.guard_review_misuse,
                       "show", {"deletion_authorized": True})
        expect_refusal(self, "review_misuse", 17, PC.guard_review_misuse,
                       "show", {"application_candidates": ["x"]})


class NormalizationAndComparatorTests(unittest.TestCase):
    def test_normalize_only_documented_fields(self):
        roots = {"<WORK>": ["/private/work/x"], "<SCRIPTS>": ["/private/scripts"]}
        text = ("path /private/work/x/ws and /private/scripts/kos_board.py "
                "at 2026-12-30T08:45:01+08:00 on 2026-12-30 08:45 id "
                + "a" * 32 + " keep 1234abcd")
        out = PC.normalize_text(text, roots)
        self.assertIn("<WORK>/ws", out)
        self.assertIn("<SCRIPTS>/kos_board.py", out)
        self.assertIn("<ISO>", out)
        self.assertIn("<MIN>", out)
        self.assertIn("<CLAIM_ID>", out)
        self.assertIn("1234abcd", out)

    def _fixtures(self):
        out = {}
        for s in PC.SURFACES:
            doc = json.loads(Path(FIXTURE_DIR, s + ".json").read_text(encoding="utf-8"))
            out[s] = copy.deepcopy(doc["result"])
        return out

    def test_compare_equal_and_injected_mismatch(self):
        product = self._fixtures()
        kit = copy.deepcopy(product)
        set_seat(kit["seat"], {"ok": True, "reasons": [],
                  "checks": {"free_seats": ["Ada", "Bea", "Cy"], "board_claimants": [],
                             "require_free": 1, "pending_identities": []}})
        as_kit_block(kit)
        res = bound_compare(product, kit)
        self.assertTrue(res["equal"], res)
        self.assertEqual(res["divergences"], [])
        kit["current"]["commands"][3]["exit_code"] = 3
        res = bound_compare(product, kit)
        self.assertFalse(res["equal"])
        self.assertIn("current", res["divergences"])
        kit2 = copy.deepcopy(kit)
        kit2["handoff"] = {"error": "missing_kit_surface"}
        res = bound_compare(product, kit2)
        self.assertEqual(res["unavailable"], ["handoff"])
        self.assertFalse(res["equal"])

    def test_confined_child_can_write_inside_and_not_outside(self):
        if not os.path.exists("/usr/bin/sandbox-exec"):
            self.skipTest("sandbox-exec unavailable")
        with tempfile.TemporaryDirectory() as td:
            root = os.path.realpath(td)
            inside = os.path.join(root, "inside")
            outside = os.path.join(os.path.dirname(root), "migration-531-outside.txt")
            os.makedirs(inside)
            if os.path.exists(outside):
                os.unlink(outside)
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": inside, "TMPDIR": inside}
            ok = PC.run_confined(["/bin/echo", "ok"], cwd=root, env=env,
                                 write_roots=[root], timeout=20)
            self.assertEqual(ok["exit_code"], 0)
            bad = PC.run_confined(
                ["/bin/bash", "-c", f"echo x > {outside}"], cwd=root, env=env,
                write_roots=[root], timeout=20)
            self.assertNotEqual(bad["exit_code"], 0)
            self.assertFalse(os.path.exists(outside))
            w = PC.run_confined(
                ["/bin/bash", "-c", f"echo hi > {inside}/ok.txt"], cwd=root, env=env,
                write_roots=[root], timeout=20)
            self.assertEqual(w["exit_code"], 0)
            self.assertEqual(Path(inside, "ok.txt").read_text().strip(), "hi")


class FixtureTests(unittest.TestCase):
    def test_committed_fixtures_valid(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = PC.cmd_check(type("A", (), {"fixture": str(FIXTURE_DIR)})())
        self.assertEqual(rc, 0, buf.getvalue())
        doc = json.loads(buf.getvalue())
        self.assertEqual(doc["surfaces"], list(PC.SURFACES))

    def test_fixture_contents_cover_lifecycle_surfaces(self):
        board = json.loads((FIXTURE_DIR / "board.json").read_text(encoding="utf-8"))
        labels = [c["label"] for c in board["result"]["commands"]]
        self.assertEqual(labels, ["show_initial", "claim", "show_claimed", "release", "show_released"])
        self.assertIn("CLAIMED: Ada", board["result"]["commands"][1]["normalized_stdout"])
        current = json.loads((FIXTURE_DIR / "current.json").read_text(encoding="utf-8"))
        cur_labels = [c["label"] for c in current["result"]["commands"]]
        self.assertIn("dispatch_initial", cur_labels)
        self.assertIn("complete", cur_labels)
        self.assertIn("dispatch_continuation", cur_labels)
        lint = json.loads((FIXTURE_DIR / "report_lint.json").read_text(encoding="utf-8"))
        self.assertEqual([c["exit_code"] for c in lint["result"]["commands"]], [0, 1])
        self.assertIn("R4_BADGE_RELEASE_LINE_MISSING",
                      lint["result"]["commands"][1]["normalized_stdout"])

    def test_tampered_fixture_fails_check(self):
        with tempfile.TemporaryDirectory() as td:
            dst = os.path.join(td, "fix")
            shutil.copytree(FIXTURE_DIR, dst)
            p = Path(dst, "seat.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            doc["schema"] = "tampered"
            p.write_text(json.dumps(doc), encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = PC.cmd_check(type("A", (), {"fixture": sqlite_free_abs(dst)})())
            self.assertEqual(rc, 1)
            self.assertTrue(any("seat.json: bad schema" in e for e in json.loads(buf.getvalue())["errors"]))

    def test_fixtures_contain_no_absolute_machine_paths(self):
        paths = list(FIXTURE_DIR.glob("*.json")) + list((FIXTURE_DIR / "raw").rglob("*"))
        for path in paths:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("/Users/", text, str(path))
            self.assertNotIn("/private/", text, str(path))
            self.assertTrue((FIXTURE_DIR / "manifest.json").is_file())
        self.assertEqual(len(list((FIXTURE_DIR / "raw").rglob("*.stdout"))),
                         sum(len(PC.REQUIRED_COMMANDS[s]) for s in PC.SURFACES))


def sqlite_free_abs(path: str) -> str:
    return os.path.realpath(os.path.abspath(path))




class R4ContainmentAndEvidenceTests(unittest.TestCase):
    def test_synthetic_forbidden_root_descendants_symlinks_traversal(self):
        with tempfile.TemporaryDirectory() as td:
            live = os.path.join(td, "live")
            os.makedirs(os.path.join(live, "sub"))
            os.makedirs(os.path.join(td, "live-sibling"))
            alias = os.path.join(td, "alias")
            os.symlink(live, alias)
            old = PC.FORBIDDEN_LIVE_ROOTS
            PC.FORBIDDEN_LIVE_ROOTS = (live,)
            try:
                for bad in (live, os.path.join(live, "sub"), alias,
                            os.path.join(alias, "sub"), live + "/../live/sub"):
                    with self.assertRaises(PC.Refusal):
                        PC.guard_explicit_root(bad, "root")
                self.assertEqual(PC.guard_explicit_root(os.path.join(td, "live-sibling"), "root"),
                                 os.path.realpath(os.path.join(td, "live-sibling")))
                with self.assertRaises(PC.Refusal):
                    PC.guard_explicit_root("relative/path", "root")
                with self.assertRaises(PC.Refusal):
                    PC.guard_fresh_destination(os.path.join(live, "fresh"), "out")
            finally:
                PC.FORBIDDEN_LIVE_ROOTS = old

    def test_fresh_destination_and_layout_and_sentinel_untouched(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "out")
            os.makedirs(out)
            sentinel = os.path.join(out, "sentinel")
            Path(sentinel).write_text("keep", encoding="utf-8")
            with self.assertRaises(PC.Refusal):
                PC.guard_fresh_destination(out, "out")
            self.assertEqual(Path(sentinel).read_text(encoding="utf-8"), "keep")
            a = os.path.join(td, "a")
            os.makedirs(os.path.join(a, "b"))
            with self.assertRaises(PC.Refusal):
                PC.guard_isolated_layout({"a": a, "b": os.path.join(a, "b")})
            fresh = os.path.join(td, "fresh")
            self.assertEqual(PC.guard_fresh_destination(fresh, "out"), os.path.realpath(fresh))

    def test_entrypoint_blocks_synthetic_forbidden_root_before_side_effects(self):
        with tempfile.TemporaryDirectory() as td:
            live = os.path.join(td, "live")
            os.makedirs(live)
            sentinel = os.path.join(live, "sentinel")
            Path(sentinel).write_text("keep", encoding="utf-8")
            old = PC.FORBIDDEN_LIVE_ROOTS
            PC.FORBIDDEN_LIVE_ROOTS = (live,)
            env = {"KOS_KIT_PRODUCT_CONTRACT": "1"}
            try:
                with mock.patch.dict(os.environ, env, clear=False):
                    args = argparse.Namespace(product_scripts=live,
                                              out=os.path.join(td, "out"),
                                              work_dir=os.path.join(td, "work"))
                    with self.assertRaises(PC.Refusal):
                        PC.cmd_capture(args)
            finally:
                PC.FORBIDDEN_LIVE_ROOTS = old
            self.assertEqual(Path(sentinel).read_text(encoding="utf-8"), "keep")
            self.assertFalse(os.path.exists(os.path.join(td, "out")))
            self.assertFalse(os.path.exists(os.path.join(td, "work")))

    def test_check_rejects_garbage_tamper_swap_missing_and_unexecuted(self):
        def run_check(dst):
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = PC.cmd_check(type("A", (), {"fixture": os.path.abspath(dst)})())
            return rc, json.loads(buf.getvalue())
        with tempfile.TemporaryDirectory() as td:
            src = FIXTURE_DIR
            # garbage result
            dst = os.path.join(td, "garbage")
            shutil.copytree(src, dst)
            p = Path(dst, "seat.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            doc["result"] = "garbage"
            p.write_text(json.dumps(doc), encoding="utf-8")
            rc, out = run_check(dst)
            self.assertEqual(rc, 1); self.assertEqual(out["status"], "invalid")
            # swapped receipts
            dst = os.path.join(td, "swap")
            shutil.copytree(src, dst)
            a = Path(dst, "board.json").read_text(encoding="utf-8")
            b = Path(dst, "seat.json").read_text(encoding="utf-8")
            Path(dst, "board.json").write_text(b, encoding="utf-8")
            Path(dst, "seat.json").write_text(a, encoding="utf-8")
            rc, out = run_check(dst)
            self.assertEqual(rc, 1)
            # missing
            dst = os.path.join(td, "missing")
            shutil.copytree(src, dst)
            os.remove(os.path.join(dst, "block.json"))
            rc, out = run_check(dst)
            self.assertEqual(rc, 1)
            # unexecuted
            dst = os.path.join(td, "unexec")
            shutil.copytree(src, dst)
            p = Path(dst, "seat.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            doc["result"]["commands"][0]["executed"] = False
            p.write_text(json.dumps(doc), encoding="utf-8")
            rc, out = run_check(dst)
            self.assertEqual(rc, 1)
            # valid still passes
            rc, out = run_check(src)
            self.assertEqual(rc, 0); self.assertEqual(out["status"], "ok")

    def test_traversal_raw_files_rejected_even_with_matching_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            dst = os.path.join(td, "fix")
            shutil.copytree(FIXTURE_DIR, dst)
            p = Path(dst, "seat.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            doc["result"]["commands"][0]["raw_files"] = ["raw/../escape.stdout", "raw/x.stderr"]
            data = (json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
            p.write_bytes(data)
            manifest = json.loads(Path(dst, "manifest.json").read_text(encoding="utf-8"))
            manifest["fixtures"]["seat.json"]["sha256"] = hashlib.sha256(data).hexdigest()
            manifest["fixtures"]["seat.json"]["commands"][0]["normalized_stdout_sha256"] = \
                doc["result"]["commands"][0]["normalized_stdout_sha256"]
            mdata = (json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
            Path(dst, "manifest.json").write_bytes(mdata)
            rep = PC.validate_fixture_dir(dst, manifest_sha256=hashlib.sha256(mdata).hexdigest())
            self.assertEqual(rep["status"], "invalid")
            self.assertTrue(any("raw_files invalid" in e for e in rep["errors"]))


def refresh_command_hashes(rec):
    for c in rec.get("commands", []):
        hout = hashlib.sha256(c["normalized_stdout"].encode("utf-8")).hexdigest()
        herr = hashlib.sha256(c.get("normalized_stderr", "").encode("utf-8")).hexdigest()
        c["normalized_stdout_sha256"] = hout
        c["normalized_stderr_sha256"] = herr
        raw = c.get("raw")
        if isinstance(raw, dict):
            raw["normalized_stdout_sha256"] = hout
            raw["normalized_stderr_sha256"] = herr
    return rec


def set_seat(rec, doc):
    for c in rec["commands"]:
        if c["label"] == "seat_json":
            c["normalized_stdout"] = json.dumps(doc, sort_keys=True)
            c["normalized_stdout_sha256"] = hashlib.sha256(
                c["normalized_stdout"].encode("utf-8")).hexdigest()
    refresh_command_hashes(rec)


def materialize(records, root):
    """Write normalized raw stdout/stderr so records can be source-bound."""
    for name, rec in records.items():
        if not isinstance(rec, dict) or not isinstance(rec.get("commands"), list):
            continue
        rdir = Path(root, "raw", name)
        rdir.mkdir(parents=True, exist_ok=True)
        for c in rec["commands"]:
            if not isinstance(c, dict) or not isinstance(c.get("label"), str):
                continue
            for key, ext in (("normalized_stdout", "stdout"),
                             ("normalized_stderr", "stderr")):
                value = c.get(key)
                if isinstance(value, str):
                    Path(rdir, c["label"] + "." + ext).write_bytes(value.encode("utf-8"))
    return root


def as_kit_block(records):
    """Give a copied product block record the kit block argv marker."""
    for c in records.get("block", {}).get("commands", []):
        argv = c.get("argv")
        if argv is None and isinstance(c.get("raw"), dict):
            argv = c["raw"].get("argv")
        if isinstance(argv, list) and argv and "--build-intent" not in argv:
            argv = argv + ["--build-intent", "none"]
            c["argv"] = list(argv)
            if isinstance(c.get("raw"), dict):
                c["raw"]["argv"] = list(argv)
    return records


def bound_compare(product, kit):
    with tempfile.TemporaryDirectory() as td:
        pdir = materialize(product, os.path.join(td, "product"))
        kdir = materialize(kit, os.path.join(td, "kit"))
        return PC.compare_surfaces(product, kit, product_source=pdir, kit_source=kdir)


def bound_eval(surface, side, rec):
    with tempfile.TemporaryDirectory() as td:
        src = materialize({surface: rec}, td)
        return PC.evaluate_surface(surface, side, rec, source_root=src)


class R4SemanticComparatorTests(unittest.TestCase):
    def _pair(self):
        product = {}
        for s in PC.SURFACES:
            doc = json.loads(Path(FIXTURE_DIR, s + ".json").read_text(encoding="utf-8"))
            product[s] = copy.deepcopy(doc["result"])
        kit = copy.deepcopy(product)
        pdoc = json.loads(product["seat"]["commands"][0]["normalized_stdout"])
        kitdoc = {"ok": True, "reasons": [],
                  "checks": {"free_seats": ["Ada", "Bea", "Cy"], "board_claimants": [],
                             "require_free": 1, "pending_identities": []}}
        set_seat(kit["seat"], kitdoc)
        as_kit_block(kit)
        return product, kit, pdoc

    def _set_cmd(self, rec, label, doc):
        for c in rec["commands"]:
            if c["label"] == label:
                c["normalized_stdout"] = json.dumps(doc, sort_keys=True)
                c["normalized_stdout_sha256"] = hashlib.sha256(
                    c["normalized_stdout"].encode("utf-8")).hexdigest()
        refresh_command_hashes(rec)

    def test_seat_equivalent_reordered_and_mutations(self):
        product, kit, pdoc = self._pair()
        # other surfaces need product-vs-product; kit handoff absent
        kit["handoff"] = {"error": "missing_kit_surface"}
        res = bound_compare(product, kit)
        self.assertEqual(res["surfaces"]["seat"]["classification"], "format_difference")
        self.assertTrue(res["surfaces"]["seat"]["semantic_equal"])
        reordered = dict(reversed(list(json.loads(
            kit["seat"]["commands"][0]["normalized_stdout"]).items())))
        self._set_cmd(kit["seat"], "seat_json", reordered)
        res = bound_compare(product, kit)
        self.assertTrue(res["surfaces"]["seat"]["semantic_equal"])
        # same count, different member -> gap
        kit2 = copy.deepcopy(kit)
        self._set_cmd(kit2["seat"], "seat_json",
                      {"ok": True, "reasons": [],
                       "checks": {"free_seats": ["Ada", "Bea", "Dee"], "board_claimants": []}})
        res = bound_compare(product, kit2)
        self.assertEqual(res["surfaces"]["seat"]["classification"], "semantic_gap")
        # product threshold change: kit exposes no policy, so it is explicitly
        # marked unobservable instead of being inferred equal via a default
        p2 = copy.deepcopy(pdoc); p2["require_free"] = 2
        prod2 = copy.deepcopy(product); self._set_cmd(prod2["seat"], "seat_json", p2)
        kit_nopolicy = copy.deepcopy(kit)
        kit_nopolicy["seat"]["commands"][0]["normalized_stdout"] = json.dumps(
            {"ok": True, "reasons": [],
             "checks": {"free_seats": ["Ada", "Bea", "Cy"], "board_claimants": []}},
            sort_keys=True)
        refresh_command_hashes(kit_nopolicy["seat"])
        seat2 = bound_compare(prod2, kit_nopolicy)["surfaces"]["seat"]
        self.assertEqual(seat2["classification"], "unknown_policy")
        self.assertIn("require_free", seat2["policy_unobservable"]["product_only"])
        # pending mutation
        p3 = copy.deepcopy(pdoc); p3["workers"][0]["pending"] = True
        prod3 = copy.deepcopy(product); self._set_cmd(prod3["seat"], "seat_json", p3)
        self.assertEqual(bound_compare(prod3, kit)["surfaces"]["seat"]["classification"],
                         "semantic_gap")
        # badge mutation
        p4 = copy.deepcopy(pdoc); p4["workers"][0]["badge"] = "工作中"
        prod4 = copy.deepcopy(product); self._set_cmd(prod4["seat"], "seat_json", p4)
        self.assertEqual(bound_compare(prod4, kit)["surfaces"]["seat"]["classification"],
                         "semantic_gap")
        # decision mutation
        kit5 = copy.deepcopy(kit)
        self._set_cmd(kit5["seat"], "seat_json",
                      {"ok": False, "reasons": ["no_free_seat"],
                       "checks": {"free_seats": ["Ada", "Bea", "Cy"], "board_claimants": []}})
        self.assertEqual(bound_compare(product, kit5)["surfaces"]["seat"]["classification"],
                         "semantic_gap")
        # reasons mutation
        kit6 = copy.deepcopy(kit)
        self._set_cmd(kit6["seat"], "seat_json",
                      {"ok": True, "reasons": ["unexpected"],
                       "checks": {"free_seats": ["Ada", "Bea", "Cy"], "board_claimants": []}})
        self.assertEqual(bound_compare(product, kit6)["surfaces"]["seat"]["classification"],
                         "semantic_gap")

    def test_absent_malformed_empty_unexecuted_never_equal(self):
        product, kit, _ = self._pair()
        res = PC.compare_surfaces({}, {})
        self.assertFalse(res["equal"])
        self.assertEqual(res["status"], "invalid")
        bad = copy.deepcopy(kit)
        bad["seat"] = {"commands": [], "state_after": {}}
        res = bound_compare(product, bad)
        self.assertEqual(res["surfaces"]["seat"]["classification"], "invalid")
        bad = copy.deepcopy(kit)
        bad["seat"]["commands"][0]["normalized_stdout"] = "not-json"
        bad["seat"]["commands"][0]["normalized_stdout_sha256"] = hashlib.sha256(
            b"not-json").hexdigest()
        res = bound_compare(product, bad)
        self.assertEqual(res["surfaces"]["seat"]["classification"], "invalid")
        bad = copy.deepcopy(kit)
        bad["seat"]["commands"][0]["executed"] = False
        res = bound_compare(product, bad)
        self.assertEqual(res["surfaces"]["seat"]["classification"], "invalid")
        bad = copy.deepcopy(kit)
        bad["seat"] = {"error": "missing_kit_surface"}
        res = bound_compare(product, bad)
        self.assertFalse(res["equal"])


class R6SeatPolicyTests(unittest.TestCase):
    def _records(self):
        out = {}
        for name in PC.SURFACES:
            doc = json.loads(Path(FIXTURE_DIR, name + ".json").read_text(encoding="utf-8"))
            out[name] = copy.deepcopy(doc["result"])
        return out

    def _seat_doc(self, rec, doc):
        set_seat(rec, doc)
        return json.loads(rec["commands"][0]["normalized_stdout"])

    def _ev(self, side, doc, exit_code=0):
        rec = {"commands": [{"label": "seat_json", "exit_code": exit_code,
                             "timed_out": False, "executed": True,
                             "normalized_stdout": json.dumps(doc, sort_keys=True),
                             "normalized_stderr": "",
                             "argv": ["-B", "kos-seat-preflight.py", "--json"],
                             "raw": {"argv": ["-B", "kos-seat-preflight.py", "--json"],
                                     "exit_code": exit_code,
                                     "timed_out": False, "executed": True,
                                     "raw_files": ["raw/seat/seat_json.stdout",
                                                   "raw/seat/seat_json.stderr"],
                                     "normalized_stdout_sha256": "",
                                     "normalized_stderr_sha256": ""},
                             "raw_files": ["raw/seat/seat_json.stdout",
                                           "raw/seat/seat_json.stderr"]}],
               "state_after": {"state/x": {"mode": "0o644", "sha256_normalized": "a" * 64}}}
        return bound_eval("seat", side, refresh_command_hashes(rec))

    def _base_docs(self):
        prod = {"free": 3, "total": 3, "require_free": 1, "workers": [
            {"name": n, "role": "Executor（代码）", "free": True, "pending": False,
             "badge": "空闲", "task": "", "queue_task": ""} for n in ("Ada", "Bea", "Cy")]}
        kit = {"ok": True, "reasons": [], "checks": {
            "free_seats": ["Ada", "Bea", "Cy"], "board_claimants": [],
            "require_free": 1, "pending_identities": [],
            "work_dir": "<W>", "task_id": "SYN-002", "role": "Executor（代码）",
            "current_state": None, "terminal_reports": []}}
        return prod, kit

    def test_probe_positive_neighbors_equal_and_policy_unobservable(self):
        prod, kit = self._base_docs()
        pv = self._ev("product", prod)
        kv = self._ev("kit", kit)
        self.assertTrue(pv["canonical"] == kv["canonical"])
        self.assertIn("require_free", pv["canonical"]["policy"])
        self.assertEqual(kv["canonical"]["policy"], pv["canonical"]["policy"])
        # pending product worker is not a free-seat false gap
        p = copy.deepcopy(prod)
        p["workers"][0].update({"free": False, "pending": True, "badge": "已预占"})
        p["free"] = 2
        k = copy.deepcopy(kit)
        k["checks"]["free_seats"] = ["Bea", "Cy"]
        k["checks"]["pending_identities"] = ["Ada"]
        self.assertTrue(self._ev("product", p)["canonical"] == self._ev("kit", k)["canonical"])
        # busy board claimant vs product working badge
        p = copy.deepcopy(prod)
        p["workers"][0].update({"free": False, "badge": "工作中", "task": "SYN-009"})
        p["free"] = 2
        k = copy.deepcopy(kit)
        k["checks"]["free_seats"] = ["Bea", "Cy"]
        k["checks"]["board_claimants"] = ["Ada"]
        self.assertTrue(self._ev("product", p)["canonical"] == self._ev("kit", k)["canonical"])

    def test_probe_mutations_differ_or_are_unobservable(self):
        prod, kit = self._base_docs()
        # same count, member replaced
        k = copy.deepcopy(kit)
        k["checks"]["free_seats"] = ["Ada", "Bea", "Dee"]
        self.assertFalse(self._ev("product", prod)["canonical"] == self._ev("kit", k)["canonical"])
        # kit extra require_free conflicts with product threshold
        k = copy.deepcopy(kit)
        k["require_free"] = 2
        k["checks"]["require_free"] = 2
        self.assertFalse(self._ev("product", prod)["canonical"] == self._ev("kit", k)["canonical"])
        # refusal reason wording is not a semantic gap; busy set aligns
        p = {"free": 0, "total": 3, "require_free": 1, "workers": [
            {"name": n, "role": "Executor（代码）", "free": False, "pending": False,
             "badge": "工作中", "task": "SYN-009", "queue_task": ""}
            for n in ("Ada", "Bea", "Cy")]}
        k = {"ok": False, "reasons": ["no free seat for role 'Executor（代码）' in <W>"],
             "checks": {"free_seats": [], "board_claimants": ["Ada", "Bea", "Cy"],
                        "require_free": 1, "pending_identities": []}}
        pv = self._ev("product", p, 2)
        kv = self._ev("kit", k, 1)
        self.assertTrue(pv["canonical"] == kv["canonical"])
        # contradictory pending+free is refused by product canonical
        p = copy.deepcopy(prod)
        p["workers"][0]["pending"] = True
        self.assertFalse(self._ev("product", p)["canonical"] == self._ev("kit", kit)["canonical"])


class R6EvidenceIntegrityTests(unittest.TestCase):
    def _copy(self, td, name):
        dst = os.path.join(td, name)
        shutil.copytree(FIXTURE_DIR, dst)
        return dst

    def _deep(self, dst, rebuild=False):
        if rebuild:
            manifest = PC.build_manifest(dst)
            mdata = (json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
            Path(dst, "manifest.json").write_bytes(mdata)
        actual = hashlib.sha256(Path(dst, "manifest.json").read_bytes()).hexdigest()
        return PC.validate_fixture_dir(dst, manifest_sha256=actual)

    def test_deep_validation_rejects_garbage_and_forged_metadata_after_rebuild(self):
        with tempfile.TemporaryDirectory() as td:
            dst = self._copy(td, "garbage")
            p = Path(dst, "seat.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            doc["result"]["garbage"] = True
            p.write_text(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                         encoding="utf-8")
            rep = self._deep(dst, rebuild=True)
            self.assertEqual(rep["status"], "invalid")
            self.assertTrue(any("result keys mismatch" in e for e in rep["errors"]))

            dst = self._copy(td, "forged")
            p = Path(dst, "seat.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            doc["result"]["commands"][0]["raw"].update(
                {"argv": ["forged"], "exit_code": 999, "executed": False})
            p.write_text(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                         encoding="utf-8")
            rep = self._deep(dst, rebuild=True)
            self.assertEqual(rep["status"], "invalid")
            self.assertTrue(any("raw.argv mismatch" in e for e in rep["errors"]))
            self.assertTrue(any("raw.exit_code mismatch" in e for e in rep["errors"]))

    def test_deep_validation_rejects_missing_raw_files_and_tampered_raw_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            dst = self._copy(td, "missingraw")
            p = Path(dst, "seat.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            doc["result"]["commands"][0]["raw_files"] = [
                "raw/seat/seat_json.nonexistent1", "raw/seat/seat_json.nonexistent2"]
            p.write_text(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                         encoding="utf-8")
            rep = self._deep(dst, rebuild=True)
            self.assertEqual(rep["status"], "invalid")
            self.assertTrue(any("raw_files invalid" in e for e in rep["errors"]))

            dst = self._copy(td, "tamperraw")
            rp = Path(dst, "raw", "seat", "seat_json.stdout")
            rp.write_text(rp.read_text(encoding="utf-8") + "tampered", encoding="utf-8")
            rep = self._deep(dst)
            self.assertEqual(rep["status"], "invalid")
            self.assertTrue(any("raw file hash mismatch" in e for e in rep["errors"]))

            dst = self._copy(td, "swapraw")
            p = Path(dst, "current.json")
            doc = json.loads(p.read_text(encoding="utf-8"))
            cmds = doc["result"]["commands"]
            cmds[0]["raw"], cmds[1]["raw"] = cmds[1]["raw"], cmds[0]["raw"]
            p.write_text(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                         encoding="utf-8")
            rep = self._deep(dst, rebuild=True)
            self.assertEqual(rep["status"], "invalid")
            self.assertTrue(any("raw.raw_files mismatch" in e for e in rep["errors"]))

    def test_comparator_rejects_stripped_proof_and_duplicate_keys(self):
        records = {}
        for name in PC.SURFACES:
            doc = json.loads(Path(FIXTURE_DIR, name + ".json").read_text(encoding="utf-8"))
            records[name] = copy.deepcopy(doc["result"])
        product = copy.deepcopy(records)
        kit = copy.deepcopy(records)
        kit["handoff"] = {"error": "missing_kit_surface"}
        pdoc = json.loads(product["seat"]["commands"][0]["normalized_stdout"])
        kdoc = {"ok": True, "reasons": [], "checks": {
            "free_seats": ["Ada", "Bea", "Cy"], "board_claimants": []}}
        set_seat(kit["seat"], kdoc)
        for side in (product, kit):
            c = side["seat"]["commands"][0]
            c.pop("raw_files", None)
            c["raw"]["argv"] = ["forged"]
            c["raw"]["exit_code"] = 999
            c["raw"]["executed"] = False
        res = bound_compare(product, kit)
        self.assertEqual(res["surfaces"]["seat"]["classification"], "invalid")
        # duplicate JSON keys in seat output are rejected by strict parse
        dup_p = json.dumps(pdoc, sort_keys=True).replace('"free": 3,', '"free": 999, "free": 3,', 1)
        dup_k = json.dumps(kdoc, sort_keys=True).replace('"ok": true,', '"ok": false, "ok": true,', 1)
        p2 = copy.deepcopy(records)
        k2 = copy.deepcopy(records)
        k2["handoff"] = {"error": "missing_kit_surface"}
        set_seat(k2["seat"], kdoc)
        for rec, dup in ((p2["seat"], dup_p), (k2["seat"], dup_k)):
            rec["commands"][0]["normalized_stdout"] = dup
            refresh_command_hashes(rec)
        res2 = bound_compare(p2, k2)
        self.assertEqual(res2["surfaces"]["seat"]["classification"], "invalid")


class R6BlockHarnessTests(unittest.TestCase):
    def _tree(self, td):
        root = os.path.join(td, "block-tree")
        t = PC.build_tree(root, "kit", str(KIT / "scripts"), td)
        t["surface"] = "block"
        return t

    def test_block_surface_valid_reaches_target_and_invalid_role_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            t = self._tree(td)
            cmds = PC._surface_block(t, product=False)
            by_label = {c["label"]: c for c in cmds}
            valid = by_label["block"]
            self.assertEqual(valid["exit_code"], 0)
            self.assertIn("block.txt", valid.get("artifacts", {}))
            self.assertTrue(valid["artifacts"]["block.txt"].strip())
            cur = Path(t["task_dir"], "CURRENT.json")
            self.assertTrue(cur.is_file())
            cur_doc = json.loads(cur.read_text(encoding="utf-8"))
            self.assertEqual(cur_doc.get("role"), "Executor（代码）")
            self.assertEqual(cur_doc.get("updated_by"), "Pax")
            invalid = by_label["invalid_role_refused"]
            self.assertEqual(invalid["exit_code"], 2)
            self.assertEqual(invalid.get("artifacts", {}), {})
            self.assertIn("STOPPED", invalid["normalized_stderr"])
            snap = PC._tree_snapshot(t)
            ev = bound_eval("block", "kit", {"commands": cmds, "state_after": snap})
            self.assertTrue(ev["valid"], ev["problems"])
            # a harness exit 2 on the valid command is invalid evidence, not a gap
            bad = copy.deepcopy(cmds)
            bad[0]["exit_code"] = 2
            bad[0]["raw"]["exit_code"] = 2
            bad[0]["normalized_stdout"] = ""
            bad[0]["normalized_stderr"] = "O41 CURRENT.json 更新缺少必要参数"
            bad[0].pop("artifacts", None)
            refresh_command_hashes(bad[0])
            rec = {"commands": [bad[0]], "state_after": snap}
            ev2 = bound_eval("block", "kit", rec)
            self.assertFalse(ev2["valid"])
            self.assertTrue(any("harness/unexpected exit" in p for p in ev2["problems"]))


class R8SeatPolicyPositiveTests(unittest.TestCase):
    def _prod(self):
        doc = json.loads(Path(FIXTURE_DIR, "seat.json").read_text(encoding="utf-8"))
        return doc["result"]

    def _kit(self, policy=True):
        checks = {"free_seats": ["Ada", "Bea", "Cy"], "board_claimants": []}
        if policy:
            checks.update({"require_free": 1, "pending_identities": []})
        return {"commands": [{"label": "seat_json", "exit_code": 0,
                              "timed_out": False, "executed": True,
                              "normalized_stdout": json.dumps(
                                  {"ok": True, "reasons": [], "checks": checks},
                                  sort_keys=True),
                              "normalized_stderr": "",
                              "argv": ["-B", "kos-seat-preflight.py", "--json"],
                              "raw": {"argv": ["-B", "kos-seat-preflight.py", "--json"],
                                      "exit_code": 0,
                                      "timed_out": False, "executed": True,
                                      "raw_files": ["raw/seat/seat_json.stdout",
                                                    "raw/seat/seat_json.stderr"],
                                      "normalized_stdout_sha256": "",
                                      "normalized_stderr_sha256": ""},
                              "raw_files": ["raw/seat/seat_json.stdout",
                                            "raw/seat/seat_json.stderr"]}],
                "state_after": {"state/x": {"mode": "0o644", "sha256_normalized": "a" * 64}}}

    def _canon(self, side, rec):
        ev = bound_eval("seat", side, refresh_command_hashes(rec))
        self.assertTrue(ev["valid"], ev["problems"])
        return ev["canonical"]

    def test_matching_policy_is_equal_and_missing_policy_is_never_equal(self):
        p = self._canon("product", self._prod())
        k = self._canon("kit", self._kit(True))
        self.assertEqual(p, k)
        self.assertFalse(p.policy_missing)
        self.assertFalse(k.policy_missing)
        # the product seat schema requires require_free/workers, so dropping it
        # makes the record invalid (malformed), never equal
        rec = self._prod()
        doc = json.loads(rec["commands"][0]["normalized_stdout"])
        doc.pop("require_free")
        rec["commands"][0]["normalized_stdout"] = json.dumps(doc, sort_keys=True)
        ev = bound_eval("seat", "product", refresh_command_hashes(rec))
        self.assertFalse(ev["valid"])
        # kit policy keys are optional: dropping either key is unknown, never equal
        for mutate in ("require_free", "pending_identities"):
            rec = self._kit(True)
            doc = json.loads(rec["commands"][0]["normalized_stdout"])
            doc["checks"].pop(mutate)
            rec["commands"][0]["normalized_stdout"] = json.dumps(doc, sort_keys=True)
            canon = self._canon("kit", rec)
            self.assertTrue(canon.policy_missing, mutate)
            self.assertNotEqual(canon, self._canon("product", self._prod()))

    def test_threshold_change_is_gap_even_when_allow_unchanged(self):
        prod = self._prod()
        doc = json.loads(prod["commands"][0]["normalized_stdout"])
        doc["require_free"] = 2
        prod["commands"][0]["normalized_stdout"] = json.dumps(doc, sort_keys=True)
        p = self._canon("product", prod)
        k = self._canon("kit", self._kit(True))
        self.assertEqual(p._shared(), k._shared())  # same allow decision and identities
        self.assertNotEqual(p, k)
        obs = PC.seat_policy_observation(p, k)
        self.assertTrue(obs["observed_conflicts"])

    def test_equal_threshold_without_pending_is_unknown(self):
        prod = self._prod()
        p = self._canon("product", prod)
        k = self._canon("kit", self._kit(True))
        self.assertEqual(p._shared(), k._shared())
        self.assertFalse(PC.seat_policy_observation(p, k)["observed_conflicts"])
        k_nopending = self._canon("kit", self._kit(False))
        obs = PC.seat_policy_observation(p, k_nopending)
        self.assertIn("require_free", obs["kit_missing"])
        self.assertIn("pending_identities", obs["kit_missing"])


class R8SourceBoundEvidenceTests(unittest.TestCase):
    def _records(self):
        out = {}
        for name in PC.SURFACES:
            doc = json.loads(Path(FIXTURE_DIR, name + ".json").read_text(encoding="utf-8"))
            out[name] = copy.deepcopy(doc["result"])
        return out

    def _kit_with_policy(self, records):
        kit = copy.deepcopy(records)
        kit["handoff"] = {"error": "missing_kit_surface"}
        doc = json.loads(records["seat"]["commands"][0]["normalized_stdout"])
        set_seat(kit["seat"], {"ok": True, "reasons": [], "checks": {
            "free_seats": sorted(w["name"] for w in doc["workers"]),
            "board_claimants": [], "require_free": doc["require_free"],
            "pending_identities": []}})
        as_kit_block(kit)
        return kit

    def test_public_comparator_accepts_valid_source_and_rejects_tampered_source(self):
        prod = self._records()
        kit = self._kit_with_policy(prod)
        with tempfile.TemporaryDirectory() as td:
            pdir = os.path.join(td, "prod")
            shutil.copytree(FIXTURE_DIR, pdir)
            kdir = materialize(kit, os.path.join(td, "kit"))
            res = PC.compare_surfaces(prod, kit, product_source=pdir, kit_source=kdir)
            self.assertNotEqual(res["status"], "invalid", res)
            self.assertFalse(res.get("source_errors"))
            # missing raw file on disk under the public API
            missing = os.path.join(td, "missing")
            shutil.copytree(FIXTURE_DIR, missing)
            os.unlink(os.path.join(missing, "raw", "seat", "seat_json.stdout"))
            res = PC.compare_surfaces(prod, kit, product_source=missing, kit_source=kdir)
            self.assertEqual(res["status"], "invalid")
            self.assertIn("product", res["source_errors"])
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = PC.cmd_check(type("A", (), {"fixture": sqlite_free_abs(missing)})())
            self.assertEqual(rc, 1)
            # swapped raw bytes on disk
            swapped = os.path.join(td, "swapped")
            shutil.copytree(FIXTURE_DIR, swapped)
            a = os.path.join(swapped, "raw", "seat", "seat_json.stdout")
            b = os.path.join(swapped, "raw", "seat", "seat_json.stderr")
            raw_a, raw_b = Path(a).read_bytes(), Path(b).read_bytes()
            Path(a).write_bytes(raw_b)
            Path(b).write_bytes(raw_a)
            res = PC.compare_surfaces(prod, kit, product_source=swapped, kit_source=kdir)
            self.assertEqual(res["status"], "invalid")

    def test_public_comparator_rejects_extra_command(self):
        prod = self._records()
        kit = self._kit_with_policy(prod)
        for side in (prod, kit):
            cmds = side["current"]["commands"]
            extra = copy.deepcopy(cmds[0])
            extra["label"] = "extra_command"
            cmds.append(extra)
            refresh_command_hashes(side["current"])
        with tempfile.TemporaryDirectory() as td:
            pdir = materialize(prod, os.path.join(td, "product"))
            kdir = materialize(kit, os.path.join(td, "kit"))
            res = PC.compare_surfaces(prod, kit, product_source=pdir, kit_source=kdir)
        self.assertEqual(res["surfaces"]["current"]["classification"], "invalid")
        self.assertTrue(any("command set mismatch" in str(p)
                            for p in res["surfaces"]["current"]["detail"]["kit"]))


class R10FailClosedTests(unittest.TestCase):
    def _pair(self):
        product = {}
        for s in PC.SURFACES:
            doc = json.loads(Path(FIXTURE_DIR, s + ".json").read_text(encoding="utf-8"))
            product[s] = copy.deepcopy(doc["result"])
        kit = copy.deepcopy(product)
        set_seat(kit["seat"], {"ok": True, "reasons": [], "checks": {
            "free_seats": ["Ada", "Bea", "Cy"], "board_claimants": [],
            "require_free": 1, "pending_identities": []}})
        as_kit_block(kit)
        return product, kit

    def test_unanchored_compare_never_equal_and_source_bound_positive(self):
        product, kit = self._pair()
        res = PC.compare_surfaces(product, kit)
        self.assertEqual(res["status"], "invalid")
        self.assertFalse(res["equal"])
        self.assertEqual(res["invalid"], list(PC.SURFACES))
        self.assertIn("product", res.get("source_errors", {}))
        self.assertIn("kit", res.get("source_errors", {}))
        self.assertEqual(res["surfaces"]["seat"]["classification"], "invalid")
        # a missing source directory is refused as invalid, never equal
        res_missing = PC.compare_surfaces(product, kit, product_source="/nonexistent-r10")
        self.assertEqual(res_missing["status"], "invalid")
        self.assertFalse(res_missing["equal"])
        # unanchored evaluate_surface refuses too
        ev = PC.evaluate_surface("seat", "product", product["seat"])
        self.assertFalse(ev["valid"])
        self.assertTrue(any("physical source root required" in p for p in ev["problems"]))
        # positive control: source-backed equivalent records still compare
        bound = bound_compare(product, kit)
        self.assertEqual(bound["status"], "equal", bound)
        self.assertTrue(bound["equal"])
        self.assertEqual(bound["invalid"], [])
        self.assertIn(bound["surfaces"]["seat"]["classification"],
                      ("format_difference", "equivalent"))
        self.assertNotIn("seat", bound["unknown"])
        # hidden source inside the record (capture path) is honoured
        with tempfile.TemporaryDirectory() as td:
            pdir = materialize(product, os.path.join(td, "p"))
            kdir = materialize(kit, os.path.join(td, "k"))
            p2 = copy.deepcopy(product)
            k2 = copy.deepcopy(kit)
            for rec in p2.values():
                if isinstance(rec, dict):
                    rec["_source_root"] = pdir
            for rec in k2.values():
                if isinstance(rec, dict):
                    rec["_source_root"] = kdir
            embedded = PC.compare_surfaces(p2, k2)
            self.assertEqual(embedded["status"], "equal", embedded)
            # tampered embedded raw file is invalid, not equal
            Path(pdir, "raw", "seat", "seat_json.stdout").write_bytes(b"tampered")
            tampered = PC.compare_surfaces(p2, k2)
            self.assertEqual(tampered["status"], "invalid")
            self.assertIn("seat", tampered["invalid"])

    def test_restore_helper_rejects_same_size_tamper_and_restores_clean_mode(self):
        helper = Path(__file__).resolve().parent.parent / "helpers" / "restore_owned_modes.py"
        if not helper.is_file():
            helper = Path(os.environ.get("R10_RESTORE_HELPER", ""))
        self.assertTrue(helper.is_file(), helper)
        with tempfile.TemporaryDirectory() as td:
            def setup(name, tamper):
                root = Path(td, name, "root")
                (root / "scripts").mkdir(parents=True)
                target = root / "scripts" / "kos_block.sh"
                content = b"#!/bin/sh\necho owned rollback fixture\n"
                target.write_bytes(content)
                os.chmod(target, 0o755)
                inv = Path(td, name, "pre.json")
                inv.write_text(json.dumps({"entries": {"scripts/kos_block.sh": {
                    "type": "file", "mode": "0o775", "size": len(content),
                    "sha256": hashlib.sha256(content).hexdigest()}}}), encoding="utf-8")
                owned = Path(td, name, "owned.txt")
                owned.write_text("scripts/kos_block.sh\n", encoding="utf-8")
                if tamper:
                    data = bytearray(content)
                    data[-2] = (data[-2] + 1) % 256
                    target.write_bytes(bytes(data))
                    self.assertEqual(len(data), len(content))
                p = subprocess.run([sys.executable, "-B", str(helper), str(root),
                                    str(inv), str(owned)], capture_output=True, text=True)
                return p, target
            import subprocess
            p_tamper, target_t = setup("tamper", True)
            self.assertNotEqual(p_tamper.returncode, 0)
            self.assertEqual(json.loads(p_tamper.stdout)["status"], "DRIFT")
            self.assertTrue(any("content drift" in x for x in
                                json.loads(p_tamper.stdout)["problems"]))
            self.assertEqual(oct(stat.S_IMODE(os.stat(target_t).st_mode)), "0o755")
            p_clean, target_c = setup("clean", False)
            self.assertEqual(p_clean.returncode, 0, p_clean.stdout + p_clean.stderr)
            out = json.loads(p_clean.stdout)
            self.assertEqual(out["status"], "RESTORED")
            self.assertEqual(out["chmod"], [{"path": "scripts/kos_block.sh",
                                             "from": "0o755", "to": "0o775"}])
            self.assertEqual(oct(stat.S_IMODE(os.stat(target_c).st_mode)), "0o775")


class R12Batch1ConvergenceTests(unittest.TestCase):
    def _env(self, tmp):
        env = dict(os.environ)
        env.update({"HOME": str(tmp), "TMPDIR": str(tmp), "PYTHONDONTWRITEBYTECODE": "1"})
        return env

    def _run(self, tmp, argv, extra_env=None):
        env = self._env(tmp)
        if extra_env:
            env.update(extra_env)
        return subprocess.run(argv, cwd=str(tmp), env=env, capture_output=True, text=True)

    def test_kit_board_omits_product_absent_extras_and_keeps_unverified_audit(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            state = tmp / "state"
            roles = state / "KOS-ROLES-001"
            (roles / "roles").mkdir(parents=True)
            (roles / "roles" / "ROSTER.md").write_text(
                "| 名字 | 角色 | 当前担任者 | 角色卡 |\n|---|---|---|---|\n"
                "| Ada | Executor（代码） | Fixture | Ada.md |\n", encoding="utf-8")
            (roles / "BOARD.md").write_text(
                "| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n|---|---|---|---|---|\n"
                "| Ada | 空闲 |  |  |  |\n| Bea | 空闲 |  |  |  |\n", encoding="utf-8")
            script = str(KIT / "scripts" / "kos_board.py")
            claim = self._run(tmp, [sys.executable, "-B", script, "claim", "--role",
                                    "Executor（代码）", "--task", "SYN-001",
                                    "--work-dir", str(state)])
            self.assertEqual(claim.returncode, 0, claim.stderr)
            self.assertIn("CLAIMED: Ada", claim.stdout)
            self.assertNotIn("CLAIM_ID:", claim.stdout)
            release = self._run(tmp, [sys.executable, "-B", script, "set", "Ada", "idle",
                                      "SYN-001", "--work-dir", str(state)])
            self.assertEqual(release.returncode, 0, release.stderr)
            self.assertNotIn("AUDIT-WARNING", release.stderr)
            audit = self._run(tmp, [sys.executable, "-B", script, "audit",
                                    "--work-dir", str(state)])
            self.assertEqual(audit.returncode, 1)
            self.assertIn("release_without_claim_id", audit.stdout)

    def test_kit_report_lint_flags_missing_badge_release_line(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            good = tmp / "good.md"
            bad = tmp / "bad.md"
            good.write_text("PASS\nAda (Executor); runtime identity: Claude Code\n"
                            "看板角色：Ada 已交卸\n", encoding="utf-8")
            bad.write_text("PASS\nAda (Executor); runtime identity: Claude Code\n",
                           encoding="utf-8")
            script = str(KIT / "scripts" / "kos_report_lint.py")
            g = self._run(tmp, [sys.executable, "-B", script, str(good)])
            self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
            self.assertEqual(g.stdout.strip(), "OK")
            b = self._run(tmp, [sys.executable, "-B", script, str(bad)])
            self.assertEqual(b.returncode, 1)
            self.assertIn("R4_BADGE_RELEASE_LINE_MISSING", b.stdout + b.stderr)

    def test_kit_block_and_handoff_render_product_seven_line_contract(self):
        PC = load_module()
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            pkg = tmp / "ws" / "SYN-001" / "instructions" / "mock-r1.md"
            pkg.parent.mkdir(parents=True)
            pkg.write_text("package body\n", encoding="utf-8")
            roster = tmp / "roster.md"
            roster.write_text(
                "| 名字 | 角色 | 当前担任者 | 角色卡 |\n|---|---|---|---|\n"
                "| Ada | Executor（代码） | Fixture | Ada.md |\n", encoding="utf-8")
            block = tmp / "block.txt"
            params = tmp / "params.txt"
            b = self._run(tmp, ["/bin/bash", str(KIT / "scripts" / "kos_block.sh"),
                                "Ada", "setup", str(pkg), str(params), str(block),
                                "--role", "Executor（代码）", "--task-id", "SYN-001",
                                "--build-intent", "none"],
                          {"KOS_ROSTER": str(roster)})
            self.assertEqual(b.returncode, 0, b.stdout + b.stderr)
            block_text = block.read_text(encoding="utf-8").replace(str(tmp), "<WORK>")
            block_feat = PC._block_features(block_text)
            self.assertEqual(block_feat, {
                "rendered": True, "empty": False, "line_count": 7,
                "task_line": True, "role_line": True, "package_line": True,
                "sha_line": True, "authorization_line": True,
                "claim_footer": True, "release_footer": True})
            h = self._run(tmp, [sys.executable, "-B",
                                str(KIT / "scripts" / "kos_handoff.py"), "dispatch",
                                "--packet", str(pkg), "--role", "Executor（代码）",
                                "--task-name", "SYN-001"])
            self.assertEqual(h.returncode, 0, h.stdout + h.stderr)
            handoff_feat = PC._block_features(h.stdout.replace(str(tmp), "<WORK>"))
            self.assertEqual(handoff_feat, block_feat)
            legacy = tmp / "legacy.txt"
            legacy_params = tmp / "legacy-params.txt"
            l = self._run(tmp, ["/bin/bash", str(KIT / "scripts" / "kos_block.sh"),
                                "Ada", "legacy", str(pkg), str(legacy_params), str(legacy)])
            self.assertEqual(l.returncode, 0, l.stdout + l.stderr)
            self.assertEqual(len(legacy.read_text(encoding="utf-8").splitlines()), 3)


class R14SeatPolicyAlignmentTests(unittest.TestCase):
    """Actual kit seat preflight <-> product canonical seat contract."""

    ROLE = "Executor（代码）"

    def _run(self, tmp, argv):
        env = dict(os.environ)
        env.update({"HOME": str(tmp), "TMPDIR": str(tmp),
                    "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"})
        return subprocess.run(argv, cwd=str(tmp), env=env,
                              capture_output=True, text=True)

    def _work(self, tmp, names, rows=None):
        state = tmp / "state"
        roles = state / "KOS-ROLES-001"
        (roles / "roles").mkdir(parents=True)
        roster = ["| 名字 | 角色 | 当前担任者 | 角色卡 |", "|---|---|---|---|"]
        board = ["| 名字 | 牌子 | 任务 | 更新时间 | 备注 |", "|---|---|---|---|---|"]
        rows = rows or {}
        for name in names:
            roster.append("| %s | %s | Fixture | %s.md |" % (name, self.ROLE, name))
            badge, task = rows.get(name, ("空闲", ""))
            board.append("| %s | %s | %s |  |  |" % (name, badge, task))
        (roles / "roles" / "ROSTER.md").write_text("\n".join(roster) + "\n", encoding="utf-8")
        (roles / "BOARD.md").write_text("\n".join(board) + "\n", encoding="utf-8")
        return state

    def _preflight(self, tmp, state, *extra):
        script = str(KIT / "scripts" / "kos_dispatch_preflight.py")
        return self._run(tmp, [sys.executable, "-B", script, "--task-id", "SYN-002",
                               "--role", self.ROLE, "--work-dir", str(state),
                               "--json"] + list(extra))

    def _product(self, workers, free_count, require_free, exit_code):
        doc = {"free": free_count, "total": len(workers),
               "require_free": require_free, "workers": workers}
        return PC.canonical_seat_product(doc, exit_code)

    def _worker(self, name, free, pending, badge="空闲", task="", queue_task=""):
        return {"name": name, "role": self.ROLE, "free": free, "pending": pending,
                "badge": badge, "task": task, "queue_task": queue_task}

    def test_require_free_threshold_boundaries_match_product_policy(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            state = self._work(tmp, ["Ada", "Bea", "Cy"],
                               {"Cy": ("工作中", "SYN-009")})
            workers = [
                self._worker("Ada", True, False),
                self._worker("Bea", True, False),
                self._worker("Cy", False, False, "工作中", "SYN-009"),
            ]
            for threshold in (0, 1, 2, 3):
                proc = self._preflight(tmp, state, "--require-free", str(threshold))
                expected_rc = 0 if threshold <= 2 else 1
                self.assertEqual(proc.returncode, expected_rc, proc.stdout + proc.stderr)
                doc = json.loads(proc.stdout)
                checks = doc["checks"]
                self.assertEqual(checks["require_free"], threshold)
                self.assertEqual(checks["free_seats"], ["Ada", "Bea"])
                self.assertEqual(checks["pending_identities"], [])
                self.assertEqual(checks["board_claimants"], ["Cy"])
                self.assertIs(doc["ok"], threshold <= 2)
                k = PC.canonical_seat_kit(doc, proc.returncode)
                p = self._product(workers, 2, threshold,
                                  0 if threshold <= 2 else 2)
                self.assertEqual(k, p, "threshold=%d" % threshold)
            bad = self._preflight(tmp, state, "--require-free", "not-an-int")
            self.assertEqual(bad.returncode, 2, bad.stdout + bad.stderr)
            missing = self._preflight(tmp, state, "--require-free")
            self.assertEqual(missing.returncode, 2, missing.stdout + missing.stderr)

    def test_pending_seat_semantics_are_never_free_and_round_trip(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            state = self._work(tmp, ["Ada", "Bea", "Cy"],
                               {"Ada": ("待转达", "SYN-001")})
            workers = [
                self._worker("Ada", False, True, "待转达", "SYN-001"),
                self._worker("Bea", True, False),
                self._worker("Cy", True, False),
            ]
            proc = self._preflight(tmp, state)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            doc = json.loads(proc.stdout)
            checks = doc["checks"]
            self.assertEqual(checks["free_seats"], ["Bea", "Cy"])
            self.assertEqual(checks["pending_identities"], ["Ada"])
            self.assertEqual(checks["board_claimants"], [])
            k = PC.canonical_seat_kit(doc, proc.returncode)
            p = self._product(workers, 2, 1, 0)
            self.assertEqual(k, p)
            self.assertEqual(p["policy"]["pending_identities"], ["Ada"])
            self.assertNotIn("Ada", k["free_identities"])
            self.assertNotIn("Ada", k["busy_identities"])
            refused = self._preflight(tmp, state, "--require-free", "3")
            self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
            doc2 = json.loads(refused.stdout)
            k2 = PC.canonical_seat_kit(doc2, refused.returncode)
            p2 = self._product(workers, 2, 3, 2)
            self.assertEqual(k2, p2)
            self.assertEqual(k2["decision"], "refuse")

    def test_same_count_member_replacement_and_missing_policy_refusal(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            state1 = self._work(tmp, ["Ada", "Bea", "Cy"])
            proc1 = self._preflight(tmp, state1)
            self.assertEqual(proc1.returncode, 0, proc1.stdout + proc1.stderr)
            doc1 = json.loads(proc1.stdout)
            k1 = PC.canonical_seat_kit(doc1, proc1.returncode)
            p1 = self._product([
                self._worker("Ada", True, False),
                self._worker("Bea", True, False),
                self._worker("Cy", True, False),
            ], 3, 1, 0)
            self.assertEqual(k1, p1)
            # Same free-seat count, one member replaced: identities must differ.
            work2 = self._work(tmp / "pair2", ["Ada", "Bea", "Dee"])
            proc2 = self._preflight(tmp, work2)
            self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
            doc2 = json.loads(proc2.stdout)
            k2 = PC.canonical_seat_kit(doc2, proc2.returncode)
            p2 = self._product([
                self._worker("Ada", True, False),
                self._worker("Bea", True, False),
                self._worker("Dee", True, False),
            ], 3, 1, 0)
            self.assertEqual(doc2["checks"]["free_seats"], ["Ada", "Bea", "Dee"])
            self.assertEqual(k2, p2)
            self.assertNotEqual(k1, k2)
            self.assertNotEqual(k1["free_identities"], k2["free_identities"])
            # Missing kit policy keys are unobservable, never equal to product.
            for dropped in (("require_free",), ("pending_identities",),
                            ("require_free", "pending_identities")):
                doc = copy.deepcopy(doc1)
                for key in dropped:
                    doc["checks"].pop(key)
                km = PC.canonical_seat_kit(doc, proc1.returncode)
                self.assertTrue(km.policy_missing)
                self.assertNotEqual(km, p1)
                obs = PC.seat_policy_observation(p1, km)
                for key in dropped:
                    self.assertIn(key, obs["kit_missing"])
            # Malformed policy types fail closed (ValueError -> invalid).
            for key, value in (("require_free", "1"),
                               ("pending_identities", "Ada")):
                doc = copy.deepcopy(doc1)
                doc["checks"][key] = value
                with self.assertRaises(ValueError):
                    PC.canonical_seat_kit(doc, proc1.returncode)


if __name__ == "__main__":
    unittest.main()

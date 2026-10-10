"""V-TPL-1: scratch-root validation of the Kit templates with the KOS-WORKSPACE-001 records (phase doc section 6.1 / 6.2 row 3).

The scratch root is a temporary directory holding a copy of ``templates/`` plus the KOS-WORKSPACE-001 Assignment
(``docs/assignments/``), every ``KOS-WORKSPACE-001-*`` Decision (``docs/decisions/``) and every ``KOS-WORKSPACE-001-*``
Authorization (``docs/authorizations/``). ``scripts/kos_validate.py`` must report ``structural_result: pass`` and exactly one
diagnostic, ``KOS2006`` (the template Profile keeps its TODO placeholders). The ``--as-of`` instant is the latest ``updated_at``
among the copied records, so the result does not depend on the wall clock. The repository tree is never modified.

The negative controls target the single AUTH named by the Assignment envelope's top-level ``authorization_refs``.
The lookup glob is limited to ``KOS-WORKSPACE-001-*.md``. The KOS2293 ``--as-of`` instant is that AUTH's ``expires_at`` plus one year.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "kos_validate.py"
RECORD = re.compile(r"```kos-record\n(.*?)\n```", re.S)


def envelope(path):
    return json.loads(RECORD.search(path.read_text(encoding="utf-8")).group(1))


def build_scratch(target):
    shutil.copytree(ROOT / "templates", target, dirs_exist_ok=True)
    copied = {"assignments": [], "decisions": [], "authorizations": []}
    sources = {
        "assignments": [ROOT / "docs" / "assignments" / "KOS-WORKSPACE-001.md"],
        "decisions": sorted((ROOT / "docs" / "product-decisions").glob("KOS-WORKSPACE-001-*.md")),
        "authorizations": sorted((ROOT / "docs" / "authorizations").glob("KOS-WORKSPACE-001-*.md")),
    }
    for folder, paths in sources.items():
        (target / "docs" / folder).mkdir(parents=True, exist_ok=True)
        for path in paths:
            shutil.copyfile(path, target / "docs" / folder / path.name)
            copied[folder].append(target / "docs" / folder / path.name)
    return copied



def top_level_auth_path(root):
    """Return the AUTH file named by the Assignment top-level authorization_refs.

    The glob is limited to KOS-WORKSPACE-001-*.md under docs/authorizations.
    """
    assignment = envelope(root / "docs" / "assignments" / "KOS-WORKSPACE-001.md")
    refs = assignment["authorization_refs"]
    if len(refs) != 1:
        raise AssertionError(refs)
    matches = []
    for path in sorted((root / "docs" / "authorizations").glob("KOS-WORKSPACE-001-*.md")):
        if envelope(path)["record_id"] == refs[0]:
            matches.append(path)
    if len(matches) != 1:
        raise AssertionError((refs[0], [item.name for item in matches]))
    return matches[0]


def latest_updated_at(copied):
    stamps = [envelope(path)["updated_at"] for paths in copied.values() for path in paths]
    return max(stamps, key=datetime.fromisoformat)


def validate(root, as_of):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(
        [sys.executable, "-B", str(VALIDATOR), str(root), "--as-of", as_of, "--format", "json"],
        capture_output=True, text=True, env=env, cwd=str(ROOT), check=False,
    )
    return result.returncode, json.loads(result.stdout)


class TemplatesScratchRootTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "scratch"
        self.copied = build_scratch(self.root)
        self.as_of = latest_updated_at(self.copied)

    def tearDown(self):
        self.tmp.cleanup()

    def test_scratch_root_has_templates_and_all_records(self):
        """V-TPL-1: the scratch root holds templates/ plus the Assignment, every KOS-WORKSPACE-001 Decision and Authorization."""
        self.assertTrue((self.root / ".kos" / "project.json").is_file())
        for relative in ("docs/assignments/_template.md", "docs/authorizations/_template.md", "docs/kos/HANDOFF_SNAPSHOT.md",
                         "docs/plans/_plan_template.md", "docs/plans/_phase_template.md"):
            self.assertTrue((self.root / relative).is_file(), relative)
        self.assertEqual(len(self.copied["assignments"]), 1)
        self.assertGreaterEqual(len(self.copied["decisions"]), 1)
        self.assertGreaterEqual(len(self.copied["authorizations"]), 1)
        for paths, record_type in ((self.copied["decisions"], "decision"), (self.copied["authorizations"], "authorization")):
            for path in paths:
                self.assertEqual(envelope(path)["record_type"], record_type, path.name)

    def test_scratch_root_diagnostics_are_exactly_kos2006(self):
        """V-TPL-1: kos_validate.py on the scratch root -> structural_result pass and diagnostics exactly [KOS2006]."""
        code, report = validate(self.root, self.as_of)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["structural_result"], "pass")
        self.assertEqual([item["code"] for item in report["diagnostics"]], ["KOS2006"], report["diagnostics"])
        self.assertEqual(report["diagnostics"][0]["path"], ".kos/project.json")

    def test_scratch_root_negative_control_is_detected(self):
        """V-TPL-1: control - changing issuer_role on the top-level AUTH reports KOS2437 in addition to KOS2006."""
        path = top_level_auth_path(self.root)
        text = path.read_text(encoding="utf-8")
        record = envelope(path)
        old = json.dumps(record["authorization"]["issuer_role"], ensure_ascii=False)
        self.assertEqual(text.count(f'"issuer_role": {old}'), 1)
        path.write_text(text.replace(f'"issuer_role": {old}', '"issuer_role": "Product Lead"'), encoding="utf-8")
        code, report = validate(self.root, self.as_of)
        codes = {item["code"] for item in report["diagnostics"]}
        self.assertIn("KOS2006", codes)
        self.assertIn("KOS2437", codes)

    def test_repository_tree_is_not_modified(self):
        """V-TPL-1: building and validating the scratch root leaves the repository templates and records unchanged."""
        watched = [ROOT / "templates" / ".kos" / "project.json", ROOT / "docs" / "assignments" / "KOS-WORKSPACE-001.md"]
        before = [path.read_bytes() for path in watched]
        validate(self.root, self.as_of)
        self.assertEqual([path.read_bytes() for path in watched], before)
        self.assertFalse((ROOT / "templates" / "docs" / "decisions" / "KOS-WORKSPACE-001-approach.md").exists())



class TemplatesScratchNegativeControlsFix2Tests(unittest.TestCase):
    """FIX-2 (AUTH-KOS-WORKSPACE-001-R2-FIX-2 section 2.7, S8-Q-03): parametrized negative controls on the same scratch root
    (supersedes KOS2436, --as-of after expires_at KOS2293, sha placeholder KOS2290); the issuer_role control above is kept.
    The target is the AUTH named by the Assignment top-level authorization_refs, and the KOS2293 as-of is that AUTH's expires_at plus one year."""

    setUp = TemplatesScratchRootTests.setUp  # borrowed, not inherited, so the base tests do not run twice
    tearDown = TemplatesScratchRootTests.tearDown

    def edit(self, old, new):
        path = top_level_auth_path(self.root)
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, old)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_parametrized_negative_controls_are_detected(self):
        """V-TPL-1 / S8-Q-03: each control alone adds its validator code to KOS2006 (supersedes -> KOS2436; --as-of later than
        the top-level AUTH expires_at -> KOS2293; an artifact_bindings sha256 placeholder -> KOS2290), each on a fresh scratch root."""
        record = envelope(top_level_auth_path(self.root))
        sha = record["authorization"]["artifact_bindings"][0]["sha256"]
        expires = record["authorization"]["expires_at"]
        later = datetime.fromisoformat(expires).replace(year=datetime.fromisoformat(expires).year + 1).isoformat()
        controls = {
            "KOS2436": ('"supersedes_ref": null', '"supersedes_ref": "AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE"', self.as_of),
            "KOS2293": (None, None, later),
            "KOS2290": (f'"sha256": "{sha}"', '"sha256": "<64-hex>"', self.as_of),
        }
        for expected, (old, new, as_of) in controls.items():
            with self.subTest(control=expected):
                self.tearDown()
                self.setUp()
                if old is not None:
                    self.edit(old, new)
                _code, report = validate(self.root, as_of)
                codes = {item["code"] for item in report["diagnostics"]}
                self.assertIn("KOS2006", codes)
                self.assertIn(expected, codes, report["diagnostics"])


if __name__ == "__main__":
    unittest.main()

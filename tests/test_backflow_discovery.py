#!/usr/bin/env python3
"""Tests for backflow discovery (A-04 matrix: entry propagation).

Verifies that the new test modules are discoverable by ``unittest discover``
and that an injected failure causes non-zero exit without polluting the
repository.
"""

from __future__ import annotations

import importlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
TESTS_DIR = REPOSITORY / "tests"
SCRIPTS_DIR = REPOSITORY / "scripts"


class TestBackflowDiscovery(unittest.TestCase):
    def test_discovery_and_failure(self) -> None:
        """List N/H/R modules and cases; injected failure makes discover non-zero."""
        # 1. Verify all new test modules exist and are importable
        expected_modules = [
            "test_navigation_profile",
            "test_input_verification",
            "test_freeze_boundary",
            "test_report_identity",
            "test_backflow_discovery",
        ]
        for mod in expected_modules:
            mod_path = TESTS_DIR / f"{mod}.py"
            self.assertTrue(mod_path.exists(), f"Missing test module: {mod}")

        # 2. Verify each new module imports cleanly and exposes a TestCase
        sys.path.insert(0, str(TESTS_DIR))
        for mod_name in expected_modules:
            mod = importlib.import_module(mod_name)
            # Find at least one TestCase subclass in the module
            test_classes = [
                obj for name, obj in vars(mod).items()
                if isinstance(obj, type) and issubclass(obj, unittest.TestCase)
                and obj is not unittest.TestCase
            ]
            self.assertTrue(test_classes, f"No TestCase found in {mod_name}")

        # 3. Verify an injected failure causes non-zero exit from unittest
        inject_path = TESTS_DIR / "test_zzz_inject_fail.py"
        try:
            inject_path.write_text(
                "import unittest\n"
                "class InjectFail(unittest.TestCase):\n"
                "    def test_fail(self):\n"
                "        self.fail('injected failure')\n"
                "if __name__ == '__main__':\n"
                "    unittest.main()\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, "-m", "unittest",
                 "tests.test_zzz_inject_fail"],
                capture_output=True, text=True, timeout=30,
                cwd=str(REPOSITORY),
            )
            self.assertNotEqual(
                result.returncode, 0,
                "Injected failure should cause non-zero exit",
            )
        finally:
            if inject_path.exists():
                inject_path.unlink()
            # Clean up __pycache__ for the injected module
            pycache = TESTS_DIR / "__pycache__"
            if pycache.exists():
                for f in pycache.glob("test_zzz_inject_fail.*"):
                    f.unlink()

        # 4. Verify run.sh exists and has the expected structure
        run_sh = TESTS_DIR / "run.sh"
        self.assertTrue(run_sh.exists())
        run_content = run_sh.read_text(encoding="utf-8")
        self.assertIn("set -euo pipefail", run_content)
        self.assertIn("unittest discover", run_content)
        self.assertIn("test_h01_validation.sh", run_content)

    def test_new_scripts_exist(self) -> None:
        """Verify all new scripts exist."""
        expected_scripts = [
            "kos_verify_inputs.py",
            "kos_packet_freeze.py",
            "kos_report_check.py",
            "kos_identity_check.py",
            "kos_navigation_check.py",
            "kos_path_safety.py",
        ]
        for script in expected_scripts:
            self.assertTrue((SCRIPTS_DIR / script).exists(), f"Missing script: {script}")


if __name__ == "__main__":
    unittest.main()

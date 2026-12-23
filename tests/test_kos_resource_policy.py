import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import kos_resource_policy as krp


class TestKosResourcePolicy(unittest.TestCase):
    def test_idle_admitted_full_budget(self) -> None:
        res = krp.evaluate_policy(
            load1=2.0, load5=2.1, load15=2.0, cpu_count=8, free_gib=64.0, requested_j=4, requested_batch_size=3
        )
        self.assertEqual(res["decision"], krp.DECISION_ADMIT)
        self.assertTrue(res["safe_to_proceed"])
        self.assertEqual(res["suggested_j"], 4)
        self.assertEqual(res["suggested_batch_size"], 3)

    def test_high_but_falling_load_from_144_measurement_not_paused(self) -> None:
        # Real KOS-KIT-CAS-REAL-BENCH-RETRY-144 snapshot: ncpu=8, load 8.78/18.01/16.01, free=64 GiB
        res = krp.evaluate_policy(
            load1=8.78, load5=18.01, load15=16.01, cpu_count=8, free_gib=64.0, requested_j=2
        )
        self.assertEqual(res["decision"], krp.DECISION_REDUCE)
        self.assertTrue(res["safe_to_proceed"])
        self.assertEqual(res["budget"]["trend"], "falling")
        self.assertEqual(res["suggested_j"], 1)

    def test_cpu_90_to_100_percent_falling_still_runs(self) -> None:
        res = krp.evaluate_policy(
            load1=7.8, load5=12.0, load15=11.5, cpu_count=8, free_gib=50.0, requested_j=2
        )
        self.assertIn(res["decision"], {krp.DECISION_ADMIT, krp.DECISION_REDUCE})
        self.assertTrue(res["safe_to_proceed"])

    def test_sustained_overload_pauses(self) -> None:
        res = krp.evaluate_policy(
            load1=22.0, load5=20.0, load15=19.0, cpu_count=8, free_gib=64.0, requested_j=2
        )
        self.assertEqual(res["decision"], krp.DECISION_PAUSE)
        self.assertFalse(res["safe_to_proceed"])
        self.assertEqual(res["suggested_j"], 0)

    def test_low_disk_hard_floor_pauses_and_blocks_override(self) -> None:
        res = krp.evaluate_policy(
            load1=1.0,
            load5=1.0,
            load15=1.0,
            cpu_count=8,
            free_gib=12.0,
            requested_j=2,
            allow_override=True,
        )
        self.assertEqual(res["decision"], krp.DECISION_PAUSE)
        self.assertFalse(res["safe_to_proceed"])
        self.assertTrue(res["budget"]["override_blocked"])

    def test_soft_disk_warning_reduces_parallelism(self) -> None:
        res = krp.evaluate_policy(
            load1=2.0, load5=2.0, load15=2.0, cpu_count=8, free_gib=20.0, requested_j=4, requested_batch_size=2
        )
        self.assertEqual(res["decision"], krp.DECISION_REDUCE)
        self.assertTrue(res["safe_to_proceed"])
        self.assertEqual(res["suggested_j"], 1)
        self.assertEqual(res["suggested_batch_size"], 1)

    def test_recovery_returns_to_admit(self) -> None:
        overloaded = krp.evaluate_policy(
            load1=24.0, load5=22.0, load15=18.0, cpu_count=8, free_gib=64.0, requested_j=2
        )
        self.assertEqual(overloaded["decision"], krp.DECISION_PAUSE)

        recovered = krp.evaluate_policy(
            load1=4.0, load5=10.0, load15=12.0, cpu_count=8, free_gib=64.0, requested_j=2
        )
        self.assertEqual(recovered["decision"], krp.DECISION_ADMIT)
        self.assertTrue(recovered["safe_to_proceed"])


if __name__ == "__main__":
    unittest.main()

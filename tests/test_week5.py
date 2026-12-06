from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_week5 as w5


def sample():
    seed = 2209
    stamp = datetime(2026, 12, 6, tzinfo=timezone.utc)
    trials = []
    for i, order in enumerate(w5.order_plan(2, seed), 1):
        pair = {"pair": i, "order": order, "trials": []}
        trials.append(pair)
        for label in order:
            stamp += timedelta(milliseconds=1)
            a, b = (2, 3) if label == "A" else (3, 5)
            pair["trials"].append({"label": label, "result": {
                "schema": 1, "experiment": "ordinary_linux_fixed_window",
                "policy_load_verified": False, "rollback_verified": False,
                "observed_at_utc": stamp.isoformat(),
                "machine": {"cpu": 0, "scheduler": "SCHED_OTHER",
                            "sched_ext_state": {"status": "not_visible"}},
                "profile": {"window_ms": 100, "period_ms": 50, "workers": 1,
                            "foreground_iterations": 20, "worker_iterations": 50},
                "implementation_sha256": "w4-fixture",
                "foreground": [
                    {"due_offset_ns": 0, "status": "complete", "wake_ns": 1, "response_ns": a},
                    {"due_offset_ns": 50_000_000, "status": "missed", "wake_ns": None, "response_ns": None},
                ],
                "background": [{"worker": 0, "completed": b, "longest_no_progress_ns": 25_000_000}],
                "summary": {"offered": 2, "complete": 1, "missed": 1,
                            "unfinished": 0, "response_p95_ns": a, "wake_p95_ns": 1,
                            "background_units": b, "longest_no_progress_ns": 25_000_000},
            }})
    return {"schema": 1, "comparison": "AA_runner_control", "seed": seed, "pairs": trials}


class PairTests(unittest.TestCase):
    def test_plan_is_seeded_and_balanced(self):
        seed = 2209
        for n in range(2, 11):
            plan = w5.order_plan(n, seed)
            self.assertEqual(plan, w5.order_plan(n, seed))
            self.assertLessEqual(abs(plan.count("AB") - plan.count("BA")), 1)

    def test_matched_deltas_use_labels_not_execution_order(self):
        analyzed = w5.analyze(sample())
        self.assertEqual(analyzed["order_counts"], {"AB": 1, "BA": 1})
        self.assertEqual(analyzed["metrics"]["response_p95_ns"]["median_delta"], 1)
        self.assertEqual(analyzed["metrics"]["background_units"]["lowest_delta"], 2)
        self.assertEqual(analyzed["metrics"]["missed"]["highest_delta"], 0)

    def test_claimed_loaded_policy_rejected(self):
        p = sample()
        p["pairs"][0]["trials"][0]["result"]["policy_load_verified"] = True
        with self.assertRaisesRegex(ValueError, "no policy-load"):
            w5.analyze(p)

    def test_unmatched_configuration_rejected(self):
        p = sample()
        p["pairs"][0]["trials"][1]["result"]["machine"]["cpu"] = 1
        with self.assertRaisesRegex(ValueError, "mismatch"):
            w5.analyze(p)

    def test_summary_is_recalculated_and_checked(self):
        p = sample()
        p["pairs"][0]["trials"][0]["result"]["summary"]["missed"] = 0
        with self.assertRaisesRegex(ValueError, "summary disagree"):
            w5.analyze(p)

    def test_missing_request_rejected(self):
        p = sample()
        p["pairs"][0]["trials"][0]["result"]["foreground"].pop()
        with self.assertRaisesRegex(ValueError, "offered request"):
            w5.analyze(p)

    def test_invalid_worker_gap_rejected(self):
        p = sample()
        p["pairs"][0]["trials"][0]["result"]["background"][0]["longest_no_progress_ns"] = 500_000_000
        with self.assertRaisesRegex(ValueError, "invalid worker gap"):
            w5.analyze(p)

    def test_reused_timestamps_rejected(self):
        p = sample()
        first, second = p["pairs"][0]["trials"]
        second["result"]["observed_at_utc"] = first["result"]["observed_at_utc"]
        with self.assertRaisesRegex(ValueError, "out-of-order"):
            w5.analyze(p)

    def test_existing_archive_cannot_be_replaced(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "archive"
            raw = sample()
            w5.safe_write(target, raw, w5.analyze(raw))
            previous = (target / "raw.json").read_bytes()
            unknown = deepcopy(raw)
            unknown["seed"] = 7
            with self.assertRaisesRegex(ValueError, "must not already exist"):
                w5.safe_write(target, unknown, {})
            self.assertEqual((target / "raw.json").read_bytes(), previous)

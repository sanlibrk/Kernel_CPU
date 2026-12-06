from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_week4 as w4


class WindowTests(unittest.TestCase):
    def test_gap_includes_first_and_last_interval(self):
        state = (0, 0)
        for t in (2, 3, 6, 12):
            state = w4.update_gap(*state, t, 12)
        self.assertEqual(state[1], 6)
        self.assertEqual(w4.update_gap(10, 0, 20, 20)[1], 10)

    def test_gap_rejects_outside_and_unsorted(self):
        for timestamp in (11, 21, 1):
            with self.subTest(timestamp=timestamp), self.assertRaises(ValueError):
                w4.update_gap(12, 0, timestamp, 20)

    @patch.object(w4, "wait_until")
    @patch.object(w4, "unit")
    @patch.object(w4.time, "monotonic_ns", side_effect=[11, 13, 31, 38, 45])
    def test_counts_completed_missed_and_unfinished(self, *_):
        got = w4.foreground(10, 40, 10, 12)
        self.assertEqual([x["status"] for x in got], ["complete", "missed", "unfinished"])
        self.assertEqual([x["response_ns"] for x in got], [3, None, None])
        self.assertEqual([x["wake_ns"] for x in got], [1, None, 8])

    def test_percentile_nearest_rank(self):
        self.assertIsNone(w4.percentile([], 95))
        self.assertEqual(w4.percentile([1, 40, 2], 95), 40)
        self.assertEqual(w4.percentile(list(range(1, 101)), 95), 95)

    @patch.object(w4, "collect", return_value={"sched_ext_state": {"status": "readable", "value": "enabled"}})
    @patch.object(w4.os, "sched_setaffinity")
    @patch.object(w4.platform, "system", return_value="Linux")
    def test_enabled_sched_ext_refused_before_affinity_change(self, _system, affinity, _probe):
        with self.assertRaisesRegex(RuntimeError, "refusing ordinary baseline"):
            w4.run(SimpleNamespace())
        affinity.assert_not_called()

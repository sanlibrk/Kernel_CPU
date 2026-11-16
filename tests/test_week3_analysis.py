"""Independent hand-worked fixtures for the pilot's raw-data validation."""
from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("week3_pilot", ROOT / "scripts/run_week3.py")
PILOT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PILOT)


def tick(time, task, kind, reason, before, after, remaining, wait=0, dispatch=1):
    return dict(zip(PILOT.TRACE_FIELDS,
                    (time, task, kind, reason, before, after, remaining, wait,
                     time // 20, int(time % 20 == 0), dispatch)))


class PilotAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.workload = [{"id": 1, "class": "interactive", "arrival_ms": 0, "burst_ms": 1},
                         {"id": 2, "class": "background", "arrival_ms": 0, "burst_ms": 1}]
        self.tasks = [dict(zip(PILOT.TASK_FIELDS, (1, "interactive", 0, 1, 0, 1, 0, 0, 1))),
                      dict(zip(PILOT.TASK_FIELDS, (2, "background", 0, 1, 1, 2, 1, 1, 2)))]
        self.trace = [tick(0, 1, "interactive", "interactive", 1, 0, 0),
                      tick(1, 2, "background", "background_budget", 0, 0, 0, wait=1)]

    def summarize(self, tasks=None, trace=None):
        return PILOT.validate_and_summarize(
            self.tasks if tasks is None else tasks, self.trace if trace is None else trace,
            self.workload, policy="interactive", window=20, budget=1)

    def test_hand_computed_mixed_summary(self):
        result = self.summarize()
        self.assertEqual(result["makespan_ms"], 2)
        self.assertEqual(result["busy_ms"], 2)
        self.assertEqual(result["idle_ms"], 0)
        self.assertEqual(result["interactive_response_mean_ms"], 0)
        self.assertEqual(result["background_response_mean_ms"], 1)
        self.assertEqual(result["background_waiting_mean_ms"], 1)
        self.assertEqual(result["background_turnaround_mean_ms"], 2)
        self.assertEqual(result["background_finish_max_ms"], 2)
        self.assertEqual(result["background_budget_dispatch_count"], 1)

    def test_missing_or_reordered_ticks_are_rejected(self):
        for trace in (self.trace[:1], list(reversed(self.trace))):
            with self.subTest(trace=trace), self.assertRaises(ValueError):
                self.summarize(trace=trace)

    def test_corrupted_cpu_and_budget_records_are_rejected(self):
        changes = ((0, "remaining_ms", 1), (0, "budget_after_ms", 1),
                   (1, "budget_before_ms", 1), (1, "budget_after_ms", -1),
                   (1, "window_reset", 1), (1, "window_index", 1),
                   (1, "class", "interactive"), (1, "task_id", 99))
        for index, field, value in changes:
            trace = deepcopy(self.trace)
            trace[index][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.summarize(trace=trace)

    def test_impossible_task_metrics_are_rejected(self):
        for field, value in (("response_ms", 5), ("waiting_ms", -1), ("burst_ms", 2),
                             ("finish_ms", 0), ("arrival_ms", 5)):
            tasks = deepcopy(self.tasks)
            tasks[0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.summarize(tasks=tasks)

    def test_false_idle_and_unannounced_task_switch_are_rejected(self):
        idle = tick(0, 0, "idle", "idle", 1, 1, 0, dispatch=0)
        with self.assertRaises(ValueError):
            self.summarize(trace=[idle, self.trace[1]])
        trace = deepcopy(self.trace)
        trace[1].update(reason="continue", dispatched=0, ready_wait_ms=0)
        with self.assertRaises(ValueError):
            self.summarize(trace=trace)

    def test_empty_class_is_undefined_not_zero_response(self):
        workload = [{"id": 1, "class": "background", "arrival_ms": 1, "burst_ms": 2}]
        tasks = [dict(zip(PILOT.TASK_FIELDS, (1, "background", 1, 2, 1, 3, 0, 0, 2)))]
        trace = [tick(0, 0, "idle", "idle", 1, 1, 0, dispatch=0),
                 tick(1, 1, "background", "rr", 1, 1, 1),
                 tick(2, 1, "background", "continue", 1, 1, 0, dispatch=0)]
        result = PILOT.validate_and_summarize(tasks, trace, workload,
                                             policy="rr", window=20, budget=1)
        self.assertEqual(result["interactive_count"], 0)
        self.assertIsNone(result["interactive_response_mean_ms"])
        self.assertIsNone(result["interactive_response_p95_ms"])
        self.assertEqual(result["background_response_mean_ms"], 0)
        self.assertEqual(result["idle_ms"], 1)


if __name__ == "__main__":
    unittest.main()

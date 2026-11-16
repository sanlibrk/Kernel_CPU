"""Observable scheduling invariants and boundary cases for the 1 ms model."""
from collections import Counter
import csv
import io
from pathlib import Path
import random
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SIM = ROOT / "build/scheduler_sim"
HEADER = "id,class,arrival_ms,burst_ms\n"
TRACE_FIELDS = [
    "time_ms", "task_id", "class", "reason", "budget_before_ms",
    "budget_after_ms", "remaining_ms", "ready_wait_ms", "window_index",
    "window_reset", "dispatched",
]


def decode_csv(text):
    return [
        {key: value if key in ("class", "reason") else int(value)
         for key, value in row.items()}
        for row in csv.DictReader(io.StringIO(text))
    ]


class TraceTests(unittest.TestCase):
    def run_trace(self, workload, *options):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.csv"
            trace = Path(directory) / "trace.csv"
            path.write_text(HEADER + workload)
            result = subprocess.run(
                [str(SIM), *options, "--trace", str(trace), str(path)],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            trace_text = trace.read_text()
        reader = csv.DictReader(io.StringIO(trace_text))
        self.assertEqual(reader.fieldnames, TRACE_FIELDS)
        return decode_csv(result.stdout), decode_csv(trace_text), result.stdout, trace_text

    def assert_accounting(self, workload, results, trace, *, budget=8, window=20):
        """Check a timeline against its independent workload and final metrics."""
        tasks = {row["id"]: row for row in decode_csv(HEADER + workload)}
        completed = Counter()
        execution = {task_id: [] for task_id in tasks}
        self.assertEqual([row["time_ms"] for row in trace], list(range(len(trace))))
        self.assertEqual(len(trace), max(row["finish_ms"] for row in results))
        previous_budget = budget
        for row in trace:
            now = row["time_ms"]
            ready = {task_id for task_id, task in tasks.items()
                     if task["arrival_ms"] <= now and completed[task_id] < task["burst_ms"]}
            self.assertEqual(row["window_index"], now // window)
            self.assertEqual(row["window_reset"], int(now % window == 0))
            self.assertEqual(row["budget_before_ms"],
                             budget if row["window_reset"] else previous_budget)
            self.assertGreaterEqual(row["budget_after_ms"], 0)
            self.assertLessEqual(row["budget_after_ms"], budget)
            if row["class"] == "idle":
                self.assertFalse(ready, "CPU is idle although a task can run")
                self.assertEqual((row["task_id"], row["reason"], row["dispatched"],
                                  row["remaining_ms"], row["ready_wait_ms"]),
                                 (0, "idle", 0, 0, 0))
            else:
                task_id = row["task_id"]
                self.assertIn(task_id, ready)
                self.assertEqual(row["class"], tasks[task_id]["class"])
                completed[task_id] += 1
                execution[task_id].append(now)
                self.assertEqual(row["remaining_ms"],
                                 tasks[task_id]["burst_ms"] - completed[task_id])
                self.assertIn(row["dispatched"], (0, 1))
                if row["dispatched"]:
                    self.assertIn(row["reason"], (
                        "rr", "aging", "interactive", "background_budget", "fifo"))
                    self.assertGreaterEqual(row["ready_wait_ms"], 0)
                else:
                    self.assertEqual((row["reason"], row["ready_wait_ms"]),
                                     ("continue", 0))
            consumed = int(row["class"] == "interactive" and row["budget_before_ms"] > 0)
            self.assertEqual(row["budget_after_ms"], row["budget_before_ms"] - consumed)
            previous_budget = row["budget_after_ms"]
        self.assertEqual(completed, Counter({i: task["burst_ms"] for i, task in tasks.items()}))
        for result in results:
            times = execution[result["id"]]
            self.assertEqual(result["start_ms"], times[0])
            self.assertEqual(result["finish_ms"], times[-1] + 1)
            self.assertEqual(result["response_ms"], times[0] - result["arrival_ms"])
            self.assertEqual(result["turnaround_ms"], result["finish_ms"] - result["arrival_ms"])
            self.assertEqual(result["waiting_ms"], result["turnaround_ms"] - result["burst_ms"])

    def test_trace_does_not_change_results(self):
        for name in ("mixed", "cpu_only", "interactive_pressure"):
            workload = (ROOT / "workloads" / (name + ".csv")).read_text()
            for policy in ("rr", "interactive"):
                with self.subTest(workload=name, policy=policy):
                    plain = subprocess.run(
                        [str(SIM), "--policy", policy, str(ROOT / "workloads" / (name + ".csv"))],
                        capture_output=True, text=True, timeout=10,
                    )
                    self.assertEqual(plain.returncode, 0, plain.stderr)
                    _, _, stdout, _ = self.run_trace(workload.split("\n", 1)[1], "--policy", policy)
                    self.assertEqual(stdout, plain.stdout)

    def test_randomized_timeline_conserves_cpu_and_work(self):
        rng = random.Random(210504018)
        for case in range(12):
            workload = "".join(
                f"{i},{rng.choice(('background', 'interactive'))},{rng.randrange(19)},{rng.randrange(1, 13)}\n"
                for i in range(1, 7)
            )
            for policy in ("rr", "interactive"):
                with self.subTest(case=case, policy=policy):
                    results, trace, _, _ = self.run_trace(workload, "--policy", policy)
                    self.assert_accounting(workload, results, trace)

    def test_initial_and_between_task_idle_preserve_budget(self):
        workload = "1,background,3,2\n2,interactive,10,1\n"
        results, trace, _, _ = self.run_trace(workload, "--window", "4", "--budget", "2")
        self.assert_accounting(workload, results, trace, budget=2, window=4)
        self.assertEqual([row["time_ms"] for row in trace if row["class"] == "idle"],
                         [0, 1, 2, 5, 6, 7, 8, 9])

    def test_window_reset_occurs_during_unfinished_quantum(self):
        workload = "1,interactive,0,13\n"
        results, trace, _, _ = self.run_trace(
            workload, "--quantum", "8", "--window", "5", "--budget", "5")
        self.assert_accounting(workload, results, trace, budget=5, window=5)
        self.assertEqual([row["time_ms"] for row in trace if row["window_reset"]], [0, 5, 10])
        self.assertEqual(trace[5]["reason"], "continue")
        self.assertEqual(trace[5]["dispatched"], 0)
        self.assertEqual((trace[5]["budget_before_ms"], trace[5]["budget_after_ms"]), (5, 4))

    def test_aging_threshold_and_next_dispatch_boundary(self):
        workload = "1,background,0,1\n2,interactive,0,12\n3,interactive,0,12\n"
        for threshold, expected_start in ((3, 4), (4, 4), (5, 6)):
            with self.subTest(threshold=threshold):
                results, trace, _, _ = self.run_trace(
                    workload, "--quantum", "2", "--budget", "20", "--aging", str(threshold))
                first = next(row for row in trace if row["task_id"] == 1)
                self.assertEqual(first["time_ms"], expected_start)
                self.assertEqual(first["reason"], "aging")
                self.assertEqual(first["ready_wait_ms"], expected_start)
                self.assertTrue(all(row["reason"] != "aging" for row in trace[:expected_start]))
                self.assert_accounting(workload, results, trace, budget=20)

    def test_budget_exhaustion_preempts_before_quantum_ends(self):
        workload = "1,background,0,5\n2,interactive,0,12\n"
        results, trace, _, _ = self.run_trace(
            workload, "--quantum", "8", "--budget", "3", "--aging", "1000")
        self.assert_accounting(workload, results, trace, budget=3)
        self.assertEqual([row["task_id"] for row in trace[:3]], [2, 2, 2])
        self.assertEqual((trace[3]["task_id"], trace[3]["reason"], trace[3]["dispatched"]),
                         (1, "background_budget", 1))
        self.assertEqual(trace[3]["budget_before_ms"], 0)

    def test_only_interactive_tasks_run_after_budget_exhaustion(self):
        workload = "1,interactive,0,7\n2,interactive,0,5\n"
        results, trace, _, _ = self.run_trace(workload, "--budget", "1", "--aging", "1000")
        self.assert_accounting(workload, results, trace, budget=1)
        self.assertEqual(len(trace), 12)
        self.assertTrue(all(row["class"] == "interactive" for row in trace))
        self.assertTrue(any(row["dispatched"] and row["reason"] == "interactive"
                            and row["budget_before_ms"] == 0 for row in trace))

    def test_background_execution_does_not_consume_preference_budget(self):
        workload = "1,background,0,7\n2,background,0,5\n"
        results, trace, _, _ = self.run_trace(workload)
        self.assert_accounting(workload, results, trace)
        self.assertTrue(all(row["budget_before_ms"] == row["budget_after_ms"] == 8 for row in trace))

    def test_trace_is_deterministic_and_independent_of_csv_order(self):
        workload = "3,interactive,5,2\n2,background,0,9\n1,background,0,9\n"
        a = self.run_trace(workload)
        b = self.run_trace(workload)
        reverse = self.run_trace("\n".join(reversed(workload.strip().splitlines())) + "\n")
        self.assertEqual(a[2:], b[2:])
        self.assertEqual(a[3], reverse[3])
        self.assertEqual(sorted(a[0], key=lambda row: row["id"]),
                         sorted(reverse[0], key=lambda row: row["id"]))

    def test_dense_workload_keeps_waiting_regression_visible(self):
        workload = (ROOT / "workloads/interactive_pressure.csv").read_text().split("\n", 1)[1]
        rr, rr_trace, _, _ = self.run_trace(workload, "--policy", "rr")
        interactive, custom_trace, _, _ = self.run_trace(workload, "--policy", "interactive")
        for results, trace in ((rr, rr_trace), (interactive, custom_trace)):
            self.assert_accounting(workload, results, trace)
        short_rr = [row for row in rr if row["class"] == "interactive"]
        short_custom = [row for row in interactive if row["class"] == "interactive"]
        self.assertLess(sum(row["response_ms"] for row in short_custom),
                        sum(row["response_ms"] for row in short_rr))
        self.assertGreater(sum(row["waiting_ms"] for row in short_custom),
                           sum(row["waiting_ms"] for row in short_rr))

    def test_invalid_trace_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.csv"
            path.write_text(HEADER + "1,background,0,1\n")
            result = subprocess.run(
                [str(SIM), "--trace", str(Path(directory) / "missing/trace.csv"), str(path)],
                capture_output=True, text=True, timeout=10,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("trace", result.stderr.lower())

    def test_trace_never_overwrites_workload_or_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.csv"
            content = HEADER + "1,background,0,1\n"
            path.write_text(content)
            trace = Path(directory) / "trace.csv"
            trace.write_text("keep this existing trace\n")
            for target in (path, trace):
                with self.subTest(target=target.name):
                    original = target.read_bytes()
                    result = subprocess.run(
                        [str(SIM), "--trace", str(target), str(path)],
                        capture_output=True, text=True, timeout=10,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(target.read_bytes(), original)
            self.assertEqual(path.read_text(), content)


if __name__ == "__main__":
    unittest.main()

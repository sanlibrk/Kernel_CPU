"""Week 6 model-property checker verification with actual C output."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_week6_model as w6


class Week6ContractTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.binary = ROOT / "build/scheduler_sim"
        self.profile = w6.PROFILES[2]
        self.tasks = ((1, 0, 3, "background"), (2, 0, 1, "background"))

    def run_model(self, tasks=None, profile=None, policy="interactive"):
        return w6.execute(self.binary, self.folder, tasks or self.tasks,
                          profile or self.profile, policy)

    def test_observed_metrics_follow_trace(self):
        out = self.run_model()
        w6.conservation(self.tasks, *out, self.profile)
        self.assertEqual(out[0][1]["response_ms"], 3)

    def test_false_idle_mutation_is_rejected(self):
        metrics, trace = self.run_model()
        wrong = copy.deepcopy(trace)
        wrong[0]["task_id"] = 0
        with self.assertRaisesRegex(AssertionError, "false idle"):
            w6.conservation(self.tasks, metrics, wrong, self.profile)

    def test_bad_budget_mutation_is_rejected(self):
        metrics, trace = self.run_model()
        wrong = copy.deepcopy(trace)
        wrong[0]["budget_after_ms"] -= 1
        with self.assertRaisesRegex(AssertionError, "budget accounting"):
            w6.conservation(self.tasks, metrics, wrong, self.profile)

    def test_invented_latency_mutation_is_rejected(self):
        metrics, trace = self.run_model()
        wrong = copy.deepcopy(metrics)
        wrong[1]["response_ms"] = 2
        with self.assertRaisesRegex(AssertionError, "metric reconstruction"):
            w6.conservation(self.tasks, wrong, trace, self.profile)

    def test_translation_rejects_window_index_mutation(self):
        metrics, trace = self.run_model()
        moved = tuple((i, a + self.profile.window, b, c) for i, a, b, c in self.tasks)
        new_metrics, new_trace = self.run_model(tasks=moved)
        w6.translated((metrics, trace), (new_metrics, new_trace), self.profile.window)
        new_trace[-1]["window_index"] -= 1
        with self.assertRaisesRegex(AssertionError, "window-aligned"):
            w6.translated((metrics, trace), (new_metrics, new_trace), self.profile.window)

    def test_aging_counterexample_uses_real_boundary(self):
        found = dict(w6.witnesses(self.tasks, *self.run_model(), self.profile))
        self.assertEqual(found["aging_is_hard_response_bound"], 3)

    def test_rr_semantic_signature_excludes_only_observer_fields(self):
        primary = self.run_model(policy="rr")
        other = self.run_model(profile=w6.Profile(3, 4, 3, 1), policy="rr")
        self.assertNotEqual(primary, other)
        self.assertEqual(w6.rr_signature(primary), w6.rr_signature(other))
        other[1][0]["reason"] = "fifo"
        self.assertNotEqual(w6.rr_signature(primary), w6.rr_signature(other))


if __name__ == "__main__":
    unittest.main()

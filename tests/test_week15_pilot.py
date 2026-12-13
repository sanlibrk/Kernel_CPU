import copy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_week15_pilot as w15


ARCHIVE = ROOT / "experiments/hafta15/2026-12-13-stock-aa"


class Week15ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = w15.read_json(ARCHIVE / "raw.json")

    def mut(self):
        return copy.deepcopy(self.raw)

    def first(self, raw):
        return raw["pairs"][0]["runs"][0]["result"]

    def test_archive_recomputes_actual_32_stock_windows(self):
        found = w15.verify(ARCHIVE)
        self.assertEqual((found["pairs"], found["total_offered"], found["warmup_excluded"]),
                         (16, 3200, 2))
        self.assertEqual(found["order_counts"], {"AB": 8, "BA": 8})
        self.assertEqual(found["total_offered"], found["total_complete"] + found["total_missed"] +
                         found["total_unfinished"])
        self.assertEqual(found["p0_runs"], 0)
        self.assertIsNone(found["AB_performance_claim"])
        repeat = w15.verify(ARCHIVE.with_name(ARCHIVE.name + "-repeat"))
        self.assertEqual((repeat["pairs"], repeat["total_offered"], repeat["p0_runs"]), (16, 3200, 0))
        self.assertLess(w15.utc_stamp(found["last_observation_utc"]),
                        w15.utc_stamp(repeat["first_observation_utc"]))

    def test_ab_cannot_be_relabelled_as_actual_pilot(self):
        raw = self.mut()
        raw["kind"] = "guest_linux_AB"
        with self.assertRaisesRegex(ValueError, "not A/B"):
            w15.analyze(raw)

    def test_rejects_truncated_pairs_and_misordered_labels(self):
        with self.subTest("truncated"):
            raw = self.mut()
            raw["pairs"].pop()
            with self.assertRaisesRegex(ValueError, "incomplete pair"):
                w15.analyze(raw)
        with self.subTest("misordered"):
            raw = self.mut()
            raw["pairs"][0]["runs"].reverse()
            with self.assertRaisesRegex(ValueError, "mislabelled"):
                w15.analyze(raw)

    def test_changed_affinity_or_policy_is_rejected(self):
        for key, value in (("cpu", 999999), ("scheduler", "SCHED_EXT")):
            with self.subTest(key=key):
                raw = self.mut()
                self.first(raw)["machine"][key] = value
                with self.assertRaises(ValueError):
                    w15.analyze(raw)
        raw = self.mut()
        self.first(raw)["policy_load_verified"] = True
        with self.assertRaisesRegex(ValueError, "no policy-load"):
            w15.analyze(raw)

    def test_rejects_stale_time_wrong_runner_identity_and_forged_summary(self):
        raw = self.mut()
        self.first(raw)["observed_at_utc"] = raw["warmup"][-1]["result"]["observed_at_utc"]
        with self.assertRaisesRegex(ValueError, "stale"):
            w15.analyze(raw)
        raw = self.mut()
        self.first(raw)["implementation_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "mismatch"):
            w15.analyze(raw)
        raw = self.mut()
        self.first(raw)["summary"]["wake_p95_ns"] += 1
        with self.assertRaisesRegex(ValueError, "raw records and summary disagree"):
            w15.analyze(raw)

    def test_rejects_missed_request_with_timing(self):
        raw = self.mut()
        row = next(x for x in self.first(raw)["foreground"] if x["status"] == "complete")
        row["status"] = "missed"
        with self.assertRaisesRegex(ValueError, "missed request cannot have timings"):
            w15.analyze(raw)

    def test_rejects_worker_with_zero_work_and_zero_gap(self):
        raw = self.mut()
        w = self.first(raw)["background"][0]
        w.update(completed=0, longest_no_progress_ns=0)
        with self.assertRaisesRegex(ValueError, "full-window gap"):
            w15.analyze(raw)

    def test_modified_archive_hash_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            for name in ("raw.json", "summary.json", "sha256sums.txt"):
                (dest / name).write_bytes((ARCHIVE / name).read_bytes())
            with (dest / "summary.json").open("ab") as fp:
                fp.write(b" ")
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                w15.verify(dest)

    def test_rejects_duplicate_json_member(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test.json"
            p.write_text('{"schema":1,"schema":2}', encoding="ascii")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                w15.read_json(p)


def synthetic(wake=100, work=100):
    return {"offered": 100, "complete": 100, "missed": 0, "unfinished": 0,
            "wake_p95_ns": wake, "background_units": work}


class Week15FutureGateTests(unittest.TestCase):
    def test_inclusive_thresholds_and_non_compensation(self):
        f = w15.compare_ready_pairs([
            {"stock": synthetic(), "p0": synthetic(wake=80, work=90)},
            {"stock": synthetic(), "p0": synthetic(wake=20, work=89)},
            {"stock": synthetic(), "p0": synthetic(wake=81, work=1000)},
        ])
        self.assertEqual([x["both_thresholds_met"] for x in f["pairs"]], [True, False, False])
        self.assertEqual(f["pairs_meeting_both_thresholds"], 1)
        self.assertFalse(f["evidence_verified"])
        self.assertIsNone(f["overall_performance_claim"])

    def test_loss_and_unfinished_block_even_good_p95(self):
        for status in ("missed", "unfinished"):
            with self.subTest(status=status):
                bad = synthetic(wake=1, work=200)
                bad[status] = 1
                bad["complete"] -= 1
                pair = {"stock": synthetic(), "p0": bad}
                f = w15.compare_ready_pairs([pair, pair])
                self.assertFalse(f["all_pairs_eligible"])
                self.assertIn("missed or unfinished requests", f["pairs"][0]["ineligible_reasons"])
                self.assertIsNone(f["pairs"][0]["both_thresholds_met"])

    def test_zero_baselines_and_mismatched_offered_counts_are_not_silently_dropped(self):
        a, b = synthetic(wake=0, work=0), synthetic()
        b.update(offered=99, complete=99)
        f = w15.compare_ready_pairs([{"stock": a, "p0": b}] * 2)
        self.assertEqual(f["pairs"][0]["ineligible_reasons"],
                         ["different offered counts", "undefined wake ratio", "undefined progress ratio"])

    def test_malformed_counts_and_unlabelled_arms_are_rejected(self):
        b = synthetic()
        b["complete"] = 98
        with self.assertRaisesRegex(ValueError, "counts|count"):
            w15.compare_ready_pairs([{"stock": synthetic(), "p0": b}] * 2)
        with self.assertRaisesRegex(ValueError, "explicit"):
            w15.compare_ready_pairs([{"A": synthetic(), "B": synthetic()}] * 2)


if __name__ == "__main__":
    unittest.main()

"""Regression tests for model/portable crosswalk artifacts and witnesses."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "experiments/hafta13/2026-12-13-local"
RUNNER = ROOT / "scripts/run_week13_crosswalk.py"


class Week13CrosswalkTests(unittest.TestCase):
    def test_archive_matches_new_model_and_helper_run(self):
        subprocess.run(["sha256sum", "-c", "sha256sums.txt"], cwd=ARCHIVE,
                       check=True, capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "crosswalk"
            observed = subprocess.run([sys.executable, str(RUNNER), "--output", str(output)],
                                      check=True, capture_output=True, text=True, timeout=20)
            self.assertEqual(json.loads(observed.stdout)["disagreements"], 4)
            for path in sorted(ARCHIVE.rglob("*")):
                if path.is_file() and path.name not in ("README.md", "summary.json", "sha256sums.txt"):
                    with self.subTest(path=path.relative_to(ARCHIVE)):
                        self.assertEqual(path.read_bytes(), (output / path.relative_to(ARCHIVE)).read_bytes())

    def test_divergences_keep_explicit_semantic_scope(self):
        records = {r["case"]: r for r in json.loads((ARCHIVE / "witnesses.json").read_text())}
        preempt = records["preemption_mid_quantum"]
        self.assertIn("by stipulation", preempt["portable"]["event"])
        self.assertEqual(preempt["model_native_row"]["dispatched"], 1)
        self.assertNotIn("reason_code", preempt["portable"])
        tie = records["tie_aged_background_id_first"]
        self.assertEqual(tie["portable"]["helper_inputs_ns"], [31_000_000, 31_000_000, 0])
        self.assertEqual(tie["model_native_row"]["task_id"], 10)
        self.assertEqual(tie["portable"]["selected_class"], "interactive")
        edge = records["window_stops_at_edge"]
        self.assertEqual(edge["model_charged_by_window_ms"], {"0": 4})
        self.assertEqual(edge["portable"]["clipped_ns"], 0)
        crossing = records["window_crosses_edge"]
        self.assertEqual(crossing["model_charged_by_window_ms"], {"0": 2, "1": 2})
        self.assertEqual(crossing["portable"]["clipped_ns"], 2_000_000)

    def test_matrix_has_no_new_guest_claims(self):
        matrix = ROOT / "docs/hafta13/kabul-matrisi.csv"
        with matrix.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 25)
        self.assertEqual({row["rule"] for row in rows}, {f"G{i}" for i in range(1, 9)})
        self.assertEqual(len({row["scenario"] for row in rows}), len(rows))
        states = {"historical_guest", "portable_contract", "local_differential", "not_run"}
        self.assertEqual({row["evidence_level"] for row in rows}, states)
        for row in rows:
            self.assertEqual(row["new_live_guest"], "no")
            if row["evidence_level"] != "not_run":
                self.assertTrue((ROOT / row["evidence"]).is_file(), row)
            else:
                self.assertEqual(row["outcome"], "open")

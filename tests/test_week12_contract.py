"""Regression of the portable P0-contract entry point and published evidence."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "experiments/hafta12/2026-12-13-local"
RUNNER = ROOT / "scripts/run_week12_contract.py"


class Week12ContractTests(unittest.TestCase):
    def test_published_hashes_and_case_arithmetic(self):
        subprocess.run(["sha256sum", "-c", "sha256sums.txt"], cwd=ARCHIVE,
                       check=True, capture_output=True, text=True)
        summary = json.loads((ARCHIVE / "summary.json").read_text())
        with (ARCHIVE / "cases.csv").open(newline="") as fp:
            rows = list(csv.DictReader(fp))
        self.assertEqual(len(rows), sum(summary["cases"].values()))
        self.assertEqual({r["match"] for r in rows}, {"1"})
        self.assertTrue(all(json.loads(r["expected_json"]) == json.loads(r["observed_json"])
                            for r in rows))
        self.assertEqual(summary["scope"], "compiled portable P0 header only; not BPF or live Linux")

    def test_new_run_reproduces_matrix_and_mutant_witnesses(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "matrix"
            subprocess.run([sys.executable, str(RUNNER), "--output", str(output)],
                           check=True, capture_output=True, text=True, timeout=20)
            for name in ("cases.csv", "mutations.json"):
                with self.subTest(artifact=name):
                    self.assertEqual((output / name).read_bytes(), (ARCHIVE / name).read_bytes())
        faults = json.loads((ARCHIVE / "mutations.json").read_text())
        self.assertEqual(len({m["name"] for m in faults}), 8)
        self.assertTrue(all(m["divergent_rows"] > 0 and
                            m["first_witness"]["expected"] != m["first_witness"]["observed"]
                            for m in faults))

    def test_existing_destination_is_refused_without_changing_data(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "keep"
            marker.write_text("never rewrite")
            result = subprocess.run([sys.executable, str(RUNNER), "--output", directory],
                                    capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("FileExistsError", result.stderr)
            self.assertEqual(marker.read_text(), "never rewrite")
            self.assertEqual(sorted(p.name for p in Path(directory).iterdir()), ["keep"])

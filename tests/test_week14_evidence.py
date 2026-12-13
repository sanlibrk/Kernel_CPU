import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PATH9 = Path("hafta9/2026-12-06-guest")
PATH10 = Path("hafta10/2026-12-06-recovery")


class Week14EvidenceTests(unittest.TestCase):
    def cli(self, evidence, claim, archives=None):
        args = [sys.executable, str(ROOT / "scripts/verify_week14_evidence.py"),
                "--evidence", evidence, "--claim", claim]
        if archives is not None:
            args.extend(["--archive-root", str(archives)])
        run = subprocess.run(args, cwd="/tmp", capture_output=True, text=True, timeout=10)
        self.assertEqual(run.stderr, "")
        return run.returncode, json.loads(run.stdout)

    def fixture(self, directory):
        for path in (PATH9, PATH10):
            shutil.copytree(ROOT / "experiments" / path, directory / path)

    def test_real_archives_remain_separate_and_narrow(self):
        status, report = self.cli("archived", "functional")
        self.assertEqual(status, 0)
        self.assertEqual(report["decision"], "archived-functional-only")
        self.assertFalse(report["new_execution"])
        week9, week10 = report["archives"]
        self.assertEqual(week9["observations"]["cycles"], 6)
        self.assertEqual(week10["observations"]["forced_shutdowns"], 4)
        self.assertEqual(week10["observations"]["normal_shutdowns"], 4)
        self.assertEqual([a["observations"]["cold_boots"] for a in report["archives"]], [2, 2])
        self.assertTrue(all(a["sha256"]["status"] == "pinned-and-verified" for a in report["archives"]))
        self.assertTrue(all(not a["sha256"]["authenticated"] for a in report["archives"]))
        self.assertFalse(report["acceptance_ready"])
        self.assertFalse(report["benchmark_ready"])

    def test_archives_cannot_upgrade_to_benchmark_or_acceptance(self):
        for claim in ("benchmark", "acceptance"):
            with self.subTest(claim=claim):
                status, report = self.cli("archived", claim)
                self.assertEqual(status, 78)
                self.assertEqual(report["decision"], "refused")
                self.assertEqual(len(report["archives"]), 2)

    def test_host_and_fresh_labels_never_upgrade_evidence(self):
        for evidence in ("host-model", "fresh"):
            with self.subTest(evidence=evidence):
                status, report = self.cli(evidence, "functional")
                self.assertEqual(status, 78)
                self.assertEqual(report["archives"], [])
                self.assertFalse(report["new_execution"])

    def test_tampered_bytes_are_rejected_by_original_verifier(self):
        with tempfile.TemporaryDirectory() as storage:
            directory = Path(storage)
            self.fixture(directory)
            with (directory / PATH10 / "boot-a.log").open("ab") as trace:
                trace.write(b"tampered\n")
            status, report = self.cli("archived", "functional", directory)
            self.assertEqual(status, 65)
            self.assertEqual(report["failed_week"], 10)
            self.assertEqual(report["reason"], "recorded-evidence-verification-failed")
            self.assertIn("artifact checksum", report["detail"])

    def test_changed_manifest_is_not_treated_as_a_new_trust_root(self):
        with tempfile.TemporaryDirectory() as storage:
            directory = Path(storage)
            self.fixture(directory)
            manifest = directory / PATH9 / "sha256sums.txt"
            manifest.write_text(manifest.read_text() + "\n")
            status, report = self.cli("archived", "functional", directory)
            self.assertEqual(status, 65)
            self.assertEqual(report["failed_week"], 9)
            self.assertIn("manifest anchor mismatch", report["detail"])

    def test_missing_record_and_archive_symlink_are_rejected(self):
        with tempfile.TemporaryDirectory() as storage:
            directory = Path(storage)
            status, report = self.cli("archived", "functional", directory)
            self.assertEqual(status, 65)
            self.assertEqual(report["failed_week"], 9)
            self.fixture(directory)
            trace = directory / PATH9 / "guest-a.log"
            trace.unlink()
            trace.symlink_to(ROOT / "experiments" / PATH9 / "guest-a.log")
            status, report = self.cli("archived", "functional", directory)
            self.assertEqual(status, 65)
            self.assertIn("symlink rejected", report["detail"])

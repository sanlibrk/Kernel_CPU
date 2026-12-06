import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from verify_week10_recovery import derive, parse


class RecoveryEvidenceTests(unittest.TestCase):
    archive = ROOT / "experiments/hafta10/2026-12-06-recovery"

    @classmethod
    def setUpClass(cls):
        cls.log = (cls.archive / "boot-a.log").read_text()

    def test_archived_counts(self):
        result = derive(self.archive)
        self.assertEqual(result, json.loads((self.archive / "summary.json").read_text()))
        self.assertEqual((result["forced_shutdowns"], result["normal_shutdowns"],
                          result["same_pid_restores"], result["reattach_after_kill"],
                          result["custom_worker_completions"]), (4, 4, 8, 4, 24))

    def test_false_signal_status_rejected(self):
        with self.assertRaisesRegex(ValueError, "termination path"):
            parse(self.log.replace("mode=KILL code=137", "mode=KILL code=0", 1))

    def test_wrong_post_exit_pid_rejected(self):
        log = re.sub(r"(phase=restored pid=)\d+", r"\g<1>90001", self.log, count=1)
        with self.assertRaisesRegex(ValueError, "same-PID"):
            parse(log)

    def test_lost_kernel_unregister_rejected(self):
        with self.assertRaisesRegex(ValueError, "kernel lifecycle"):
            parse(self.log.replace('disabled (unregistered from user space)', "disabled (missing)", 1))

    def test_missing_guest_fallback_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing/reordered fallback"):
            parse(re.sub(r"^W10_FALLBACK trial=2 seq=2\n", "", self.log, flags=re.M))

    def test_corrupted_work_checksum_rejected(self):
        log = re.sub(r"(W9_PROGRESS mode=custom [^\n]+checksum=)\d+", r"\g<1>0", self.log, count=1)
        with self.assertRaisesRegex(ValueError, "custom work"):
            parse(log)

    def test_unexpected_graceful_telemetry_on_kill_rejected(self):
        line = next(x for x in self.log.splitlines() if x.startswith("W9_STATS "))
        log = self.log.replace("W10_EXIT trial=2", line + "\nW10_EXIT trial=2", 1)
        with self.assertRaisesRegex(ValueError, "termination path"):
            parse(log)

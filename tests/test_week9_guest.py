"""Read-only archive checks and portable selection contract; never loads BPF."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "experiments/hafta9/2026-12-06-guest"
sys.path.insert(0, str(ROOT / "scripts"))
import verify_week9_guest as w9


class Week9ProofTests(unittest.TestCase):
    def test_userspace_contract_shared_with_bpf(self):
        with tempfile.TemporaryDirectory() as out:
            binary = Path(out) / "contract-test"
            subprocess.run([os.environ.get("CC", "gcc"), "-std=c11", "-Wall", "-Wextra",
                            "-Werror", str(ROOT / "src/hafta9/contract_test.c"),
                            "-o", str(binary)], check=True)
            result = subprocess.check_output([binary], text=True)
        self.assertEqual(result.strip(), "P0 pure-C contract: 13 assertions passed")

    def test_independent_affine_checksum_matches_iterative_reference(self):
        for n in (0, 1, 17, 256):
            value = 9
            for _ in range(n):
                value = (value * 1664525 + 1013904223) & 0xFFFFFFFF
            self.assertEqual(w9.checksum(9, n), value)

    def test_actual_two_boots_have_six_restores(self):
        result = w9.observed(ARCHIVE)
        self.assertEqual(result["same_pid_restores"], 6)
        self.assertEqual(len(result["boots"][1]["trials"]), 3)

    def test_mutated_workload_checksum_rejected(self):
        text = (ARCHIVE / "guest-a.log").read_text()
        invalid = text.replace("checksum=573694979", "checksum=573694978", 1)
        with self.assertRaisesRegex(ValueError, "custom workload"):
            w9.parse(invalid)

    def test_mutated_same_pid_rejected(self):
        text = (ARCHIVE / "guest-a.log").read_text()
        invalid = text.replace("phase=restored pid=", "phase=restored pid=9", 1)
        with self.assertRaisesRegex(ValueError, "same enrolled PID"):
            w9.parse(invalid)

    def test_missing_class_telemetry_rejected(self):
        text = (ARCHIVE / "guest-a.log").read_text()
        invalid = text.replace("run_b=26", "run_b=0", 1)
        with self.assertRaisesRegex(ValueError, "no telemetry"):
            w9.parse(invalid)

    def test_wrong_loader_name_rejected(self):
        text = (ARCHIVE / "guest-a.log").read_text()
        invalid = text.replace("ops=kernel_cpu_p0", "ops=simple", 1)
        with self.assertRaisesRegex(ValueError, "attach state"):
            w9.parse(invalid)

    def test_wrong_actual_ext_after_detach_rejected(self):
        text = (ARCHIVE / "guest-a.log").read_text()
        import re
        invalid = re.sub(r"(phase=restored pid=\d+ policy=7 ext=)0", r"\g<1>1", text, count=1)
        with self.assertRaisesRegex(ValueError, "same enrolled PID"):
            w9.parse(invalid)

    def test_unsealed_mutated_bytes_rejected(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "archive"
            shutil.copytree(ARCHIVE, copy)
            with (copy / "guest-b.log").open("ab") as fh:
                fh.write(b"changed\n")
            # Generate a minimal seal to test negative verification even before tests.txt is produced.
            known = (ARCHIVE / "guest-b.log").read_bytes()
            from hashlib import sha256
            (copy / "sha256sums.txt").write_text(f"{sha256(known).hexdigest()}  guest-b.log\n")
            with self.assertRaisesRegex(ValueError, "bad SHA-256"):
                w9.verify(copy)


if __name__ == "__main__":
    unittest.main()

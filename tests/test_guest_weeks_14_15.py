import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

W14=load("w14m","scripts/hafta14/verify_guest_matrix.py")
W15=load("w15p","scripts/hafta15/verify_guest_pairs.py")
A14=ROOT/"experiments/hafta14/2026-12-13-guest-matrix"
A15=ROOT/"experiments/hafta15/2026-12-13-guest"

class LiveEvidenceTests(unittest.TestCase):
    def test_matrix_rederives_25_different_cells_and_50_observations(self):
        v=W14.summarize(A14)
        self.assertEqual(v,json.loads((A14/"summary.json").read_text()))
        self.assertEqual(len({(r["phase"],r["nice"]) for r in v["scenarios"]}),25)
        self.assertEqual(v["observations"],50)
    def test_matrix_wrong_membership_is_rejected(self):
        raw=(A14/"boot-a.log").read_text()
        altered=raw.replace("phase=before_ext nice=0 policy=7 before=0 after=0",
                            "phase=before_ext nice=0 policy=7 before=1 after=0",1)
        self.assertNotEqual(raw,altered)
        with self.assertRaises(ValueError): W14.parse(altered)
    def test_matrix_requires_kernel_detach(self):
        raw=(A14/"boot-a.log").read_text()
        with self.assertRaisesRegex(ValueError,"detach"):
            W14.parse(raw.replace('BPF scheduler "kernel_cpu_p0" disabled (unregistered from user space)',""))
    def test_matrix_rejects_missing_row(self):
        raw=(A14/"boot-a.log").read_text()
        with self.assertRaises(ValueError):
            W14.parse("\n".join(s for s in raw.splitlines() if not s.startswith("W14_CASE phase=before_other nice=1 ")))
    def test_pilot_rederives_pairs_without_pooling_aa(self):
        v=W15.summarize([A15/f"boot-{b}.log" for b in "ab"])
        self.assertEqual(v,json.loads((A15/"summary.json").read_text()))
        self.assertEqual(len(v["pairs"]),8)
        self.assertEqual([p["order"] for p in v["pairs"]].count("AB"),4)
        self.assertEqual(v["aggregate"]["A"]["foreground"]["complete"],240)
        self.assertEqual(v["aggregate"]["B"]["foreground"]["complete"],240)
    def test_pilot_missing_job_is_not_silently_dropped(self):
        raw=(A15/"boot-a.log").read_text()
        with self.assertRaises(ValueError):
            W15.parse("\n".join(s for s in raw.splitlines() if not s.startswith("W15_JOB id=7 ")))
    def test_pilot_rejects_wrong_policy(self):
        raw=(A15/"boot-a.log").read_text()
        with self.assertRaises(ValueError):
            W15.parse(raw.replace("policy=7 ext_before=1 ext_after=1","policy=7 ext_before=0 ext_after=1",1))
    def test_pilot_rejects_same_boot_as_independent(self):
        with self.assertRaises(ValueError):
            W15.summarize([A15/"boot-a.log",A15/"boot-a.log"])
    def test_pilot_rejects_work_checksum_error_and_bad_cadence(self):
        raw=(A15/"boot-a.log").read_text()
        import re
        for change in (r'(W15_WORK .*checksum=)\d+',r'(W15_JOB id=0 status=complete due=)\d+'):
            edited,n=re.subn(change,r'\g<1>0',raw,count=1)
            self.assertEqual(n,1)
            with self.assertRaises(ValueError): W15.parse(edited)

if __name__=="__main__":
    unittest.main()

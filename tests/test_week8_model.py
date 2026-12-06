"""Week 8 exact workload transformation and metamorphic replay contracts."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from run_week8_model import check_metamorphic, input_csv, input_rows, transform, workloads


class Week8Tests(unittest.TestCase):
    def test_phase_moves_only_short_jobs_and_pressure_rounds_up(self):
        rows=[dict(id=1,**{"class":"background"},arrival_ms=0,burst_ms=3),
              dict(id=2,**{"class":"interactive"},arrival_ms=2,burst_ms=1)]
        original=input_csv(rows)
        other=transform(rows,phase=19,heavy=True)
        self.assertEqual([(r["arrival_ms"],r["burst_ms"]) for r in other],[(0,5),(21,1)])
        self.assertEqual(input_csv(rows),original)
        self.assertEqual(input_rows(input_csv(other)),other)

    def test_global_shift_and_reverse_preserve_identity(self):
        rows=[dict(id=1,**{"class":"background"},arrival_ms=0,burst_ms=2),
              dict(id=9,**{"class":"interactive"},arrival_ms=2,burst_ms=1)]
        trans=transform(rows,shift=20,reverse=True)
        self.assertEqual([(r["id"],r["arrival_ms"]) for r in trans],[(9,22),(1,20)])

    def test_frozen_panel_dimensions(self):
        from run_week8_model import FAMILIES
        allcases=list(workloads({f:[] for f in FAMILIES}))
        self.assertEqual(len(allcases),36)
        self.assertEqual(len({c[0] for c in allcases}),36)

    def test_metamorphic_rejects_changed_relative_timing(self):
        base=[dict(id=1,arrival_ms=0,start_ms=1,finish_ms=2)]
        mutated=[dict(id=1,arrival_ms=20,start_ms=22,finish_ms=23)]
        with self.assertRaisesRegex(ValueError,"Task metrics changed"):
            check_metamorphic(base,[],mutated,[],20)

    def test_metamorphic_rejects_changed_selection_reason(self):
        a=[dict(task_id=1,reason="fifo",time_ms=0,window_index=0)]
        b=[dict(task_id=1,reason="aging",time_ms=0,window_index=0)]
        with self.assertRaisesRegex(ValueError,"Dispatch/tick mismatch"):
            check_metamorphic([],a,[],b,0)

"""Week 7 candidate-freeze and trace summary contracts."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from run_week7_model import CONFIGS, CELLS, DELTA, METRICS, calc_row, dominates, select


def sample(variant=None):
    rows=[]
    for split, family in CELLS:
        for cfg,(policy,q,_,_) in CONFIGS.items():
            if policy=="rr":
                continue
            a=(-1,-1,1) if cfg=="P0" else (1,1,3)
            if split=="sinama" and variant is not None:
                a=variant
            rows.append(dict(split=split,family=family,configuration=cfg,
                             **dict(zip(DELTA,map(str,a),strict=True))))
    return rows


class Week7Tests(unittest.TestCase):
    def test_holdout_does_not_select_candidate(self):
        for result in ((93,92,91),(-54,-53,-52)):
            out=select(sample(result))
            self.assertEqual(out["frozen_candidate"],"P0")
            self.assertEqual(out["holdout_post_selection"]["P0"],list(map(str,result)))

    def test_all_fail_guard_and_are_not_selected(self):
        rows=sample()
        for r in rows:
            if r["configuration"]=="P0":
                r[DELTA[2]]="201/100"
        out=select(rows)
        self.assertIsNone(out["frozen_candidate"])
        self.assertEqual(out["calibration_feasible"],[])

    def test_quantum_not_mixed_in_candidate_selection(self):
        rows=sample()
        for r in rows:
            if r["configuration"]=="P1":
                r.update(dict.fromkeys(DELTA,"-99"))
        self.assertNotIn("P1",select(rows)["calibration_scores"])

    def test_dominance_is_strict_and_respects_each_axis(self):
        self.assertTrue(dominates((0,-2,1),(0,-2,2)))
        self.assertFalse(dominates((0,-2,1),(0,-2,1)))
        self.assertFalse(dominates((0,-2,3),(0,-1,1)))

    def test_summary_rr_match_and_exact_rational_delta(self):
        base=dict(zip(METRICS,(3,"16/7",4),strict=True))
        ref=dict(zip(METRICS,(4,"13/7",7),strict=True))
        row=calc_row("sinama","dalga_gecisi","P8",base,ref)
        self.assertEqual(row["matched_rr"],"RR8")
        self.assertEqual([row[d] for d in DELTA],["-1","3/7","-3"])

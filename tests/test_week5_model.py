"""Additional ÍP2 decision replay and boundary checks."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from run_week5_model import check_choice, WORKLOADS
import test_trace

class DecisionReplayTests(unittest.TestCase):
    def run_case(self, src, policy="interactive", quantum=4, window=20, budget=8, aging=20):
        data = ["id,class,arrival_ms,burst_ms"]
        data += [",".join(map(str, row)) for row in src]
        workload = [dict(zip(("id","class","arrival_ms","burst_ms"), row)) for row in src]
        fixture = test_trace.TraceTests()
        _, trace, _, _ = fixture.run_trace("\n".join(data[1:])+"\n", "--policy", policy,
                       "--quantum",str(quantum),"--window",str(window),
                       "--budget",str(budget),"--aging",str(aging))
        check_choice(trace, workload, policy, quantum, window, budget, aging)
        return trace, workload

    def test_analytical_arrival_before_requeue_and_fresh_age(self):
        t, _ = self.run_case([(1,"background",0,5),(2,"background",2,2)],
                             quantum=2, aging=1)
        self.assertEqual([x["task_id"] for x in t], [1,1,2,2,1,1,1])
        self.assertEqual(t[4]["ready_wait_ms"],2)
        self.assertEqual(t[6]["ready_wait_ms"],0)

    def test_aged_same_ready_instant_prefers_fifo_ticket(self):
        t, _ = self.run_case([(5,"interactive",0,6),(9,"background",0,1),
                              (2,"background",0,1)],
                             quantum=2,budget=20,aging=2)
        self.assertEqual((t[2]["task_id"],t[2]["reason"],t[2]["ready_wait_ms"]), (2,"aging",2))
        self.assertEqual((t[3]["task_id"],t[3]["reason"],t[3]["ready_wait_ms"]), (9,"aging",3))

    def test_oracle_rejects_wrong_dispatch_reason_and_gap(self):
        t, w = self.run_case(WORKLOADS["kume"])
        for k,v in (("reason","rr"),("ready_wait_ms",99)):
            copy=[dict(r) for r in t]
            row=next(r for r in copy if r["dispatched"])
            row[k]=v
            with self.subTest(field=k),self.assertRaises(ValueError):
                check_choice(copy,w,"interactive",4,20,8,20)

    def test_256_distinct_model_records_in_both_policies(self):
        job = [(i,"background" if i % 2 else "interactive", i%15,1) for i in range(1,257)]
        for policy in ("rr","interactive"):
            with self.subTest(policy=policy):
                t,_=self.run_case(job,policy)
                self.assertEqual(len({r["task_id"] for r in t if r["task_id"]}),256)

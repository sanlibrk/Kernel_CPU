#!/usr/bin/env python3
"""Offline verification for the Week 5 model archive; no kernel access or timing."""
import argparse
import csv
import json
from pathlib import Path
import tempfile
import zipfile

from run_week3 import read_workload, read_trace, parse_tasks, sha256, require, validate_and_summarize
from run_week5_model import check_choice

def verify(root):
    meta = json.loads((root/"manifest.json").read_text())
    archive = root / "ham-izler.zip"
    with tempfile.TemporaryDirectory(prefix="week5-verify-") as temp:
        if archive.exists():
            with zipfile.ZipFile(archive) as z:
                names = z.namelist()
                allowed = {p for p in meta["artifacts_sha256"] if p.startswith(("tasks/", "traces/"))}
                require(len(names) == len(set(names)) and set(names) == allowed,
                        "Raw archive path set differs")
                z.extractall(temp)
        get = lambda p: root/p if (root/p).is_file() else Path(temp)/p
        for name, expected in meta["artifacts_sha256"].items():
            require(sha256(get(name)) == expected, f"SHA mismatch: {name}")
        with (root/"summary.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        require(len(rows) == len({(r["family"],r["configuration"]) for r in rows}) ==
                meta["counts"]["total"] == 30, "Unexpected model run count/duplicates")
        refs={}
        for r in rows:
            family, cfg, policy = r["family"],r["configuration"],r["policy"]
            workload = read_workload(get(f"inputs/{family}.csv"))
            trace = read_trace(get(f"traces/{family}-{cfg}.csv"))
            tasks = parse_tasks(get(f"tasks/{family}-{cfg}.csv").read_text())
            quantum,window,budget,aging = [int(r[k+"_ms"]) for k in ("quantum","window","budget","aging")]
            base = validate_and_summarize(tasks, trace, workload, policy=policy,window=window,budget=budget)
            check_choice(trace, workload, policy, quantum, window, budget, aging)
            for cls in ("interactive","background"):
                base[f"{cls}_max_ready_gap_ms"] = max((x["ready_wait_ms"] for x in trace if x["class"]==cls),default=None)
            if policy == "rr":
                refs[(family,quantum)] = base
            reference=refs[(family,quantum)]
            for k in ("interactive_response_mean_ms", "interactive_waiting_mean_ms",
                      "background_max_ready_gap_ms", "background_finish_max_ms"):
                base[k.replace("_ms","_delta_vs_rr_ms")] = base[k]-reference[k] if base[k] is not None else None
            for k,v in base.items():
                require(r[k] == (str(v) if v is not None else ""), f"Summary mismatch: {family}/{cfg}/{k}")
        return len(rows)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    a = parser.parse_args()
    print(f"Verified raw CSV hashes, independent decisions and recomputed summary for {verify(a.archive)} model cases.")

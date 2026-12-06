#!/usr/bin/env python3
"""Week 5 İP2: deterministic policy model boundary replay; not a Linux benchmark."""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

from run_week3 import (ROOT, SIMULATOR, CONFIGURATIONS, read_workload, parse_tasks,
    read_trace, require, sha256, validate_and_summarize)

WORKLOADS = {
    "eszamanli": [(i, "background" if i <= 4 else "interactive", 0,
                   18 + 5*i if i <= 4 else 1 + i % 4) for i in range(1, 13)],
    "seyrek": [(1, "background", 0, 24), (2, "background", 31, 14),
               (3, "background", 80, 14)] +
              [(10+i, "interactive", 9+11*i, 2+i % 2) for i in range(8)],
    "kume": [(1, "background", 0, 32), (2, "background", 0, 36),
             (3, "background", 13, 45)] +
            [(10+4*g+j, "interactive", t+j//2, 2+j % 3)
             for g, t in enumerate((0, 17, 39)) for j in range(4)],
}

def check_choice(trace, workload, policy, quantum, window, limit, aging):
    """Oracle based on an explicit ordered ready list, not simulator counters."""
    remaining = {r["id"]: r["burst_ms"] for r in workload}
    arrivals = {}
    for t in sorted(workload, key=lambda t: (t["arrival_ms"], t["id"])):
        arrivals.setdefault(t["arrival_ms"], []).append(t["id"])
    interactive = {r["id"] for r in workload if r["class"] == "interactive"}
    since = {}
    queue = []
    current, left, budget = None, 0, limit
    for now, row in enumerate(trace):
        if now % window == 0:
            budget = limit
        for i in arrivals.get(now, []):
            since[i] = now
            queue.append(i)
        background = any(i not in interactive for i in queue)
        if current is not None and (left == 0 or
              policy == "interactive" and current in interactive and not budget and background):
            since[current] = now
            queue.append(current)
            current = None
        why, dispatched, gap = "continue", 0, 0
        if current is None:
            if not queue:
                why = "idle"
            else:
                if policy == "rr":
                    why, current = "rr", queue[0]
                else:
                    aged = [i for i in queue if now - since[i] >= aging]
                    if aged:
                        why, current = "aging", min(aged, key=since.__getitem__)
                    else:
                        prefer_short = bool(budget) or not any(i not in interactive for i in queue)
                        matches = [i for i in queue if (i in interactive) == prefer_short]
                        if matches:
                            current = matches[0]
                            why = "interactive" if prefer_short else "background_budget"
                        else:
                            current, why = queue[0], "fifo"
                queue.remove(current)
                gap, dispatched, left = now - since[current], 1, quantum
        actual = tuple(row[k] for k in ("task_id","reason","dispatched","ready_wait_ms","budget_before_ms"))
        require(actual == (current or 0, why, dispatched, gap, budget),
                f"Week 5 independent oracle disagreement at tick {now}: {actual}")
        if current is not None:
            if current in interactive and budget:
                budget -= 1
            remaining[current] -= 1
            left -= 1
            if remaining[current] == 0:
                current = None
    require(not any(remaining.values()), "Oracle did not finish all tasks")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    out = p.parse_args().output.resolve()
    require(SIMULATOR.exists(), "Run make first")
    out.mkdir(parents=True, exist_ok=False)
    for sub in ("inputs", "tasks", "traces"):
        (out / sub).mkdir()
    summary = []
    options = [(f"RR{q}", "rr", q, 8, 20) for q in (2,4,8)]
    options += [(n,"interactive",q,b,a) for n,q,b,a in CONFIGURATIONS]
    source = ("src/scheduler_sim.c", "scripts/run_week3.py",
              "scripts/run_week5_model.py", "tests/test_week5_model.py")
    start = {p: sha256(ROOT / p) for p in source}
    for family, rows in WORKLOADS.items():
        path = out / "inputs" / (family + ".csv")
        with path.open("w", newline="") as fd:
            w = csv.writer(fd, lineterminator="\n")
            w.writerow(("id","class","arrival_ms","burst_ms"))
            w.writerows(rows)
        workload = read_workload(path)
        ref = {}
        for n, policy, quantum, budget, aging in options:
            run = f"{family}-{n}"
            trace_path = out / "traces" / (run+".csv")
            tasks_path = out / "tasks" / (run+".csv")
            res = subprocess.run([str(SIMULATOR), "--policy", policy, "--quantum", str(quantum),
                                  "--window", "20", "--budget", str(budget), "--aging", str(aging),
                                  "--trace", str(trace_path), str(path)], check=True, text=True,
                                 capture_output=True, timeout=15)
            tasks_path.write_text(res.stdout)
            tasks, trace = parse_tasks(res.stdout), read_trace(trace_path)
            m = validate_and_summarize(tasks, trace, workload, policy=policy, window=20, budget=budget)
            check_choice(trace, workload, policy, quantum, 20, budget, aging)
            m["interactive_max_ready_gap_ms"] = max((x["ready_wait_ms"] for x in trace if x["class"]=="interactive"), default=None)
            m["background_max_ready_gap_ms"] = max((x["ready_wait_ms"] for x in trace if x["class"]=="background"), default=None)
            if policy == "rr":
                ref[quantum] = m
            delta_fields = ("interactive_response_mean_ms", "interactive_waiting_mean_ms",
                             "background_max_ready_gap_ms", "background_finish_max_ms")
            deltas = {k.replace("_ms", "_delta_vs_rr_ms"): (m[k]-ref[quantum][k] if m[k] is not None else None)
                      for k in delta_fields}
            summary.append({"family":family, "configuration":n, "policy":policy, "quantum_ms":quantum,
                            "window_ms":20, "budget_ms":budget, "aging_ms":aging,
                            "matched_rr":f"RR{quantum}", **m, **deltas})
    with (out / "summary.csv").open("w", newline="") as fd:
        w = csv.DictWriter(fd, fieldnames=list(summary[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(summary)
    require(start == {p: sha256(ROOT / p) for p in source}, "Model source changed during run")
    meta = {"experiment":"Week 5 İP2 model, additional to A/A apparatus control",
            "date_utc":datetime.now(timezone.utc).isoformat(),
            "counts":{"families":len(WORKLOADS),"object_policy":21,"matched_rr":9,"total":len(summary)},
            "input_order":"arrival then numeric id; deterministic, no statistical repetitions",
            "source_sha256":start,"simulator_binary_sha256":sha256(SIMULATOR),
            "artifacts_sha256":{p.relative_to(out).as_posix():sha256(p) for p in sorted(out.rglob("*.csv"))}}
    (out / "manifest.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2)+"\n")
    print(f"{len(summary)} model cases with validated accounting and independent choice replay: {out}")

if __name__ == "__main__":
    main()

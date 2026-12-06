#!/usr/bin/env python3
"""Bounded exhaustive model checks, metamorphic relations and counterexamples."""
import argparse
import csv
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path
import platform
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Profile:
    quantum: int
    window: int
    budget: int
    aging: int


PROFILES = (Profile(1, 2, 1, 1), Profile(2, 3, 1, 2),
            Profile(3, 3, 2, 2), Profile(4, 4, 2, 3))
RR_CONTROL = Profile(4, 4, 2, 3)


def require(condition, name):
    if not condition:
        raise AssertionError(name)


def structured(text, kind):
    records = list(csv.DictReader(StringIO(text)))
    numeric = {
        "trace": ("time_ms", "task_id", "budget_before_ms", "budget_after_ms", "remaining_ms",
                  "ready_wait_ms", "window_index", "window_reset", "dispatched"),
        "task": ("id", "arrival_ms", "burst_ms", "start_ms", "finish_ms", "response_ms",
                 "waiting_ms", "turnaround_ms"),
    }
    return [{k: int(v) if k in numeric[kind] else v for k, v in row.items()} for row in records]


def execute(binary, folder, tasks, profile, policy):
    workload = folder / "input.csv"
    trace_path = folder / "trace.csv"
    trace_path.unlink(missing_ok=True)
    workload.write_text("id,class,arrival_ms,burst_ms\n" + "".join(
        f"{i},{kind},{a},{b}\n" for i, a, b, kind in tasks), encoding="utf-8")
    command = [str(binary), "--policy", policy, "--quantum", str(profile.quantum),
               "--window", str(profile.window), "--budget", str(profile.budget),
               "--aging", str(profile.aging), "--trace", str(trace_path), str(workload)]
    proc = subprocess.run(command, check=True, capture_output=True, text=True, timeout=5)
    return (sorted(structured(proc.stdout, "task"), key=lambda x: x["id"]),
            structured(trace_path.read_text(encoding="utf-8"), "trace"))


def conservation(tasks, metrics, trace, profile):
    """Independent work-conserving workload envelope, no selection oracle."""
    expected = {i: (a, b, kind) for i, a, b, kind in tasks}
    require(len(metrics) == len(tasks) and {r["id"] for r in metrics} == set(expected), "task set")
    slots = {i: [] for i in expected}
    credit = {i: b for i, (_, b, _) in expected.items()}
    online = 0
    previous_budget = profile.budget
    for t, row in enumerate(trace):
        for a, burst, _ in expected.values():
            if a == t:
                online += burst
        i = row["task_id"]
        require(row["time_ms"] == t, "contiguous clock")
        require(bool(i) == bool(online), "work conservation / false idle")
        reset = t % profile.window == 0
        before = profile.budget if reset else previous_budget
        require(row["window_index"] == t // profile.window and row["window_reset"] == reset,
                "window membership and reset")
        after = before
        if i:
            require(i in expected and expected[i][0] <= t and credit[i] > 0, "eligibility")
            kind = expected[i][2]
            require(row["class"] == kind, "class identity")
            if kind == "interactive":
                after = max(0, before - 1)
            slots[i].append(t)
            credit[i] -= 1
            online -= 1
            require(row["remaining_ms"] == credit[i], "task credit")
        else:
            require(row["class"] == "idle" and row["remaining_ms"] == 0, "idle representation")
        require((row["budget_before_ms"], row["budget_after_ms"]) == (before, after), "budget accounting")
        previous_budget = after
    require(trace and trace[-1]["task_id"] and not any(credit.values()), "termination / trailing idle")
    for row in metrics:
        i = row["id"]
        a, b, _ = expected[i]
        start, finish = slots[i][0], slots[i][-1] + 1
        require((row["arrival_ms"], row["burst_ms"], row["class"]) == expected[i], "metric identity")
        require((row["start_ms"], row["finish_ms"], row["response_ms"], row["waiting_ms"],
                 row["turnaround_ms"]) == (start, finish, start-a, finish-a-b, finish-a), "metric reconstruction")


def translated(original, shifted, horizon):
    tasks, trace = original
    new_tasks, new_trace = shifted
    for row in new_trace[:horizon]:
        require(row["task_id"] == 0 and row["dispatched"] == 0, "translation idle prefix")
    expected_tasks = [{k: v + horizon if k in ("arrival_ms", "start_ms", "finish_ms") else v
                       for k, v in row.items()} for row in tasks]
    expected_trace = [{**r, "time_ms": r["time_ms"] + horizon, "window_index": r["window_index"] + 1}
                      for r in trace]
    require((expected_tasks, expected_trace) == (new_tasks, new_trace[horizon:]), "window-aligned translation")


def rr_signature(result):
    metrics, trace = result
    return metrics, [(r["time_ms"], r["task_id"], r["reason"], r["remaining_ms"],
                      r["ready_wait_ms"], r["dispatched"]) for r in trace]


def witnesses(tasks, metrics, trace, profile):
    n = profile.aging
    # These hypotheses are deliberately stronger than the documented contract.
    totals = {}
    for row in trace:
        t = row["time_ms"]
        if row["class"] == "interactive":
            totals[t // profile.window] = totals.get(t // profile.window, 0) + 1
            if totals[t // profile.window] > profile.budget:
                yield "budget_is_hard_quota", t
                break
    for row in metrics:
        if row["response_ms"] > n:
            yield "aging_is_hard_response_bound", row["start_ms"]
            break
    for previous, current in zip(trace, trace[1:]):
        t, i = current["time_ms"], current["task_id"]
        continued = i and i == previous["task_id"] and not current["dispatched"]
        if continued and any(a == t and task_id != i for task_id, a, _, _ in tasks):
            yield "arrival_always_preempts", t
            break
    for previous, current in zip(trace, trace[1:]):
        if (current["window_reset"] and current["task_id"]
                and current["task_id"] == previous["task_id"] and not current["dispatched"]):
            yield "window_reset_always_preempts", current["time_ms"]
            break


def check(binary, folder):
    domain = list(product(range(3), range(1, 4), ("background", "interactive")))
    pairs = sorted(product(domain, repeat=2),
                   key=lambda pair: (sum(x[1] for x in pair), max(x[0] for x in pair), pair))
    records, first = [], {}
    counter = {"base_pairs": 0, "transform_runs": 0, "single_runs": 0, "rr_independence_runs": 0}
    for k, profile in enumerate(PROFILES, 1):
        for left, right in pairs:
            tasks = ((1, *left), (2, *right))
            for policy in ("interactive", "rr"):
                out = execute(binary, folder, tasks, profile, policy)
                counter["base_pairs"] += 1
                conservation(tasks, *out, profile)
                reverse = execute(binary, folder, tasks[::-1], profile, policy)
                require(out == reverse, "input order invariance")
                shift = [(i, a + profile.window, b, c) for i, a, b, c in tasks]
                shifted = execute(binary, folder, shift, profile, policy)
                translated(out, shifted, profile.window)
                counter["transform_runs"] += 2
                if policy == "rr":
                    alt = replace(RR_CONTROL, quantum=profile.quantum)
                    if profile == alt:
                        alt = Profile(profile.quantum, 2, 1, 1)
                    require(rr_signature(out) == rr_signature(execute(binary, folder, tasks, alt, "rr")),
                            "RR choice ignores window, budget and aging")
                    counter["rr_independence_runs"] += 1
                observations = list(witnesses(tasks, *out, profile)) if policy == "interactive" else []
                for name, at in observations:
                    key = (sum(x[2] for x in tasks), max(x[1] for x in tasks), left, right, k)
                    if name not in first or key < first[name][0]:
                        first[name] = (key, {"at_ms": at, "profile": profile.__dict__, "tasks": tasks,
                                             "task_metrics": out[0], "trace": out[1]})
                records.append([k, policy, *left, *right, out[0][0]["response_ms"],
                                out[0][1]["response_ms"], len(out[1]),
                                sum(r["task_id"] == 0 for r in out[1]),
                                "|".join(name for name, _ in observations)])
        for row in domain:
            tasks = ((1, *row),)
            a, b, _ = row
            for policy in ("interactive", "rr"):
                out = execute(binary, folder, tasks, profile, policy)
                conservation(tasks, *out, profile)
                require([r["task_id"] for r in out[1]] == [0]*a + [1]*b, "one-task analytic law")
                counter["single_runs"] += 1
    return records, {name: item[1] for name, item in sorted(first.items())}, counter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=ROOT / "build/scheduler_sim")
    parser.add_argument("--output", required=True, type=Path, help="A new directory; never overwrites archives.")
    parser.add_argument("--verify", type=Path, help="Compare rerun outputs byte-for-byte to this prior archive.")
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="kernel-week6-") as path:
        rows, examples, counts = check(args.binary.resolve(), Path(path))
    result = args.output
    with (result / "cases.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["profile", "policy", "task1_arrival", "task1_burst", "task1_class", "task2_arrival",
                         "task2_burst", "task2_class", "task1_response", "task2_response", "finish", "idle", "witnesses"])
        writer.writerows(rows)
    (result / "witnesses.json").write_text(json.dumps(examples, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    case_counts = {name: sum(name in r[-1].split("|") for r in rows) for name in examples}
    if args.verify:
        for name in ("cases.csv", "witnesses.json"):
            require((result / name).read_bytes() == (args.verify / name).read_bytes(), f"replay: {name}")
    source_files = [Path(__file__), ROOT / "src/scheduler_sim.c"]
    manifest = {"observed_at_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
                "compiler": subprocess.check_output(["gcc", "--version"], text=True).splitlines()[0],
                "machine": platform.machine(), "kernel": platform.release(),
                "profiles": [p.__dict__ for p in PROFILES], "counts": counts, "total_invocations": sum(counts.values()),
                "counterexample_case_counts": case_counts, "policy_scope": "userspace C model only",
                "sha256": {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in source_files}}
    (result / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

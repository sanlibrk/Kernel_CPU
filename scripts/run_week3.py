#!/usr/bin/env python3
"""Run the fixed week-three parameter pilot for the single-CPU reference model."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SIMULATOR = ROOT / "build" / "scheduler_sim"
WINDOW_MS = 20
CONFIGURATIONS = (
    ("P0", 4, 8, 20),
    ("P1", 2, 8, 20),
    ("P2", 8, 8, 20),
    ("P3", 4, 4, 20),
    ("P4", 4, 12, 20),
    ("P5", 4, 8, 10),
    ("P6", 4, 8, 40),
)
WORKLOADS = ("cpu_only", "interactive_pressure", "mixed")
TASK_FIELDS = (
    "id", "class", "arrival_ms", "burst_ms", "start_ms", "finish_ms",
    "response_ms", "waiting_ms", "turnaround_ms",
)
TRACE_FIELDS = (
    "time_ms", "task_id", "class", "reason", "budget_before_ms",
    "budget_after_ms", "remaining_ms", "ready_wait_ms", "window_index",
    "window_reset", "dispatched",
)
DISPATCH_REASONS = {"rr", "aging", "interactive", "background_budget", "fifo"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_tasks(text):
    reader = csv.DictReader(io.StringIO(text))
    require(tuple(reader.fieldnames or ()) == TASK_FIELDS, "Unexpected model CSV header")
    rows = []
    for row in reader:
        require(None not in row and all(v is not None for v in row.values()),
                "Incomplete or overlong model CSV row")
        rows.append({key: value if key == "class" else int(value)
                     for key, value in row.items()})
    require(bool(rows), "Model emitted no task records")
    return rows


def read_workload(path):
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle)
        require(tuple(reader.fieldnames or ()) == ("id", "class", "arrival_ms", "burst_ms"),
                "Unexpected workload CSV header")
        rows = [{key: value if key == "class" else int(value)
                 for key, value in row.items()} for row in reader]
    require(bool(rows), "Empty workload")
    return rows


def validate_and_summarize(tasks, trace, workload, *, policy, window, budget):
    """Check raw accounting before summarizing; values are model milliseconds."""
    require(policy in ("rr", "interactive"), "Unknown model policy")
    expected = {row["id"]: row for row in workload}
    actual = {row["id"]: row for row in tasks}
    require(len(expected) == len(workload) and len(actual) == len(tasks),
            "Duplicate task id")
    require(set(expected) == set(actual), "Input/output task ids differ")
    require(window > 0 and 0 < budget <= window, "Invalid window or budget")
    for task_id, row in actual.items():
        source = expected[task_id]
        require(row["class"] in ("interactive", "background"), "Unknown task class")
        for field in ("class", "arrival_ms", "burst_ms"):
            require(row[field] == source[field], "Task input fields changed")
        require(row["start_ms"] >= row["arrival_ms"] >= 0 and row["burst_ms"] > 0,
                "Task starts before arrival or has invalid demand")
        require(row["finish_ms"] > row["start_ms"], "Invalid task finish")
        require(row["response_ms"] == row["start_ms"] - row["arrival_ms"],
                "Invalid first response accounting")
        require(row["turnaround_ms"] == row["finish_ms"] - row["arrival_ms"],
                "Invalid turnaround accounting")
        require(row["waiting_ms"] == row["turnaround_ms"] - row["burst_ms"] >= 0,
                "Invalid waiting accounting")
        require(row["waiting_ms"] >= row["response_ms"], "Response exceeds total wait")

    makespan = max(row["finish_ms"] for row in tasks)
    require(len(trace) == makespan, "Trace does not cover every model time step")
    remaining = {task_id: row["burst_ms"] for task_id, row in expected.items()}
    first, last, dispatches = {}, {}, Counter()
    previous_budget = budget
    busy = idle = 0
    for now, tick in enumerate(trace):
        require(set(tick) == set(TRACE_FIELDS), "Unexpected trace CSV fields")
        require(tick["time_ms"] == now, "Non-contiguous trace time")
        require(tick["window_index"] == now // window, "Invalid trace window index")
        reset = int(now % window == 0)
        require(tick["window_reset"] == reset, "Invalid window reset marker")
        before = budget if reset else previous_budget
        require(tick["budget_before_ms"] == before, "Budget changed outside reset/work")
        require(tick["dispatched"] in (0, 1), "Invalid dispatch marker")
        require(tick["ready_wait_ms"] >= 0, "Negative dispatch wait")
        task_id = tick["task_id"]
        if task_id == 0:
            require(tick["class"] == "idle" and tick["reason"] == "idle",
                    "Invalid idle trace row")
            require(not tick["dispatched"] and tick["remaining_ms"] == 0 and
                    tick["ready_wait_ms"] == 0, "Invalid idle counters")
            require(not any(count > 0 and expected[i]["arrival_ms"] <= now
                            for i, count in remaining.items()),
                    "CPU idled while a task was ready")
            after = before
            idle += 1
        else:
            require(task_id in expected, "Unknown task in trace")
            source = expected[task_id]
            require(source["arrival_ms"] <= now and remaining[task_id] > 0,
                    "Task executed before arrival or after completion")
            require(tick["class"] == source["class"], "Trace class changed")
            if tick["dispatched"]:
                allowed = {"rr"} if policy == "rr" else DISPATCH_REASONS - {"rr"}
                require(tick["reason"] in allowed, "Invalid decision reason")
                dispatches[tick["reason"]] += 1
            else:
                require(tick["reason"] == "continue" and tick["ready_wait_ms"] == 0,
                        "Invalid continuation reason or wait")
                require(now > 0 and trace[now - 1]["task_id"] == task_id,
                        "Task changed without dispatch")
            first.setdefault(task_id, now)
            last[task_id] = now + 1
            remaining[task_id] -= 1
            require(tick["remaining_ms"] == remaining[task_id], "CPU demand not conserved")
            after = max(0, before - 1) if source["class"] == "interactive" else before
            busy += 1
        require(tick["budget_after_ms"] == after, "Budget not charged to interactive CPU")
        previous_budget = after
    require(all(value == 0 for value in remaining.values()), "Incomplete task in trace")
    for task_id, row in actual.items():
        require(first.get(task_id) == row["start_ms"] and last.get(task_id) == row["finish_ms"],
                "Task CSV start/finish disagrees with trace")
    require(busy == sum(row["burst_ms"] for row in tasks), "Total CPU demand changed")

    result = {"task_count": len(tasks), "makespan_ms": makespan, "busy_ms": busy,
              "idle_ms": idle, "dispatch_count": sum(dispatches.values())}
    for reason in sorted(DISPATCH_REASONS):
        result[f"{reason}_dispatch_count"] = dispatches[reason]
    for kind in ("interactive", "background"):
        group = [row for row in tasks if row["class"] == kind]
        result[f"{kind}_count"] = len(group)
        for field in ("response", "waiting", "turnaround"):
            result[f"{kind}_{field}_mean_ms"] = (
                statistics.mean(row[f"{field}_ms"] for row in group) if group else None)
        values = sorted(row["response_ms"] for row in group)
        result[f"{kind}_response_p95_ms"] = (
            values[math.ceil(len(values) * .95) - 1] if values else None)
        result[f"{kind}_finish_max_ms"] = max((row["finish_ms"] for row in group), default=None)
    return result


def read_trace(path):
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle)
        require(tuple(reader.fieldnames or ()) == TRACE_FIELDS, "Unexpected trace CSV header")
        return [{key: value if key in ("class", "reason") else int(value)
                 for key, value in row.items()} for row in reader]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes():
    paths = [ROOT / "Makefile", Path(__file__).resolve()]
    probe = ROOT / "scripts" / "check_kernel_support.py"
    if probe.is_file():
        paths.append(probe)
    for directory, pattern in (("src", "*.c"), ("tests", "test_*.py"),
                               ("workloads", "*.csv")):
        paths.extend(sorted((ROOT / directory).glob(pattern)))
    return {str(path.relative_to(ROOT)): sha256(path) for path in sorted(set(paths))}


def git_state():
    def read(*args):
        result = subprocess.run(["git", *args], cwd=ROOT, text=True,
                                capture_output=True, timeout=10, check=True)
        return result.stdout.strip()
    return {"commit": read("rev-parse", "HEAD"),
            "status_porcelain": read("status", "--porcelain"),
            "diff_sha256": hashlib.sha256(read("diff", "HEAD", "--", "src", "scripts",
                                              "tests", "workloads", "Makefile").encode()).hexdigest()}


def now_utc():
    return datetime.now(timezone.utc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        help="New output directory (default: results/hafta3/<UTC timestamp>)")
    args = parser.parse_args()
    require(SIMULATOR.is_file(), "Missing build/scheduler_sim; run make first")
    require(SIMULATOR.stat().st_mtime_ns >= (ROOT / "src/scheduler_sim.c").stat().st_mtime_ns,
            "Simulator source is newer than binary; run make first")
    started = now_utc()
    directory = (args.output or ROOT / "results" / "hafta3" /
                 started.strftime("%Y%m%dT%H%M%S-%fZ")).resolve()
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "tasks").mkdir()
    (directory / "traces").mkdir()
    initial_hashes = source_hashes()
    binary_hash = sha256(SIMULATOR)
    compiler = subprocess.run([os.environ.get("CC", "gcc"), "--version"],
                              capture_output=True, text=True, check=True, timeout=10)
    manifest = {
        "schema_version": 1,
        "experiment_kind": "deterministic_single_cpu_reference_model",
        "started_at_utc": started.isoformat(),
        "scope": "Model milliseconds; not measured Linux scheduling latency or kernel policy gain.",
        "repetition": "One run per unique input and configuration; identical repeats are not independent samples.",
        "parameters": [{"id": name, "quantum_ms": quantum, "window_ms": WINDOW_MS,
                        "budget_ms": budget, "aging_ms": aging}
                       for name, quantum, budget, aging in CONFIGURATIONS],
        "environment": {"system": platform.platform(), "kernel": platform.release(),
                        "python": platform.python_version(), "machine": platform.machine(),
                        "compiler": compiler.stdout.splitlines()[0],
                        "allowed_cpus": sorted(os.sched_getaffinity(0))
                        if hasattr(os, "sched_getaffinity") else None},
        "git": git_state(),
        "source_sha256": initial_hashes,
        "simulator_binary": {"path": str(SIMULATOR), "sha256": binary_hash},
        "runs": [],
    }
    summaries = []
    for workload_name in WORKLOADS:
        path = ROOT / "workloads" / f"{workload_name}.csv"
        workload = read_workload(path)
        references = {}
        specs = [(f"rr-q{q}", "rr", q, 8, 20)
                 for q in sorted({item[1] for item in CONFIGURATIONS})]
        specs += [(name, "interactive", quantum, budget, aging)
                  for name, quantum, budget, aging in CONFIGURATIONS]
        for name, policy, quantum, budget, aging in specs:
            run_id = f"{workload_name}-{name}"
            tasks_path = directory / "tasks" / f"{run_id}.csv"
            trace_path = directory / "traces" / f"{run_id}.csv"
            command = [str(SIMULATOR), "--policy", policy, "--quantum", str(quantum),
                       "--window", str(WINDOW_MS), "--budget", str(budget),
                       "--aging", str(aging), "--trace", str(trace_path), str(path)]
            completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                       check=True, timeout=30)
            with tasks_path.open("x") as handle:
                handle.write(completed.stdout)
            summary = validate_and_summarize(parse_tasks(completed.stdout), read_trace(trace_path),
                                             workload, policy=policy, window=WINDOW_MS, budget=budget)
            summary = {"run_id": run_id, "workload": workload_name, "configuration": name,
                       "policy": policy, "quantum_ms": quantum, "window_ms": WINDOW_MS,
                       "budget_ms": budget, "aging_ms": aging,
                       "matched_rr_run_id": f"{workload_name}-rr-q{quantum}", **summary}
            if policy == "rr":
                references[quantum] = summary
            reference = references[quantum]
            for metric in ("interactive_response_mean_ms", "interactive_waiting_mean_ms",
                           "background_turnaround_mean_ms", "background_finish_max_ms", "makespan_ms"):
                summary[metric.removesuffix("_ms") + "_delta_vs_rr_ms"] = (
                    summary[metric] - reference[metric] if summary[metric] is not None and
                    reference[metric] is not None else None)
            summaries.append(summary)
            manifest["runs"].append({"run_id": run_id, "command": command,
                                     "tasks_csv": str(tasks_path.relative_to(directory)),
                                     "trace_csv": str(trace_path.relative_to(directory)),
                                     "tasks_sha256": sha256(tasks_path), "trace_sha256": sha256(trace_path),
                                     "trace_accounting_validated": True})
    require(source_hashes() == initial_hashes and sha256(SIMULATOR) == binary_hash,
            "Source or simulator changed during pilot; discard this output and rerun")
    require(len(summaries) == 30, "Pilot matrix is incomplete")
    with (directory / "summary.csv").open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    manifest["run_count"] = {"interactive": 21, "rr": 9, "total": 30}
    manifest["summary_sha256"] = sha256(directory / "summary.csv")
    manifest["finished_at_utc"] = now_utc().isoformat()
    with (directory / "manifest.json").open("x") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"Results: {directory}")
    print("Validated 21 interactive pilot runs and 9 matched-quantum RR references (30 model runs).")
    print("Times are reference-model milliseconds; no custom Linux policy was loaded.")


if __name__ == "__main__":
    main()

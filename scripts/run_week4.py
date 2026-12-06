#!/usr/bin/env python3
"""Bounded, unprivileged Linux workload baseline. No scheduler is installed."""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import platform
import sys
import time

from check_kernel_support import collect

NANO = 1_000_000


def unit(iterations):
    """Fixed algorithm and iteration count; a unit is not CPU milliseconds."""
    n = 1
    for _ in range(iterations):
        n = (n * 1664525 + 1013904223) & 0xffffffff
    return n


def update_gap(previous, longest, timestamp, end):
    if not previous <= timestamp <= end:
        raise ValueError("invalid progress timestamp")
    return timestamp, max(longest, timestamp - previous)


def wait_until(instant):
    remaining = instant - time.monotonic_ns()
    if remaining > 0:
        time.sleep(remaining / 1_000_000_000)


def background(worker_id, control, result, iterations):
    control.send("ready")
    start, end = control.recv()
    control.close()
    wait_until(start)
    previous, longest, completed = start, 0, 0
    while time.monotonic_ns() < end:
        unit(iterations)
        timestamp = time.monotonic_ns()
        if timestamp > end:
            break
        previous, longest = update_gap(previous, longest, timestamp, end)
        completed += 1
    _, longest = update_gap(previous, longest, end, end)
    result.send({"worker": worker_id, "completed": completed,
                 "longest_no_progress_ns": longest})
    result.close()


def percentile(values, percent):
    """Nearest rank, not interpolation; None when no observations exist."""
    if not values:
        return None
    return sorted(values)[max(1, (percent * len(values) + 99) // 100) - 1]


def foreground(start, end, period, iterations):
    """One bounded stream: an arrival that overlaps a preceding period is missed."""
    records = []
    for due in range(start, end, period):
        wait_until(due)
        observed = time.monotonic_ns()
        if observed >= min(due + period, end):
            records.append({"due_offset_ns": due - start, "status": "missed",
                            "wake_ns": None, "response_ns": None})
            continue
        unit(iterations)
        finished = time.monotonic_ns()
        status = "complete" if finished <= end else "unfinished"
        records.append({"due_offset_ns": due - start, "status": status,
                        "wake_ns": observed - due,
                        "response_ns": finished - due if status == "complete" else None})
    return records


def profile(args):
    return {k: getattr(args, k) for k in (
        "window_ms", "period_ms", "workers", "foreground_iterations", "worker_iterations")}


def run(args):
    if platform.system() != "Linux" or not hasattr(os, "sched_getaffinity"):
        raise RuntimeError("Linux and CPU-affinity support required")
    probe = collect()
    state = probe["sched_ext_state"]
    if state.get("status") == "readable" and state.get("value") != "disabled":
        raise RuntimeError("sched_ext state is not explicitly disabled; refusing ordinary baseline")
    if os.sched_getscheduler(0) != os.SCHED_OTHER:
        raise RuntimeError("expected ordinary SCHED_OTHER")
    saved_affinity = os.sched_getaffinity(0)
    cpu = min(saved_affinity) if args.cpu is None else args.cpu
    if cpu not in saved_affinity:
        raise RuntimeError("requested CPU is outside current affinity")
    ctx = mp.get_context("fork")
    jobs = []
    try:
        os.sched_setaffinity(0, {cpu})
        with ExitStack() as stack:
            for number in range(args.workers):
                parent, child = ctx.Pipe()
                collector, sender = ctx.Pipe(duplex=False)
                for handle in (parent, child, collector, sender):
                    stack.callback(handle.close)
                p = ctx.Process(target=background, args=(number, child, sender,
                                                        args.worker_iterations))
                p.start()
                jobs.append((p, parent, collector))
                child.close()
                sender.close()
            for _, ctl, _ in jobs:
                if not ctl.poll(3) or ctl.recv() != "ready":
                    raise RuntimeError("worker did not initialize")
            start = time.monotonic_ns() + 100 * NANO
            end = start + args.window_ms * NANO
            for _, ctl, _ in jobs:
                ctl.send((start, end))
            rows = foreground(start, end, args.period_ms * NANO, args.foreground_iterations)
            workers = []
            for p, _, output in jobs:
                if not output.poll(3):
                    raise RuntimeError("worker results timed out")
                workers.append(output.recv())
                p.join(3)
                if p.exitcode != 0:
                    raise RuntimeError("worker exited unsuccessfully")
    finally:
        for p, _, _ in jobs:
            if p.is_alive():
                p.terminate()
                p.join(2)
                if p.is_alive():
                    p.kill()
                    p.join()
            p.close()
        os.sched_setaffinity(0, saved_affinity)
    counts = {s: sum(x["status"] == s for x in rows)
              for s in ("complete", "missed", "unfinished")}
    result = {
        "schema": 1, "experiment": "ordinary_linux_fixed_window",
        "policy_load_verified": False, "rollback_verified": False,
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "machine": {"kernel": platform.release(), "architecture": platform.machine(),
                    "cpu": cpu, "scheduler": "SCHED_OTHER", "python": platform.python_version(),
                    "sched_ext_state": state, "kernel_config": probe["kernel_config"]["values"]},
        "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "profile": profile(args), "foreground": rows, "background": workers,
        "summary": {"offered": len(rows), **counts,
                    "response_p95_ns": percentile([x["response_ns"] for x in rows
                                                   if x["response_ns"] is not None], 95),
                    "wake_p95_ns": percentile([x["wake_ns"] for x in rows
                                               if x["wake_ns"] is not None], 95),
                    "background_units": sum(w["completed"] for w in workers),
                    "longest_no_progress_ns": max((w["longest_no_progress_ns"]
                                                  for w in workers), default=None)}
    }
    return result


def bounded(lo, hi):
    def read(value):
        number = int(value)
        if lo <= number <= hi:
            return number
        raise argparse.ArgumentTypeError(f"must be between {lo} and {hi}")
    return read


def add_arguments(p):
    p.add_argument("--window-ms", type=bounded(100, 5000), default=500)
    p.add_argument("--period-ms", type=bounded(2, 1000), default=20)
    p.add_argument("--workers", type=bounded(0, 3), default=2)
    p.add_argument("--foreground-iterations", type=bounded(1, 20000), default=2000)
    p.add_argument("--worker-iterations", type=bounded(50, 30000), default=4000)
    p.add_argument("--cpu", type=bounded(0, 65535))
    return p


def main():
    p = add_arguments(argparse.ArgumentParser(description=__doc__))
    try:
        print(json.dumps(run(p.parse_args()), ensure_ascii=False, indent=2))
    except (OSError, RuntimeError) as error:
        print(f"week4: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()

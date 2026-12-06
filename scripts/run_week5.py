#!/usr/bin/env python3
"""Generate and verify a randomized, paired A/A Linux runner-control pilot."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import random
from statistics import median
import sys
import tempfile
import time

import run_week4 as w4

METRICS = ("offered", "complete", "missed", "unfinished", "response_p95_ns",
           "wake_p95_ns", "background_units", "longest_no_progress_ns")
LIMIT = 4 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact_int(value, low, high):
    return type(value) is int and low <= value <= high


def order_plan(count, seed):
    """AB and BA counts differ by at most one; flags label identical treatments."""
    rng = random.Random(seed)
    first = rng.choice(("AB", "BA"))
    second = "BA" if first == "AB" else "AB"
    orders = [first if i % 2 == 0 else second for i in range(count)]
    rng.shuffle(orders)
    return orders


def check_trial(raw, common):
    require(raw.get("schema") == 1 and raw.get("experiment") == "ordinary_linux_fixed_window",
            "unexpected measurement protocol")
    require(raw.get("policy_load_verified") is False and raw.get("rollback_verified") is False,
            "A/A source must contain no policy-load or rollback claim")
    require(raw["machine"].get("scheduler") == "SCHED_OTHER", "ordinary SCHED_OTHER required")
    state = raw["machine"]["sched_ext_state"]
    require(state["status"] != "readable" or state.get("value") == "disabled",
            "sched_ext is not recorded as disabled")
    identity = {k: raw[k] for k in ("machine", "profile", "implementation_sha256")}
    require(identity == common, "CPU, system, configuration, profile or implementation mismatch")
    p = raw["profile"]
    constraints = {"window_ms": (100, 5000), "period_ms": (2, 1000), "workers": (0, 3),
                   "foreground_iterations": (1, 20000), "worker_iterations": (50, 30000)}
    for name, limits in constraints.items():
        require(exact_int(p[name], *limits), f"invalid profile field: {name}")
    end, step = p["window_ms"] * w4.NANO, p["period_ms"] * w4.NANO
    rows, workers = raw["foreground"], raw["background"]
    expected = list(range(0, end, step))
    require(len(rows) == len(expected), "incorrect offered request count")
    for due, row in zip(expected, rows):
        require(row["due_offset_ns"] == due, "unexpected or out-of-order request")
        status, wake, response = row["status"], row["wake_ns"], row["response_ns"]
        require(status in ("complete", "missed", "unfinished"), "unknown request status")
        if status == "missed":
            require(wake is None and response is None, "missed request cannot have timings")
        else:
            require(exact_int(wake, 0, min(step, end - due) - 1), "invalid wake time")
            if status == "complete":
                require(exact_int(response, wake, end - due), "invalid response time")
            else:
                require(response is None, "unfinished request cannot have a response")
    require([w["worker"] for w in workers] == list(range(p["workers"])),
            "worker identities or count inconsistent")
    for w in workers:
        require(exact_int(w["completed"], 0, 10**9), "invalid worker count")
        require(exact_int(w["longest_no_progress_ns"], 0, end), "invalid worker gap")
        require(w["completed"] > 0 or w["longest_no_progress_ns"] == end,
                "a worker without completions must have a full-window gap")
    computed = {
        "offered": len(rows),
        **{s: sum(row["status"] == s for row in rows)
           for s in ("complete", "missed", "unfinished")},
        "response_p95_ns": w4.percentile([r["response_ns"] for r in rows if
                                          r["response_ns"] is not None], 95),
        "wake_p95_ns": w4.percentile([r["wake_ns"] for r in rows if r["wake_ns"] is not None], 95),
        "background_units": sum(w["completed"] for w in workers),
        "longest_no_progress_ns": max((w["longest_no_progress_ns"] for w in workers), default=None),
    }
    require(raw["summary"] == computed, "raw records and summary disagree")
    return computed


def analyze(raw):
    require(raw.get("schema") == 1 and raw.get("comparison") == "AA_runner_control",
            "only matched A/A data are accepted")
    seed, pairs = raw["seed"], raw["pairs"]
    require(exact_int(seed, 0, 2**31 - 1), "out-of-range seed")
    require(2 <= len(pairs) <= 10, "expected two to ten complete matched pairs")
    plan = order_plan(len(pairs), seed)
    first = pairs[0]["trials"][0]["result"]
    common = {k: first[k] for k in ("machine", "profile", "implementation_sha256")}
    seen_timestamps = []
    per_pair = []
    for i, (pair, order) in enumerate(zip(pairs, plan), 1):
        require(pair["pair"] == i and pair["order"] == order, "unexpected pair order")
        require([t["label"] for t in pair["trials"]] == list(order), "missing or misordered trial")
        summaries = {}
        for trial in pair["trials"]:
            item = trial["result"]
            ts = datetime.fromisoformat(item["observed_at_utc"])
            require(ts.tzinfo is not None, "measurement time must include an offset")
            seen_timestamps.append(ts)
            summaries[trial["label"]] = check_trial(item, common)
        a, b = summaries["A"], summaries["B"]
        per_pair.append({
            "pair": i, "order": order, "A": a, "B": b,
            "delta_B_minus_A": {k: b[k] - a[k] if b[k] is not None and a[k] is not None
                                else None for k in METRICS},
        })
    require(all(a < b for a, b in zip(seen_timestamps, seen_timestamps[1:])),
            "reused or out-of-order measurement timestamps")
    by_metric = {}
    for key in METRICS:
        values = [p["delta_B_minus_A"][key] for p in per_pair if
                  p["delta_B_minus_A"][key] is not None]
        by_metric[key] = {"pairs_with_values": len(values),
                          "median_delta": median(values) if values else None,
                          "lowest_delta": min(values) if values else None,
                          "highest_delta": max(values) if values else None}
    return {"schema": 1, "comparison": "AA_runner_control", "pairs": len(pairs),
            "seed": seed, "order_counts": {o: plan.count(o) for o in ("AB", "BA")},
            "profile": common["profile"], "metrics": by_metric, "per_pair": per_pair,
            "notes": ["A and B are identical ordinary Linux profiles, not different schedulers.",
                      "Deltas describe this sample only; no confidence interval or causal claim.",
                      "Response percentiles exclude missed and unfinished windows; check counts.",
                      "P95 is nearest rank; short windows can make it the maximum.",
                      "Separate guest policy load, scoping and rollback remain unverified."]}


def safe_write(destination, raw, summary):
    if destination.exists():
        raise ValueError("destination must not already exist")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".week5-") as temp:
        work = Path(temp) / "pilot"
        work.mkdir()
        files = {"raw.json": raw, "summary.json": summary}
        digests = []
        for name, value in files.items():
            path = work / name
            path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            digests.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {name}\n")
        (work / "sha256sums.txt").write_text("".join(digests), encoding="ascii")
        # A fresh empty destination reservation prevents replacement races.
        destination.mkdir()
        os.replace(work, destination)


def load_raw(path):
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    require(len(raw) <= LIMIT, "input exceeds JSON size limit")
    return json.loads(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    w4.add_arguments(p)
    p.add_argument("--pairs", type=w4.bounded(2, 10), default=6)
    p.add_argument("--seed", type=w4.bounded(0, 2**31 - 1), default=2209)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path, help="recompute the summary from a raw A/A JSON")
    args = p.parse_args()
    try:
        if args.verify is not None:
            print(json.dumps(analyze(load_raw(args.verify)), indent=2, ensure_ascii=False))
            return
        if args.output.exists():
            raise ValueError("destination must not already exist")
        orders = order_plan(args.pairs, args.seed)
        raw = {"schema": 1, "comparison": "AA_runner_control", "seed": args.seed, "pairs": []}
        for i, order in enumerate(orders, 1):
            trials = []
            for label in order:
                trials.append({"label": label, "result": w4.run(args)})
                time.sleep(0.03)
            raw["pairs"].append({"pair": i, "order": order, "trials": trials})
        safe_write(args.output, raw, analyze(raw))
        print(args.output)
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, IndexError, AttributeError) as error:
        print(f"week5: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()

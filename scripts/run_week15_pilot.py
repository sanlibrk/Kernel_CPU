#!/usr/bin/env python3
"""Re-run and independently verify a stock-Linux A/A measurement pilot."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
from statistics import median
import sys
import time
from types import SimpleNamespace

import run_week4 as baseline
from run_week5 import check_trial, order_plan, require

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = ROOT / "docs/hafta15/pilot_protokolu.json"
HASHED_SOURCES = ("docs/hafta15/pilot_protokolu.json", "scripts/run_week4.py",
                  "scripts/run_week5.py", "scripts/run_week15_pilot.py",
                  "scripts/check_kernel_support.py")
METRICS = ("offered", "complete", "missed", "unfinished", "wake_p95_ns",
           "response_p95_ns", "background_units", "longest_no_progress_ns")
MAX_JSON = 8 * 1024 * 1024


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_digests():
    return {name: sha256(ROOT / name) for name in HASHED_SOURCES}


def read_json(path):
    def pairs_no_duplicates(pairs):
        d = dict(pairs)
        require(len(d) == len(pairs), "duplicate JSON member")
        return d
    with path.open("rb") as stream:
        data = stream.read(MAX_JSON + 1)
    require(len(data) <= MAX_JSON, "input exceeds JSON size limit")
    return json.loads(data, object_pairs_hook=pairs_no_duplicates)


def json_write(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) +
                    "\n", encoding="utf-8")


def utc_stamp(value):
    t = datetime.fromisoformat(value)
    require(t.utcoffset() == timezone.utc.utcoffset(t), "UTC timestamp required")
    return t


def measured_trial(label, options):
    start = time.monotonic_ns()
    result = baseline.run(options)
    stop = time.monotonic_ns()
    return {"label": label, "elapsed_ns": stop - start, "result": result}


def collect():
    protocol = read_json(PROTOCOL)
    order = order_plan(protocol["pairs"], protocol["seed"])
    options = SimpleNamespace(**protocol["profile"], cpu=None)
    cpu = min(os.sched_getaffinity(0))
    options.cpu = cpu
    cgroup_path = Path("/sys/fs/cgroup/cpu.max")
    cgroup_cpu_max = cgroup_path.read_text(encoding="ascii").strip() if cgroup_path.is_file() else None
    provenance = {
        "sources_sha256": source_digests(),
        "runtime": {
            "scope": "Linux execution container; no scheduler was loaded or changed",
            "pinned_cpu": cpu,
            "cpu_max_at_visible_cgroup_root": cgroup_cpu_max,
            "position_1_and_2_share_profile": True,
            "order_interpretation": "AB and BA are positions for identical stock runs",
        },
    }
    return {"schema": 1, "kind": "stock_linux_AA", "protocol": protocol,
            "provenance": provenance,
            "warmup": [measured_trial("W", options) for _ in range(protocol["warmup_runs"])],
            "pairs": [{"id": n, "order": o, "runs": [measured_trial(label, options) for label in o]}
                      for n, o in enumerate(order, 1)]}


def central(values, signed=False):
    values = [x for x in values if x is not None]
    result = {"n": len(values), "min": None, "median": None, "max": None}
    if values:
        result.update(min=min(values), median=median(values), max=max(values))
    if signed:
        result["p90_absolute_delta"] = baseline.percentile([abs(x) for x in values], 90)
    return result


def percent_delta(new, old):
    if new is None or old is None or old <= 0:
        return None
    return float(100 * Fraction(new - old, old))


def compare_ready_pairs(arithmetic_input):
    """Future A/B arithmetic-only contract. Does not ingest or authenticate measurements.

    Only call this with stock/P0 summaries whose pairing and same-guest evidence have
    been independently established. Output is never an attestation of a live A/B run.
    """
    require(isinstance(arithmetic_input, list) and len(arithmetic_input) >= 2,
            "at least two pairs are required")
    out = []
    for index, pair in enumerate(arithmetic_input, 1):
        require(set(pair) == {"stock", "p0"}, "explicit stock and P0 required")
        a, b = pair["stock"], pair["p0"]
        reasons = []
        for record in (a, b):
            for k in ("offered", "complete", "missed", "unfinished", "background_units"):
                require(type(record[k]) is int and record[k] >= 0, f"invalid {k}")
            require(record["offered"] > 0 and
                    record["offered"] == record["complete"] + record["missed"] + record["unfinished"],
                    "offered count must match all statuses")
            wake = record["wake_p95_ns"]
            require((record["complete"] + record["unfinished"] == 0 and wake is None)
                    or (record["complete"] + record["unfinished"] > 0
                        and type(wake) is int and wake >= 0),
                    "invalid or missing P95 for available started requests")
        if a["offered"] != b["offered"]:
            reasons.append("different offered counts")
        if any(record["missed"] or record["unfinished"] for record in (a, b)):
            reasons.append("missed or unfinished requests")
        wake_ratio = (None if a["wake_p95_ns"] in (None, 0) or b["wake_p95_ns"] is None else
                      Fraction(b["wake_p95_ns"], a["wake_p95_ns"]))
        progress_ratio = (None if not a["background_units"] else
                          Fraction(b["background_units"], a["background_units"]))
        if wake_ratio is None:
            reasons.append("undefined wake ratio")
        if progress_ratio is None:
            reasons.append("undefined progress ratio")
        hit = (None if reasons else
               wake_ratio <= Fraction(4, 5) and progress_ratio >= Fraction(9, 10))
        out.append({"pair": index, "stock": a, "p0": b, "ineligible_reasons": reasons,
                    "wake_ratio": None if wake_ratio is None else float(wake_ratio),
                    "progress_ratio": None if progress_ratio is None else float(progress_ratio),
                    "both_thresholds_met": hit})
    eligible = [r for r in out if r["both_thresholds_met"] is not None]
    return {"analysis": "future_AB_arithmetic_only", "evidence_verified": False,
            "all_pairs_eligible": len(eligible) == len(out), "pairs": out,
            "pairs_meeting_both_thresholds": sum(r["both_thresholds_met"] for r in eligible),
            "overall_performance_claim": None}


def analyze(raw):
    require(raw.get("schema") == 1 and raw.get("kind") == "stock_linux_AA",
            "this verifier accepts actual stock-only A/A data, not A/B")
    protocol = read_json(PROTOCOL)
    require(raw["protocol"] == protocol, "preregistered protocol differs")
    require(raw["provenance"]["sources_sha256"] == source_digests(), "source/protocol identity mismatch")
    runtime = raw["provenance"]["runtime"]
    require(runtime["scope"] == "Linux execution container; no scheduler was loaded or changed"
            and runtime["position_1_and_2_share_profile"] is True,
            "unexpected runtime provenance")
    plan = order_plan(protocol["pairs"], protocol["seed"])
    require(len(raw["pairs"]) == len(plan), "incomplete pair series")
    require(len(raw["warmup"]) == protocol["warmup_runs"], "warmup count mismatch")
    first = raw["warmup"][0]["result"]
    common = {k: first[k] for k in ("machine", "profile", "implementation_sha256")}
    require(common["profile"] == protocol["profile"], "profile differs from preregistration")
    require(common["machine"]["cpu"] == runtime["pinned_cpu"], "CPU identity mismatch")
    require(common["implementation_sha256"] == source_digests()["scripts/run_week4.py"],
            "measurement runner identity mismatch")
    last_timestamp = None

    def trial_stats(item):
        nonlocal last_timestamp
        elapsed = item["elapsed_ns"]
        require(type(elapsed) is int and elapsed >= protocol["profile"]["window_ms"] * baseline.NANO,
                "wall time shorter than measurement window")
        value = item["result"]
        ts = utc_stamp(value["observed_at_utc"])
        require(last_timestamp is None or ts > last_timestamp, "stale or reordered timestamps")
        last_timestamp = ts
        stats = check_trial(value, common)
        return {**stats, "workers": value["background"]}

    for warmup in raw["warmup"]:
        require(warmup["label"] == "W", "mislabelled warmup")
        trial_stats(warmup)
    pairs = []
    for index, (pair, order) in enumerate(zip(raw["pairs"], plan), 1):
        require(pair["id"] == index and pair["order"] == order, "incorrect seeded pair order")
        require([t["label"] for t in pair["runs"]] == list(order), "pair missing or mislabelled")
        result = {t["label"]: trial_stats(t) for t in pair["runs"]}
        a, b = result["A"], result["B"]
        pairs.append({"id": index, "order": order, **result,
                      "B_minus_A": {k: b[k] - a[k] if a[k] is not None and b[k] is not None
                                    else None for k in METRICS},
                      "B_minus_A_pct": {k: percent_delta(b[k], a[k])
                                        for k in ("wake_p95_ns", "background_units")}})
    runs = [p[label] for p in pairs for label in "AB"]
    return {
        "schema": 1, "kind": "stock_linux_AA", "p0_runs": 0, "AB_performance_claim": None,
        "pairs": len(pairs), "warmup_excluded": len(raw["warmup"]),
        "order_counts": {o: plan.count(o) for o in ("AB", "BA")},
        "profile": protocol["profile"], "machine": common["machine"],
        "total_offered": sum(x["offered"] for x in runs),
        "total_complete": sum(x["complete"] for x in runs),
        "total_missed": sum(x["missed"] for x in runs),
        "total_unfinished": sum(x["unfinished"] for x in runs),
        "run_metric_statistics": {k: central([r[k] for r in runs]) for k in METRICS},
        "B_minus_A_statistics": {k: central([p["B_minus_A"][k] for p in pairs], signed=True)
                                 for k in METRICS},
        "relative_B_minus_A_statistics": {k: central([p["B_minus_A_pct"][k] for p in pairs], True)
                                         for k in ("wake_p95_ns", "background_units")},
        "relative_wake_by_order": {o: central([p["B_minus_A_pct"]["wake_p95_ns"] for p in pairs
                                             if p["order"] == o], True) for o in ("AB", "BA")},
        "first_observation_utc": raw["pairs"][0]["runs"][0]["result"]["observed_at_utc"],
        "last_observation_utc": raw["pairs"][-1]["runs"][-1]["result"]["observed_at_utc"],
        "per_pair": pairs,
    }


def verify(directory):
    expected = [f"{sha256(directory / name)}  {name}"
                for name in ("raw.json", "summary.json")]
    require((directory / "sha256sums.txt").read_text(encoding="ascii").splitlines() == expected,
            "archive digest mismatch")
    derived = analyze(read_json(directory / "raw.json"))
    require(derived == read_json(directory / "summary.json"), "stored and recalculated summary differ")
    return derived


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cli = parser.add_mutually_exclusive_group(required=True)
    cli.add_argument("--output", type=Path, help="new output directory")
    cli.add_argument("--verify", type=Path, help="verify archive, no workload run")
    args = parser.parse_args()
    try:
        if args.verify:
            summary = verify(args.verify)
        else:
            require(not args.output.exists(), "output directory must be new")
            raw = collect()
            summary = analyze(raw)
            args.output.mkdir(parents=True, exist_ok=False)
            json_write(args.output / "raw.json", raw)
            json_write(args.output / "summary.json", summary)
            (args.output / "sha256sums.txt").write_text("".join(
                f"{sha256(args.output / name)}  {name}\n"
                for name in ("raw.json", "summary.json")), encoding="ascii")
        print(json.dumps({k: v for k, v in summary.items() if k != "per_pair"},
                         ensure_ascii=False, indent=2))
    except (ValueError, RuntimeError, OSError, KeyError, TypeError, IndexError) as error:
        print(f"week15: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

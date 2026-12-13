#!/usr/bin/env python3
"""Compare real C-model traces against explicitly simulated P0 helper inputs."""
import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path
import subprocess
import tempfile

from run_week12_contract import (A, B, MAX, MS, ROOT, W, HEADER, ADAPTER, Contract,
                                 build_adapter, digest)

MODEL = ROOT / "src/scheduler_sim.c"
MODEL_TASKS = "id,class,arrival_ms,burst_ms\n"
P0_FLAGS = ["--policy", "interactive", "--quantum", "4", "--window", "20",
            "--budget", "8", "--aging", "20"]
FAMILIES = ("preemption", "tie", "window")
CLASS = {0: "interactive", 1: "background"}


def compile_model(target, cc):
    subprocess.run([*cc, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                    "-pedantic", str(MODEL), "-o", str(target)], check=True)


def execute(model, directory, name, inputs):
    directory.mkdir()
    workload, trace = directory / "input.csv", directory / "trace.csv"
    workload.write_text(MODEL_TASKS + "".join(",".join(map(str, r)) + "\n" for r in inputs))
    completed = subprocess.run([str(model), *P0_FLAGS, "--trace", str(trace), str(workload)],
                               capture_output=True, check=True, text=True, timeout=8)
    lines = []
    for row in csv.DictReader(io.StringIO(trace.read_text())):
        lines.append({key: int(value) if key not in ("class", "reason") else value
                      for key, value in row.items()})
    if any(row["time_ms"] != i for i, row in enumerate(lines)):
        raise AssertionError("non-contiguous C trace")
    known = {row[0]: row for row in inputs}
    counts = Counter(row["task_id"] for row in lines if row["task_id"])
    if counts != {i: task[-1] for i, task in known.items()}:
        raise AssertionError("C trace does not conserve declared CPU demand")
    if any(row["task_id"] and (row["class"] != known[row["task_id"]][1]
                            or row["time_ms"] < known[row["task_id"]][2]) for row in lines):
        raise AssertionError("ineligible C trace task")
    (directory / "tasks.csv").write_text(completed.stdout)
    return lines


def expect(value, expected, label):
    if value != expected:
        raise AssertionError(f"{label}: expected {expected!r}, observed {value!r}")


def run(output):
    output.mkdir(parents=True, exist_ok=False)
    records = []
    with tempfile.TemporaryDirectory(prefix="kernel-week13-") as temp:
        temp = Path(temp)
        cc = build_adapter(temp / "contract.so")
        contract = Contract(temp / "contract.so")
        model = temp / "scheduler_sim"
        compile_model(model, cc)

        for name, arrival, demand, decision, assumption in [
            ("preemption_mid_quantum", 9, 20, 9, "no dispatch or stop callback before expiry at t=12"),
            ("preemption_at_boundary", 8, 20, 8, "dispatch boundary exposed at t=8"),
            ("preemption_after_finish", 9, 9, 9, "dispatch boundary exposed by completion at t=9"),
        ]:
            tasks = [(1, "interactive", 0, demand), (2, "background", arrival, 5)]
            trace = execute(model, output / name, name, tasks)
            previous, row = trace[decision-1:decision+1]
            expect((previous["task_id"], row["task_id"], row["dispatched"], row["budget_before_ms"]),
                   (1, 2, 1, 0), name)
            if name.endswith("mid_quantum"):
                portable = {"event": "continued by stipulation; helper not called",
                            "selected_class": "interactive"}
                expect((trace[8]["task_id"], trace[8]["dispatched"]), (1, 1), name)
            elif name.endswith("at_boundary"):
                pick = contract.pick(0, 0, B)
                expect(pick, (1, 7), name)
                portable = {"event": "explicit dispatch", "helper_inputs_ns": [0, 0, B],
                            "selected_class": CLASS[pick[0]], "reason_code": pick[1]}
            else:
                pick = contract.pick(MAX, 0, B + MS)
                expect(pick, (1, 9), name)
                portable = {"event": "explicit dispatch", "helper_inputs_ns": [MAX, 0, B + MS],
                            "selected_class": CLASS[pick[0]], "reason_code": pick[1]}
            records.append(dict(case=name, family="preemption", assumption=assumption,
                                model_native_row=row, portable=portable, agreement=portable["selected_class"] == row["class"]))

        for name, b_id, i_id, b_at, i_at, selected in [
            ("tie_aged_background_id_first", 10, 11, 9, 9, 10),
            ("tie_aged_interactive_id_first", 11, 10, 9, 9, 10),
            ("tie_aged_background_strictly_older", 10, 11, 9, 10, 10),
        ]:
            tasks = [(i, "background", 0, 6) for i in range(1, 9)]
            tasks += [(9, "interactive", 0, 8), (b_id, "background", b_at, 2), (i_id, "interactive", i_at, 2)]
            trace = execute(model, output / name, name, tasks)
            row = trace[40]
            expect((row["task_id"], row["reason"], row["ready_wait_ms"]),
                   (selected, "aging", 40 - (b_at if row["class"] == "background" else i_at)), name)
            if any(r["task_id"] in (b_id, i_id) for r in trace[:40]):
                raise AssertionError("witness jobs must still have their original wait ages")
            # Infer assumed head ages only for this crafted case: past background requeues
            # occurred at t>=12 and therefore cannot be older than the witness heads.
            for task in range(1, 9):
                slots = [r["time_ms"] for r in trace[:40] if r["task_id"] == task]
                if len(slots) != 4 or slots[-1] + 1 <= b_at:
                    raise AssertionError("background head assumption not established")
            wi, wb = (40-i_at) * MS, (40-b_at) * MS
            picked = contract.pick(wi, wb, 0)
            expect(picked, ((1, 5) if b_at < i_at else (0, 4)), name)
            records.append(dict(case=name, family="tie",
                                assumption="explicit comparison of oldest class heads, not a real DSQ replay",
                                model_native_row=row, portable=dict(helper_inputs_ns=[wi, wb, 0],
                                selected_class=CLASS[picked[0]], reason_code=picked[1]),
                                agreement=CLASS[picked[0]] == row["class"]))

        for name, start, stop, model_bins, helper_final in [
            ("window_stops_at_edge", 16, 20, {"0": 4}, 0),
            ("window_crosses_edge", 18, 22, {"0": 2, "1": 2}, 2),
            ("window_inside_one_window", 21, 24, {"1": 3}, 3),
        ]:
            trace = execute(model, output / name, name, [(1, "interactive", start, stop-start)])
            bins = Counter()
            native = [r for r in trace if r["task_id"] == 1]
            for row in native:
                bins[str(row["window_index"])] += row["budget_before_ms"] - row["budget_after_ms"]
            expect(dict(bins), model_bins, name)
            expect([r["time_ms"] for r in native], list(range(start, stop)), name)
            clipped = contract.overlap(start * MS, stop * MS)
            expect(clipped, helper_final * MS, name)
            # A synthetic stop event reports one whole observed interval.
            # The helper records only the intersection with the window containing stop.
            expect(contract.available(clipped), B - clipped, name)
            records.append(dict(case=name, family="window", model_native_rows=native,
                                model_charged_by_window_ms=dict(bins), portable=dict(
                                helper_inputs_ns=[start * MS, stop * MS],
                                stop_window=stop*MS//W, clipped_ns=clipped,
                                cumulative_from_this_stop_only_ns=clipped),
                                assumption="one explicitly simulated stop; no live CPU or timing assertion",
                                agreement=sum(bins.values()) * MS == clipped))

    expected_disagreements = {"preemption_mid_quantum", "tie_aged_background_id_first",
                              "window_stops_at_edge", "window_crosses_edge"}
    expect({w["case"] for w in records if not w["agreement"]}, expected_disagreements, "witness set")
    (output / "witnesses.json").write_text(json.dumps(records, indent=2) + "\n")
    summary = dict(scope="live C model plus compiled P0 helper; no BPF callbacks or guest executed",
                   cases=len(records), matches=sum(r["agreement"] for r in records),
                   disagreements=len(expected_disagreements), families={
                       f: {"cases": sum(x["family"] == f for x in records),
                           "disagreements": sum(x["family"] == f and not x["agreement"] for x in records)}
                       for f in FAMILIES}, sources={str(p.relative_to(ROOT)): digest(p)
                       for p in (MODEL, HEADER, ADAPTER, Path(__file__).resolve(),
                                 Path(__file__).with_name("run_week12_contract.py").resolve())},
                   compiler=subprocess.check_output([*cc, "--version"], text=True).splitlines()[0])
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (output / "sha256sums.txt").write_text("".join(
        f"{digest(p)}  {p.relative_to(output)}\n" for p in sorted(output.rglob("*"))
        if p.is_file() and p.name != "sha256sums.txt"))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    print(json.dumps(run(ap.parse_args().output), indent=2))

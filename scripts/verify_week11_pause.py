#!/usr/bin/env python3
"""Validate two cold-boot logs from the bounded Week 11 functional test."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re

from verify_week9_guest import COUNTERS, UNITS, checksum, mark_progress, need
from verify_week10_recovery import ARTIFACTS

MODES = ("CONTROL", "PAUSE")


def parse(log):
    need("W11_FAIL" not in log and "Kernel panic" not in log, "guest failed")
    need("7.0.0-14-generic" in log and "kernel_week9_lab=isolated-single-vcpu" in log, "unexpected guest")
    begin, end = (re.findall(rf"^W9_HOST_{mark} (\d{{4}}-\d\d-\d\dT\d\d:\d\d:\d\dZ)$", log, re.M)
                  for mark in ("BEGIN", "END"))
    need(len(begin) == len(end) == 1 and
         datetime.fromisoformat(begin[0]) <= datetime.fromisoformat(end[0]), "missing/reversed UTC bounds")
    digests = {}
    for name in ARTIFACTS:
        matches = re.findall(rf"^([0-9a-f]{{64}})  \S*/{re.escape(name)}$", log, re.M)
        need(len(matches) == 1, f"missing or duplicate artifact: {name}")
        digests[name] = matches[0]
    lifecycle = re.findall(r'sched_ext: BPF scheduler "kernel_cpu_p0" ([^\n]+)', log)
    need(lifecycle == ["enabled (partial)", "disabled (unregistered from user space)"] * len(MODES),
         "kernel lifecycle mismatch")
    events = re.findall(r"^(?:W11_\w+|W9_(?:PROGRESS|TRANSITION|STATS)) .+$", log, re.M)
    need(events[:1] == ["W11_BOOT disabled seq=0"] and events[-1:] == ["W11_COMPLETE seq=2"], "boot boundaries")
    cursor = iter(events[1:-1])

    def take():
        val = next(cursor, None)
        need(val is not None, "incomplete trial")
        return val

    trials = []
    for seq, mode in enumerate(MODES, 1):
        trial = f"trial={seq}"
        need(take() == f"W11_BEGIN {trial} mode={mode} prev={seq - 1}", "wrong matrix")
        loader = re.fullmatch(rf"W11_ATTACHED {trial} seq={seq} loader_pid=([1-9]\d*)", take())
        need(loader is not None, "attachment missing")
        pid = loader[1]
        worker = re.fullmatch(rf"W9_TRANSITION phase=attached pid=([1-9]\d*) policy=7 ext=1 "
                              rf"units={UNITS} checksum={checksum(9)}", take())
        need(worker is not None and worker[1] != pid, "enrolled observer missing")
        state = "T" if mode == "PAUSE" else "running"
        need(take() == f"W11_WINDOW {trial} loader_pid={pid} state={state} seq={seq}", "window state mismatch")
        need(mark_progress(take(), "default", 0), "default scope/progress missing")
        group = {take() for _ in range(3)}
        need(len(group) == 3 and all(any(mark_progress(x, "custom", k) for x in group)
                                     for k in range(3)), "custom work checksum/class")
        if mode == "PAUSE":
            need(take() == f"W11_HELD {trial} loader_pid={pid} state=T seq={seq}", "loader stop not maintained")
        need(take() == f"W11_RUNNING {trial} loader_pid={pid} seq={seq}", "loader resume without reattach missing")
        stats = re.fullmatch(r"W9_STATS " + " ".join(f"{k}=(\\d+)" for k in COUNTERS), take())
        need(stats is not None and all(int(stats[COUNTERS.index(k)+1]) > 0 for k in ("run_i", "run_b")),
             "normal teardown telemetry missing")
        need(take() == f"W11_FALLBACK {trial} seq={seq}", "fallback sequence mismatch")
        need(take() == f"W9_TRANSITION phase=restored pid={worker[1]} policy=7 ext=0 "
                       f"units={UNITS} checksum={checksum(9, 2*UNITS)}", "same-PID/checksum fallback missing")
        need(mark_progress(take(), "default", 0) and take() == f"W11_PASS {trial}", "post-fallback progress")
        trials.append(dict(trial=seq, mode=mode, loader_pid=int(pid), observer_pid=int(worker[1]),
                           paused_without_detach=mode == "PAUSE", custom_worker_completions=3))
    need(next(cursor, None) is None, "trailing trial events")
    return dict(start_utc=begin[0], end_utc=end[0], artifacts=digests, trials=trials)


def derive(directory):
    boots = [parse((directory / f"boot-{k}.log").read_text()) for k in "ab"]
    need(boots[0]["artifacts"] == boots[1]["artifacts"], "changed guest artifacts")
    need(boots[0]["end_utc"] <= boots[1]["start_utc"], "overlapping or reversed boots")
    trials = [t for b in boots for t in b["trials"]]
    return dict(scope="bounded loader pause/resume, isolated single-vCPU sched_ext functional exercise",
                boots=boots, controls=2, paused_without_detach=sum(t["paused_without_detach"] for t in trials),
                same_pid_restores=len(trials), custom_worker_completions=sum(t["custom_worker_completions"] for t in trials))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    args = cli.parse_args()
    print(json.dumps(derive(args.directory), indent=2, sort_keys=True))

#!/usr/bin/env python3
"""Validate cold-boot serial evidence for normal and abrupt loader exits."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from verify_week9_guest import need, checksum, mark_progress, UNITS, COUNTERS

MODES = ("TERM", "KILL", "KILL", "TERM")
FILES = {"boot-a.log", "boot-b.log", "build.txt", "inputs.json", "summary.json", "tests.txt"}
SOURCES = {"scripts/hafta10/guest-init.sh", "scripts/hafta10/run_recovery.sh",
           "scripts/verify_week10_recovery.py", "scripts/verify_week9_guest.py",
           "scripts/hafta9/build.sh", "scripts/hafta9/mkinit.py", "scripts/hafta9/run_guest.sh",
           "src/hafta9/kcpu_p0.bpf.c", "src/hafta9/kcpu_p0.c", "src/hafta9/p0_contract.h",
           "src/hafta9/guest_probe.c"}
ARTIFACTS = ("vmlinuz-7.0.0-14-generic", "initramfs.cpio.gz", "vmlinux", "kcpu_p0", "guest_probe")


def parse(log):
    need("W10_FAIL" not in log and "Kernel panic" not in log, "guest failed")
    need("7.0.0-14-generic" in log and "kernel_week9_lab=isolated-single-vcpu" in log, "unexpected guest")
    start, end = (re.findall(rf"^W9_HOST_{mark} (\d{{4}}-\d\d-\d\dT\d\d:\d\d:\d\dZ)$", log, re.M)
                  for mark in ("BEGIN", "END"))
    need(len(start) == len(end) == 1 and
         datetime.fromisoformat(start[0]) <= datetime.fromisoformat(end[0]), "missing/reversed UTC bounds")
    artifacts = {}
    for name in ARTIFACTS:
        matches = re.findall(rf"^([0-9a-f]{{64}})  \S*/{re.escape(name)}$", log, re.M)
        need(len(matches) == 1, f"missing or duplicate artifact: {name}")
        artifacts[name] = matches[0]
    kernel = re.findall(r'sched_ext: BPF scheduler "kernel_cpu_p0" ([^\n]+)', log)
    need(kernel == ["enabled (partial)", "disabled (unregistered from user space)"] * 4,
         "missing or unordered kernel lifecycle records")
    events = re.findall(r"^(?:W10_\w+|W9_(?:PROGRESS|TRANSITION|STATS)) .+$", log, re.M)
    need(events[0:1] == ["W10_BOOT disabled seq=0"] and events[-1:] == ["W10_COMPLETE seq=4"], "boot boundaries")
    cursor = 1

    def take():
        nonlocal cursor
        need(cursor < len(events)-1, "truncated trial")
        val = events[cursor]
        cursor += 1
        return val

    trials = []
    for trial, mode in enumerate(MODES, 1):
        prefix = f"trial={trial}"
        need(take() == f"W10_BEGIN {prefix} mode={mode} prev={trial-1}", "missing/incorrect trial")
        need(take() == f"W10_ATTACHED {prefix} name=kernel_cpu_p0 seq={trial}", "attach identity/sequence")
        need(mark_progress(take(), "default", 0), "ordinary task changed class")
        group = {take() for _ in range(3)}
        need(len(group) == 3 and all(any(mark_progress(x, "custom", k) for x in group)
                                     for k in range(3)), "custom work checksum/class")
        before = re.fullmatch(rf"W9_TRANSITION phase=attached pid=([1-9]\d*) policy=7 ext=1 "
                              rf"units={UNITS} checksum={checksum(9)}", take())
        need(before is not None, "invalid enrolled probe")
        graceful = int(mode == "TERM")
        code = 0 if graceful else 137
        if graceful:
            stats = re.fullmatch(r"W9_STATS " + " ".join(f"{k}=(\\d+)" for k in COUNTERS), take())
            need(stats is not None and all(int(stats[COUNTERS.index(k)+1]) > 0
                                          for k in ("run_i", "run_b")), "normal telemetry missing")
        need(take() == f"W10_EXIT {prefix} mode={mode} code={code} graceful={graceful}", "wrong termination path")
        need(take() == f"W10_FALLBACK {prefix} seq={trial}", "missing/reordered fallback")
        after = re.fullmatch(rf"W9_TRANSITION phase=restored pid={before[1]} policy=7 ext=0 "
                             rf"units={UNITS} checksum={checksum(9, 2*UNITS)}", take())
        need(after is not None, "same-PID fallback or checksum failed")
        need(mark_progress(take(), "default", 0) and take() == f"W10_PASS {prefix}", "post-fallback progress")
        trials.append(dict(trial=trial, mode=mode, loader_exit=code, graceful=bool(graceful),
                           seq=trial, same_pid=int(before[1]), custom_completed=3))
    need(cursor == len(events)-1, "unexpected events after trial matrix")
    return dict(start_utc=start[0], end_utc=end[0], artifacts=artifacts, trials=trials)


def derive(archive):
    boots = [parse((archive / f"boot-{k}.log").read_text()) for k in "ab"]
    need(boots[0]["artifacts"] == boots[1]["artifacts"], "changed guest artifacts")
    need(boots[0]["end_utc"] <= boots[1]["start_utc"], "overlapping or reversed boots")
    a = [t for b in boots for t in b["trials"]]
    return dict(scope="isolated single-vCPU sched_ext functional recovery only", boots=boots,
                normal_shutdowns=sum(t["mode"] == "TERM" for t in a),
                forced_shutdowns=sum(t["mode"] == "KILL" for t in a),
                same_pid_restores=len(a), custom_worker_completions=sum(t["custom_completed"] for t in a),
                reattach_after_kill=sum(x["mode"] == "KILL" for b in boots for x in b["trials"][:-1]))


def verify(archive):
    matches = {}
    for line in (archive / "sha256sums.txt").read_text().splitlines():
        entry = re.fullmatch(r"([0-9a-f]{64})  ([a-z.-]+)", line)
        need(entry is not None and entry[2] in FILES and entry[2] not in matches, "unexpected digest entry")
        matches[entry[2]] = entry[1]
    need(set(matches) == FILES, "incomplete manifest")
    for name, digest in matches.items():
        need(sha256((archive / name).read_bytes()).hexdigest() == digest, "artifact checksum: " + name)
    expected = derive(archive)
    need(expected == json.loads((archive / "summary.json").read_text()), "derived evidence mismatch")
    inputs = json.loads((archive / "inputs.json").read_text())
    need(inputs["artifacts"] == expected["boots"][0]["artifacts"], "input artifact identity mismatch")
    root = Path(__file__).resolve().parents[1]
    need(set(inputs["source_sha256"]) == SOURCES, "unexpected source list")
    for name, digest in inputs["source_sha256"].items():
        need(sha256((root / name).read_bytes()).hexdigest() == digest, "source checksum: " + name)
    return expected


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--derive", action="store_true", help="Read and check new boot logs without an archive manifest.")
    args = cli.parse_args()
    print(json.dumps((derive if args.derive else verify)(args.archive), indent=2, sort_keys=True))

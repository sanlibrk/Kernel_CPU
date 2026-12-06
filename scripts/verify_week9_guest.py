#!/usr/bin/env python3
"""Check Week 9 archived bytes, timelines, checksums, counters and same-PID restore."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

UNITS = 16_000_000
COUNTERS = ("enq_i", "enq_b", "run_i", "run_b", "age_i", "age_b", "pref_i",
            "budget_b", "only_i", "only_b", "charged_ns")
ARCHIVE_FILES = {"build.txt", "host-guard.txt", "guest-a.log", "guest-b.log",
                 "inputs.json", "summary.json", "tests.txt"}


def need(condition, what):
    if not condition:
        raise ValueError(what)


def checksum(seed, n=UNITS):
    """Exponentiate the affine recurrence modulo 2**32."""
    a, b, mask = 1664525, 1013904223, (1 << 32) - 1
    while n:
        if n & 1:
            seed = (a * seed + b) & mask
        a, b = a*a & mask, (a+1)*b & mask
        n >>= 1
    return seed


def mark_progress(line, mode, task):
    policy, ext = (7, 1) if mode == "custom" else (0, 0)
    return (line == f"W9_PROGRESS mode={mode} task={task} policy={policy} ext={ext} "
            f"units={UNITS} checksum={checksum(task+1)}")


def parse(log):
    need("W9_FAIL" not in log, "guest signalled a failure")
    need(log.count('W9_EVIDENCE_BEGIN') == log.count('W9_ALL_THREE_PASSED') == 1, "guest markers")
    need(log.count('enabled (partial)') == 3, "partial mode kernel confirmations")
    need(log.count('disabled (unregistered from user space)') == 3, "clean kernel unregister confirmations")
    need("7.0.0-14-generic" in log and "kernel_week9_lab=isolated-single-vcpu" in log, "guest identity")
    start = re.search(r"^W9_HOST_BEGIN (\S+)$", log, re.M)
    end = re.search(r"^W9_HOST_END (\S+)$", log, re.M)
    need(start and end and start[1] <= end[1], "host UTC bounds and clean exit")
    digests = {}
    for name in ("vmlinuz-7.0.0-14-generic", "initramfs.cpio.gz", "vmlinux", "kcpu_p0", "guest_probe"):
        match = re.search(rf"^([0-9a-f]{{64}})  \S*/{re.escape(name)}$", log, re.M)
        need(match is not None, f"missing artifact hash: {name}")
        digests[name] = match[1]
    items = re.findall(r"^W9_(?:TRIAL|PROGRESS|TRANSITION|STATS) .+$", log, re.M)
    need(len(items) == 3 * 13, f"unexpected length of trial evidence: {len(items)}")
    out = []
    for trial in range(1, 4):
        pre, baseline, att, scope, *rest = items[(trial-1)*13:trial*13]
        a, b, c, ta, stats_line, det, td, fallback, passed = rest
        need(pre == f"W9_TRIAL {trial} BEFORE disabled seq={trial-1}", "initial state/sequence")
        need(mark_progress(baseline, "default", 0), "baseline progress")
        need(att == f"W9_TRIAL {trial} ATTACHED enabled ops=kernel_cpu_p0 seq={trial}", "attach state/identity")
        need(mark_progress(scope, "default", 0), "partial isolation of ordinary task")
        need(set((a,b,c)) == {f"W9_PROGRESS mode=custom task={k} policy=7 ext=1 "
                               f"units={UNITS} checksum={checksum(k+1)}" for k in range(3)},
             "custom workload progress/class evidence")
        match_a = re.fullmatch(rf"W9_TRANSITION phase=attached pid=([1-9]\d*) policy=7 ext=1 units={UNITS} "
                               rf"checksum={checksum(9)}", ta)
        match_d = re.fullmatch(rf"W9_TRANSITION phase=restored pid=([1-9]\d*) policy=7 ext=0 units={UNITS} "
                               rf"checksum={checksum(9, 2*UNITS)}", td)
        need(match_a and match_d and match_a[1] == match_d[1], "same enrolled PID must progress after detach")
        raw = re.fullmatch(r"W9_STATS " + " ".join(f"{k}=(\\d+)" for k in COUNTERS), stats_line)
        need(raw is not None, "missing/corrupt telemetry")
        stats = dict(zip(COUNTERS, map(int, raw.groups())))
        need(all(stats[k] > 0 for k in ("enq_i", "enq_b", "run_i", "run_b", "charged_ns")),
             "no telemetry for workload class")
        need(sum(stats[k] for k in ("age_i", "age_b", "pref_i", "budget_b", "only_i", "only_b")) > 0,
             "no successful decision telemetry")
        need(det == f"W9_TRIAL {trial} DETACHED disabled seq={trial}", "detach state/sequence")
        need(mark_progress(fallback, "default", 0) and passed == f"W9_TRIAL {trial} PASS", "fallback progress")
        out.append({"trial": trial, "restored_pid": int(match_d[1]), "stats": stats})
    return {"start_utc": start[1], "end_utc": end[1], "digests": digests, "trials": out}


def observed(archive):
    boots = [parse((archive / f"guest-{id}.log").read_text()) for id in ("a", "b")]
    need(boots[0]["digests"] == boots[1]["digests"], "boot inputs/artifacts changed")
    need(boots[0]["end_utc"] <= boots[1]["start_utc"], "boots must not overlap")
    return {"scope": "single-vCPU isolated QEMU sched_ext functional pilot",
            "boots": boots, "cycles": 6, "custom_worker_completions": 18, "same_pid_restores": 6}


def verify(archive):
    paths = set()
    for record in (archive / "sha256sums.txt").read_text().splitlines():
        expected, name = record.split()
        need(name in ARCHIVE_FILES and name not in paths, f"unexpected archive entry: {name}")
        need(sha256((archive / name).read_bytes()).hexdigest() == expected, f"bad SHA-256: {name}")
        paths.add(name)
    need(paths == ARCHIVE_FILES, "hash list is incomplete")
    inputs = json.loads((archive / "inputs.json").read_text())
    source = inputs["source_sha256"]
    required_sources = {"src/hafta9/" + n for n in ("contract_test.c", "guest_probe.c", "kcpu_p0.bpf.c", "kcpu_p0.c", "p0_contract.h")}
    required_sources |= {"scripts/hafta9/" + n for n in ("build.sh", "guest-init.sh", "mkinit.py", "run_guest.sh")}
    required_sources |= {"scripts/verify_week9_guest.py", "tests/test_week9_guest.py"}
    need(source.keys() == required_sources, "source list is incomplete")
    root = Path(__file__).resolve().parents[1]
    for name, expected in source.items():
        path = (root / name).resolve()
        need(path.is_relative_to(root) and sha256(path.read_bytes()).hexdigest() == expected,
             f"source mismatch: {name}")
    summary = observed(archive)
    actual = summary["boots"][0]["digests"]
    need(all(inputs["artifact_sha256"].get(k) == v for k, v in actual.items()),
         "build/boot artifact identity mismatch")
    build = (archive / "build.txt").read_text()
    need(inputs["artifact_sha256"]["kcpu_p0.bpf.o"] in build and "Linux BPF" in build, "build ELFs")
    need((archive / "host-guard.txt").read_text() == "W9_REFUSED: dedicated one-vCPU QEMU guest required\nexit=78\n",
         "host refusal evidence")
    expected = json.loads((archive / "summary.json").read_text())
    need(summary == expected, "summary mismatch")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--derive", action="store_true", help="derive summary from raw traces before sealing")
    args = parser.parse_args()
    print(json.dumps((observed if args.derive else verify)(args.archive), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

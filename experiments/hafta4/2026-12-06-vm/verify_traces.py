#!/usr/bin/env python3
"""Verify logged phase order; does not execute or prove integrity of a guest."""
import re
import sys
from pathlib import Path

def analyze(path):
    log = Path(path).read_text(errors="replace").splitlines()
    def require(ok, tag):
        if not ok:
            raise ValueError(f"{path}: missing/invalid {tag}")
    require(any("7.0.0-14-generic" in x for x in log), "kernel identity")
    for flag in ('CONFIG_SCHED_CLASS_EXT=y', 'CONFIG_BPF=y', 'CONFIG_DEBUG_INFO_BTF=y'):
        require(flag in log, flag)
    require(not any(x.startswith("FAIL") for x in log), "no failures")
    phases = [x for x in log if x.startswith("TRIAL ")]
    expected = []
    for n in (1, 2, 3):
        expected += [f"TRIAL {n} BEFORE disabled seq={n - 1}",
                     f"TRIAL {n} ATTACHED enabled ops=simple seq={n}",
                     f"TRIAL {n} DETACHED disabled seq={n}",
                     f"TRIAL {n} PASS"]
    require(phases == expected, "ordered state and enable_seq")
    require([re.search(r':\s+(\d+)',x)[1] for x in log if x.startswith('ext.enabled')] == ['1','0']*3,
            "active/default task membership")
    require(sum(x.startswith('SCHED_OTHER progress=100000 checksum=694140833') for x in log)==7,
            "initial and six attached/restored progress probes")
    require(sum(x.startswith('EXIT: unregistered from user space') for x in log)==3,
            "three unregistrations")
    require('WEEK4_GUEST_ALL_THREE_PASSED' in log, "success marker")
    require(any('reboot: Power down' in x for x in log), "clean guest poweroff")
    print(f"{path}: 3/3 attach-detach-default periods, seven progress probes, powered down")

if __name__ == "__main__":
    for name in sys.argv[1:]: analyze(name)

#!/usr/bin/env python3
"""Re-derive the 25-case functional matrix from the two QEMU logs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

PHASES = (
    ("before_other", "disabled", 0, 0, 0),
    ("before_ext", "disabled", 0, 7, 0),
    ("attached_other", "enabled", 1, 0, 0),
    ("attached_ext", "enabled", 1, 7, 1),
    ("after_ext", "disabled", 1, 7, 0),
)
NICE = (-5, 0, 1, 5, 19)
KERNEL = "6f11cd68fc0d181bb4f9a72e2d0ec6a1c2a69a59f7b9bd6bf9538630d1102456"
BTF = "57bd346a705b53a0c6eb6bfd0da2779888513a533e3456929b09e7a322328fa9"


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def checksum(seed):
    # Repeated composition of x -> a*x+b mod 2^32.
    a, b, count = 1664525, 1013904223, 1_000_000
    while count:
        if count & 1:
            seed=(a*seed+b)&0xffffffff
        a,b=(a*a)&0xffffffff,(a*b+b)&0xffffffff
        count >>= 1
    return seed


def parse(text):
    lines = text.splitlines()
    require(bool(lines) and lines[0].startswith("W9_HOST_BEGIN ") and lines[-1].startswith("W9_HOST_END "), "host boundaries")
    require(any(line.startswith("QEMU emulator version ") for line in lines[:8]), "QEMU identity")
    require(any(re.fullmatch(KERNEL+r" +.+vmlinuz-7\.0\.0-14-generic",s) for s in lines[:8]), "kernel identity")
    signatures = {}
    for line in lines:
        m=re.fullmatch(r"([0-9a-f]{64}) +(.+)",line)
        if m:
            for key in ("initramfs.cpio.gz","/sys/kernel/btf/vmlinux","/bin/kcpu_p0","/bin/guest_probe"):
                if m[2].endswith(key):
                    require(key not in signatures,"duplicate digest")
                    signatures[key]=m[1]
    require(len(signatures)==4 and signatures["/sys/kernel/btf/vmlinux"]==BTF, "guest digests/BTF")
    require(any('BPF scheduler "kernel_cpu_p0" disabled (unregistered from user space)' in s for s in lines), "missing kernel detach")
    custom=[s for s in lines if s.startswith("W14_")]
    idx=0
    def read(expected):
        nonlocal idx
        actual=custom[idx] if idx<len(custom) else "<eof>"
        require(actual==expected, f"event {idx+1}: expected {expected!r}, got {actual!r}")
        idx+=1
    read("W14_BOOT state=disabled seq=0 vcpu=1")
    results=[]
    for k,(phase,state,seq,policy,member) in enumerate(PHASES,1):
        if k==3:
            read("W14_ATTACH name=kernel_cpu_p0")
        read(f"W14_PHASE name={phase} state={state} seq={seq}")
        for nice in NICE:
            s=checksum(k*100+nice+20)
            read(f"W14_CASE phase={phase} nice={nice} policy={policy} before={member} after={member} steps=1000000 checksum={s}")
            results.append({"phase":phase,"nice":nice,"policy":policy,"ext_enabled":member,"checksum":s})
    read("W14_COMPLETE cases=25")
    require(idx==len(custom),"unexpected events")
    return signatures,results


def summarize(folder):
    paths=[folder/f"boot-{b}.log" for b in "ab"]
    blobs=[p.read_bytes() for p in paths]
    require(blobs[0]!=blobs[1],"same log reused as a separate boot")
    a,b=[parse(x.decode("utf-8",errors="replace")) for x in blobs]
    require(a==b,"matrix or guest inputs differ across boots")
    return {"scope":"functional matrix only; 5 phases x 5 nice values; no performance or same-PID claim",
            "boots":2,"unique_scenarios":len(a[1]),"observations":len(a[1])+len(b[1]),
            "signatures":a[0],"serial_sha256":[hashlib.sha256(x).hexdigest() for x in blobs],
            "scenarios":a[1]}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory",type=Path)
    try:
        print(json.dumps(summarize(cli.parse_args().directory),indent=2,sort_keys=True))
    except (OSError,ValueError) as exc:
        print(f"Week 14 matrix rejected: {exc}",file=sys.stderr)
        sys.exit(65)

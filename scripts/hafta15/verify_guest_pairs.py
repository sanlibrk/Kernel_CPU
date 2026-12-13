#!/usr/bin/env python3
"""Strict reader for the preregistered single-guest A/B pilot; no p-values."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import sys

ORDERS = ("AB", "BA", "BA", "AB")
KERNEL = "6f11cd68fc0d181bb4f9a72e2d0ec6a1c2a69a59f7b9bd6bf9538630d1102456"
BTF = "57bd346a705b53a0c6eb6bfd0da2779888513a533e3456929b09e7a322328fa9"
WINDOW, PERIOD, PHASE = 600_000_000, 20_000_000, 10_000_000
MOD = 2**32


def require(ok, message):
    if not ok:
        raise ValueError(message)


def advance(seed, count):
    """Apply the independent affine recurrence by exponentiation."""
    a, c, m, b = 1, 0, 1664525, 1013904223
    while count:
        if count & 1:
            a, c = (m * a) % MOD, (m * c + b) % MOD
        m, b = m * m % MOD, (m * b + b) % MOD
        count >>= 1
    return (a * seed + c) % MOD


def parse(text):
    lines = [line.strip() for line in text.splitlines()]
    require(not any(line.startswith(("W15_FAIL", "W15_ERROR")) for line in lines), "guest failure")
    require(lines[0].startswith("W9_HOST_BEGIN ") and lines[-1].startswith("W9_HOST_END "), "host boundaries")
    require(any(line.startswith("QEMU emulator version ") for line in lines[:5]), "missing QEMU identity")
    require(any(re.fullmatch(KERNEL + r" +.+vmlinuz-7\.0\.0-14-generic", line) for line in lines[:8]), "guest kernel hash")
    signatures = {}
    for h, f in re.findall(r"^([0-9a-f]{64}) +(.+)$", text, re.M):
        for k in ("initramfs.cpio.gz", "/sys/kernel/btf/vmlinux", "/bin/kcpu_p0", "/bin/guest_probe"):
            if f.endswith(k):
                require(k not in signatures, "repeated input hash")
                signatures[k] = h
    require(len(signatures) == 4 and signatures["/sys/kernel/btf/vmlinux"] == BTF, "input hashes/BTF")
    events = iter(line for line in lines if line.startswith("W15_"))

    def read(pattern):
        line = next(events, "")
        m = re.fullmatch(pattern, line)
        require(m is not None, f"expected {pattern}; saw {line!r}")
        return m.groups()

    read(r"W15_BOOT state=disabled seq=0 vcpu=1")
    result = []
    last_end = 0
    for number, order in enumerate(ORDERS, 1):
        read(fr"W15_PAIR id={number} order={order}")
        record = {"pair": number, "order": order, "arms": {}}
        seq = number-1
        for arm in order:
            ext = int(arm == "B")
            if ext:
                seq += 1
            state = "enabled" if ext else "disabled"
            read(fr"W15_ARM pair={number} label={arm} state={state} seq={seq}")
            t0, end = map(int, read(fr"W15_RUN arm={arm} t0=(\d+) end=(\d+) policy={ext*7} ext_before={ext} ext_after={ext}"))
            require(t0 > last_end and end-t0 == WINDOW, "wrong or overlapping window")
            last_end = end
            wakes = []
            counts = {"complete":0,"unfinished":0,"missed":0}
            for i in range(30):
                status, due, begun, done, chk = read(fr"W15_JOB id={i} status=(complete|unfinished|missed) due=(\d+) begun=(\d+) done=(\d+) checksum=(\d+)")
                due,begun,done,chk = map(int,(due,begun,done,chk))
                require(due == t0+PHASE+i*PERIOD, "wrong phase or cadence")
                if status=="missed":
                    require(begun==done==chk==0, "missed job cannot carry timings")
                else:
                    require(due<=begun<min(end,due+PERIOD) and done>=begun, "wrong timestamps")
                    require((done>=end)==(status=="unfinished"), "wrong completion status")
                    require(chk==advance(i+1,12000), "invalid foreground output")
                    wakes.append(begun-due)
                counts[status]+=1
            units=[]
            for i in range(2):
                count,chk=map(int,read(fr"W15_WORK id={i} units=(\d+) checksum=(\d+) nice=5 policy_before={ext*7} policy_after={ext*7} ext_before={ext} ext_after={ext}"))
                require(count<10_000_000 and chk==advance(i+1,count*16000), "invalid worker output")
                units.append(count)
            read("W15_RUN_OK")
            read(fr"W15_END_ARM pair={number} label={arm} state={state} seq={seq}")
            if ext:
                read(fr"W15_DETACHED pair={number} state=disabled seq={seq}")
            require(bool(wakes), "wake percentile unavailable")
            p95=sorted(wakes)[math.ceil(.95*len(wakes))-1]
            record["arms"][arm]={"wake_p95_ns":p95,"foreground":counts,"background_units":units,"background_total":sum(units)}
        a,b=(record["arms"][arm] for arm in "AB")
        require(a["background_total"]>0,"undefined paired background ratio")
        record["wake_p95_delta_ns"]=b["wake_p95_ns"]-a["wake_p95_ns"]
        record["background_delta_pct"]=round(100*(b["background_total"]-a["background_total"])/a["background_total"],4)
        result.append(record)
    read(r"W15_COMPLETE pairs=4")
    require(next(events, None) is None, "unexpected trailing evidence")
    return signatures,result


def summarize(paths):
    require(len(paths)==2 and paths[0]!=paths[1],"two cold boots required")
    payloads=[p.read_text(errors="replace") for p in paths]
    require(payloads[0]!=payloads[1],"duplicate boot log")
    boots=[parse(s) for s in payloads]
    require(boots[0][0]==boots[1][0],"guest inputs differ")
    pairs=[dict(boot=idx+1,**p) for idx,(_,rows) in enumerate(boots) for p in rows]
    aggregate={}
    for arm in "AB":
        rows=[p["arms"][arm] for p in pairs]
        aggregate[arm]={"foreground":{k:sum(r["foreground"][k] for r in rows) for k in rows[0]["foreground"]},
                        "median_run_wake_p95_ns":statistics.median(r["wake_p95_ns"] for r in rows),
                        "background_units":sum(r["background_total"] for r in rows)}
    return {"scope":"descriptive isolated single-vCPU TCG pilot; not the main experiment",
            "hashes":boots[0][0],"serial_sha256":[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths],
            "pairs":pairs,"aggregate":aggregate,
            "median_paired_wake_p95_delta_ns":statistics.median(p["wake_p95_delta_ns"] for p in pairs),
            "median_paired_background_delta_pct":statistics.median(p["background_delta_pct"] for p in pairs)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path,help="Directory with boot-a.log and boot-b.log")
    a=p.parse_args()
    try:
        print(json.dumps(summarize([a.directory/f"boot-{x}.log" for x in "ab"]),indent=2,sort_keys=True))
    except (OSError, ValueError, IndexError) as exc:
        print(f"W15 pilot rejected: {exc}",file=sys.stderr)
        return 65
    return 0

if __name__=="__main__":
    sys.exit(main())

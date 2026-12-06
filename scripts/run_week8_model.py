#!/usr/bin/env python3
"""Frozen İP2 closeout: phase/pressure stress and model metamorphic witnesses."""
import argparse
import csv
from datetime import datetime, timezone
from fractions import Fraction
import io
from pathlib import Path
import json
import subprocess
import tempfile
import zipfile

from run_week3 import parse_tasks, read_trace
from run_week7_model import CONFIGS, FAMILIES, WINDOW, LIMIT, METRICS, ROOT, require, sha, stats, json_bytes, summary_bytes

POLICIES = ("RR4", "P0", "P4", "P9", "P10")
PHASES = (0,5,10,15,19)
PRESSURE = ("B100","B150")
SOURCES = ("src/scheduler_sim.c","scripts/run_week3.py","scripts/run_week5_model.py",
           "scripts/run_week7_model.py","scripts/run_week8_model.py","tests/test_week8_model.py")
STRESS = tuple((f,b,p) for f in FAMILIES for b in PRESSURE for p in PHASES)
CONTROLS = ("T20","TERS")
FIELDS = ("id","class","arrival_ms","burst_ms")
DELTA = ("d_p95","d_mean_wait","d_bg_gap")


def workloads(pinned):
    for family,bg,phase in STRESS:
        rows=transform(pinned[family],phase=phase,heavy=bg=="B150")
        yield f"{family}-{bg}-F{phase:02}",family,bg,phase,rows
    for family in FAMILIES:
        for label in CONTROLS:
            rows=transform(pinned[family],shift=WINDOW if label=="T20" else 0,reverse=label=="TERS")
            yield f"{family}-{label}",family,label,0,rows


def transform(rows,*,phase=0,heavy=False,shift=0,reverse=False):
    changed=[]
    for src in rows:
        row=dict(src)
        row["arrival_ms"] += shift + (phase if row["class"]=="interactive" else 0)
        if heavy and row["class"]=="background":
            row["burst_ms"] = (3*row["burst_ms"]+1)//2
        changed.append(row)
    return changed[::-1] if reverse else changed


def input_csv(rows):
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=FIELDS,lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def input_rows(data):
    text=data.decode()
    reader=csv.DictReader(io.StringIO(text))
    require(tuple(reader.fieldnames or ())==FIELDS,"Unexpected input fields")
    return [{k:(v if k=="class" else int(v)) for k,v in r.items()} for r in reader]


def check_metamorphic(base_tasks,base_trace,tasks,trace,shift):
    """Absolute timestamps shift; relative quantities and decisions do not."""
    require(len(tasks)==len(base_tasks),"Task counts differ")
    byid={r["id"]:r for r in tasks}
    require(len(byid)==len(base_tasks),"Duplicate task id")
    for row in base_tasks:
        other=dict(byid[row["id"]])
        for k in ("arrival_ms","start_ms","finish_ms"):
            other[k]-=shift
        require(other==row,f"Task metrics changed for id {row['id']}")
    require(len(trace)==len(base_trace)+shift,"Trace length did not translate")
    require(all(r["task_id"]==0 and r["reason"]=="idle" for r in trace[:shift]),
            "Translation must add only initial idle")
    for old,new in zip(base_trace,trace[shift:],strict=True):
        normalized=dict(new)
        normalized["time_ms"]-=shift
        normalized["window_index"]-=shift//WINDOW
        require(normalized==old,"Dispatch/tick mismatch after normalization")


def summarize(rows):
    report={}
    for cfg in POLICIES[1:]:
        selected=[r for r in rows if r["configuration"]==cfg and r["kind"] in PRESSURE]
        require(len(selected)==len(STRESS),"Incomplete stress panel")
        v=[[Fraction(r[k]) for k in DELTA] for r in selected]
        eligible=[r["input"] for r, (a,b,c) in zip(selected,v,strict=True) if a<=0 and b<=0 and c<=LIMIT]
        report[cfg]=dict(
            cells=len(v),passing=len(eligible),worst=[str(max(x[i] for x in v)) for i in range(3)],
            pass_cells=eligible,max_gap_cells=[r["input"] for r,x in zip(selected,v,strict=True)
                    if x[2]==max(t[2] for t in v)])
    return dict(order=list(DELTA),gates=[0,0,LIMIT],interpretation="descriptive stress; no retuning or promotion",
                carry_forward_reference="P0",winner=None,stress=report)


def read_raw(archive,name,workdir):
    tasks=parse_tasks(archive[f"tasks/{name}"].decode())
    staging=workdir/"current_trace.csv"
    staging.write_bytes(archive[f"traces/{name}"])
    return tasks,read_trace(staging)


def replay(pinned,raw,workdir):
    rows, controls, base = [], [], {}
    for label,family,load,phase,workload in workloads(pinned):
        ref=None
        for cfg in POLICIES:
            names=f"{label}-{cfg}.csv"
            tasks, trace=read_raw(raw,names,workdir)
            measured=stats(tasks,trace,workload,cfg)
            if phase==0 and load=="B100":
                base[family,cfg]=(tasks,trace)
            if load in CONTROLS:
                check_metamorphic(*base[family,cfg],tasks,trace,WINDOW if load=="T20" else 0)
                controls.append(dict(input=label,configuration=cfg,control=load,passed=True))
            if cfg=="RR4":
                ref=measured
            row=dict(input=label,family=family,kind=load,phase_ms=phase,configuration=cfg,
                     matched_rr="RR4",burst_total_ms=sum(x["burst_ms"] for x in workload))
            row.update(measured)
            row.update({d:str(Fraction(measured[m])-Fraction(ref[m])) for m,d in zip(METRICS,DELTA,strict=True)})
            rows.append(row)
    return rows,controls


def verify(out):
    manifest=json.loads((out/"manifest.json").read_text())
    paths={"ham-izler.zip","ozet.csv","dayaniklilik.json","kontroller.csv"} | {f"base/{f}.csv" for f in FAMILIES}
    require(set(manifest["files"])==paths,"Unexpected file set")
    require(all(sha((out/p).read_bytes())==h for p,h in manifest["files"].items()),"Archive file checksum mismatch")
    pinned={f:input_rows((out/f"base/{f}.csv").read_bytes()) for f in FAMILIES}
    keys={f"{kind}/{label}-{cfg}.csv" for label,*_ in workloads(pinned) for cfg in POLICIES
          for kind in ("inputs","tasks","traces")}
    require(set(manifest["members"])==keys,"Unexpected evidence member set")
    with zipfile.ZipFile(out/"ham-izler.zip") as z:
        require(len(z.namelist())==len(keys) and set(z.namelist())==keys,"Invalid ZIP member set")
        raw={k:z.read(k) for k in keys}
    require(all(sha(raw[k])==h for k,h in manifest["members"].items()),"Evidence member mismatch")
    for label,_,_,_,rows in workloads(pinned):
        for cfg in POLICIES:
            require(raw[f"inputs/{label}-{cfg}.csv"]==input_csv(rows),"Derived workload mismatch")
    with tempfile.TemporaryDirectory(prefix="hafta8-check-") as temp:
        rows, controls=replay(pinned,raw,Path(temp))
    require(summary_bytes(rows)==(out/"ozet.csv").read_bytes(),"Model summary mismatch")
    require(summary_bytes(controls)==(out/"kontroller.csv").read_bytes(),"Control results mismatch")
    require(json_bytes(summarize(rows))==(out/"dayaniklilik.json").read_bytes(),"Stress decision mismatch")
    return len(rows),len(controls)


def run(out):
    binary=ROOT/"build/scheduler_sim"
    require(binary.is_file(),"Run make all first")
    out.mkdir(parents=True,exist_ok=False)
    (out/"base").mkdir()
    pinned={}
    for family in FAMILIES:
        data=(ROOT/f"workloads/hafta7/sinama-{family}.csv").read_bytes()
        (out/f"base/{family}.csv").write_bytes(data)
        pinned[family]=input_rows(data)
    archive={}
    with tempfile.TemporaryDirectory(prefix="hafta8-run-") as temp:
        work=Path(temp)
        for label,_,_,_,rows in workloads(pinned):
            source=work/"input.csv"
            source.write_bytes(input_csv(rows))
            for cfg in POLICIES:
                pol,q,b,a=CONFIGS[cfg]
                labelcfg=f"{label}-{cfg}.csv"
                trace=work/labelcfg
                run_result=subprocess.run([str(binary),"--policy",pol,"--quantum",str(q),
                         "--window",str(WINDOW),"--budget",str(b),"--aging",str(a),"--trace",str(trace),str(source)],
                         check=True,capture_output=True)
                archive[f"inputs/{labelcfg}"]=source.read_bytes()
                archive[f"tasks/{labelcfg}"]=run_result.stdout
                archive[f"traces/{labelcfg}"]=trace.read_bytes()
        rows,controls=replay(pinned,archive,work)
    with zipfile.ZipFile(out/"ham-izler.zip","w") as z:
        for label,data in sorted(archive.items()):
            z.writestr(zipfile.ZipInfo(label),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    (out/"ozet.csv").write_bytes(summary_bytes(rows))
    (out/"kontroller.csv").write_bytes(summary_bytes(controls))
    (out/"dayaniklilik.json").write_bytes(json_bytes(summarize(rows)))
    files={p.relative_to(out).as_posix():sha(p.read_bytes()) for p in sorted(out.rglob("*")) if p.is_file()}
    manifest=dict(date_utc=datetime.now(timezone.utc).isoformat(), unit="model ms",
                  total=len(rows), stress_cases=len(rows)-len(controls), control_cases=len(controls),
                  source_sha256={p:sha((ROOT/p).read_bytes()) for p in SOURCES},
                  simulator_binary_sha256=sha(binary.read_bytes()),files=files,
                  members={k:sha(v) for k,v in sorted(archive.items())})
    (out/"manifest.json").write_bytes(json_bytes(manifest))
    return verify(out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--output",type=Path)
    g.add_argument("--verify",type=Path)
    a=p.parse_args()
    count,controls=verify(a.verify) if a.verify else run(a.output)
    print(f"Verified {count} model cases, including {controls} metamorphic controls.")


if __name__=="__main__":
    main()

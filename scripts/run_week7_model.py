#!/usr/bin/env python3
"""Week 7: deterministic model generalization, with frozen calibration/holdout."""
import argparse
import csv
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

from run_week3 import read_workload, read_trace, parse_tasks, validate_and_summarize
from run_week5_model import check_choice

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = ("duzensiz_periyot", "dalga_gecisi", "degisen_arka_plan")
CELLS = tuple((split, family) for split in ("kalibrasyon", "sinama") for family in FAMILIES)
CONFIGS = {f"RR{q}": ("rr", q, 8, 20) for q in (2, 4, 8)}
CONFIGS.update({f"P{i}": ("interactive", *x) for i, x in enumerate(
    [(4,8,20),(2,8,20),(8,8,20),(4,4,20),(4,12,20),(4,8,10),(4,8,40),
     (2,4,20),(8,12,20),(4,4,10),(4,12,40)])})
WINDOW = 20
METRICS = ("interactive_response_p95_ms", "interactive_waiting_mean_ms",
           "background_max_ready_gap_ms")
DELTA = tuple("d_" + m for m in METRICS)
LIMIT = 2  # model ms relative to same-cell RR4, not a Linux success threshold
SOURCE_FILES = ("src/scheduler_sim.c", "scripts/run_week3.py", "scripts/run_week5_model.py",
                "scripts/run_week7_model.py", "tests/test_week7_model.py")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def input_name(split, family):
    return f"{split}-{family}.csv"


def case_name(split, family, cfg):
    return f"{split}-{family}-{cfg}.csv"


def stats(tasks, trace, workload, cfg):
    policy, q, budget, aging = CONFIGS[cfg]
    base = validate_and_summarize(tasks, trace, workload, policy=policy, window=WINDOW, budget=budget)
    check_choice(trace, workload, policy, q, WINDOW, budget, aging)
    counts = {cls: [r["response_ms"] for r in tasks if r["class"] == cls]
              for cls in ("interactive","background")}
    require(len(counts["interactive"]) >= 20 and bool(counts["background"]),
            "Expected >=20 interactive and >=1 background per cell")
    for cls in counts:
        fresh = [r["ready_wait_ms"] for r in trace if r["class"] == cls and r["dispatched"]]
        base[f"{cls}_max_ready_gap_ms"] = max(fresh)
        n = len(counts[cls])
        base[f"{cls}_response_p95_ms"] = sorted(counts[cls])[(95*n + 99)//100 - 1]
    first = [r for r in tasks if r["class"] == "interactive"]
    base["interactive_waiting_mean_ms"] = str(Fraction(sum(r["waiting_ms"] for r in first), len(first)))
    return base


def calc_row(split, family, cfg, base, ref):
    policy, q, budget, aging = CONFIGS[cfg]
    fields = dict(split=split, family=family, configuration=cfg, policy=policy, quantum_ms=q,
                  budget_ms=budget, aging_ms=aging, window_ms=WINDOW, matched_rr=f"RR{q}")
    fields.update(base)
    for m, d in zip(METRICS, DELTA, strict=True):
        v = Fraction(base[m]) - Fraction(ref[m])
        fields[d] = str(v)
    return fields


def objective(rows, cfg, split):
    chosen = [r for r in rows if r["configuration"] == cfg and r["split"] == split]
    require(len(chosen) == len(FAMILIES) and {r["family"] for r in chosen} == set(FAMILIES),
            "Missing/duplicate objective cells")
    return tuple(max(Fraction(r[d]) for r in chosen) for d in DELTA)


def dominates(a, b):
    return all(x <= y for x,y in zip(a,b,strict=True)) and any(x < y for x,y in zip(a,b,strict=True))


def select(rows):
    # Compare candidates with the same quantum. The q sweep remains descriptive.
    candidates = {c: objective(rows,c,"kalibrasyon") for c, (p,q,_,_) in CONFIGS.items()
                  if p == "interactive" and q == 4}
    pareto = [c for c,p in candidates.items() if not any(dominates(v,p) for v in candidates.values())]
    # Require both the progress guardrail and no worst-cell p95 or wait regression.
    feasible = [c for c,(r,w,g) in candidates.items() if r <= 0 and w <= 0 and g <= LIMIT]
    frozen = min(feasible,key=lambda c:(candidates[c], int(c[1:]))) if feasible else None
    comparison = [c for c in dict.fromkeys(("P0", frozen)) if c is not None]
    return dict(target="minimize calibration worst-cell RR4 deltas without averaging away regressions",
                axis=list(DELTA), eligible_q_ms=4, guardrails=[0,0,LIMIT],
                calibration_scores={c:list(map(str,v)) for c,v in candidates.items()},
                calibration_pareto=pareto, calibration_feasible=feasible, frozen_candidate=frozen,
                holdout_post_selection={c:list(map(str,objective(rows,c,"sinama"))) for c in comparison})


def tables(staged, raw):
    rows = []
    for split,family in CELLS:
        workload = read_workload(staged / "inputs" / input_name(split,family))
        refs = {}
        for cfg,(policy,q,_,_) in CONFIGS.items():
            name=case_name(split,family,cfg)
            tasks = parse_tasks(raw[f"tasks/{name}"].decode("utf-8"))
            with tempfile.NamedTemporaryFile() as handle:
                handle.write(raw[f"traces/{name}"])
                handle.flush()
                trace = read_trace(Path(handle.name))
            base=stats(tasks,trace,workload,cfg)
            if policy == "rr":
                refs[q]=base
            rows.append(calc_row(split,family,cfg,base,refs[q]))
    return rows


def summary_bytes(rows):
    result=io.StringIO(newline="")
    writer=csv.DictWriter(result,fieldnames=rows[0].keys(),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return result.getvalue().encode()


def json_bytes(data):
    return (json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode()


def verify(out):
    manifest=json.loads((out/"manifest.json").read_text())
    expected={f"{kind}/{case_name(s,f,c)}" for s,f in CELLS for c in CONFIGS for kind in ("tasks","traces")}
    expectedfiles={f"inputs/{input_name(s,f)}" for s,f in CELLS} | {"ham-izler.zip","ozet.csv","karar.json"}
    require(set(manifest["files"])==expectedfiles, "Unexpected manifest file set")
    require(set(manifest["raw"])==expected, "Unexpected manifest trace set")
    require(all(sha((out/p).read_bytes())==h for p,h in manifest["files"].items()), "Archive checksum mismatch")
    with zipfile.ZipFile(out/"ham-izler.zip") as z:
        require(set(z.namelist())==expected and len(z.namelist())==len(expected),"Wrong member set")
        raw={n:z.read(n) for n in sorted(expected)}
    require(all(sha(raw[n])==h for n,h in manifest["raw"].items()),"Trace checksum mismatch")
    rows=tables(out,raw)
    require(summary_bytes(rows)==(out/"ozet.csv").read_bytes(),"Recomputed summary mismatch")
    require(json_bytes(select(rows))==(out/"karar.json").read_bytes(),"Recomputed decision mismatch")
    return len(rows)


def run(out):
    binary=ROOT/"build/scheduler_sim"
    require(binary.is_file(), "Run make all first")
    out.mkdir(parents=True,exist_ok=False)
    (out/"inputs").mkdir()
    raw={}
    with tempfile.TemporaryDirectory(prefix="hafta7-") as work:
        for split,family in CELLS:
            source=input_name(split,family)
            path=out/"inputs"/source
            path.write_bytes((ROOT/"workloads/hafta7"/source).read_bytes())
            for cfg,(policy,q,budget,aging) in CONFIGS.items():
                name=case_name(split,family,cfg)
                trace=Path(work)/name
                r=subprocess.run([str(binary),"--policy",policy,"--quantum",str(q),
                   "--window",str(WINDOW),"--budget",str(budget),"--aging",str(aging),
                   "--trace",str(trace),str(path)],check=True,capture_output=True)
                raw["tasks/"+name]=r.stdout
                raw["traces/"+name]=trace.read_bytes()
    rows=tables(out,raw)
    (out/"ozet.csv").write_bytes(summary_bytes(rows))
    (out/"karar.json").write_bytes(json_bytes(select(rows)))
    with zipfile.ZipFile(out/"ham-izler.zip","w") as z:
        for name,data in sorted(raw.items()):
            z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    files={str(p.relative_to(out)):sha(p.read_bytes()) for p in sorted(out.rglob("*")) if p.is_file()}
    manifest=dict(date_utc=datetime.now(timezone.utc).isoformat(), unit="integer model ms, not wall time",
        total=len(rows), custom=len(CELLS)*11, rr=len(CELLS)*3,
        inputs=len(CELLS), source_sha256={p:sha((ROOT/p).read_bytes()) for p in SOURCE_FILES},
        simulator_binary_sha256=sha(binary.read_bytes()),files=files,raw={k:sha(v) for k,v in sorted(raw.items())})
    (out/"manifest.json").write_bytes(json_bytes(manifest))
    return verify(out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--output",type=Path)
    g.add_argument("--verify",type=Path)
    a=p.parse_args()
    if a.verify is not None:
        print(f"Verified {verify(a.verify)} archived model cases, matched summaries and calibrated decision.")
    else:
        print(f"Generated and verified {run(a.output)} model cases at {a.output}.")


if __name__=="__main__":
    main()

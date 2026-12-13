#!/usr/bin/env python3
"""Exercise the real P0 header in user space; verify the oracle with mutants."""
import argparse
import csv
import ctypes
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HEADER = ROOT / "src/hafta9/p0_contract.h"
ADAPTER = ROOT / "src/hafta12/contract_adapter.c"
MS = 1_000_000
W, B, A = 20 * MS, 8 * MS, 20 * MS  # independently fixed public specification
MAX = 2**64 - 1
UNTOUCHED = -97
MUTANTS = {
    "age_excludes_exact_boundary": ("waiting_i >= P0_AGING || waiting_b >= P0_AGING",
                                    "waiting_i > P0_AGING || waiting_b > P0_AGING"),
    "background_wins_equal_age": ("if (waiting_i >= waiting_b)", "if (waiting_i > waiting_b)"),
    "overflow_after_exhaustion": ("charged >= P0_BUDGET ? 0 : P0_BUDGET - charged",
                                  "P0_BUDGET - charged"),
    "charge_previous_window": ("return stop - (start > left ? start : left);", "return stop - start; (void)left;"),
    "charge_one_nanosecond_extra": ("return stop - (start > left ? start : left);",
                                     "return stop - (start > left ? start : left) + 1;"),
    "prefer_after_exhaustion": ("if (p0_available(charged))", "if (!p0_available(charged))"),
    "one_class_uses_wrong_reason": ("*reason = P0_ONLY_I;", "*reason = P0_PREFER_I;"),
    "empty_writes_reason": ("return P0_EMPTY;", "{ *reason = P0_ONLY_B; return P0_EMPTY; }"),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_adapter(target, header=HEADER):
    cc = shlex.split(os.environ.get("CC", "gcc"))
    subprocess.run([*cc, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                    "-pedantic", "-fPIC", "-shared", "-I", str(header.parent),
                    str(ADAPTER), "-o", str(target)], check=True, capture_output=True)
    return cc


class Contract:
    def __init__(self, path):
        self.library = ctypes.CDLL(str(path))
        c64 = ctypes.c_uint64
        for name, args, ret in [
            ("available", [c64], c64), ("overlap", [c64, c64], c64),
            ("pick", [c64, c64, c64, ctypes.POINTER(ctypes.c_int)], ctypes.c_int),
        ]:
            fn = getattr(self.library, "week12_" + name)
            fn.argtypes, fn.restype = args, ret
        self.available = self.library.week12_available
        self.overlap = self.library.week12_overlap

    def pick(self, wi, wb, charged):
        reason = ctypes.c_int(UNTOUCHED)
        picked = self.library.week12_pick(wi, wb, charged, ctypes.byref(reason))
        return picked, reason.value


def pick_oracle(wi, wb, charged):
    """Declarative priority ordering; public C enum shown in reason IDs."""
    members = {label: wait for label, wait in enumerate((wi, wb)) if wait != MAX}
    if not members:
        return -1, UNTOUCHED
    if len(members) == 1:
        chosen, = members
        return chosen, 8 + chosen
    aged = [(wait, -label) for label, wait in members.items() if wait >= A]
    if aged:
        chosen = -max(aged)[1]
        return chosen, 4 + chosen
    return (0, 6) if charged < B else (1, 7)


def overlap_oracle(start, stop):
    # Intersection with the half-open window containing the STOP timestamp.
    lower = (stop // W) * W
    return max(0, min(stop, lower + W) - max(lower, start))


def rows(con):
    wait = [0, 1, A - 2, A - 1, A, A + 1, A + 2, 2 * A, MAX - 1, MAX]
    budget = [0, 1, B - 2, B - 1, B, B + 1, B + 2, 2 * B, MAX]
    stamps = sorted({0, 1, 2, *(i * W + d for i in (1, 2, 7)
                            for d in (-2, -1, 0, 1, 2)),
                     MAX - 2, MAX - 1, MAX, *((MAX // W) * W + d for d in (-1, 0, 1))})
    for wi, wb, c in itertools.product(wait, wait, budget):
        yield "pick", (wi, wb, c), pick_oracle(wi, wb, c), con.pick(wi, wb, c)
    for start, stop in itertools.product(stamps, repeat=2):
        yield "overlap", (start, stop), (overlap_oracle(start, stop),), (con.overlap(start, stop),)
    for c in budget:
        yield "available", (c,), (max(0, B - c),), (con.available(c),)
    # Equivalent intervals under exact-window translations, checked on compiled code.
    for start, stop in itertools.product(range(W - 3, W + 4), repeat=2):
        for shift in (W, 3 * W, 1_000 * W):
            yield "window_translation", (start, stop, shift), (con.overlap(start, stop),), (
                con.overlap(start + shift, stop + shift),)


def run(output):
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="kernel-week12-") as temp:
        temp = Path(temp)
        cc = build_adapter(temp / "real.so")
        observed = list(rows(Contract(temp / "real.so")))
        with (output / "cases.csv").open("w", newline="", encoding="utf-8") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(("kind", "inputs_json", "expected_json", "observed_json", "match"))
            for kind, args, expected, actual in observed:
                out.writerow((kind, json.dumps(args), json.dumps(expected), json.dumps(actual), int(actual == expected)))
        if any(e != a for _, _, e, a in observed):
            raise AssertionError("compiled contract differs from the independent oracle; inspect cases.csv")
        original = HEADER.read_text(encoding="utf-8")
        faults = []
        for index, (name, (before, after)) in enumerate(MUTANTS.items()):
            if original.count(before) != 1:
                raise AssertionError(f"mutation anchor ambiguous: {name}")
            altered = temp / str(index)
            altered.mkdir()
            hdr = altered / HEADER.name
            hdr.write_text(original.replace(before, after), encoding="utf-8")
            so = altered / "fault.so"
            build_adapter(so, hdr)
            divergent = [(k, xs, e, a) for k, xs, e, a in rows(Contract(so)) if e != a]
            if not divergent:
                raise AssertionError(f"mutant survived: {name}")
            k, values, expect, actual = divergent[0]
            faults.append(dict(name=name, divergent_rows=len(divergent), first_witness=dict(
                operation=k, inputs=values, expected=expect, observed=actual)))
        (output / "mutations.json").write_text(json.dumps(faults, indent=2) + "\n")
        summary = dict(scope="compiled portable P0 header only; not BPF or live Linux",
                       cases={name: sum(k == name for k, *_ in observed)
                              for name in sorted({r[0] for r in observed})},
                       all_match=True, faults_killed=len(faults), faults_total=len(MUTANTS),
                       sources={str(p.relative_to(ROOT)): digest(p) for p in (HEADER, ADAPTER, Path(__file__).resolve())},
                       compiler=subprocess.check_output([*cc, "--version"], text=True).splitlines()[0],
                       machine=platform.machine(), python=platform.python_version())
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        (output / "sha256sums.txt").write_text("".join(
            f"{digest(output / name)}  {name}\n" for name in ("cases.csv", "mutations.json", "summary.json")))
        return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    print(json.dumps(run(ap.parse_args().output), indent=2))

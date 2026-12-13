#!/usr/bin/env python3
"""Week 14: scope and verify recorded scheduler evidence; never run or attach BPF."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from verify_week9_guest import verify as verify_week9
from verify_week10_recovery import verify as verify_week10

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = (
    (9, "hafta9/2026-12-06-guest",
     "b425c3cbca5ff296ed7e378068884af6dc1d81daa6230e30e4a2761b0bd67443", verify_week9),
    (10, "hafta10/2026-12-06-recovery",
     "0d9c5fc63c54fd168e6ae535682923ed21cc2124f2f9d946e1e8b529022b6a48", verify_week10),
)
SUBJECT = "kernel_cpu_p0"
ENVIRONMENT = {"kernel": "7.0.0-14-generic", "vm": "QEMU/Q35", "vcpu": 1, "acceleration": "TCG"}
RECORD_BASE = "6c172e56600ce07609f6edfcb71829352ea96a9c"


def inspect_archive(root, spec):
    week, relative, expected_digest, verifier = spec
    root = root.resolve(strict=True)
    files = (root / relative).resolve(strict=True)
    if not files.is_relative_to(root):
        raise ValueError(f"week {week}: archive path escapes root")
    for path in files.iterdir():
        if path.is_symlink():
            raise ValueError(f"week {week}: archive symlink rejected")
    manifest = files / "sha256sums.txt"
    digest = sha256(manifest.read_bytes()).hexdigest()
    if digest != expected_digest:
        raise ValueError(f"week {week}: manifest anchor mismatch")
    counts = verifier(files)
    if week == 9:
        keys = ("cycles", "custom_worker_completions", "same_pid_restores")
    else:
        keys = ("normal_shutdowns", "forced_shutdowns", "same_pid_restores",
                "custom_worker_completions", "reattach_after_kill")
    return {
        "week": week, "path": f"experiments/{relative}",
        "scope": counts["scope"],
        "sha256": {"manifest": digest, "status": "pinned-and-verified", "authenticated": False},
        "source": {"status": "workspace-files-match-recorded-digests", "record_present_at": RECORD_BASE},
        "observations": {"cold_boots": len(counts["boots"]), **{key: counts[key] for key in keys}},
    }


def assess(root, evidence, claim):
    report = {
        "schema": 1, "evidence": evidence, "claim": claim, "decision": "refused",
        "new_execution": False, "benchmark_ready": False, "acceptance_ready": False,
        "archives": [],
    }
    if evidence == "host-model":
        report["reason"] = "host-model-is-not-guest-functional-evidence"
        return 78, report
    if evidence == "fresh":
        report["reason"] = "fresh-attestation-not-verified-by-this-command"
        return 78, report
    report["subject"] = SUBJECT
    report["recorded_environment"] = ENVIRONMENT
    for spec in ARCHIVES:
        try:
            report["archives"].append(inspect_archive(root, spec))
        except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
            report["reason"] = "recorded-evidence-verification-failed"
            detail = str(error) if isinstance(error, ValueError) else type(error).__name__
            report["failed_week"] = spec[0]
            report["detail"] = detail
            return 65, report
    if claim == "functional":
        report["decision"] = "archived-functional-only"
        report["reason"] = "both-recorded-archives-verified"
        return 0, report
    report["reason"] = "archived-functional-does-not-prove-" + claim
    return 78, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", choices=("archived", "host-model", "fresh"), required=True)
    parser.add_argument("--claim", choices=("functional", "acceptance", "benchmark"), required=True)
    parser.add_argument("--archive-root", type=Path, default=ROOT / "experiments",
                        help="parent directory containing the two pinned archives")
    args = parser.parse_args()
    status, report = assess(args.archive_root, args.evidence, args.claim)
    print(json.dumps(report, indent=2, sort_keys=True))
    return status


if __name__ == "__main__":
    sys.exit(main())

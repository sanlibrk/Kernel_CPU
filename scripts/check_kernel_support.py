#!/usr/bin/env python3
"""Print a read-only kernel/tooling preflight as JSON; never load a BPF policy.

Visibility and capability observations are evidence about this process, not a
successful sched_ext load test. Missing files in a container do not establish
that the host kernel lacks the corresponding feature.
"""
from datetime import datetime, timezone
import gzip
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess


CONFIG_KEYS = (
    "CONFIG_SCHED_CLASS_EXT", "CONFIG_BPF", "CONFIG_BPF_SYSCALL",
    "CONFIG_BPF_JIT", "CONFIG_DEBUG_INFO_BTF",
)
CAPABILITY_BITS = {"CAP_SYS_ADMIN": 21, "CAP_PERFMON": 38, "CAP_BPF": 39}
TOOL_COMMANDS = {
    "clang": ("--version",),
    "bpftool": ("version",),
    "pkg-config": ("--version",),
    "qemu-system-x86_64": ("--version",),
    "qemu-img": ("--version",),
    "gcc": ("--version",),
}


def read_observation(filename, *, binary=False):
    """Read only the named public kernel interface, with a small size limit."""
    result = {"path": filename, "visible": None, "status": "unknown"}
    path = Path(filename)
    try:
        path.stat()
        result["visible"] = True
        if binary:
            with path.open("rb") as stream:
                stream.read(1)
            result.update(status="readable", readable=True)
        else:
            with path.open(encoding="utf-8", errors="replace") as stream:
                value = stream.read(4096).strip()
            result.update(status="readable", readable=True, value=value)
    except FileNotFoundError:
        result.update(status="not_visible", visible=False, readable=None)
    except OSError as error:
        result.update(status="read_error", readable=False,
                      error_type=type(error).__name__, error_errno=error.errno)
    return result


def kernel_config(release):
    result = {"status": "unknown", "source": None,
              "values": {key: None for key in CONFIG_KEYS}, "candidates": []}
    for filename in ("/proc/config.gz", f"/boot/config-{release}"):
        candidate = {"path": filename, "status": "unknown"}
        result["candidates"].append(candidate)
        try:
            opener = gzip.open if filename.endswith(".gz") else open
            with opener(filename, "rt", encoding="utf-8", errors="replace") as stream:
                # Kernel configs are small; stop rather than consume an
                # unbounded stream if a special file is unexpectedly mounted.
                text = stream.read(2 * 1024 * 1024 + 1)
            if len(text) > 2 * 1024 * 1024:
                candidate["status"] = "size_limit_exceeded"
                continue
        except FileNotFoundError:
            candidate["status"] = "not_visible"
            continue
        except (OSError, EOFError) as error:
            candidate.update(status="read_error", error_type=type(error).__name__)
            continue
        candidate["status"] = "readable"
        values = result["values"]
        for line in text.splitlines():
            assignment = re.fullmatch(r"(CONFIG_[A-Z0-9_]+)=(.*)", line)
            unset = re.fullmatch(r"# (CONFIG_[A-Z0-9_]+) is not set", line)
            if assignment and assignment[1] in values:
                values[assignment[1]] = assignment[2]
            elif unset and unset[1] in values:
                values[unset[1]] = "n"
        result.update(status="readable", source=filename)
        break
    return result


def effective_capabilities():
    result = {"status": "unknown", "effective_mask_hex": None,
              "effective": {name: None for name in CAPABILITY_BITS}}
    try:
        with open("/proc/self/status", encoding="ascii", errors="replace") as stream:
            for line in stream:
                if line.startswith("CapEff:"):
                    raw = line.partition(":")[2].strip()
                    mask = int(raw, 16)
                    result.update(status="readable", effective_mask_hex=raw,
                                  effective={name: bool(mask & (1 << bit))
                                             for name, bit in CAPABILITY_BITS.items()})
                    break
    except (OSError, ValueError) as error:
        result.update(status="read_error", error_type=type(error).__name__)
    return result


def tool_observation(name, arguments):
    executable = shutil.which(name)
    result = {"available": executable is not None, "version": None}
    if executable is None:
        return result
    try:
        completed = subprocess.run(
            [executable, *arguments], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            encoding="utf-8", errors="replace", timeout=3, check=False,
            env={**os.environ, "LC_ALL": "C"},
        )
        lines = completed.stdout.splitlines()
        result.update(version=lines[0][:300] if lines else None,
                      version_exit_code=completed.returncode)
    except subprocess.TimeoutExpired:
        result["version_status"] = "timeout"
    except OSError as error:
        result.update(version_status="execution_error", error_type=type(error).__name__)
    return result


def collect():
    release = platform.release()
    state = read_observation("/sys/kernel/sched_ext/state")
    btf = read_observation("/sys/kernel/btf/vmlinux", binary=True)
    config = kernel_config(release)
    caps = effective_capabilities()
    unprivileged = read_observation("/proc/sys/kernel/unprivileged_bpf_disabled")
    if "value" in unprivileged:
        try:
            unprivileged["value"] = int(unprivileged["value"])
        except ValueError:
            pass
    try:
        allowed_cpus = {"status": "observed", "values": sorted(os.sched_getaffinity(0))}
    except (AttributeError, OSError) as error:
        allowed_cpus = {"status": "unknown", "values": None,
                        "error_type": type(error).__name__}
    tools = {name: tool_observation(name, arguments)
             for name, arguments in TOOL_COMMANDS.items()}
    notes = [{
        "code": "load_and_rollback_not_tested",
        "detail": "No policy was built, loaded, detached, or restored. A successful "
                  "load and rollback must be verified separately in an isolated test guest.",
    }, {
        "code": "permissions_are_process_observations",
        "detail": "Effective capabilities and the unprivileged-BPF setting do not "
                  "establish permission to load sched_ext. Container restrictions, "
                  "kernel configuration, verifier acceptance and loader compatibility also matter.",
    }]
    if state["status"] != "readable" or btf["status"] != "readable":
        notes.append({"code": "visibility_is_not_feature_support",
                      "detail": "An absent or unreadable sysfs interface does not prove "
                                "that the host kernel lacks sched_ext or BTF."})
    if config["status"] != "readable":
        notes.append({"code": "kernel_configuration_unknown",
                      "detail": "No readable configuration for the running kernel was found; "
                                "the requested CONFIG values remain unknown."})
    else:
        unknown = [name for name, value in config["values"].items() if value is None]
        if unknown:
            notes.append({"code": "config_options_not_recorded", "options": unknown,
                          "detail": "These options were not recorded in the inspected config. "
                                    "Their values remain unknown; they were not inferred to be disabled."})
    missing = [name for name, observation in tools.items() if not observation["available"]]
    if missing:
        notes.append({"code": "tools_not_on_path", "tools": missing,
                      "detail": "These tools were not found on this process's PATH. "
                                "Nothing was installed or changed."})
    return {
        "schema_version": 1,
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "probe": "read_only_kernel_preflight",
        "kernel": {"release": release, "machine": platform.machine()},
        "euid": os.geteuid() if hasattr(os, "geteuid") else None,
        "sched_ext_state": state,
        "btf_vmlinux": btf,
        "kernel_config": config,
        "effective_capabilities": caps,
        "unprivileged_bpf_disabled": unprivileged,
        "allowed_cpus": allowed_cpus,
        "tools": tools,
        "readiness": "not_verified",
        "load_verified": False,
        "rollback_verified": False,
        "notes": notes,
    }


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2, ensure_ascii=False))

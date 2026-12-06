#!/usr/bin/env python3
"""Package only the isolated VM's loader, probe, dependencies and init."""
from pathlib import Path
from stat import S_IFDIR, S_IFLNK, S_IFREG
import gzip
import re
import subprocess
import sys

lab, build = (Path(arg).resolve() for arg in sys.argv[1:3])
script = Path(__file__).with_name("guest-init.sh").resolve()
entries = {}


def add(path, mode, data=b""):
    name = str(path).lstrip("/")
    parent = name.rpartition("/")[0]
    if parent and parent not in entries:
        add(parent, S_IFDIR | 0o755)
    entries[name] = (mode, data)


def file(source, target, mode=0o755):
    add(target, S_IFREG | mode, Path(source).read_bytes())


for directory in ("bin", "proc", "dev", "sys", "tmp", "run"):
    add(directory, S_IFDIR | 0o755)
file(lab / "guest/usr/bin/busybox", "bin/busybox")
for app in ("sh", "mount", "grep", "cat", "uname", "sleep", "poweroff", "seq", "timeout", "sha256sum"):
    add("bin/" + app, S_IFLNK | 0o777, b"busybox")
file(lab / "guest/boot/config-7.0.0-14-generic", "etc/kernel-config", 0o644)
file(script, "init")
for name in ("kcpu_p0", "guest_probe"):
    target = build / name
    file(target, "bin/" + name)
    if name == "guest_probe":
        continue  # linked statically
    for line in subprocess.check_output(["ldd", target], text=True).splitlines():
        if "not found" in line:
            raise ValueError(line)
        dep = re.search(r"(/[\w./+-]+) ", line)
        if dep:
            file(dep[1], dep[1])


def record(ino, name, mode, data):
    path = name.encode() + b"\0"
    values = (ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(path), 0)
    header = b"070701" + "".join(f"{v:08x}" for v in values).encode() + path
    return header + b"\0" * (-len(header) % 4) + data + b"\0" * (-len(data) % 4)


with (build / "initramfs.cpio.gz").open("xb") as f:
    with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as archive:
        for i, (name, (mode, data)) in enumerate(entries.items(), 1):
            archive.write(record(i, name, mode, data))
        archive.write(record(len(entries) + 1, "TRAILER!!!", 0, b""))

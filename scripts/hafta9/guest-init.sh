#!/bin/sh
# SPDX-License-Identifier: GPL-2.0
export PATH=/bin
set -eu
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t devtmpfs dev /dev
abort() { echo "W9_FAIL $*"; poweroff -f; exit 1; }
grep -qw 'kernel_week9_lab=isolated-single-vcpu' /proc/cmdline || abort marker
grep -q Q35 /sys/class/dmi/id/product_name || abort machine
[ "$(cat /sys/devices/system/cpu/possible)" = 0 ] || abort vcpu
base=/sys/kernel/sched_ext
[ "$(cat "$base/state")" = disabled ] || abort fresh-state
[ "$(cat "$base/enable_seq")" = 0 ] || abort fresh-sequence
echo W9_EVIDENCE_BEGIN
uname -a
cat /proc/cmdline /sys/class/dmi/id/product_name /sys/devices/system/cpu/possible
grep -E '^CONFIG_(SCHED_CLASS_EXT|BPF|BPF_JIT|BPF_SYSCALL|DEBUG_INFO_BTF)=' /etc/kernel-config
sha256sum /sys/kernel/btf/vmlinux /bin/kcpu_p0 /bin/guest_probe
pid=
probe_pid=
trap '[ -z "$pid" ] || kill -TERM "$pid" 2>/dev/null || true; [ -z "$probe_pid" ] || kill -TERM "$probe_pid" 2>/dev/null || true' EXIT
for trial in 1 2 3; do
    echo "W9_TRIAL $trial BEFORE disabled seq=$(cat "$base/enable_seq")"
    timeout 5 /bin/guest_probe default || abort initial-progress
    /bin/kcpu_p0 >"/tmp/w9-$trial.log" 2>&1 &
    pid=$!
    for n in $(seq 1 100); do
        [ "$(cat "$base/state")" != enabled ] || break
        if ! kill -0 "$pid" 2>/dev/null; then cat "/tmp/w9-$trial.log"; abort loader; fi
        sleep .02
    done
    [ "$(cat "$base/state")" = enabled ] || { cat "/tmp/w9-$trial.log"; abort attach-timeout; }
    [ "$(cat "$base/root/ops")" = kernel_cpu_p0 ] || abort policy-identity
    [ "$(cat "$base/enable_seq")" = "$trial" ] || abort attach-sequence
    echo "W9_TRIAL $trial ATTACHED enabled ops=kernel_cpu_p0 seq=$trial"
    # Verify ordinary tasks stay ordinary while the partial policy is attached.
    timeout 5 /bin/guest_probe default || abort other-class-scope
    timeout 5 /bin/guest_probe custom || abort custom-progress
    /bin/guest_probe transition >"/tmp/transition-$trial.log" 2>&1 &
    probe_pid=$!
    for n in $(seq 1 150); do
        grep -q '^W9_TRANSITION phase=attached ' "/tmp/transition-$trial.log" && break
        kill -0 "$probe_pid" 2>/dev/null || abort transition-process
        sleep .02
    done
    grep '^W9_TRANSITION phase=attached ' "/tmp/transition-$trial.log" || abort transition-ready
    kill -TERM "$pid"
    if ! wait "$pid"; then cat "/tmp/w9-$trial.log"; abort loader-return; fi
    pid=
    cat "/tmp/w9-$trial.log"
    grep -q '^W9_STATS ' "/tmp/w9-$trial.log" || abort telemetry
    [ "$(cat "$base/state")" = disabled ] || abort detach
    [ "$(cat "$base/enable_seq")" = "$trial" ] || abort detach-sequence
    echo "W9_TRIAL $trial DETACHED disabled seq=$trial"
    kill -USR1 "$probe_pid" || abort transition-resume
    for n in $(seq 1 150); do
        grep -q '^W9_TRANSITION phase=restored ' "/tmp/transition-$trial.log" && break
        kill -0 "$probe_pid" 2>/dev/null || abort transition-process-restored
        sleep .02
    done
    grep '^W9_TRANSITION phase=restored ' "/tmp/transition-$trial.log" || abort transition-restored
    wait "$probe_pid" || abort transition-exit
    probe_pid=
    timeout 5 /bin/guest_probe default || abort default-progress
    echo "W9_TRIAL $trial PASS"
done
echo W9_ALL_THREE_PASSED
poweroff -f

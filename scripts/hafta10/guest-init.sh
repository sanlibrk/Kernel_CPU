#!/bin/sh
# SPDX-License-Identifier: GPL-2.0
# Runs only as /init in the dedicated Week 9/10 guest.
export PATH=/bin
set -eu
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t devtmpfs dev /dev
abort() { echo "W10_FAIL $*"; poweroff -f; exit 1; }
grep -qw 'kernel_week9_lab=isolated-single-vcpu' /proc/cmdline || abort marker
grep -q Q35 /sys/class/dmi/id/product_name || abort machine
[ "$(cat /sys/devices/system/cpu/possible)" = 0 ] || abort vcpu
base=/sys/kernel/sched_ext
state() { cat "$base/state"; }
seqno() { cat "$base/enable_seq"; }
wait_state() {
    for tick in $(seq 1 150); do
        [ "$(state)" != "$1" ] || return 0
        sleep .02
    done
    abort "state-timeout-$1"
}
[ "$(state)" = disabled ] && [ "$(seqno)" = 0 ] || abort fresh
echo 'W10_BOOT disabled seq=0'
uname -r
sha256sum /sys/kernel/btf/vmlinux /bin/kcpu_p0 /bin/guest_probe
trial=0
for signal in TERM KILL KILL TERM; do
    trial=$((trial+1))
    prev=$((trial-1))
    [ "$(state)" = disabled ] && [ "$(seqno)" = "$prev" ] || abort prestate
    echo "W10_BEGIN trial=$trial mode=$signal prev=$prev"
    /bin/kcpu_p0 >"/tmp/loader-$trial" 2>&1 &
    loader_pid=$!
    wait_state enabled
    [ "$(seqno)" = "$trial" ] && [ "$(cat "$base/root/ops")" = kernel_cpu_p0 ] || abort identity
    echo "W10_ATTACHED trial=$trial name=kernel_cpu_p0 seq=$trial"
    timeout 5 /bin/guest_probe default || abort ordinary-scope
    timeout 5 /bin/guest_probe custom || abort custom-progress
    /bin/guest_probe transition >"/tmp/probe-$trial" 2>&1 &
    worker_pid=$!
    for tick in $(seq 1 150); do
        if grep -q '^W9_TRANSITION phase=attached ' "/tmp/probe-$trial"; then break; fi
        kill -0 "$worker_pid" 2>/dev/null || abort worker-before
        sleep .02
    done
    grep "^W9_TRANSITION phase=attached pid=$worker_pid " "/tmp/probe-$trial" || abort worker-ready
    kill "-$signal" "$loader_pid" || abort signal-delivery
    exit_status=0
    wait "$loader_pid" || exit_status=$?
    graceful=0
    if grep -q '^W9_STATS ' "/tmp/loader-$trial"; then graceful=1; fi
    case "$signal:$exit_status:$graceful" in
        TERM:0:1|KILL:137:0) ;;
        *) cat "/tmp/loader-$trial"; abort unexpected-loader-exit ;;
    esac
    cat "/tmp/loader-$trial"
    echo "W10_EXIT trial=$trial mode=$signal code=$exit_status graceful=$graceful"
    wait_state disabled
    [ "$(seqno)" = "$trial" ] || abort detach-sequence
    echo "W10_FALLBACK trial=$trial seq=$trial"
    kill -USR1 "$worker_pid" || abort worker-signal
    for tick in $(seq 1 150); do
        if grep -q '^W9_TRANSITION phase=restored ' "/tmp/probe-$trial"; then break; fi
        kill -0 "$worker_pid" 2>/dev/null || abort worker-after
        sleep .02
    done
    grep "^W9_TRANSITION phase=restored pid=$worker_pid " "/tmp/probe-$trial" || abort worker-restored
    wait "$worker_pid" || abort worker-exit
    timeout 5 /bin/guest_probe default || abort default-progress
    echo "W10_PASS trial=$trial"
done
echo 'W10_COMPLETE seq=4'
poweroff -f

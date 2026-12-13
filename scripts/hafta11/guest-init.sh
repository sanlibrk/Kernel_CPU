#!/bin/sh
# SPDX-License-Identifier: GPL-2.0
# Only the boot runner's dedicated no-NIC, no-disk one-vCPU QEMU guest.
set -eu
export PATH=/bin
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t devtmpfs dev /dev
abort() { echo "W11_FAIL $*"; poweroff -f; exit 1; }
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
is_stopped() { grep -q '^State:[[:space:]]*T[[:space:]]' "/proc/$1/status"; }
attached() {
    [ "$(state)" = enabled ] && [ "$(seqno)" = "$1" ] &&
        [ "$(cat "$base/root/ops")" = kernel_cpu_p0 ] || abort identity
}
[ "$(state)" = disabled ] && [ "$(seqno)" = 0 ] || abort fresh
echo 'W11_BOOT disabled seq=0'
uname -r
sha256sum /sys/kernel/btf/vmlinux /bin/kcpu_p0 /bin/guest_probe
trial=0
for mode in CONTROL PAUSE; do
    trial=$((trial+1))
    prev=$((trial-1))
    [ "$(state)" = disabled ] && [ "$(seqno)" = "$prev" ] || abort prestate
    echo "W11_BEGIN trial=$trial mode=$mode prev=$prev"
    /bin/kcpu_p0 >"/tmp/loader-$trial" 2>&1 &
    loader_pid=$!
    wait_state enabled
    attached "$trial"
    echo "W11_ATTACHED trial=$trial seq=$trial loader_pid=$loader_pid"
    /bin/guest_probe transition >"/tmp/probe-$trial" 2>&1 &
    worker_pid=$!
    for tick in $(seq 1 150); do
        if grep -q '^W9_TRANSITION phase=attached ' "/tmp/probe-$trial"; then break; fi
        kill -0 "$worker_pid" 2>/dev/null || abort worker-before
        sleep .02
    done
    grep "^W9_TRANSITION phase=attached pid=$worker_pid " "/tmp/probe-$trial" || abort worker-ready
    if [ "$mode" = PAUSE ]; then
        kill -STOP "$loader_pid" || abort stop-delivery
        for tick in $(seq 1 150); do
            if is_stopped "$loader_pid"; then break; fi
            kill -0 "$loader_pid" 2>/dev/null || abort stop-liveness
            sleep .02
        done
        is_stopped "$loader_pid" || abort stopped-state
        loader_state=T
    else
        kill -0 "$loader_pid" && ! is_stopped "$loader_pid" || abort control-state
        loader_state=running
    fi
    attached "$trial"
    echo "W11_WINDOW trial=$trial loader_pid=$loader_pid state=$loader_state seq=$trial"
    timeout 5 /bin/guest_probe default || abort ordinary-progress
    timeout 5 /bin/guest_probe custom || abort enrolled-progress
    attached "$trial"
    if [ "$mode" = PAUSE ]; then
        is_stopped "$loader_pid" || abort stop-window
        echo "W11_HELD trial=$trial loader_pid=$loader_pid state=T seq=$trial"
        kill -CONT "$loader_pid" || abort continue-delivery
        for tick in $(seq 1 150); do
            kill -0 "$loader_pid" || abort continue-liveness
            if ! is_stopped "$loader_pid"; then break; fi
            sleep .02
        done
    fi
    kill -0 "$loader_pid" && ! is_stopped "$loader_pid" || abort resumed-state
    attached "$trial"
    echo "W11_RUNNING trial=$trial loader_pid=$loader_pid seq=$trial"
    kill -TERM "$loader_pid" || abort term-delivery
    if ! wait "$loader_pid"; then cat "/tmp/loader-$trial"; abort loader-exit; fi
    cat "/tmp/loader-$trial"
    wait_state disabled
    [ "$(seqno)" = "$trial" ] || abort detach-sequence
    echo "W11_FALLBACK trial=$trial seq=$trial"
    kill -USR1 "$worker_pid" || abort worker-signal
    for tick in $(seq 1 150); do
        if grep -q '^W9_TRANSITION phase=restored ' "/tmp/probe-$trial"; then break; fi
        kill -0 "$worker_pid" 2>/dev/null || abort worker-after
        sleep .02
    done
    grep "^W9_TRANSITION phase=restored pid=$worker_pid " "/tmp/probe-$trial" || abort worker-restored
    wait "$worker_pid" || abort worker-exit
    timeout 5 /bin/guest_probe default || abort default-progress
    echo "W11_PASS trial=$trial"
done
echo 'W11_COMPLETE seq=2'
poweroff -f

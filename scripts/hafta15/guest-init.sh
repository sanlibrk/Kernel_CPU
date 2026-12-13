#!/bin/sh
# SPDX-License-Identifier: GPL-2.0
export PATH=/bin
set -eu
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t devtmpfs dev /dev
abort() { echo "W15_FAIL $*"; poweroff -f; exit 1; }
grep -qw 'kernel_week9_lab=isolated-single-vcpu' /proc/cmdline || abort marker
grep -q Q35 /sys/class/dmi/id/product_name || abort machine
[ "$(cat /sys/devices/system/cpu/possible)" = 0 ] || abort vcpu
base=/sys/kernel/sched_ext
state() { cat "$base/state"; }
seqno() { cat "$base/enable_seq"; }
wait_ready() {
    for k in $(seq 1 150); do
        [ "$(state)" = "$1" ] && return 0
        sleep .02
    done
    abort "timeout-$1"
}
[ "$(state)" = disabled ] && [ "$(seqno)" = 0 ] || abort dirty
echo 'W15_BOOT state=disabled seq=0 vcpu=1'
uname -r
sha256sum /sys/kernel/btf/vmlinux /bin/kcpu_p0 /bin/guest_probe
pair=0
for order in AB BA BA AB; do
    pair=$((pair+1))
    echo "W15_PAIR id=$pair order=$order"
    case "$order" in AB) items='A B';; BA) items='B A';; esac
    for arm in $items; do
        [ "$(state)" = disabled ] || abort prestate
        if [ "$arm" = B ]; then
            /bin/kcpu_p0 >"/tmp/loader-$pair" 2>&1 &
            LP=$!
            wait_ready enabled
            [ "$(cat "$base/root/ops")" = kernel_cpu_p0 ] && [ "$(seqno)" = "$pair" ] || abort identity
        fi
        echo "W15_ARM pair=$pair label=$arm state=$(state) seq=$(seqno)"
        timeout 6 /bin/guest_probe "$arm" || abort probe
        echo "W15_END_ARM pair=$pair label=$arm state=$(state) seq=$(seqno)"
        if [ "$arm" = B ]; then
            kill -TERM "$LP" || abort stop
            wait "$LP" || abort loader
            cat "/tmp/loader-$pair"
            wait_ready disabled
            [ "$(seqno)" = "$pair" ] || abort detach
            echo "W15_DETACHED pair=$pair state=disabled seq=$pair"
        fi
    done
done
echo 'W15_COMPLETE pairs=4'
poweroff -f

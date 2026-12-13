#!/bin/sh
# SPDX-License-Identifier: GPL-2.0
export PATH=/bin
set -eu
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t devtmpfs dev /dev
abort(){ echo "W14_FAIL $*"; poweroff -f; exit 1; }
grep -qw 'kernel_week9_lab=isolated-single-vcpu' /proc/cmdline || abort marker
grep -q Q35 /sys/class/dmi/id/product_name || abort machine
[ "$(cat /sys/devices/system/cpu/possible)" = 0 ] || abort vcpu
b=/sys/kernel/sched_ext
state(){ cat "$b/state"; }
seqno(){ cat "$b/enable_seq"; }
wait_state(){
    for k in $(seq 1 150); do [ "$(state)" != "$1" ] || return 0; sleep .02; done
    abort "$1"
}
phase(){
    name=$1; expected=$2; seq=$3
    [ "$(state)" = "$expected" ] && [ "$(seqno)" = "$seq" ] || abort "$name-pre"
    echo "W14_PHASE name=$name state=$expected seq=$seq"
    for profile in -5 0 1 5 19; do
        timeout 4 /bin/guest_probe "$name" "$profile" || abort "$name-$profile"
    done
    [ "$(state)" = "$expected" ] && [ "$(seqno)" = "$seq" ] || abort "$name-post"
}
[ "$(state)" = disabled ] && [ "$(seqno)" = 0 ] || abort dirty
echo 'W14_BOOT state=disabled seq=0 vcpu=1'
uname -r
sha256sum /sys/kernel/btf/vmlinux /bin/kcpu_p0 /bin/guest_probe
phase before_other disabled 0
phase before_ext disabled 0
/bin/kcpu_p0 >/tmp/loader 2>&1 &
LP=$!
wait_state enabled
[ "$(cat "$b/root/ops")" = kernel_cpu_p0 ] || abort ops
echo 'W14_ATTACH name=kernel_cpu_p0'
phase attached_other enabled 1
phase attached_ext enabled 1
kill -TERM "$LP" || abort stop
wait "$LP" || abort loader
cat /tmp/loader
wait_state disabled
phase after_ext disabled 1
echo 'W14_COMPLETE cases=25'
poweroff -f

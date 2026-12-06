#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 3 ]]; then echo "usage: $0 WEEK4_LAB_DIR BUILD_DIR NEW_SERIAL_LOG" >&2; exit 2; fi
lab=$(realpath "$1")
out=$(realpath "$2")
log=$(realpath -m "$3")
export LD_LIBRARY_PATH="$lab/host/usr/lib/x86_64-linux-gnu"
qemu="$lab/host/usr/bin/qemu-system-x86_64"
set -o noclobber
{
   date -u '+W9_HOST_BEGIN %Y-%m-%dT%H:%M:%SZ'
   "$qemu" --version | head -1
   sha256sum "$lab/guest/boot/vmlinuz-7.0.0-14-generic" "$out/initramfs.cpio.gz"
   timeout --kill-after=8 45 "$qemu" \
       -accel tcg,thread=single -machine q35 -cpu max -smp 1 -m 4096 \
       -L "$lab/host/usr/share/qemu" -bios "$lab/host/usr/share/seabios/bios-256k.bin" \
       -nodefaults -nic none -monitor none -display none -serial stdio -no-reboot \
       -kernel "$lab/guest/boot/vmlinuz-7.0.0-14-generic" -initrd "$out/initramfs.cpio.gz" \
       -append 'console=ttyS0 rdinit=/init panic=-1 kernel_week9_lab=isolated-single-vcpu'
   date -u '+W9_HOST_END %Y-%m-%dT%H:%M:%SZ'
} > "$log" 2>&1

#!/usr/bin/env bash
set -eu
R=$(cd "$(dirname "$0")" && pwd)
export LD_LIBRARY_PATH="$R/host/usr/lib/x86_64-linux-gnu"
exec timeout --kill-after=8 "${GUEST_TIMEOUT:-100}" "$R/host/usr/bin/qemu-system-x86_64" \
 -accel tcg,thread=multi -machine q35 -cpu max -smp 2 -m 4096 \
 -L "$R/host/usr/share/qemu" -bios "$R/host/usr/share/seabios/bios-256k.bin" \
 -nodefaults -nic none -monitor none -display none -serial stdio -no-reboot \
 -kernel "$R/guest/boot/vmlinuz-7.0.0-14-generic" -initrd "$R/initramfs.cpio.gz" \
 -append 'console=ttyS0 rdinit=/init panic=-1 kernel_week4_lab=isolated-tcg'

#!/usr/bin/env bash
set -euo pipefail
R=$(cd "$(dirname "$0")" && pwd)
cd "$R"
mkdir -p host llvm guest download
test "$(uname -s):$(uname -m)" = Linux:x86_64
curl -fLsS --retry 2 https://deb.debian.org/debian/dists/trixie/main/binary-amd64/Packages.xz -o download/debian-Packages.xz
curl -fLsS --retry 2 https://archive.ubuntu.com/ubuntu/dists/resolute/main/binary-amd64/Packages.xz -o download/ubuntu-Main.xz
curl -fLsS --retry 2 https://archive.ubuntu.com/ubuntu/dists/resolute/universe/binary-amd64/Packages.xz -o download/ubuntu-Universe.xz
python3 pkg.py debian host qemu-system-x86 qemu-system-common qemu-system-data seabios \
 libcapstone5 libpmem1 libfdt1 libslirp0 libvdeplug2t64 libaio1t64 liburing2 libndctl6 libdaxctl1 >host-packages.log
python3 pkg.py ubuntu guest linux-image-7.0.0-14-generic linux-modules-7.0.0-14-generic >guest-packages.log
python3 pkg.py debian guest busybox-static >busybox-packages.log
python3 pkg.py debian llvm clang-19 libllvm19 libclang-cpp19 libclang1-19 libclang-common-19-dev libobjc4 libelf-dev libelf1t64 bpftool zlib1g-dev >llvm-packages.log
curl -fLsS --retry 2 https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.0.tar.xz -o download/linux-7.0.tar.xz
curl -fLsS --retry 2 https://cdn.kernel.org/pub/linux/kernel/v7.x/sha256sums.asc -o download/linux-sha256sums.asc
grep ' linux-7.0.tar.xz$' download/linux-sha256sums.asc | (cd download && sha256sum -c -)
tar -xJf download/linux-7.0.tar.xz linux-7.0/tools linux-7.0/include linux-7.0/scripts linux-7.0/arch/x86/include
bash linux-7.0/scripts/extract-vmlinux guest/boot/vmlinuz-7.0.0-14-generic >guest/vmlinux
readelf -SW guest/vmlinux | grep -F '.BTF '
CFG=guest/boot/config-7.0.0-14-generic
for CONFIG in SCHED_CLASS_EXT BPF BPF_SYSCALL BPF_JIT DEBUG_INFO_BTF; do grep -Fx "CONFIG_$CONFIG=y" "$CFG"; done
(
 export LD_LIBRARY_PATH="$R/llvm/usr/lib/x86_64-linux-gnu"
 export CPATH="$R/llvm/usr/include"
 export LIBRARY_PATH="$R/llvm/usr/lib/x86_64-linux-gnu"
 export PKG_CONFIG_PATH="$R/llvm/usr/lib/x86_64-linux-gnu/pkgconfig"
 "$R/llvm/usr/bin/clang-19" --print-targets | grep 'bpf '
 make -C linux-7.0/tools/sched_ext -j2 "VMLINUX_BTF=$R/guest/vmlinux" "CLANG=$R/llvm/usr/bin/clang-19" "BPFTOOL=$R/llvm/usr/sbin/bpftool" scx_simple
) >sample-build.log 2>&1
gcc -std=c11 -Wall -Wextra -Werror -O2 -static progress.c -o progress-probe
cp guest-trials guest-init
python3 mkinit.py linux-7.0/tools/sched_ext/build/bin/scx_simple progress-probe
echo 'Guest is prepared; run bash run-vm.sh from this private work folder.'

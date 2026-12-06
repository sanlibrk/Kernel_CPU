#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 2 ]]; then echo "usage: $0 WEEK4_LAB_DIR NEW_BUILD_DIR" >&2; exit 2; fi
lab=$(realpath "$1")
out=$(realpath -m "$2")
src=$(cd "$(dirname "$0")/../../src/hafta9" && pwd)
mkdir "$out"
base="$lab/linux-7.0/tools/sched_ext"
inc="$base/build/include"
llvm="$lab/llvm"
export LD_LIBRARY_PATH="$llvm/usr/lib/x86_64-linux-gnu:$llvm/usr/lib/llvm-19/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
clang="$llvm/usr/lib/llvm-19/bin/clang"
bpftool="$llvm/usr/sbin/bpftool"
"$clang" --version | head -1
"$bpftool" version
gcc --version | head -1
sha256sum "$inc/vmlinux.h"
set -x
"$clang" -target bpf -mcpu=v3 -D__TARGET_ARCH_x86 -O2 -g -Wall -Werror -Wno-missing-declarations \
    -I"$inc" -I"$base/include" -I"$src" -c "$src/kcpu_p0.bpf.c" -o "$out/kcpu_p0.bpf.o"
"$bpftool" gen skeleton "$out/kcpu_p0.bpf.o" name kcpu_p0 > "$out/kcpu_p0.bpf.skel.h"
gcc -g -O2 -std=gnu11 -Wall -Wextra -Werror -Wno-unused-parameter -Wno-sign-compare \
    -I"$out" -I"$inc" -I"$base/include" -I"$lab/linux-7.0/tools/include/uapi" \
    "$src/kcpu_p0.c" "$base/build/obj/libbpf/libbpf.a" -l:libelf.so.1 -lz -lpthread -o "$out/kcpu_p0"
gcc -static -g -O2 -std=c11 -Wall -Wextra -Werror "$src/guest_probe.c" -o "$out/guest_probe"
sha256sum "$out/kcpu_p0.bpf.o" "$out/kcpu_p0" "$out/guest_probe"

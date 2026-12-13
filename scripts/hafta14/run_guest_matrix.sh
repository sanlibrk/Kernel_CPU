#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0
set -euo pipefail
if [[ $# != 2 ]]; then echo "usage: $0 PREPARED_WEEK4_LAB NEW_OUTPUT" >&2; exit 64; fi
root=$(cd "$(dirname "$0")/../.." && pwd)
lab=$(realpath "$1")
out=$(realpath -m "$2")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
protocol="$root/experiments/hafta14/2026-12-13-guest-matrix/protocol.json"
sha256sum "$protocol" | sed 's@  .*@  protocol.json@' >"$tmp/protocol-before.txt"
date -u +%FT%TZ >>"$tmp/protocol-before.txt"
bash "$root/scripts/hafta9/build.sh" "$lab" "$out" >"$tmp/build.txt" 2>&1 || { cat "$tmp/build.txt"; exit 1; }
cp "$tmp/build.txt" "$tmp/protocol-before.txt" "$out/"
gcc -std=c11 -O2 -g -static -Wall -Wextra -Werror "$root/src/hafta14/guest_matrix_probe.c" -o "$out/guest_probe"
set +e
"$out/guest_probe" before_other 0
rc=$?
set -e
[ "$rc" = 78 ] || { echo "Host guard did not reject before schedule changes" >&2; exit 1; }
printf 'host guard returned %s without running the workload\n' "$rc" >>"$out/build.txt"
gcc --version | head -1 >>"$out/build.txt"
sha256sum "$out/guest_probe" "$root/src/hafta14/guest_matrix_probe.c" >>"$out/build.txt"
cp "$root/scripts/hafta9/mkinit.py" "$tmp/mkinit.py"
cp "$root/scripts/hafta14/guest-matrix-init.sh" "$tmp/guest-init.sh"
python3 "$tmp/mkinit.py" "$lab" "$out"
for boot in a b; do
    bash "$root/scripts/hafta9/run_guest.sh" "$lab" "$out" "$out/boot-$boot.log"
    grep -q '^W14_COMPLETE cases=25' "$out/boot-$boot.log"
done
printf '%s\n' "$out"

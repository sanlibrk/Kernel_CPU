#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0
set -euo pipefail
if [[ $# -ne 2 ]]; then echo "usage: $0 WEEK4_LAB_DIR NEW_BUILD_DIR" >&2; exit 2; fi
root=$(cd "$(dirname "$0")/../.." && pwd)
lab=$(realpath "$1")
out=$(realpath -m "$2")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bash "$root/scripts/hafta9/build.sh" "$lab" "$out" >"$tmp/build.txt" 2>&1 || { cat "$tmp/build.txt"; exit 1; }
cp "$tmp/build.txt" "$out/build.txt"
cp "$root/scripts/hafta9/mkinit.py" "$tmp/mkinit.py"
cp "$root/scripts/hafta10/guest-init.sh" "$tmp/guest-init.sh"
python3 "$tmp/mkinit.py" "$lab" "$out"
for boot in a b; do
    bash "$root/scripts/hafta9/run_guest.sh" "$lab" "$out" "$out/boot-$boot.log"
    grep -q '^W10_COMPLETE seq=4' "$out/boot-$boot.log"
done
printf '%s\n' "$out"

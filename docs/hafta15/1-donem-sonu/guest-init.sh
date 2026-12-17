#!/bin/busybox sh
export PATH=/bin
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
echo '=== LAB ==='
printf '%s\n' '\$ dmesg | grep -E "Using ACPI.*MADT|smp: Brought up"'
/bin/busybox dmesg | grep -E "Using ACPI.*MADT|smp: Brought up"
echo '$ uname -rm'
uname -rm
c=/sys/devices/system/cpu
for key in possible present online; do printf '%s: ' "$key"; cat "$c/$key"; done
echo "$ cat /sys/devices/system/cpu/online"
cat /sys/devices/system/cpu/online
for n in 0 1; do
  d="$c/cpu$n/topology"
  printf 'cpu%s core_id=' "$n"; cat "$d/core_id"
  printf 'cpu%s thread_siblings_list=' "$n"; cat "$d/thread_siblings_list"
done
echo '$ grep -m1 "^model name" /proc/cpuinfo'
grep -m1 '^model name' /proc/cpuinfo
echo '$ cat /sys/devices/system/clocksource/clocksource0/current_clocksource'
cat /sys/devices/system/clocksource/clocksource0/current_clocksource
sleep 1
echo '$ sleep 20 & PID=$!'
sleep 20 & P=$!
echo '$ taskset -pc 1 "$PID"'
taskset -pc 1 "$P"
echo '$ grep Cpus_allowed_list /proc/$PID/status'
grep Cpus_allowed_list "/proc/$P/status"
echo '$ taskset -pc 0 "$PID"'
taskset -pc 0 "$P"
echo '$ grep Cpus_allowed_list /proc/$PID/status'
grep Cpus_allowed_list "/proc/$P/status"
kill "$P"
for x in "$c/cpufreq" "$c/cpuidle"; do
  echo "$x"
  ls "$x" 2>/dev/null
done
printf "cpuidle current_driver: "; cat "$c/cpuidle/current_driver" 2>/dev/null
printf "cpufreq policy count: "; ls -d "$c"/cpufreq/policy* 2>/dev/null | /bin/busybox wc -l
echo '=== END ==='
poweroff -f

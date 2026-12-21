#!/usr/bin/env bash
# Read-only Linux host metrics. Exit 0 OK, 1 warning, 2 critical, 3 unknown.
set -uo pipefail
export LC_ALL=C
warn=${WARN:-80}
crit=${CRIT:-90}
target=${1:-/}
unknown() { echo "UNKNOWN | $1" >&2; exit 3; }
for n in "$warn" "$crit"; do
    [[ $n =~ ^([1-9][0-9]?|100)$ ]] || unknown 'invalid threshold'
done
(( warn < crit && $# <= 1 )) || unknown 'use WARN < CRIT and at most one path'

cpu_sample() {
    # user and nice already include guest time. Do not count guest twice.
    awk '/^cpu / {printf "%.0f %.0f\n", $2+$3+$4+$7+$8+$9, $5+$6; exit}' /proc/stat
}
read -r busy idle < <(cpu_sample) || unknown cpu
sleep 1
read -r busy2 idle2 < <(cpu_sample) || unknown cpu
delta=$((busy2 - busy))
total=$((delta + idle2 - idle))
(( total > 0 && delta >= 0 && delta <= total )) || unknown 'invalid cpu sample'
cpu=$((100 * delta / total))
mem=$(awk '/^MemTotal:/ {t=$2} /^MemAvailable:/ {a=$2; seen=1}
 END {if (!seen || t<=0 || a>t) exit 1; print int(100*(t-a)/t)}' /proc/meminfo) || unknown memory
disk=$(df -P -- "$target" | awk 'NR==2 {sub(/%$/, "", $5); print $5}') || unknown disk
[[ $disk =~ ^[0-9]+$ ]] || unknown disk
read -r uptime _ < /proc/uptime || unknown uptime

failed=unknown
if command -v systemctl >/dev/null && [[ -d /run/systemd/system ]]; then
    if units=$(systemctl --failed --type=service --no-legend --plain --no-pager 2>/dev/null); then
        failed=$(awk 'NF {n++} END {print n+0}' <<< "$units")
    fi
fi

code=0
for value in "$cpu" "$mem" "$disk"; do
    if (( value >= crit )); then code=2
    elif (( value >= warn && code == 0 )); then code=1
    fi
done
if [[ $failed == unknown ]]; then
    if (( code == 0 )); then code=3; fi
elif (( failed > 0 )); then code=2
fi
labels=(OK WARNING CRITICAL UNKNOWN)
printf '%s | cpu=%s%% memory=%s%% disk=%s%% uptime_s=%s failed_services=%s\n' \
    "${labels[code]}" "$cpu" "$mem" "$disk" "${uptime%%.*}" "$failed"
exit "$code"

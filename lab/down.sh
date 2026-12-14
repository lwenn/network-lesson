#!/usr/bin/env bash
set -euo pipefail
[[ $EUID == 0 ]] || { echo '请使用 sudo bash down.sh'; exit 1; }
for pair in nl-c:c0 nl-r:lan0 nl-s:s0; do
    n=${pair%:*}
    ip -n "$n" link show dev "${pair#*:}" >/dev/null
    pids=$(ip netns pids "$n")
    [[ -z "$pids" ]] || { echo "$n 仍有进程 $pids"; exit 1; }
done
for n in nl-c nl-s nl-r; do ip netns del "$n"; done

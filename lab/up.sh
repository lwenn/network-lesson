#!/usr/bin/env bash
set -euo pipefail
[[ $EUID == 0 ]] || { echo '请使用 sudo bash up.sh'; exit 1; }
made=()
cleanup_on_error() {
    for n in "${made[@]}"; do ip netns del "$n" || true; done
}
trap cleanup_on_error ERR
for n in nl-c nl-r nl-s; do
    ip netns add "$n"
    made+=("$n")
    ip -n "$n" link set lo up
done
ip -n nl-r link add lan0 type veth peer name c0 netns nl-c
ip -n nl-r link add srv0 type veth peer name s0 netns nl-s
ip -n nl-c addr add 192.0.2.10/24 dev c0
ip -n nl-r addr add 192.0.2.1/24 dev lan0
ip -n nl-r addr add 198.51.100.1/24 dev srv0
ip -n nl-s addr add 198.51.100.20/24 dev s0
ip -n nl-c link set c0 up
ip -n nl-r link set lan0 up
ip -n nl-r link set srv0 up
ip -n nl-s link set s0 up
ip -n nl-c route add default via 192.0.2.1
ip -n nl-s route add default via 198.51.100.1
ip netns exec nl-r sysctl -qw net.ipv4.ip_forward=1
trap - ERR
echo 'nl-c / nl-r / nl-s 就绪'

#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/fresh.sh"
ip -n nl-c route del default via 192.0.2.1
ip -n nl-s route del default via 198.51.100.1
ip -n nl-s addr del 198.51.100.20/24 dev s0
ip -n nl-s addr add 192.0.2.20/24 dev s0
ip -n nl-r addr del 192.0.2.1/24 dev lan0
ip -n nl-r addr del 198.51.100.1/24 dev srv0
ip -n nl-r link add br0 type bridge vlan_filtering 1 vlan_default_pvid 0
ip -n nl-r link set br0 up
for p in lan0 srv0; do
    ip -n nl-r link set "$p" master br0
    ip netns exec nl-r bridge vlan add dev "$p" vid 10 pvid untagged
done
ip netns exec nl-r bridge vlan show

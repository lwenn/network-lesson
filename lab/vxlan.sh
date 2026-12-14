#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/fresh.sh"
ip -n nl-c link add vx42 type vxlan id 42 dev c0 dstport 4789 \
    local 192.0.2.10 remote 198.51.100.20
ip -n nl-s link add vx42 type vxlan id 42 dev s0 dstport 4789 \
    local 198.51.100.20 remote 192.0.2.10
ip -n nl-c addr add 10.42.0.10/24 dev vx42
ip -n nl-s addr add 10.42.0.20/24 dev vx42
for n in nl-c nl-s; do
    ip -n "$n" link set vx42 mtu 1450 up
done
ip -n nl-c -d link show vx42

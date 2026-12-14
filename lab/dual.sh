#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/fresh.sh"
ip -n nl-r link add alt0 type veth peer name s1 netns nl-s
ip -n nl-r addr add 203.0.113.1/24 dev alt0
ip -n nl-s addr add 203.0.113.20/24 dev s1
ip -n nl-r link set alt0 up
ip -n nl-s link set s1 up
ip -n nl-s route add 203.0.113.0/24 dev s1 src 203.0.113.20 table 100
ip -n nl-s route add default via 203.0.113.1 dev s1 table 100
ip -n nl-s rule add pref 100 from 203.0.113.20/32 lookup 100
ip -n nl-s rule show
ip -n nl-s route get 192.0.2.10 from 203.0.113.20

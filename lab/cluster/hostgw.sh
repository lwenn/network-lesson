#!/usr/bin/env bash
# 仅用于有管理权限的独立 Linux 实验虚拟机。全过程只改四个新建的网络空间。
set -euo pipefail
[[ $EUID == 0 ]] || { echo '请在实验虚拟机内使用 sudo bash cluster/hostgw.sh'; exit 1; }
for tool in ip sysctl ping; do command -v "$tool" >/dev/null; done
made=()
cleanup_lab_networks() {
    for n in "${made[@]}"; do ip netns del "$n" || echo "请核对 $n" >&2; done
}
trap cleanup_lab_networks EXIT
trap 'exit 130' INT TERM
for n in ln17-pa ln17-pb ln17-a ln17-b; do
    ip netns add "$n"
    made+=("$n")
    ip -n "$n" link set lo up
done
ip -n ln17-a link add eth0 type veth peer name eth0 netns ln17-b
for side in a b; do
    if [[ "$side" == a ]]; then id=1; host=11; pod=10; else id=2; host=12; pod=20; fi
    ns="ln17-$side"
    ps="ln17-p$side"
    ip -n "$ns" addr add "10.0.1.$host/24" dev eth0
    ip -n "$ns" link set eth0 up
    ip -n "$ns" link add cbr0 type bridge
    ip -n "$ns" addr add "10.244.$id.1/24" dev cbr0
    ip -n "$ns" link set cbr0 up
    ip -n "$ns" link add port0 type veth peer name eth0 netns "$ps"
    ip -n "$ns" link set port0 master cbr0
    ip -n "$ns" link set port0 up
    ip -n "$ps" addr add "10.244.$id.$pod/24" dev eth0
    ip -n "$ps" link set eth0 up
    ip -n "$ps" route add default via "10.244.$id.1"
    ip netns exec "$ns" sysctl -qw net.ipv4.ip_forward=1
done
ip -n ln17-a route add 10.244.2.0/24 via 10.0.1.12
ip -n ln17-b route add 10.244.1.0/24 via 10.0.1.11
echo '第一轮  两端都有远端前缀'
ip -n ln17-a route get 10.244.2.20 from 10.244.1.10 iif cbr0
ip netns exec ln17-pa ping -c 2 -W 2 10.244.2.20
echo '第二轮  在 B 撤掉回程，预期无法收到回复'
ip -n ln17-b route del 10.244.1.0/24 via 10.0.1.11
if ip netns exec ln17-pa ping -c 1 -W 2 10.244.2.20; then
    echo '结果异常，请检查其他可达路径' >&2
    exit 1
fi
ip -n ln17-b route show
echo '第三轮  恢复后再验证'
ip -n ln17-b route add 10.244.1.0/24 via 10.0.1.11
ip netns exec ln17-pa ping -c 2 -W 2 10.244.2.20
echo '三轮结束，自动清理本次创建的网络空间。'

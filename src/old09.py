page(c2,'用抓包和邻居表定位问题')
body('在自己的实验网络中选一台可响应 ping 的邻居。下例使用 eth0 和 192.168.1.20，操作时换成实验环境里的接口与目标。抓包通常需要相应权限。',lead=True)
h('两个终端观察一次 ping')
body('终端一记录报文。@-i@ 指定接口，@-nn@ 保留数字地址和端口，@-e@ 显示以太网头。使用 Ctrl+C 结束抓包。')
lines("sudo tcpdump -i eth0 -nn -e 'arp or icmp'")
body('终端二先查看缓存，再发送一次 ICMP 回显请求，最后重新查看邻居状态。')
lines('ip -4 neigh show to 192.168.1.20 dev eth0\nping -c 1 192.168.1.20\nip -4 neigh show to 192.168.1.20 dev eth0')
body('以下是首次解析时的精简示例。如果已有可用的 MAC 地址，可能直接看到后两行。')
lines('ARP, Request who-has 192.168.1.20 tell 192.168.1.10\nARP, Reply 192.168.1.20 is-at 02:00:00:00:00:20\n192.168.1.10 > 192.168.1.20: ICMP echo request\n192.168.1.20 > 192.168.1.10: ICMP echo reply')
h('根据看到的现象缩小范围')
table(['观察到的现象','下一步检查'],[
['网关反复被询问，始终没人应答','核实网关 IP、接口状态、VLAN 与网桥，再检查网关是否收到请求和是否允许应答。'],
['ARP 成功，只有 ICMP 请求','检查对端是否允许回显、回程路由及过滤规则。未收到回显不足以证明主机宕机。'],
['直接询问远端 8.8.8.8 的 MAC','查看是否有 default dev eth0 或更具体的直连路由，使内核将目标当成链路邻居。'],
['出现大量 FAILED 或 INCOMPLETE','按接口统计失败条目，结合网络拓扑和内核日志判断是否有表容量压力。']
],[193,317],tint=True,py=4)
h('常用核查命令')
lines('ip -4 route get 8.8.8.8\nip -4 neigh show nud failed\nip -4 neigh show nud incomplete\nip -4 neigh show | wc -l')

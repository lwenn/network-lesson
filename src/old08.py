page(c2,'多网卡的 ARP 行为与缓存回收')
body('假设 eth0 配有 192.168.1.10/24，eth1 配有 192.168.1.20/24，两者接入同一广播域。客户端询问 .20 时，两个接口可能都收到广播。哪些接口会回复？',lead=True)
h('三个参数分别控制什么')
table(['参数','作用','常见取值'],[
['arp_ignore','控制收到请求时能否应答','0 允许为本机其他接口的地址应答。1 要求目标 IP 配置在收包接口上。'],
['arp_announce','选择 ARP 请求的源 IP','0 可使用其他接口的本地地址。1 尽量避开不匹配的子网。2 尽量选择适合目标的本地地址。'],
['arp_filter','结合路由限制 ARP 应答','1 会检查从被询问的 IP 发往请求方时，路由是否选择这个收包接口。']
],[107,133,270],monos=(0,),py=4)
body('其他条件允许时，@arp_ignore@ 为 0，两个接口都可能回应，引起相同 IP 对应的 MAC 来回变化，即 ARP Flux。设为 1 时，只有 eth1 满足本例的地址归属条件。',6)
body('值 2 还要求发送方与目标 IP 在收包接口的同一子网。值 3 排除作用域为 host 的本地地址。值 8 禁止对本地地址作 ARP 应答。')
h('读取当前值')
lines('sysctl net.ipv4.conf.all.arp_ignore net.ipv4.conf.eth0.arp_ignore\nsysctl net.ipv4.conf.all.arp_announce net.ipv4.conf.eth0.arp_announce\nsysctl net.ipv4.conf.all.arp_filter net.ipv4.conf.eth0.arp_filter',9.9)
body('前两个参数取 all 与接口配置中的较大值。@arp_filter@ 在任一处启用即生效。@conf.default@ 主要提供新接口的初值。变更前要核对拓扑和选路。')
h('邻居表何时回收')
body('内核会结合表项使用情况和容量压力回收动态条目。进入 STALE 不会立刻删除条目。常见的三个阈值是 @gc_thresh1@、@gc_thresh2@ 和 @gc_thresh3@，分别对应常规回收低水位、软阈值和硬阈值。')
lines('sysctl net.ipv4.neigh.default.gc_thresh1\nsysctl net.ipv4.neigh.default.gc_thresh2\nsysctl net.ipv4.neigh.default.gc_thresh3')
small('常见示例值依次为 128、512、1024。不同系统可能调高阈值或限制这些参数的可见性。若日志出现 neighbor table overflow，检查表项规模、失败条目和异常增长来源。')

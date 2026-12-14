# Appendix A follows the Netfilter chapters, outside the 1–20 chapter sequence.
assert len(pages)==124
def appendix_a(title):
    page('第三阶段    附录 A    网络内核参数',title)
def params(prefix,rows,width=183):
    table([prefix+' 下的键','含义、单位与判断依据'],rows,[width,510-width],monos=(0,),sz=10.1,ht=15.2,py=4.5)
def reference_a(s,url):
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    p=fmt(D.add_paragraph(),1,2,16)
    el=o('hyperlink');el.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=face(p.add_run(s),10.3,False,teal);el.append(r._r);p._p.append(el)
appendix_a('先按故障选参数和观察点')
lead('先确定谁在处理报文。转发网关、TCP 端点和应用进程分别维护不同的状态。一台机器即使同时承担三种角色，也要分清具体流量走到哪一步。')
two(['看到的现象','先查哪一页'],[
['多网卡单向不通','第 126 页　A.2　转发、反向路径、ARP 和 IPv6 通告'],
['建连慢或收到复位','第 127 页　A.3　握手、监听队列与异常报文'],
['空闲连接断开或端口紧张','第 128 页　A.4　重试、保活、端口与状态回收'],
['吞吐低或 UDP 丢包','第 129 页　A.5　套接字缓冲、窗口和路径 MTU'],
['高负载时出现排队','第 130 页　A.6　接收预算、软件队列与协议内存'],
['有状态网关丢新连接','第 131 页　A.7　连接跟踪容量、匹配与超时'],
['准备修改参数','第 132 页　A.8　验证、恢复与原始资料']
],151,py=4.5)
h('先确认读的是哪台主机和哪个网络命名空间')
lines("""uname -r
readlink /proc/self/ns/net
ip netns list
sysctl net.core.somaxconn net.ipv4.tcp_syncookies
cat /proc/sys/net/ipv4/tcp_syncookies""",10)
body('最后两条用了两种接口读同一个开关。常规键名把点换成斜线，放到 /proc/sys 下即可查文件。接口名本身含点时，直接用对应文件路径更清楚。')
body('三节点已建好且加载 env.sh 时，用 @lab_server ss -lnt@ 查服务器，用 @lab_router sysctl net.ipv4.ip_forward@ 查网关。容器 PID 所在的网络命名空间可能与宿主机不同。部分键由主机共享，或只允许初始命名空间写入。')
small('数值以 Linux 6.12 文档为参照，表中写明的默认值仅帮助理解。以运行内核、发行版和实际回读为准。缺失的键可能受模块、内核配置或容器视图影响，不能按 0 处理。')

appendix_a('转发与多网卡选路')
lead('客户端的 SYN 已经到达网关 lan0，却没有从 srv0 发出。要区分转发是否开启、源地址是否通过反向检查，以及正向路由是否存在。')
params('net.ipv4',[
['ip_forward','0 关闭、1 开启 IPv4 转发。改动会重置一批与主机或路由器角色有关的 IPv4 配置，改后重查接口参数。'],
['conf.IF.rp_filter','0 关闭，1 严格检查最佳反向路径，2 宽松检查源地址是否可达。实际取 all 与入接口的较大值。'],
['conf.IF.src_valid_mark','1 让反查考虑报文的 fwmark。取 all 与接口的较大值。双向选路是否都依赖标记要先核实。'],
['conf.IF.arp_ignore','控制是否响应收到的 ARP 请求。常用 1 要求目标地址配置在请求进入的接口。按 all 与接口较大值。'],
['conf.IF.arp_announce','限制本机发 ARP 请求时的源 IP 选择。2 尽量选适合目标和出口的本地地址。按较大值。'],
['conf.IF.arp_filter','启用后结合到请求者的路由判断是否由该接口回答。all 或接口任一启用即生效，需配合源策略。']
],163)
h('接口、全部与新建时的默认值')
body('IF 换成实际接口。default 通常提供新接口初值，已有接口要单独核对。all 的合并规则逐项不同。例如 all 为 2、lan0 为 1 时，rp_filter 取值 2，实际为宽松模式。')
lines("""sysctl net.ipv4.conf.all.rp_filter net.ipv4.conf.lan0.rp_filter
ip rule show
ip route get 192.0.2.10
ip route get 198.51.100.20 from 192.0.2.10 iif lan0""",9.75)
body('第一条选路初查返回客户端的路径，第二条带入转发条件。复杂策略还要补齐 mark、VRF 等上下文。ip route get 不能替代内核反向检查或防火墙的实际判决。')
small('IPv6 另查 net.ipv6.conf.all.forwarding 和 net.ipv6.conf.IF.accept_ra。后者为 0 拒收通告，1 在未开启转发时接受，2 可在转发时仍接受。默认路由学习还受 accept_ra_defrtr 等设置影响。')

appendix_a('握手队列与异常报文')
lead('同一服务在三处排队。握手没完成时保留请求，握手完成后等待 accept，进程取走连接后由应用安排工作。先认出队列，再判断参数有没有机会发挥作用。')
h('已完成队列看 net.core.somaxconn')
body('应用调用 listen 时传入 backlog，内核用 somaxconn 限制该请求值。应用传 128、系统上限 4096 时，继续增大后者不会把请求值变大。改变系统上限后还需让监听者重新调用 listen 并核验。')
params('net.ipv4',[
['tcp_max_syn_backlog','每个监听者可记住的未完成握手请求上限，单位为请求数。还受监听配置和内存等约束。'],
['tcp_syncookies','0 关闭，1 在 SYN 队列溢出时回退，2 无条件发送，主要用于测试。依赖 CONFIG_SYN_COOKIES。'],
['tcp_syn_retries','主动建连端初始 SYN 的重传次数。应用的连接期限可能先到。次数不能直接当秒数。'],
['tcp_synack_retries','被动端 SYN+ACK 的重传次数。过低会减少高时延或丢包客户端的恢复机会。'],
['tcp_abort_on_overflow','布尔值。启用后部分接入溢出会以 RST 失败。正常突发原本可能恢复，开启后会增加失败风险。'],
['tcp_invalid_ratelimit','对部分无效报文回送重复 ACK 的最小间隔，毫秒。0 取消这项限制。与普通流量的 ACK 速率无关。'],
['tcp_challenge_ack_limit','网络命名空间每秒质询 ACK 的共享上限。6.12 默认 INT_MAX。低共享值有侧信道和误伤风险。']
],165)
h('用两次读数验证')
lines("""ss -lnt '( sport = :8000 )'
nstat -az TcpExtSyncookiesSent TcpExtListenOverflows TcpExtListenDrops""",9.75)
small('相隔十秒再读。ss 的 LISTEN 行给出当前排队数和上限提示。后两种监听计数有重叠，不能直接相加算失败连接数，重试还会产生多次事件。对照第 42 至 44 页。')

appendix_a('重传、保活与端口回收')
lead('先问计时器在等什么。空闲无数据、已经发送但未确认、应用不再持有连接、对端尚未关闭，各自走不同的路径。')
params('net.ipv4',[
['tcp_retries1','数据重传遇到困难时，向网络层报告怀疑路径有问题的门槛。达到它不代表连接立即销毁。'],
['tcp_retries2','影响已建连数据在连续重传超时后何时放弃。计数门槛按重传次数理解，实际等待受 RTO 和退避影响。'],
['tcp_keepalive_time','启用 SO_KEEPALIVE 后，空闲多久开始保活探测，秒。应用可按套接字覆盖。'],
['tcp_keepalive_intvl','未收到保活答复时的探测间隔，秒。间隔太短会提高探测开销。'],
['tcp_keepalive_probes','连续未获回复的保活探测次数限制。已有未确认数据时还要看重传和用户超时。'],
['tcp_fin_timeout','孤儿 FIN_WAIT_2 的等待时间，秒。应用仍持有的半关闭套接字可能合法地继续读。'],
['tcp_max_tw_buckets','允许同时保留的 TIME_WAIT 状态数量上限。人为降低可能使旧连接保护过早消失。'],
['tcp_tw_reuse','安全条件下复用 TIME_WAIT 状态。6.12 的 0 关闭、1 全局允许、2 仅回环。它不直接设置时长。'],
['ip_local_port_range','自动分配本地端口的闭区间，两个端点都计入。要同时核对源地址、目标组合和绑定方式。'],
['ip_local_reserved_ports','自动分配时跳过的端口集合。写入会替换旧列表。显式绑定另行判断。']
],169)
h('算一次保活与网关超时的先后')
body('假设套接字已启用保活，首次探测等待 600 秒，网关 NAT 状态空闲 300 秒就会过期。没有其他流量时，第一次探测可能已经晚了。应实测中间设备是否用这类探测刷新状态。')
small('ss -ton 观察计时器。TCP_USER_TIMEOUT 用毫秒指定套接字行为，HTTP 请求截止时间由应用控制。调 tcp_fin_timeout 对进程持有的 CLOSE_WAIT 没有帮助。')

appendix_a('TCP 窗口、UDP 缓冲与路径 MTU')
lead('服务端 send 返回成功，只表明本机接受了数据。发送队列还能积压，接收方也可能因应用读取不及时而限制窗口。用同一连接两端的证据选择检查方向。')
params('net.core',[
['rmem_default / wmem_default','通用收、发套接字缓冲默认值，单位为字节。TCP 有单独的初始值。'],
['rmem_max / wmem_max','普通 SO_RCVBUF 和 SO_SNDBUF 请求的上限，字节。不要把它直接等同于 TCP 自动调节上限。']
],182)
h('自动调节与应用显式设置')
params('net.ipv4',[
['tcp_rmem / tcp_wmem','分别是 TCP 接收和发送缓冲的最小值、默认值、自动调节上限，三项均以字节计。上限不代表已分配。'],
['tcp_moderate_rcvbuf','启用接收缓冲自动调节。若应用显式设置 SO_RCVBUF，会影响该套接字的自动调节。'],
['tcp_window_scaling','允许协商窗口扩大选项。建连时按方向协商。SYN 自身的窗口字段不应用缩放。'],
['tcp_sack / tcp_timestamps','允许协商选择确认和时间戳。前者帮助恢复缺口，后者可辅助 RTT 和旧报文判断。核实实际协商。'],
['tcp_congestion_control','新连接的默认拥塞控制算法。可选项看 tcp_available_congestion_control。比较时保持负载、路径与 RTT 一致。'],
['tcp_mtu_probing','TCP 分组层 MTU 探测。0 关闭，1 发现黑洞时启用，2 始终启用。无法修复 UDP 的路径。'],
['udp_rmem_min','内存调节时 UDP 套接字可使用的最小接收缓冲，字节。与应用一次 recv 的长度分开判断。']
],180)
lines("ss -tinm\nss -unam\nnstat -az UdpInErrors UdpRcvbufErrors IpReasmFails",9.7)
small('Linux 普通套接字显式设置缓冲后，内核为记账开销通常按两倍值管理并回报。ss 的内存计数包含开销。应用读取截断不一定增加内核丢包数。大包失败请返回第 33 至 34 页。')

appendix_a('从网卡接收到协议内存')
lead('同一份 UDP 数据先经过网卡和驱动，再由内核处理，最后排入套接字。哪一层先丢失，决定了应该测哪组参数。某些设备路径会跳过通用软件积压队列。')
params('net.core',[
['netdev_max_backlog','通用输入积压队列可排的包数。接收处理追不上才可能相关。与 listen 队列和网卡 ring 深度无关。'],
['netdev_budget','一次网络接收轮询周期跨多个接口的包数预算。增大可能占用更多 CPU 时间。'],
['netdev_budget_usecs','同一轮询周期的时间预算，微秒。时间或包数预算先耗尽都可能使余下工作推迟。'],
['default_qdisc','默认出口排队规则名称。已有接口的实际规则看 tc，虚拟或多队列设备还可能有不同的根规则。']
],171)
h('区分单个套接字与一批套接字')
params('net.ipv4',[
['tcp_mem','TCP 总体内存的三个阈值，单位是内存页。低位、压力位和上限影响内存调节。'],
['udp_mem','UDP 总体内存的三个页数阈值。不要把它当单个数据报长度，也不要套用 TCP 每个阈值的实现细节。']
],137)
lines("""ip -s link show dev eth0
ethtool -S eth0
cat /proc/net/softnet_stat
tc -s qdisc show dev eth0
getconf PAGESIZE
cat /proc/net/sockstat""",9.8)
body('把 eth0 换成实际设备。驱动丢包先查 ring 与 CPU 分布，软件接收路径看各 CPU 的丢弃和预算耗尽趋势，套接字层再看 ss -m 与协议统计。softnet_stat 列含义应对照对应内核，预算耗尽本身不等于丢包。')
small('若页大小为 4096 字节，16384 页就是 64 MiB。页数阈值、字节上限和排队包数不要直接相加。加深队列时还应同时比较尾延迟和 CPU 占用。')

appendix_a('连接跟踪容量与状态超时')
lead('在真正执行跟踪或 NAT 的节点观察。下表所有键都位于 net.netfilter 下。条目、桶、时间和命中事件是四种不同的量，不能互换。')
params('net.netfilter',[
['nf_conntrack_count','当前分配的跟踪条目数，只读。正反方向的查找键关联同一条目，不能把读数再乘二。'],
['nf_conntrack_max','跟踪条目数上限。增加前评估内存、条目扩展、查表成本与流量峰值。'],
['nf_conntrack_buckets','哈希桶数，影响碰撞与查找成本。6.12 文档说明仅能在初始网络命名空间写入。'],
['nf_conntrack_tcp_loose','非零时允许在一定条件下接管已建立流。改为 0 会影响非对称路径或状态重建，仍需单独判断防火墙规则。'],
['nf_conntrack_tcp_timeout_syn_sent','跟踪器等待对应方向进展的超时，秒。6.12 默认 120。独立于端点 SYN 的重传次数。'],
['nf_conntrack_tcp_timeout_syn_recv','跟踪器观察到回复、等待握手后续进展时的超时，秒。6.12 默认 60。'],
['nf_conntrack_tcp_timeout_established','已建立状态的空闲超时，秒。6.12 默认 432000。中间设备和具体流策略可能更短。'],
['nf_conntrack_tcp_timeout_time_wait','跟踪器 TIME_WAIT 状态的超时，秒。6.12 默认 120。改动不影响端点 TCP 状态机。'],
['nf_conntrack_udp_timeout','普通 UDP 跟踪超时，秒。6.12 默认 30。单个 UDP 应用可能产生很多流。'],
['nf_conntrack_udp_timeout_stream','被识别为 UDP 流时的较长超时，秒。6.12 默认 120。不能简单假定一有回包就一定使用它。']
],229)
lines("sysctl net.netfilter.nf_conntrack_count net.netfilter.nf_conntrack_max\nconntrack -S",9.55)
small('算例中，每秒新建 400 条流，若平均实际驻留 120 秒，稳态约占 48000 条。驻留时间会被刷新、关闭及回收改变。缩短超时可能导致 NAT 绑定丢失，尤其要回归测试空闲后首次请求。')

appendix_a('如何验证改动并恢复原值')
lead('把“哪个指标应该改善、什么结果说明判断错了”写在修改之前。一次只改变一个条件。以下用监听队列做演算，无需改动运行中的主机。')
h('演算　为什么上限从 128 提到 512 仍可能无效')
three(['条件','预期观察','如何解释'],[
['应用请求 64，系统上限 128','LISTEN 的 Send-Q 约为 64','此时系统允许的值大于应用请求值。'],
['系统上限改为 512，应用仍请求 64','重新 listen 后仍约为 64','应用请求值未变。不能把结果归因于内核没有读取配置。'],
['应用也请求 256，系统上限仍为 512','重新 listen 后约为 256','若溢出减少但请求尾延迟恶化，说明可能把拒绝变成了排队。']
],156,149,py=4.2)
h('记录、对照与回退')
body('记录内核版本、网络命名空间、应用参数及 sysctl 原值。区分临时运行值和 sysctl.d 或编排系统提供的持久配置。保存同一观察窗口内的成功率、延迟分位数、内存与计数器增量。')
body('只在可恢复的隔离实验中做对照。按原值恢复运行参数和应用配置，必要时重新 listen 或重建测试连接，再次回读并复测。持久化前检查配置来源，避免整批加载无关配置。')
h('查阅原文')
reference_a('Linux 6.12    IPv4、IPv6、TCP 与 UDP 参数','https://docs.kernel.org/6.12/networking/ip-sysctl.html')
reference_a('Linux 6.12    网络核心队列、预算与缓冲','https://docs.kernel.org/6.12/admin-guide/sysctl/net.html')
reference_a('Linux 6.12    Netfilter 连接跟踪参数','https://docs.kernel.org/6.12/networking/nf_conntrack-sysctl.html')
reference_a('Linux 6.12    TCP 计数器与监听溢出','https://docs.kernel.org/6.12/networking/snmp_counter.html')
reference_a('RFC 9293    TCP 协议规范','https://www.rfc-editor.org/rfc/rfc9293')
reference_a('RFC 5961    控制报文校验与质询 ACK','https://www.rfc-editor.org/rfc/rfc5961')
reference_a('RFC 4987    SYN Flood 与防护取舍','https://www.rfc-editor.org/rfc/rfc4987')
reference_a('Linux tcp(7)    保活与 TCP_USER_TIMEOUT','https://man7.org/linux/man-pages/man7/tcp.7.html')
assert len(pages)==132

new(7,'UDP 保留每个数据报的边界')
lead('UDP 用端口把数据报交给应用，不建立 TCP 式连接，也不在传输层补发、排序或消除重复。应用可以按自己的时效和可靠性要求决定怎样处理遗失与重复。')
fig('udp','发送两份分别为 AA 和 BCD 的 UDP 数据报。缓冲足够时，接收方分两次读取，保留各自边界。')
h('本机回环实验')
body('在普通用户终端运行 @python3 udp.py@，或直接将下面的代码保存为 udp.py。操作系统给服务端分配一个空闲端口。两个套接字都只在本机通信。')
src('udp.py')
body('在常见的本机运行结果中，两行内容依次为 AA 和 BCD，来源端口相同。协议本身不保证顺序。把 recvfrom(32) 改为 recvfrom(1)，每份报文只读到首字节，剩余部分会被丢弃。')
h('与 TCP 字节流对照')
two(['情况','应用能据此做什么判断'],[
['两次 TCP 写入','对端一次接收可能只读到部分，也可能读到两次写入的内容。应用需要长度字段或分隔符。'],
['UDP 调用 connect','内核记录默认对端，限定接收来源，便于返回异步差错。没有三次握手。'],
['UDP 发送成功','只表明本地接受了发送请求，无法证明远端应用已接收。'],
['大数据报','分片会放大丢包影响。尽量结合路径 MTU 控制应用数据报大小。']
],140,py=3.8)
small('UDP 头长 8 字节。IPv4 无选项且 MTU 为 1500 时，1472 字节是这个例子中不需分片的 UDP 应用负载上限。')
new(7,'从监听套接字到已连接套接字')
lead('客户端用 connect 发起连接。TCP 服务端通常先创建并绑定套接字，再开始监听。握手主要由内核执行，应用调用 accept 取出已完成连接，原监听套接字继续接待其他客户端。')
fig('socket','服务端依次调用 socket、bind、listen、accept。accept 返回一个新的已连接套接字。')
h('监听在哪个地址')
two(['本地监听地址','可达范围与注意事项'],[
['127.0.0.1:8000','仅限当前网络命名空间的 IPv4 回环，外部客户端无法通过业务 IP 连接。'],
['198.51.100.20:8000','绑定到指定本地 IP，实验中只有访问该地址的请求能匹配。'],
['0.0.0.0:8000','匹配本命名空间的本地 IPv4 地址，实际能否到达仍受路由与防火墙限制。'],
['[::]:8000','IPv6 通配监听。是否同时接收映射的 IPv4 连接取决于 IPV6_V6ONLY 等配置。']
],142,monos=(0,),py=4)
h('同一个端口怎样同时服务多个连接')
body('不同客户端可以同时访问同一服务端口。对 TCP 来说，本地地址、端口、对端地址和端口在同一网络命名空间内区分连接。TCP 和 UDP 具有独立端口空间。')
lines("lab_server ss -lntp 'sport = :8000'\nlab_server ss -ntp 'sport = :8000'\nlab_server ss -lunp\nlab_client sysctl net.ipv4.ip_local_port_range")
body('第一条看监听，第二条看非监听 TCP 套接字，第三条看未连接的 UDP 套接字。客户端没有显式 bind 时，内核通常为新连接挑选临时端口。查看其他用户的进程信息可能需要额外权限。')
h('常见报错')
body('EADDRINUSE 常见于地址和端口占用，先查同协议、同命名空间和通配监听。EADDRNOTAVAIL 也可能是绑定了非本机地址或主动连接时临时端口资源紧张。')
new(7,'用 ss 分清三种排队现象')
lead('同样的 Recv-Q 和 Send-Q，在监听套接字与已建立连接上单位不同。先读状态，再看数值。把所有队列都当作缓存字节数，容易误判服务过载。')
three(['状态','Recv-Q','Send-Q'],[
['LISTEN','已经完成握手，等待应用 accept 的连接数','已完成连接队列的上限提示'],
['ESTAB','已收到但应用尚未取走的字节','尚未确认的发送数据，可能包含尚未发出的部分']
],88,208,monos=(0,),py=5)
h('有两条队列在起作用')
body('SYN 到达后，正常握手过程中要保存尚未完成的请求。握手完成后，等待 accept 的连接进入另一条队列。listen 的 backlog 会受 somaxconn 限制。半连接容量还受 tcp_max_syn_backlog、SYN cookies 和内存条件影响。')
lines('lab_server sysctl net.core.somaxconn net.ipv4.tcp_max_syn_backlog\nlab_server ss -nt state syn-recv\nlab_server nstat -az TcpExtListenOverflows TcpExtListenDrops')
h('在实验服务器上保留一条可观察的连接')
body('先运行第 142 页的 web.py。在客户端终端发起连接但暂时不发送 HTTP 请求。趁 15 秒等待期，在另一个终端查看服务端状态。')
lines("""lab_client python3 -c 'import socket,time
s=socket.create_connection(("198.51.100.20",8000),3)
time.sleep(15)
s.close()'""",9.8)
lines("lab_server ss -lnt 'sport = :8000'\nlab_server ss -tin 'sport = :8000'")
body('预期能看到一条 ESTAB。若应用已经 accept，LISTEN 的 Recv-Q 可能仍为 0。本例服务是单线程，此时它可能在等待请求行。已建立连接数与排队等待 accept 的连接数含义不同。')
body('**定位积压**　若 LISTEN 的 Recv-Q 长期接近上限且溢出计数持续增长，核对应用取连接速度、工作线程和 CPU。若单个 ESTAB 的 Recv-Q 持续上升，优先看应用读取速度。')
new(8,'名称解析从应用走到 DNS')
lead('访问域名时，应用先取得地址，再对选中的地址发起连接。Linux 程序常通过 getaddrinfo 和名称服务切换机制 NSS 完成查询。自带解析库或加密 DNS 的应用可能走另一条路径。')
fig('dns','常见路径是应用通过 NSS 选择本地文件或解析服务，必要时再发起上游 DNS 请求。缓存命中时可提前返回。')
h('先问系统实际会返回什么')
lines("getent ahosts localhost\ngrep '^hosts:' /etc/nsswitch.conf\ncat /etc/resolv.conf\nresolvectl status")
body('hosts 行的来源顺序和条件决定何时查询本地文件、DNS 或 systemd-resolved。若看到 127.0.0.53，它通常是本机的存根解析器，实际的上游地址和分流域可在 resolvectl 中查看。没有运行该服务的机器可跳过最后一条。')
h('再读 DNS 的回答')
three(['记录','指向什么','常见判断'],[
['A 与 AAAA','IPv4 或 IPv6 地址','分开查询，判断是否只有一种地址族可达。'],
['CNAME','名称别名','沿别名链看到最终地址，注意每段 TTL。'],
['NS 与 SOA','权威服务器和区域信息','判断委派、区域版本以及负答案缓存。'],
['PTR','反向解析名称','反向结果不一定是发起查询时使用的主机名。'],
['MX 与 TXT','邮件交换及文本记录','用途由相应协议或应用约定。']
],94,166,py=3.6)
body('在允许常规 DNS 访问的机器上，对公开示例域名查询。末尾的点表示完整域名，避免搜索后缀影响。隔离三节点没有外部 DNS。',6)
lines('dig example.com. A\ndig example.com. AAAA\ngetent ahosts example.com')
small('dig 一般向解析器发出 DNS 查询，getent 经过 NSS。两者返回不同的结果时，先查 /etc/hosts、缓存、分流 DNS 和应用所在命名空间。')
new(8,'把域名故障与连接故障分开')
lead('单看“域名打不开”无法区分查询失败、选错地址、TCP 失败或 HTTP 拒绝。保留相同主机名和端口，只改变获取地址的方式，是一个可重复的对照实验。')
h('先辨别返回状态')
two(['观察','含义与下一步'],[
['NXDOMAIN','问到的名称不存在。核对拼写、搜索后缀、所用视图和负缓存。'],
['NOERROR 且无目标记录','名称可能存在，但没有这个查询类型的数据。检查别名和权威区。'],
['SERVFAIL','解析器无法完成本次查询。查看上游、委派链、验证失败或服务日志。'],
['超时','没有及时得到回应。检查解析器地址、出口、UDP 和 TCP 的 53 端口。'],
['TC 标志置位','UDP 响应被截断。客户端通常会通过 TCP 重试，需允许该路径。']
],151,py=4)
body('普通 DNS 常用 UDP 53，也使用 TCP 53。记录的 TTL 通常以秒计，缓存到期前可能仍返回旧地址。递归解析器会向其他服务器查询或转发，本地应用还有自己的缓存。',7)
lines('dig example.com. A +noall +answer +comments\ndig example.com. A +tcp')
h('用固定地址验证 HTTP 服务')
body('在实验服务器启动 web.py。下列第一条直接访问地址，第二条只为本次 curl 提供域名到地址的映射，保留 URL 中的主机名和 HTTP Host。无需修改系统文件。')
lines("lab_client curl --noproxy '*' -v --max-time 3 http://198.51.100.20:8000/\nlab_client curl --noproxy '*' -v --max-time 3 \\\n  --resolve app.test:8000:198.51.100.20 http://app.test:8000/",9.7)
body('两次都应返回同一段文本。若真实服务的固定映射成功而默认解析失败，比较默认返回的所有地址与本次指定地址。若两次均超时，继续查路由、握手和服务监听。')
small('对 HTTPS 也可以使用 --resolve 保留主机名与 SNI。不要通过关闭证书验证来判定 DNS 是否正常。')
new(8,'DHCP 怎样配置主机')
lead('DHCPv4 让客户端租用地址，还能提供掩码、路由、DNS 和租期。下图是一次常见的初次获取过程。已有租约的续租通常不经过完整四步。')
fig('dhcp','最初的 DHCPv4 流程是 Discover、Offer、Request 和 ACK。客户端使用 UDP 68，服务器使用 UDP 67。')
body('客户端起初可能用 0.0.0.0 作为源地址广播。服务器可提供多个配置选项，客户端在 Request 中表明选择。中继可把请求转发给其他网段的服务器。ACK 后还需核对系统是否实际安装了地址和路由。')
h('从租约走到业务')
two(['信息','怎样验证'],[
['地址与前缀','ip -br -4 addr 查看地址与前缀，核对租约记录。'],
['默认网关及静态路由','ip -4 route 查看实际路由，注意 DHCP 的无类别静态路由选项。'],
['DNS 与搜索域','查看 resolvectl status 或网络管理器提供的 DNS 列表。'],
['续租与重绑定','通常 T1 先向原服务器续租，T2 再尝试其他服务器。实际时点由租约决定。']
],145,py=3.5)
h('被动观察一次配置过程')
body('在运行 DHCP 的授权实验接口上，用真实接口名替换 eth0。可以在下次自然续租时观察。无需在远程管理接口上释放租约。')
lines("sudo tcpdump -nni eth0 -vv 'udp port 67 or udp port 68'\nip -br -4 addr\nip -4 route\nnmcli device show eth0",9.9)
small('nmcli 适用于 NetworkManager。仅有 Discover 时查广播域、中继和地址池。收到 ACK 仍不通时，核对路由、邻居和解析。IPv6 默认路由器通常由 RA 提供，DHCPv6 使用 UDP 546 和 547。')

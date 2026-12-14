new(19,'19.1　先找到应该观察的队列')
lead('客户下载慢，应该在网关哪张网卡上看发送队列？从数据流向画箭头。服务器发往客户端的响应从 srv0 进入网关，经 lan0 离开。下载方向通常要先看 lan0 的出口。')
fig('qdiscs','常见出站路径先确定设备，再按规则分类、排队、调度，最后交给驱动。')
h('用 tc 读流量控制对象')
three(['对象','解决的问题','常见类型或例子'],[
['qdisc','报文如何排队和出队','fq_codel 兼顾流公平和延迟控制，TBF 可限制长期速率，netem 可模拟链路条件。'],
['class','带宽如何分配给子类','HTB 可定义层级、速率与借用上限。并非所有 qdisc 都支持分类。'],
['filter','哪些包进入目标类或动作','可按协议字段等选择流量。动作可以计数、重定向或丢弃。'],
['ingress 与 clsact','在哪里附着分类器和动作','clsact 提供 ingress 与 egress 挂点。仅挂一个 clsact 不会自动排队限速。']
],113,145)
lines('lab_router tc -s qdisc show dev lan0\nlab_router tc -s qdisc show dev srv0\nlab_router tc class show dev srv0\nlab_router tc filter show dev srv0')
h('计数器怎样读')
body('backlog 描述读取那一刻仍排队的字节与包。dropped 是该队列记录的丢弃。overlimits 的含义依类型而定，令牌不足导致暂缓发送也可能累加，不能直接当成丢包。')
body('整形通常让包等待合适的发送时机。监管可对超出约束的流量执行动作，例如丢弃。需要在入口做复杂整形时，常见方式是重定向到 IFB 的出口排队。')
small('本章只操作新建实验网关的虚拟出接口。若发现已有自定义根队列，请停止并重建实验，不要覆盖未知配置。')
new(19,'19.2　分两轮改变延迟和带宽')
lead('沿用第 210 页的基础拓扑与 iperf3 前台服务。确认 srv0 的根队列为实验初始状态。每次使用 add，成功后再按对应句柄删除，避免覆盖原有配置。')
h('第一轮只改变一个方向的延迟')
lines('lab_router tc qdisc show dev srv0\nlab_client ping -c 5 198.51.100.20\nlab_router tc qdisc add dev srv0 root handle 10: netem delay 25ms\nlab_client ping -c 5 198.51.100.20\nlab_router tc -s qdisc show dev srv0',9.8)
body('只有请求从 srv0 发出，回包从 lan0 发出。在其他条件稳定时 RTT 应比原来多约 25 毫秒。若来回两个出口都各加 25 毫秒，才预期多约 50 毫秒。')
lines('lab_router tc qdisc del dev srv0 root handle 10:\nlab_client ping -c 3 198.51.100.20')
h('第二轮只对同一出口应用令牌桶')
body('先确认上一轮队列已删除。执行基线和受限测试，比较接收端汇总的长期速率，同时观察队列是否积压。')
lines('lab_client iperf3 -c 198.51.100.20 -t 8\nlab_router tc qdisc add dev srv0 root handle 20: tbf \\\n  rate 10mbit burst 32kb latency 80ms\nlab_client iperf3 -c 198.51.100.20 -t 8\nlab_router tc -s qdisc show dev srv0',9.8)
body('rate 规定长期令牌补充速率，burst 控制可积累的突发额度。latency 参与计算队列上限，不保证每个包固定等待 80 毫秒。短时发送可以超过平均速率。')
h('撤销并重复同一测试')
lines('lab_router tc qdisc del dev srv0 root handle 20:\nlab_router tc -s qdisc show dev srv0\nlab_client iperf3 -c 198.51.100.20 -t 8')
small('若 add 报错，不要运行对应删除命令。确认实验完成后停止 iperf3，再核实并执行 sudo bash down.sh。结果若未接近 10 Mbit/s，先查方向、原始瓶颈与测试时长。')
new(19,'19.3　选择 XDP 还是 TC 观察点')
lead('eBPF 程序可以挂到不同的内核位置。选择哪种程序，取决于你需要看到原始入站帧、内核包对象还是某个协议事件。观察点不同，统计值不必相等。')
fig('bpfpath','常见转发路径示意。原生 XDP 位于驱动接收阶段，TC ingress 可观察入站 skb，经网络层转发后可到 TC egress。')
h('三种常见位置')
two(['挂载位置','能说明什么'],[
['原生 XDP','驱动支持时，通常在构造常规 skb 前处理入站帧。XDP_PASS 允许继续，DROP 可早期丢弃，REDIRECT 可交给其他目标。'],
['TC ingress 或 egress','可在 skb 上处理入站或出站流量，读取部分元数据。仅统计某张网卡的 egress 无法覆盖所有本机交付流量。'],
['tracepoint','观察内核定义的事件，如 TCP 重传。事件数反映触发次数，与唯一连接数、线上包数不一定相同。']
],136)
body('通用 XDP 使用较晚的软件路径，硬件卸载模式又可能在网卡上执行。不同模式、驱动和重定向行为会改变能观察到的内容，不能把上图当成所有系统的固定顺序。')
h('查看当前已经附着的程序')
lines('ip -d link show dev eth0\ntc filter show dev eth0 ingress\ntc filter show dev eth0 egress\nsudo bpftool net show')
body('先确认设备和网络空间。检查是否有 XDP 模式、程序编号、TC 过滤器或其他链接。不同内核和工具版本可见范围不同，空输出需要结合权限判断。')
h('为什么 tcpdump 没看到包')
body('若原生 XDP 提前处理或重定向了帧，普通抓包点可能看不到。先核对网卡 RX、相应程序公开的动作计数和目标设备，再检查抓包过滤器。')
small('只查看自己管理的测试环境。不要为排查问题卸载现有程序。一个程序挂在那里并不代表它一定处理了这次请求。')
new(19,'19.4　在十秒窗口观察 TCP 重传')
lead('先用系统计数器判断这个时间段是否出现重传，再决定是否需要跟踪内核事件。这里仅统计事件次数，不记录业务内容。实验要求独立测试虚拟机。')
h('先用不加载程序的查询')
lines("nstat -asz TcpRetransSegs TcpExtTCPSynRetrans\nss -tin\nsudo bpftrace -l 'tracepoint:tcp:tcp_retransmit_skb'")
body('第一条命令读取当前网络空间的统计，第二条是存活连接的快照。最后一条检查运行内核是否提供目标跟踪点。若未安装 bpftrace 或权限不足，保留前两项即可。')
h('有跟踪点时做一次有限观察')
lines("""sudo bpftrace -e '
tracepoint:tcp:tcp_retransmit_skb { @events = count(); }
interval:s:10 { exit(); }'""",10)
body('观察窗口中从另一终端复现自己控制的测试请求。结束后再执行同样的 nstat 和 ss。若没有触发事件，聚合项可能根本不显示。空白也可能与探针加载失败有关，先看启动与退出信息。')
h('为什么两边的计数对不上')
two(['差异来源','如何避免误判'],[
['作用域','内核跟踪点通常能覆盖整台主机。仅在某个网络空间中启动跟踪工具，不会自动把事件限制在该空间。'],
['单位','内核事件、逻辑 TCP 段、带卸载的 skb 和物理帧是不同统计单位。一次事件不保证对应一个线上帧。'],
['时间窗口','应用请求可能在开始跟踪前已经重试。统一计时并记录连接的本地和远端端点，避免混入其他请求。'],
['归因','重传可能由数据丢失、ACK 丢失、乱序或时延突增引起。需要对照收发两端序号和 ACK。']
],112)
small('bpftrace 需要内核支持与相应权限。遇到限制时沿用 ss、nstat 和应用计时，不要关闭安全机制。任何观测都可能增加开销，先缩短窗口并减少输出。')

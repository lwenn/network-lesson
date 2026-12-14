new(15,'15.1　把不同来源送往不同出口')
lead('服务器有两个地址。访问者连到第二个地址时，希望服务器的回复也从第二条链路发回。这里先用两个网关地址验证规则，实际生产环境还要考虑两个上游各自的路由与过滤。')
fig('dual','服务器的 s0 以 198.51.100.1 为网关，s1 以 203.0.113.1 为网关。客户端位于网关的另一侧。')
h('建立双出口实验')
body('在无同名空间的实验虚拟机中进入 lab 目录。dual.sh 自行创建基础拓扑并增加第二对 veth。两个出口连到同一个实验路由器，便于抓包并排除运营商差异。')
lines('sudo bash dual.sh\nsource ./env.sh\nlab_server ip -br -4 addr\nlab_server ip -4 rule show\nlab_server ip -4 route show table main\nlab_server ip -4 route show table 100')
two(['查询对象','预期看到的配置'],[
['main','两个直连前缀，默认路由经 198.51.100.1 从 s0 发出。'],
['表 100','203.0.113.0/24 的直连路由和经 203.0.113.1 的默认路由。'],
['优先级 100','源地址是 203.0.113.20 时优先查表 100。规则优先级数字越小越早处理。']
],110,tint=True)
h('先写预测再查路由')
lines('lab_server ip route get 192.0.2.10 from 198.51.100.20\nlab_server ip route get 192.0.2.10 from 203.0.113.20\nlab_server ip route get 192.0.2.10')
body('前两次查询预期依次为 s0、s1。最后一次没有预先指定源，通常先按 main 表选 s0 及其源地址。仅靠 from 规则无法保证未绑定源地址的新连接自动平均分流。')
small('这里的 ip route get 只模拟查找。它不会替你完成 ARP，也不会主动发送测试包。下一页用真实回显验证。')
new(15,'15.2　沿请求和回程分别验证策略')
lead('从客户端访问服务器第二个地址。先确认请求走到了正确接口，再检查服务器本机的反向查找以及它实际发出的应答。')
h('核对规则来自哪几条命令')
src('dual.sh',8,11,9.55)
body('以上是脚本已经执行的片段，不要重复添加。表中的直连路由明确下一跳的可达链路。优先级 100 的规则匹配来源后，只要表 100 返回可用结果，通常不会再查 main。')
h('把抓包时间对齐')
body('在两个加载过 env.sh 的终端分别观察服务器的 s0 与 s1。第三个终端从客户端依次发起两个请求。')
lines("lab_server tcpdump -nni s0 'icmp'\nlab_server tcpdump -nni s1 'icmp'")
lines('lab_client ping -c 2 198.51.100.20\nlab_client ping -c 2 203.0.113.20')
three(['目标地址','请求与回复','若只看到请求'],[
['198.51.100.20','预期都经 s0','查服务器本地地址、INPUT 和普通回程。'],
['203.0.113.20','预期都经 s1','查来源规则、表 100、反向路径检查及回复出口。']
],126,122)
h('哪条规则会先终止查找')
body('若表 100 对某一目标只有 throw 路由且该前缀被选中，就结束本表查询并继续后续规则。若命中 prohibit，则直接拒绝。两个情况对应用的结果完全不同。')
lines('lab_server ip route get 192.0.2.10 from 203.0.113.20\nlab_server ip route get 203.0.113.20 from 192.0.2.10 iif s1')
small('第一条模拟本机回复，第二条模拟从 s1 收到发给本机的包。后者可能显示 local。两次查询的方向不要颠倒。')
new(15,'15.3　用报文标记选择路由表')
lead('应用还没有选源地址时，也可以按报文标记选择路由。先让内核模拟一个已经带标记的包，确认规则正确，再讨论标记从何而来。')
h('给标记的低八位分配含义')
body('沿用 dual.sh 实验。在 nl-s 核对优先级 90 未被占用。示例只使用低八位，0x02 表示选择表 100，其他位留给不同用途。')
lines('lab_server ip rule show\nlab_server ip rule add pref 90 fwmark 0x02/0xff lookup 100\nlab_server ip route get 192.0.2.10 mark 0x102\nlab_server ip route get 192.0.2.10 mark 0x103\nlab_server ip route get 192.0.2.10')
body('0x102 与 0xff 按位与得到 0x02，预期走 s1。另两条查询在未指定源地址时通常走 s0。查询命令中的 mark 只影响这次查找，不会替下一次 curl 设置标记。')
h('在什么时刻提供标记')
two(['位置','对路由的影响'],[
['本机套接字','有相应权限的程序可在连接前使用 SO_MARK，使标记参与初次查找。'],
['转发入站','常在 PREROUTING 的路由判断之前设置 meta mark。到 FORWARD 才设置通常已错过本次选路。'],
['本机 OUTPUT','本地包已有初始路由。nftables 的 route 类型 output 链能在相关字段变化时触发重新查找。'],
['连接跟踪','ct mark 属于这条跟踪记录，meta mark 属于单个包。跨包复用需要显式保存与恢复，并保留其他业务使用的位。']
],121,py=4)
h('观察一个真正带标记的包')
body('若 iputils 的 ping 支持 -m 且具备权限，可在抓取 s1 的同时执行下列测试。若不支持，保留查找结果并跳过第一条。最后按原条件移除本轮标记规则。')
lines('lab_server ping -n -m 2 -c 2 192.0.2.10\nlab_server ip rule del pref 90 fwmark 0x02/0xff lookup 100')
small('标记是本机内核元数据。普通 IP 抓包没有名为 fwmark 的线上字段。需要对照本地规则计数与真实发包接口。')
new(15,'15.4　从非对称路径排查回包丢失')
lead('现象是 s1 收到了请求，客户端一直超时。先保留基线，再在隔离服务器撤掉一条来源规则，比较规则改变前后的选路与实际报文。')
h('记下原值并做一次对照')
lines('lab_server sysctl net.ipv4.conf.all.rp_filter\nlab_server sysctl net.ipv4.conf.s1.rp_filter\nlab_server sysctl net.ipv4.conf.all.src_valid_mark\nlab_server ip route get 192.0.2.10 from 203.0.113.20')
body('确认上页标记规则已撤销。保留两侧抓包，随后只在 nl-s 中执行。两次回显之间对照出接口，记录回复有没有到达网关。')
lines('lab_server ip rule del pref 100 from 203.0.113.20/32 lookup 100\nlab_server ip route get 192.0.2.10 from 203.0.113.20\nlab_client ping -c 2 -W 1 203.0.113.20')
h('同一次改动可能产生不同结果')
two(['证据','下一步验证'],[
['s1 收到请求却无回复','若有效 rp_filter 为严格模式，反查客户端地址可能选到 s0。还要检查 INPUT、ICMP 设置和内核丢弃计数。'],
['回复从 s0 发出','查 nl-r 对 srv0 的反向检查、过滤与回程。即使本次能通，也说明路径偏离原来的对称要求。'],
['两侧都有应答','先按 ICMP 标识与序号核对是否同一包，再核查客户端接收和应用。不能靠一个抓包点直接判断交付成功。']
],148)
h('恢复并验证')
lines('lab_server ip rule add pref 100 from 203.0.113.20/32 lookup 100\nlab_server ip route get 192.0.2.10 from 203.0.113.20\nlab_client ping -c 2 203.0.113.20')
body('rp_filter 取 all 与入接口设置的较大值。依赖双向标记时还要验证 src_valid_mark。先恢复明确的回程规则，再评估校验策略，不要把全局关闭校验当成通用修复。')
small('停止抓包后按第 226 页清理。多出口真实容灾还需要独立的健康检查和路由更新。两条默认路由的 metric 无法检测上游服务故障。')

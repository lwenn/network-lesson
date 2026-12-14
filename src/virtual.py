new(14,'14.1　进程从哪个网络空间发包')
lead('两条命令都在一台 Linux 虚拟机里执行，看到的默认路由却不同。要解释这个现象，先找发起连接的进程，再查它打开套接字时所在的网络命名空间。')
fig('pair','进程在所在网络命名空间中查路由和邻居，通过一对 veth 把以太网帧交给对端。')
h('先辨认边界')
two(['对象','隔离的含义'],[
['网卡与地址','一个网络设备在同一时刻属于一个网络命名空间。每个空间可以有自己的 lo 和名为 eth0 的设备。'],
['路由与邻居','各空间独立查找路由、策略规则和邻居表。宿主机有默认路由，容器内仍可能无路可走。'],
['端口与防火墙','两个空间通常可各自监听同一个地址与端口。观察过滤规则和连接跟踪时也要选对空间。'],
['文件与名字解析','单独隔离网络不会自动隔离文件系统。ip netns exec 可为命名空间挂载特定配置文件。']
],112)
h('对比三个视角')
body('在独立实验虚拟机中进入学习包的 lab 目录。确认没有 nl-c、nl-r、nl-s 后执行下列命令。up.sh 创建上册的三节点拓扑。每个新终端都要加载 env.sh。')
lines('ip netns list\nsudo bash up.sh\nsource ./env.sh\nreadlink /proc/self/ns/net\nlab_client readlink /proc/self/ns/net\nlab_client ip -br addr\nlab_router ip -br addr\nlab_server ip -4 route')
body('两个 readlink 通常给出不同的 net:[编号]。nl-c 只有一条实验链路 c0，nl-r 同时看见 lan0 和 srv0。nl-s 的默认下一跳应为 198.51.100.1。')
small('ip netns list 只列出已命名的空间。容器运行时创建的空间未必在列表里。对自己管理的进程，可对比 /proc/PID/ns/net 的编号。保留当前实验到下一页。')
new(14,'14.2　沿着一对 veth 找到另一端')
lead('veth 总是成对创建。从一端发出的以太网帧，会出现在另一端的接收路径上。它常用来连接两个网络命名空间，也可把其中一端接到网桥。')
h('从索引交叉确认')
lines('lab_client ip -o link show c0\nlab_router ip -o link show lan0\nlab_client cat /sys/class/net/c0/iflink\nlab_router cat /sys/class/net/lan0/ifindex')
body('假设前两条命令出现以下片段。c0 的本地索引为 3，@if7 提示关联索引为 7。网关一侧正好是 7 与 3 相反。编号只在各自的空间内有意义，不能靠一个数字在全机唯一定位。')
lines('3: c0@if7: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500\n7: lan0@if3: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500')
h('同一个包在哪一跳发生改变')
body('在两个已加载辅助函数的终端分别监听网关入、出接口。第三个终端发一次回显。用同一个 ICMP 标识和序号对照，抓包完成后按 Ctrl+C 停止。')
lines("lab_router tcpdump -enni lan0 -v 'icmp'\nlab_router tcpdump -enni srv0 -v 'icmp'\nlab_client ping -n -c 1 -t 64 198.51.100.20")
body('预期 lan0 上看到请求的 TTL 为 64，srv0 上为 63。两个以太网目的地址不同。TTL 变化发生在 nl-r 执行三层转发时，经过一对 veth 本身不会消耗一跳。')
h('按传递对象区分几种设备')
two(['设备','数据的另一端在哪里'],[
['veth','另一张内核虚拟网卡。适合把容器接入宿主机的数据路径。'],
['TUN 与 TAP','另一端是读写设备文件的用户进程。TUN 通常收发三层包，TAP 收发二层以太网帧。'],
['macvlan 与 ipvlan','子接口依附下层链路。macvlan 常有独立 MAC，ipvlan 通常共享下层 MAC。主机与子接口通信还受模式影响。']
],122,tint=True)
small('确认三个空间均为本轮创建且无残留进程，再执行 sudo bash down.sh。下一页会使用另一套地址。')
new(14,'14.3　把中间节点改成二层网桥')
lead('这一次，两台主机都在 192.0.2.0/24。中间节点只在网桥端口间转发帧。先预测客户端会查询谁的 MAC，再用两端的邻居表和网桥转发表验证。')
fig('br_lab','客户端 c0 和服务器 s0 分别通过 veth 连接网桥的 lan0 与 srv0。两个端口都属于 VLAN 10。')
h('运行网桥场景')
body('从干净环境进入 lab 目录。bridge.sh 会自行创建三节点，移除本次实验中的旧地址与默认路由，然后把 lan0、srv0 接入 br0。请勿再单独运行 up.sh。')
lines('sudo bash bridge.sh\nsource ./env.sh\nlab_router ip -d link show br0\nlab_router bridge link show\nlab_router bridge vlan show\nlab_client ip route get 192.0.2.20\nlab_client ping -c 2 192.0.2.20')
body('输出应显示两个端口的 master 为 br0，状态为 forwarding。两个端口都接受 VLAN 10。客户端的路由查询应为 dev c0，没有 via。此时服务器是 192.0.2.20。')
h('对照脚本里的关键步骤')
src('bridge.sh',9,15,9.55)
body('br0 本身没有配置 IPv4 地址也可以做二层转发。若需要主机作为该网段的三层节点，通常在网桥设备或对应 VLAN 接口上配置地址，并核对本机的 VLAN 成员关系。')
small('此场景不需要打开 IPv4 转发。若桥接流量仍被过滤，检查 bridge 族规则以及 br_netfilter 的实际启用情况。保留拓扑至第 149 页。')
new(14,'14.4　区分邻居表和网桥转发表')
lead('客户端的邻居表解决 IP 到 MAC 的映射。网桥的转发数据库 FDB 解决目的 MAC 和 VLAN 对应哪个端口。两张表的学习方式和失效时间都不同。')
h('从一轮 ARP 请求推导转发表')
three(['进入 br0 的帧','学到的来源','下一步'],[
['lan0 收到广播 ARP','客户端 MAC 在 lan0','在同一 VLAN 的可转发端口中泛洪，通常排除入端口。'],
['srv0 收到单播回复','服务器 MAC 在 srv0','查到客户端 MAC 对应 lan0，定向转发。'],
['后续单播 ICMP','刷新相应源 MAC','查询目的 MAC。若条目已老化，默认可能再次泛洪。']
],142,156)
h('把下面四个结果并排看')
lines('lab_client ip neigh show dev c0\nlab_server cat /sys/class/net/s0/address\nlab_router bridge fdb show br br0\nlab_router bridge -s link show dev srv0')
body('取服务器 s0 的真实 MAC。它应同时出现在客户端的邻居表和网桥动态 FDB 里。假设 MAC 是 02:00:00:00:00:20，下面只保留关键字段。')
lines('192.0.2.20 dev c0 lladdr 02:00:00:00:00:20 REACHABLE\n02:00:00:00:00:20 dev srv0 vlan 10 master br0')
body('permanent 或 self 项可能属于设备本身。要验证动态学习，优先比对刚刚发过帧的端点地址、VLAN 和 master。执行命令的时刻不同，邻居状态可能已经变成 STALE。')
h('看见缓存仍然不通')
body('假设把 srv0 改进另一个 VLAN。客户端暂时仍保留服务器的 MAC，但入端口所属 VLAN 已无法到达 srv0。邻居项存在只能证明之前获得过映射。')
lines('lab_router bridge monitor fdb\nlab_client ip monitor neigh')
small('在不同终端观察变化。若事件很少，先产生测试流量，再对照快照。无需清空整张邻居表或 FDB。')
new(14,'14.5　用 VLAN 制造并定位隔离')
lead('保留第 147 页的网桥拓扑。实验只改变 srv0 的 VLAN 归属。两端 IP、前缀和接口状态保持不变，观察通信是否还能成功。')
two(['端口属性','在本实验中的作用'],[
['VID','网桥按 VLAN ID 区分广播域。两个端口都要允许目标 VLAN 参与转发。'],
['PVID','对入站的无标签帧分配 VLAN。此例设置为 10。'],
['Egress Untagged','从该端口发出对应 VLAN 的帧时去掉标签。终端无需创建 VLAN 子接口。'],
['带标签链路','同一条链路可承载多个 VLAN。两端必须约定允许列表以及无标签流量如何归类。']
],135)
h('让服务器单独进入 VLAN 20')
lines('lab_router bridge vlan del dev srv0 vid 10\nlab_router bridge vlan add dev srv0 vid 20 pvid untagged\nlab_router bridge vlan show\nlab_client ping -c 2 -W 1 192.0.2.20')
body('预期回显失败。若客户端仍记得服务器的 MAC，可能只看到单播 ICMP。要专门观察 ARP，可在这个隔离客户端删除单条缓存，再触发查询。缓存不存在时无需删除。')
lines("lab_client ip neigh del 192.0.2.20 dev c0\nlab_client ping -c 1 -W 2 192.0.2.20\nlab_client ip neigh show dev c0")
body('分别在 lan0 与 srv0 抓取 arp 或 icmp，比较同一请求是否跨过网桥。主机端抓不到 802.1Q 标签并不能证明 VLAN 过滤未启用。')
h('恢复原来的成员关系')
lines('lab_router bridge vlan del dev srv0 vid 20\nlab_router bridge vlan add dev srv0 vid 10 pvid untagged\nlab_client ping -c 3 192.0.2.20')
small('恢复后允许邻居重新解析。若仍失败，检查两端 PVID 和端口状态。退出抓包及监视程序，确认实验归属后执行 sudo bash down.sh。')

new(11,'防火墙状态与 TCP 状态')
lead('iptables 的 --ctstate 与 nftables 的 ct state 主要回答当前包与跟踪记录有什么关系。TCP 自身的握手和关闭状态更细，两者不能一一对应。')
fig('ct','正常跟踪下，首个 SYN 匹配 NEW，返回的 SYN 加 ACK 已匹配 ESTABLISHED，第三个 ACK 也匹配 ESTABLISHED。')
three(['状态','常见情况','容易混淆的地方'],[
['NEW','新流或尚未观察到双向流量','首个 SYN 和某些重传都可匹配。'],
['ESTABLISHED','跟踪到已有流的双向通信','正常握手的 SYN+ACK 已可匹配。'],
['RELATED','可关联到现有连接的其他包','例如携带原包信息且可被识别的 ICMP 差错。'],
['INVALID','无法关联为有效的跟踪流量','可能与报文、状态缺失或异常路径有关。'],
['UNTRACKED','显式跳过了连接跟踪','不能按普通连接期待有状态匹配和 NAT 映射。']
],107,176,monos=(0,),py=4)
body('UDP 协议本身没有握手。跟踪器仍能按地址和端口维护限时映射，首次请求与匹配的回包可以分别命中 NEW 和 ESTABLISHED。',6)
h('实时观察一次连接')
body('在干净实验网关先开启事件监听。为确保相关跟踪钩子已启用，可在该隔离网关先加入一个只有计数用途的状态匹配规则。')
lines('lab_router iptables -A FORWARD -m conntrack --ctstate NEW\nlab_router conntrack -E -p tcp --dport 8000')
body('启动 web.py，按第 84 页保留一条连接。在另一终端查看第 83 页的列表。事件中的 [NEW]、[UPDATE]、[DESTROY] 表示记录的生命周期。只有在条目销毁时才出现 DESTROY，应用退出后可能仍要等一段时间。')
small('无 -j 的 iptables 规则匹配时只增加计数。结束监听后，用相同条件把 -A 改为 -D 删除本次规则，或重建实验环境。事件订阅和可见字段取决于内核与工具支持。')

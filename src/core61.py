new(10,'iptables 的表与链怎样配合')
lead('iptables 是配置内核规则的命令行工具。先选择表，再选择链，随后按顺序判断匹配条件与动作。没写 -t 时默认查看 filter 表。')
three(['表','常见内建链','主要作用'],[
['filter','INPUT、FORWARD、OUTPUT','允许、丢弃或明确拒绝流量。'],
['nat','PREROUTING、INPUT、OUTPUT、POSTROUTING','为受跟踪的新流量建立地址转换映射。'],
['mangle','五个主要挂钩','设置包标记、调整特定字段。'],
['raw','PREROUTING、OUTPUT','在普通连接跟踪前做特定处理。'],
['security','INPUT、FORWARD、OUTPUT','在支持的系统上配合强制访问控制。']
],84,201,monos=(0,),py=4)
h('先查工具后端和现有规则')
lines('lab_router iptables -V\nlab_router iptables -S\nlab_router iptables -t nat -S\nlab_router iptables -L FORWARD -n -v -x --line-numbers')
body('版本输出中的 nf_tables 表示兼容前端使用 nftables 内核接口，legacy 使用另一套接口。@-S@ 便于读完整条件，@-L@ 配合数字地址、详细计数和行号便于定位。检查是否另有管理程序维护规则。')
h('读一条规则')
lines('lab_router iptables -C FORWARD -i lan0 -o srv0 -p tcp \\\n  -s 192.0.2.10 -d 198.51.100.20 --dport 8000 -j ACCEPT',9.8)
body('这条 -C 命令检查是否存在等价规则，不添加规则。条件需要同时满足。-i 与 -o 指定入、出接口，-p 选择 TCP，-s 与 -d 匹配地址，--dport 匹配目的端口，-j 指定动作。')
body('**规则顺序**　-A 追加到末尾，-I 可插入指定位置，-D 按规则或行号删除，-R 替换指定行。前面若已有终止动作，后续同类规则就看不到该包。删除前重新核对行号和链。')
small('iptables 通常处理 IPv4。IPv6 对应 ip6tables。修改规则前先评估管理连接和恢复方式，本章只操作 nl-r。')

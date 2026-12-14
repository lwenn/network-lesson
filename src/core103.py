new(13,'nftables 的对象和规则顺序')
lead('nft 是管理 nftables 规则集的命令行工具。与 iptables 的固定内建链不同，nftables 需要显式创建基础链，指定类型、挂钩位置、优先级和默认策略。普通链由其他规则跳转进入。')
two(['对象','读取一份配置时先问什么'],[
['family 与 table','ip 处理 IPv4，ip6 处理 IPv6，inet 能容纳两者。表为链、集合和映射提供命名范围。'],
['base chain','type 指链用途，hook 决定路径，priority 决定同一挂钩内的顺序。policy 在链无终止判决时生效。'],
['regular chain','没有独立 hook。jump 会保留返回位置，goto 不保留当前链中的续执行位置。'],
['rule','表达式和动作按从左到右执行。先写匹配条件，再放 counter，可统计实际命中的包。'],
['set 与 map','set 检查成员资格。map 能由一个键查出一个值，verdict map 还可以返回判决。']
],128,py=4)
h('从一条规则读出检查顺序')
lines('iifname "lan0" ip saddr @clients tcp dport 8000 counter accept')
body('先限定入口，再检查源 IPv4 是否属于命名集合 clients，最后匹配 TCP 目的端口并计数、放行。若把 counter 放到所有条件之前，未通过后续条件的包也会增加这个计数。')
h('先观察已有管理者')
lines('lab_router nft -a list ruleset\nlab_router iptables -V\nlab_router nft list tables')
body('带 -a 的输出显示规则 handle。删除单条规则时，先读当前链和 handle，再指定 family、表、链和编号。重新加载后 handle 可能变化。无需清空全局规则集来替换一个实验表。')
body('**跨链排查**　同一挂钩可以有多个基础链。一个链放行后，其他链仍可能丢弃，所以要检查全部相关表、优先级和默认策略。使用 iptables-nft 的系统也可能在 nft 视图中显示兼容规则。')
small('以下原生 nft 实验从干净的 nl-r 开始。使用独立的表名。先确认没有同名表，校验后只加载一次，避免重复追加规则。')

new(13,'firewalld 的区域和配置生命周期')
lead('firewalld 以区域、服务和策略组织规则。区域可由接口或来源地址关联，服务是预定义的协议与端口集合。先找出流量实际归属的区域，再判断本机访问或跨区转发。')
h('在独立测试虚拟机上查看归属')
lines('firewall-cmd --state\nfirewall-cmd --get-active-zones\nfirewall-cmd --get-zone-of-interface=eth0\nfirewall-cmd --zone=public --list-all\nfirewall-cmd --permanent --zone=public --list-all')
body('本页假设专用测试虚拟机已运行 firewalld，实验接口为 eth0，属于 public 区。请使用实际名称，按需要加 sudo。不要在三节点实验的命名空间内运行 firewall-cmd，D-Bus 可能仍连接宿主机的守护进程。')
h('临时允许一个来源并观察结果')
body('假设测试机本地有 HTTP 服务，8000 尚未开放，测试客户端为 192.0.2.10。只对该来源增加两分钟的运行时许可。')
lines(r"""rule='rule family="ipv4" source address="192.0.2.10/32"'
rule="$rule port port=\"8000\" protocol=\"tcp\" accept"
sudo firewall-cmd --zone=public --add-rich-rule="$rule" --timeout=120
sudo firewall-cmd --zone=public --query-rich-rule="$rule"
""".rstrip(),9.7)
body('现在从授权客户端访问，检查请求是否成功。可等两分钟自动过期，或在同一终端用下列命令提前移除。若其他规则也放行了该流量，删除此规则后仍可能访问成功。')
lines('sudo firewall-cmd --zone=public --remove-rich-rule="$rule"',9.7)
two(['操作','作用与风险'],[
['运行时修改','立即影响当前规则，重新加载或重启后可能消失。'],
['--permanent','仅写入永久配置。先核对 permanent 视图，再计划应用。'],
['--check-config','校验永久配置。通过不代表实际服务、路由和回程一定正确。'],
['--reload','按永久配置重载，可能丢弃未保存的运行时修改。需先评估影响。']
],130,monos=(0,),py=3.7,tint=True)
small('对外提供本机服务与跨区转发使用不同的控制路径。查转发时还要看策略对象、路由、ip_forward 及 NAT。不要让多个工具争用同一组规则。')

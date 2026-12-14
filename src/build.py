from base import *
import base
def run(name): exec(compile((P/(name+'.py')).read_text(),name+'.py','exec'),globals())
def old(*a):
    for n in a:run('old%02d'%n)
from catalog import bounds
base.bounds=bounds
stages=base.stages=['第一阶段  Linux 网络基础','第二阶段  传输层与应用层','第三阶段  Netfilter 与防火墙','第四阶段  虚拟网络与多出口路由','第五阶段  容器与集群网络','第六阶段  性能分析与故障排查']
names=['网络基础与地址体系','网络接口与邻居子系统','路由与转发','ICMP 与路径 MTU','TCP 握手和连接关闭','TCP 可靠性与性能','UDP 与套接字','DNS 与 DHCP','Netfilter 框架','iptables 规则','连接跟踪','NAT 与端口映射','nftables 与 firewalld','网络命名空间与网桥','策略路由与多出口','Docker 网络','Kubernetes 网络','内核收发与性能测量','流量控制与可观测性','网络故障排查实战']
cnnum='一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十'.split()
def new(n,title):
    assert bounds[n-1][0]<=len(pages)+1<=bounds[n-1][1],(n,len(pages)+1)
    page('第'+cnnum[n-1]+'章    '+names[n-1],title)
def two(title,rows,w=144,**kw):
    table(title,rows,[w,510-w],**kw)
def three(title,rows,a,b,**kw):
    table(title,rows,[a,b,510-a-b],**kw)
def src(name,a=None,b=None,sz=9.7):
    text=(P/'lab'/name).read_text().splitlines()[a:b]
    lines(chr(10).join(text),sz)
def lead(s):body(s,lead=True)
def fig(name,s):graphic(name,s)
def phase(n):
    h(stages[n-1])
    for i in ([1,2,3,4],[5,6,7,8],[9,10,11,12,13],[14,15],[16,17],[18,19,20])[n-1]:
        ix=i-1; f,l=bounds[ix]
        linkrow(f,'%d    '%i+names[ix]+'     '+extra[ix],'%02d – %02d'%(f,l))
extra=['以太网、IPv4、IPv6、CIDR','ARP、NUD、抓包与内核参数','选路推演、逐跳抓包、策略与回程诊断','差错报文、分片、MSS 与 PMTUD','字节序号、状态转换与半关闭','重传、窗口、保活与 TCP 攻击防护','端口、监听队列与 ss','名称解析、缓存、租约与故障定位','挂钩、优先级与数据包路径','表、链、状态防火墙与回滚','nf_conntrack、状态、超时与容量','DNAT、SNAT、MASQUERADE','集合、事务、区域与配置管理','veth、Bridge、FDB、VLAN','多路由表、fwmark 与回程验证','容器通信、名称解析和端口发布','kube-proxy、腾讯云 TKE、Cilium','NAPI、多队列、吞吐量和延迟分位数','tc、eBPF、XDP 与计数器','从抓包和应用耗时定位故障']
page('导读','Linux 网络原理与实战')
lead('全书二十章围绕一次 HTTP 请求展开。上册从地址、路由、传输层讲到防火墙和 NAT。下册把同一请求放到虚拟网桥、容器和集群中，学习测量延迟、判断丢包位置并验证修复结果。')
fig('lab','三台隔离节点。客户端 192.0.2.10 经双接口网关访问服务器 198.51.100.20。')
h('第一跳发给谁')
body('客户端要访问 198.51.100.20，抓到的以太网目的 MAC 却属于 192.0.2.1。先算前缀、查路由，再读邻居表，就能解释这两个地址为什么同时出现。第一阶段还会验证大包经过窄链路时发生了什么。')
h('握手成功为什么仍然打不开网页')
body('一次请求可能卡在名称解析、连接建立、服务端取走连接或应用返回数据的任一处。第二阶段用序号、队列和时间戳区分这些情况。第三阶段再将请求切换到网关端口，观察过滤规则、连接跟踪和地址转换如何协作。')
h('阅读与实验')
two(['使用方式','建议路径'],[
['继续学习','第三章从第 12 页开始。第三阶段从第 55 页开始，参数速查见第 125 页。下册目录在第 144 页。'],
['边读边做','第 22 页说明通用拓扑。第 141 至 142 页列出可复现实验的命令及清理步骤。'],
['自测与复核','第 133 至 136 页是分章练习，上册答案从第 137 页开始。下册练习从第 220 页开始。']
],116,tint=True)
body('**实验边界**　示例以常见 Linux 6.x、iproute2 和 IPv4 以太网为主。第 1 至 3 章的独立算例按各自题设处理。修改路由、MTU 或防火墙的操作只在隔离实验环境完成。',8)
page('上册    第一至第三阶段','上册目录与页码')
lead('点击章节名称可跳转。代码为命令、配置或注明用途的示例输出。示例中的接口名、计时参数和计数器会随发行版及运行环境变化。')
for i in [1,2,3]:phase(i)
linkrow(125,'附录 A    Linux 网络内核参数速查与验证','125 – 132')
h('习题与附录')
for n,s,r in [(133, '分章练习    子网计算、选路表、抓包判读与规则匹配', '133 – 136'), (137, '参考答案    判断依据与验证方法', '137 – 140'), (141, '实验附录    三节点拓扑、服务启动与清理', '141 – 142'), (143, '参考资料    内核文档、命令手册与协议规范', '143')]:linkrow(n,s,r)
linkrow(144,'下册目录    第十四至二十章及配套实验','144 – 227')
old(2,3,4)
new(1,'地址作用域和 IPv6 邻居发现')
lead('先看地址的用途，再判断能否跨路由器到达。接口上可以同时配置多个 IPv4 和 IPv6 地址，每个地址都有自己的前缀和作用域。')
three(['范围或例子','用途','如何判断'],[
['10.0.0.0/8','私有 IPv4','可以在多个私有网络重复使用。'],
['172.16.0.0/12','私有 IPv4','第二个字节只覆盖 16 至 31。'],
['192.168.0.0/16','私有 IPv4','局域网常见，不能据此推断一定是 /24。'],
['127.0.0.0/8 与 ::1','回环','用于本机，本实验的每台逻辑主机各自独立。'],
['169.254.0.0/16','IPv4 链路本地','只靠该地址通常不能访问外网。'],
['fe80::/10','IPv6 链路本地','使用时要明确链路，路由器不会跨链路转发。'],
['2001:db8::/32','IPv6 文档地址','适合写示例，实际通信请替换为实验地址。']
],129,107,py=3.6)
h('读懂压缩的 IPv6 地址')
body('每组最多 4 个十六进制数字，完整地址共有 8 组。组内可省略前导零，双冒号代表一串全零组，每个地址最多用一次。下列两种写法等价。',1)
lines('2001:0db8:0001:0002:0000:0000:0000:0010/64\n2001:db8:1:2::10/64')
body('前 64 位对应前四组。IPv6 地址前缀和链路是否直连要结合路由、路由器通告的标志判断。IPv6 的 /64 不套用 IPv4 扣除网络地址和广播地址的算法。')
h('用邻居发现验证网关')
lines('ip -6 addr show\nip -6 route show default\nip -6 neigh show\nsudo tcpdump -ni eth0 icmp6')
body('观察默认路由中的 via 与 dev。若下一跳是 fe80::1，需要接口来区分不同链路上的同名地址。首次解析时常见邻居请求 NS 和邻居通告 NA。路由器通告 RA 还可提供前缀和默认路由器信息。')
small('如果只有链路本地地址，先查路由与 RA，再查上游配置。笼统丢弃 ICMPv6 会影响邻居发现和路径 MTU 探测。')
old(5,6,7,8,9)
for name in ['routing','transport','tcp_defense','application','format3','c09','c10','c11','c12','c13','sysctls','review','appendix','part2','virtual','policy','docker','cluster','kernel','observe','cases','practice','extra']:
    run(name)

if __name__ == '__main__':
    finish()

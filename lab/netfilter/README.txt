第三阶段    Netfilter 与防火墙实验
第 9 至 13 章    全书第 55 至 124 页

准备与边界
所有命令从解压后的 lab 目录开始。只使用自己可以重建的测试虚拟机。
先读上一级 README.txt 和全书第 141 至 142 页。单独使用第三阶段 PDF 时可直接按本文件准备。
需要支持网络命名空间的 Linux、iproute2、Bash、Python 3、curl、iputils、tcpdump、iptables、
nftables 和 conntrack-tools。没有相应权限时可直接阅读下列记录。记录中的时间、端口和计数不必完全重现。

每一轮先运行 ip netns list。若已有 nl-c、nl-r 或 nl-s，停止，不要删除别人的环境。
终端一在 lab 目录执行以下三行
sudo bash up.sh
source ./env.sh
lab_server python3 web.py

终端二和其他终端在 lab 目录先执行
source ./env.sh
lab_client curl --noproxy '*' --max-time 3 http://198.51.100.20:8000/

应返回 network lab ok。客户端 C 是 192.0.2.10，网关 R 两侧是 192.0.2.1 和 198.51.100.1，
服务器 S 是 198.51.100.20。命令前的 lab_router 等函数会把命令放进相应命名空间。
网络命名空间共用文件系统。不要直接在主机装载这些规则。每次只运行一个实验组。
结束后用 Ctrl+C 停止前台服务、监视与抓包，确认都是自己创建的节点，再执行 sudo bash down.sh。
每个新实验组重新建拓扑。除明确串联的实验，避免叠加规则。命令块中预期超时的测试会以非零码返回。

建议顺序
9.9    observe.nft 在上一级目录。按两次请求的增量分开判断本地接收与转发。
9.10   netfilter/hops.nft 区分请求与时间超限。09-observed.txt 先记录 TTL 对照，再记录 9.9。
10.8   加载上一级 filter.v4 前先备份。在恢复基线前可插入 10.7 的临时 REJECT 对照。
10.9   读 10-observed.txt。一次访问 8000 后再访问 8001，最后做一次主动拒绝对照并恢复配置。
11.2   启用单条计数规则后运行 lab_client python3 netfilter/hold.py。观察时先不要按回车。
11.7   11-observed.txt 前半轮为 39972，#11-IDLE 后是 39978。该轮只在一次性虚拟机中临时
       缩短网关的跟踪超时并已恢复。阅读样本即可，不要修改业务系统的超时。
12.4   载入 DNAT 后、撤销之前可接 10.10 的原始方向计数和 12.9 的 SNAT 测试。
12.5   dnat 两份样本只改目标，both 两份样本同时改目的与来源。按文件名配对。
       每个样本均有同名 .pcap 与 .txt，文本列为时间、两端、TCP 标志、绝对序号、确认号、TTL 和负载字节。
       可在 Wireshark 中打开，或在 lab 目录运行下面两条只读命令。
       tcpdump -nn -tt -S -r netfilter/dnat-lan0.pcap
       tcpdump -nn -tt -S -r netfilter/dnat-srv0.pcap
12.6   12-observed.txt 是两轮映射的累计计数。测试中为识别两次 curl，使用 --local-port 53000 与 53001。
13.4   先装载上一级 filter.nft，恢复集合后可做 13.3 的 list.nft，再接 13.5 的 nat.nft，最后清理。
13.6   另起一套环境，顺序为 13.6 校验、13.7 加载、13.8 开始监听、13.7 做对照、13.8 清理。
       13-observed.txt 按上面两轮顺序记录。查找 4856ebb2 可以追踪同一份 SYN。
13.10 至 13.12   firewalld 使用独立测试机，检查系统支持的功能。切勿在网络命名空间内借宿主机 D-Bus 操作。

实测记录
Linux 6.12.121，iproute2 6.15.0，iptables 1.8.11（nf_tables），nftables 1.1.3，conntrack-tools 1.4.8。
测试机不接外部网卡。09 至 13 的 observed 文件为实验输出节选，移除了重复日志和抓包的编码数据，
保留两侧原始 PCAP。firewalld 命令是独立练习，未在这套精简内核实验中启动守护进程。
原有记录中某些 curl 等待上限缩短为 0.85 秒，方便观察第一份 SYN。重试次数与调度和系统配置有关。

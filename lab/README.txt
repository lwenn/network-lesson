Linux 网络原理与实战   第 1 至 20 章实验配套文件

在可自行管理的隔离 Linux 虚拟机中解压。阅读第 22、141、142 页，确认没有同名网络命名空间。
先核对脚本，再从本目录运行 sudo bash up.sh。若提示同名冲突，不要手动删除已有环境。
每个 Bash 终端进入本目录后执行 source ./env.sh。
终端一用 lab_server python3 web.py 启动固定响应服务。按 Ctrl+C 停止。
终端二用 lab_client curl --noproxy '*' --max-time 3 http://198.51.100.20:8000/ 验证。
仅在自己的实验中使用 lab_router 执行修改。不要在宿主机上直接载入规则。
各章默认从干净的三节点环境开始。跨章节时先退出相关进程，再执行 sudo bash down.sh 和 sudo bash up.sh。
第 9 章用 observe.nft，第 10 章用 filter.v4，第 13 章用 filter.nft 和 nat.nft。
第 7 章的 udp.py 只用本机回环，运行 python3 udp.py 即可，不需要管理员权限。
第 13 章的 firewalld 示例是另一台独立测试虚拟机上的运行时实验，无须在本拓扑上启动 firewalld。
课后务必先退出实验进程，确认三个命名空间属于本次实验，再用 sudo bash down.sh 移除它们。

下册    第 14 至 20 章
完整书与下册 PDF 共用页码。以下命令均从解压后的 lab 目录开始，建议先看第 144 页和第 226 页。
凡出现 lab_client、lab_router、lab_server 的命令，每个终端都要先 source ./env.sh。
网络命名空间共用文件系统。请在可信的独立测试虚拟机中运行脚本。sudo 只用于确需系统权限的操作。

第 14 章    基础查询用 sudo bash up.sh。网桥实验单独用 sudo bash bridge.sh。
第 15 章    双出口实验用 sudo bash dual.sh。
第 17 章    独立的 VXLAN 实验用 sudo bash vxlan.sh，不需要 Kubernetes。
这三个变体脚本会通过 fresh.sh 调用 up.sh，每次只选择一个，不要叠加。出现同名空间时会停止。
需要 Linux 内核支持 veth、网络命名空间及选定模块。网桥实验还要 bridge 命令和 VLAN 过滤支持。
切换实验时，先退出所有抓包、服务、iperf3 和命名空间内的 shell，再确认资源归属，执行 sudo bash down.sh。
若启动过程报错，核对 ip netns list 与各节点的链路，避免误删已有实验资源。网络配置不会自动跨实验保留。

第 16 章    使用本地独立 Docker Engine，先检查上下文与名称冲突。第 154 至 157 页按顺序运行。
构建上下文是 container/，使用支持 COPY --chmod 的 BuildKit，基础镜像是 python:3.12-slim。只将 18080 发布到 IPv4 回环地址。
第 17 章    第 158 至 205 页。请先看 cluster/README.txt。
第 17 章    Kubernetes 实验依赖可用的测试集群、kubectl、集群 DNS、镜像拉取及网络策略支持。
在专用新命名空间 nl-study 内使用 cluster/demo.yaml 和 cluster/allow.yaml。依照第 169 页清理实验对象。
禁止在已有业务命名空间上照搬清理步骤。没有集群可先阅读请求路径与示例，再做第 221 页练习。

第 18 章    python3 timings.py。只用 Python 3 标准库，在本机回环上测试两轮 HTTP 请求。
第 19 章    在全新 up.sh 拓扑中使用 iperf3 和 tc。内核须支持相应 qdisc。可选的 bpftrace 实验另用独立虚拟机。
第 20 章    python3 incident.py。仅读取随附的模拟数据 incident.csv，无需联网。参考答案见第 225 页。
CSV 中 connect_ms 是 TCP 建连时间，headers_ms 为连接完成到收到响应头的增量，total_ms 为总用时。
retrans 是该请求观察到的 TCP 重传次数，worker_queue_ms 是服务端记录的任务排队时间，包含在 headers_ms 内。
样本来自教学构造，时延测量请以实际环境为准。两种 Python 实验均不依赖管理员权限。

第三章    路由与转发精讲
无管理员权限可在 routing 目录查看三组双侧抓包和解码文本，详情见 routing/README.txt。
在空实验虚拟机做两轮独立实验。每轮启动前都先检查 ip netns list，已有 nl-c、nl-r 或 nl-s 时停止。
第一轮运行 sudo bash dual.sh，按第 20 至 21 页检查来源选路和 throw。若要复现第 26 页的反查实验，在清理双出口拓扑之前执行。
第二轮运行 sudo bash up.sh，按第 22 至 25 页和第 27 页依次验证转发、错误直连与错误回程。
所有修改命令只在本次实验空间内执行。用 Ctrl+C 停止抓包，核对归属和进程后，每轮结尾都运行 sudo bash down.sh。
第 30 页有 7 道诊断题，第 31 页有答案。全书第 134 页还有 7 行双网卡选路表，答案见第 138 页。

第三阶段    过滤、跟踪与地址转换
请先读 netfilter/README.txt。第 55 至 124 页为第 9 至 13 章，每章最后两节是诊断题和答案。

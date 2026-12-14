new(16,'16.1　从网络模式推断容器能看见什么')
lead('在原生 Linux 上使用本机 Docker Engine。给两个容器分配同一张用户自定义网桥网络后，一个可以按名字访问另一个。把服务端口发布给宿主机是另一项配置。')
fig('dockerpath','同一用户自定义网桥中的两个容器通过两对 veth 与 Linux 网桥交换以太网帧。')
three(['网络模式','地址与端口','适合验证的问题'],[
['用户自定义 bridge','每个容器有独立接口与地址','同网容器按名称解析、二层转发、端口发布。'],
['默认 bridge','通常连接到 docker0','与自定义网络的名称解析行为有区别，勿假设同样支持容器名。'],
['host','在原生 Linux 上共用主机网络','端口冲突、主机监听。此时发布端口选项没有独立映射意义。'],
['none','通常只有回环设备','应用是否依赖外部网络。'],
['container 模式','共用目标容器的网络空间','同一 localhost 和端口空间如何被多个进程使用。']
],123,151,py=4)
h('实验前先选对 Docker 引擎')
lines("docker context show\ndocker version\ndocker network ls\ndocker ps -a --format '{{.Names}}'\ndocker image ls nl-web:study\nss -lnt 'sport = :18080'")
body('本章使用单独的 Linux 测试机。确认命令操作本机引擎，nl-net、nl-web、nl-web:study 和 18080 均未被占用。先进入学习包的 lab 目录。')
body('Rootless 模式、Docker Desktop 或远程引擎可能把网桥放在另一个空间或虚拟机中。此时客户端所在系统的 ip link 未必看得见对应端口。')
small('拥有 Docker 守护进程控制权限通常意味着很高的主机权限。只在获准的本地测试环境中操作。不要为了抓包而给容器增加特权。')
new(16,'16.2　部署固定响应服务并验证名称解析')
lead('服务只返回 network lab ok。先在容器网络内完成一次请求，再验证宿主机入口。这样能区分应用未启动、名字解析失败和发布配置错误。')
h('检查镜像入口')
body('查看 container/Dockerfile。server.py 使用 Python 标准库，在容器内监听 0.0.0.0:8000。容器内的 127.0.0.1 只能供同一网络空间的进程使用。')
src('container/Dockerfile',sz=10)
body('请使用支持 COPY --chmod 的 BuildKit 和可信镜像。0644 让普通用户能读取脚本。EXPOSE 说明端口用途，实际发布由运行参数决定。')
lines("docker build -t nl-web:study ./container\ndocker network create --driver bridge nl-net\ndocker run -d --name nl-web --network nl-net \\\n  -p 127.0.0.1:18080:8000 nl-web:study\ndocker logs --tail 10 nl-web\ndocker network inspect nl-net",9.9)
h('在同一网络启动一次性客户端')
lines("""docker run --rm --network nl-net nl-web:study python3 -c '
import socket, urllib.request
print(socket.gethostbyname("nl-web"))
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
with opener.open("http://nl-web:8000/", timeout=3) as r:
    print(r.status, r.read().decode().strip())'""",9.65)
body('预期先看到 nl-web 在该网络内的 IP，再看到 200 network lab ok。地址由运行时分配。对照 inspect 中的网段、网关和容器地址，不要把某次得到的地址写进业务配置。')
h('名字解析失败时')
body('先查 docker ps -a 和日志。脚本若只有属主可读，普通用户可能无法启动服务，容器退出后名字也会消失。再检查拼写和网络归属。解析成功却连接被拒时，查监听地址与端口。')
small('若镜像拉取失败，先区分引擎访问镜像仓库的问题与应用容器联网问题。两个请求由不同进程发起。')
new(16,'16.3　从宿主机找到容器的网桥端口')
lead('容器内只有一张 eth0，宿主机却可能有几十个 veth。用容器进程的网络空间和接口对端索引做对应，再用 MAC 与 FDB 交叉确认。')
h('找服务进程和接口')
lines("""pid=$(docker inspect -f '{{.State.Pid}}' nl-web)
printf '%s\\n' "$pid"
docker inspect -f '{{.State.Running}}' nl-web""")
body('只在本机引擎、返回 true 且 PID 为有效正数时继续。容器重启后要重新读取 PID。以下 nsenter 只进入网络空间，执行宿主机上的工具，不要求镜像安装 iproute2。')
lines('sudo nsenter -t "$pid" -n ip -br addr\nsudo nsenter -t "$pid" -n ip -o link show eth0\nsudo nsenter -t "$pid" -n ip route\nsudo nsenter -t "$pid" -n ss -lnt\nip -o link show type veth\nbridge link show')
body('假设容器内显示 eth0@if18，在本机引擎所在网络空间查找索引 18 的接口。确认它的 master，再在这个网桥里核对容器 eth0 的 MAC。')
h('不要依赖生成的网桥名字')
lines('docker network inspect nl-net\nip -d link show type bridge\nbridge fdb show')
two(['证据','接下来如何解释'],[
['eth0 没有 IPv4 地址','先查容器是否真的接入 nl-net，地址池和运行时是否正常。'],
['能解析却只有 SYN','从客户端出口到宿主机网桥、服务端入口逐点核查。核对 VLAN、转发过滤和客户端实际使用的地址。'],
['服务只监听回环','同一网络空间访问可成功，容器 IP 和发布端口通常到不了该监听。修改服务绑定后再验证。']
],141)
small('eth0 只是本实验单网络容器的常见接口名。多个网络或不同驱动下要先识别真实设备。PID 变化时停止并重新定位，避免进入其他进程的空间。')
new(16,'16.4　分开验证容器端口和宿主机端口')
lead('客户端在 nl-net 中请求 nl-web:8000。宿主机的请求则发往 127.0.0.1:18080。两个入口最终指向同一服务进程，但在不同位置验证。')
h('先看映射再做请求')
lines("docker port nl-web 8000/tcp\ncurl --noproxy '*' -sv --max-time 3 http://127.0.0.1:18080/\ndocker logs --tail 5 nl-web")
body('映射应为 127.0.0.1:18080。响应体和服务日志可验证请求确实进入 nl-web。仅看到 docker port 的声明还不能证明容器内有人接收连接。')
three(['观察位置','目标端点','优先确认'],[
['同网客户端','nl-web:8000','容器 DNS、网桥、进程绑定。'],
['宿主机','127.0.0.1:18080','端口发布、转发或代理路径。'],
['另一台机器','其自己的 127.0.0.1','回环地址属于发起连接的一方。本实验没有对外发布入口。']
],131,146)
h('为什么看不到对应的监听进程')
body('一些配置通过内核 NAT 转发，另一些会在特定路径使用用户态代理。若流量由内核改写，宿主机 ss 中没有对应的监听套接字仍可能访问成功。')
body('本机产生的请求与从外部网卡到达的请求可能走不同的挂钩点。确认 Docker 版本和防火墙后端后，再对照 OUTPUT、PREROUTING、网桥抓包与服务日志。不要手改运行时生成的规则。')
h('只回收自己创建的资源')
body('确认名称和归属后依次停止、移除容器，再移除实验网络和镜像标签。网络仍有其他端点时先核实，不要批量清理。')
lines('docker stop nl-web\ndocker rm nl-web\ndocker network rm nl-net\ndocker image rm nl-web:study')
small('最后复查 docker ps -a 与 docker network ls。镜像基础层可能仍由其他镜像使用。本实验不需要清理整个构建缓存。')

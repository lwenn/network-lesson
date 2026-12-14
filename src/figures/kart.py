exec(open('routeplots.py').read().split('def computer(')[0])
def flow(name,rows):
    start(38*len(rows)+4)
    for i,row in enumerate(rows):
        y=21+i*38
        label,*pairs=row
        txt(0,y,label,9.9,ink,True,'left')
        w=(415-14*(len(pairs)-1))/len(pairs)
        for j,s in enumerate(pairs):
            x=93+j*(w+14); tone={'*':(teal,white),'-':(amber,rust),'+':(navy,white)}.get(s[0],(blue,navy))
            rect(x,y-14,w,28,tone[0],4)
            text=s.lstrip('*-+')
            sz=10.2
            while font(sz,True).getlength(text)>K*(w-7):sz-=.2
            assert sz>=8.1,(name,text)
            txt(x+w/2,y,text,sz,tone[1])
            if j<len(pairs)-1:ln([(x+w+1,y),(x+w+13,y)],grey,1.15,True)
    save(name)
flow('ksvc',[['识别服务','web.nl-study','*10.96.0.8 : 8080','TCP 首包'],['选择后端','匹配服务入口','+10.244.2.20 : 80','查询路由'],['交付报文','节点 A','*Pod 网络','节点 B 的 web']])
flow('kapi',[['控制面','Service 与 Pod','*EndpointSlice','节点代理同步规则'],['数据面','客户端 SYN','+节点内核改写地址','后端监听套接字']])
flow('kchain',[['来自 Pod','PREROUTING','*KUBE-SERVICES','KUBE-SVC-…'],['选中后端','KUBE-SEP-…','+DNAT 到 Pod IP','重新确定去向'],['跨节点','FORWARD','POSTROUTING','*发往节点 B']])
flow('kreturn',[['请求到 A','源 1.10 : 49152','*目的 VIP : 8080'],['请求离开 A','源 1.10 : 49152','+目的 2.20 : 80'],['回包抵达 A','源 2.20 : 80','目的 1.10 : 49152'],['回包回到客户端','*源 VIP : 8080','目的 1.10 : 49152']])
flow('kext',[['Cluster 策略','客户端','Node A : 30080','*Node B 的 Pod'],['Local 策略','客户端','Node A : 30080','-无本地后端'],['直连后端','客户端','+云负载均衡器','Pod IP : 80']])
flow('kcni',[['创建','kubelet','*CRI 运行时','准备网络空间'],['接入','CNI ADD','*申请地址与接口','安装路由'],['回收','终止沙箱','+CNI DEL','回收资源']])
flow('kmap',[['VPC-CNI','10.0.8.23','*辅助 IP 绑定','ENI B'],['GlobalRouter','10.244.2.20','*10.244.2.0/24','节点 B'],['VXLAN','内层 Pod IP','+远端隧道端点','外层节点 IP']])
flow('kshared',[['节点 A','Pod A 的 veth','*源地址查表 2003','eth1 / ENI A'],['VPC','目的 10.0.8.23','*绑定到 ENI B','交给节点 B'],['节点 B','ENI B 收包','+目的地址查 main','Pod C 的 veth']])
flow('kexclusive',[['共享','Pod 内 eth0','宿主机 veth 对端','*策略路由','共享 ENI'],['独占','Pod 内的 ENI','+云网络','远端接口']])
flow('kdirect',[['节点 A','10.244.1.10','*cbr0 网关','eth0'],['云网络','目标 10.244.2.20','+匹配 10.244.2.0/24','下一跳 10.0.1.12'],['节点 B','eth0','*cbr0 本地交付','10.244.2.20']])
flow('kbgp',[['发起者 B','本地 /24 可达','导出策略','*BGP UPDATE'],['学习者 A','导入与选优','+下一跳可达','装入转发表'],['业务数据','发往 Pod B','查最长前缀','*转发到下一跳']])
flow('krr',[['路由通告','节点 B','*路由反射器 RR','节点 A'],['业务流量','节点 A','+可达的下一跳','节点 B'],['故障对照','RR 正常','-下一跳不可达','业务仍失败']])
flow('kgrctrl',[['地址规划','集群容器网段','*给 B 分配 /24','本地网桥就绪'],['路由管理','期望网段与节点','+云端集群路由','核对实际下一跳'],['业务验证','从 A 发起新连接','B 收到 SYN','*A 收到 SYN+ACK']])
flow('kbpf',[['状态来源','Kubernetes 对象','*Cilium Agent','BPF Map'],['连接阶段','connect(VIP)','+可选 Socket LB','后端套接字地址'],['包处理阶段','端点设备','*策略与转发程序','物理或虚拟出口']])
flow('koverlay',[['封装','Pod A 的原始包','*VXLAN / Geneve','对端解封装'],['原生路由','Pod A 的原始包','+上游可达前缀','对端交付']])
flow('kcompare',[['iptables','connect(VIP)','veth 看到 VIP','*节点 DNAT'],['Socket LB','connect(VIP)','+连接时选择后端','veth 已是后端'],['报文级 LB','connect(VIP)','发出 VIP 报文','*BPF 选择后端']])

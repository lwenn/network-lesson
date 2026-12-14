from pathlib import Path
titles=['Kubernetes 网络模型与服务入口','Service 类型与端口映射','EndpointSlice 与集群 DNS','kube-proxy 与 iptables 转发','IPVS 与 nftables 代理模式','ClusterIP 的去程与回程','NodePort 与 LoadBalancer','Service 实验与故障定位','CNI、CRI、IPAM 与 Pod 网络生命周期','Underlay 网络与弹性网卡 ENI','腾讯云 VPC-CNI 共享网卡实现','独占网卡与 IP 资源管理','全局路由网络模型与地址规划','Linux 网桥与跨节点静态路由','BGP 动态路由与 Pod 路由传播','大规模集群路由设计','腾讯云 GlobalRouter 控制面','GlobalRouter 转发与网络互通','Cilium 架构与 eBPF 程序','Overlay 隧道与原生路由','用 eBPF 实现 Service 转发','网络策略与身份识别','Hubble 观测与综合诊断']
starts=[159,160,161,162,164,165,166,167,170,172,174,178,181,183,186,188,190,193,197,198,200,202,204]
groups={1:'模块一    Kubernetes 基础网络服务与 kube-proxy',9:'模块二    Underlay 网络与云厂商网卡实现',13:'模块三    全局路由网络与云厂商实现',19:'模块四    Cilium 与 eBPF 网络'}
def parent(a):return max([0]+[j for j,p in enumerate(starts,1) if p<=a])
def module(j):return groups[max(k for k in groups if k<=j)]
def shift(n):return {142:142,143:183,144:151,145:152,146:186,147:153}.get(n,n+42 if n>=148 else n)
def sub(n):
    j=parent(n)
    if not j:return '17'
    a='17.'+str(j)
    return a

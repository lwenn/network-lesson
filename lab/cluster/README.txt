第十七章  Kubernetes 网络实验
本页的命令从解压后的 lab 目录执行。单章 PDF 沿用全书的 142 至 189 页。

一  任意支持 Python 3.8 以上的环境
python3 cluster/pathlab.py eni
python3 cluster/pathlab.py eni --fault missing-local
python3 cluster/pathlab.py gr
python3 cluster/pathlab.py gr --fault missing-return
不连接网络，不需要管理员权限。用规则优先级与最长前缀判断已知地址的交付。
在正常共享网卡场景，A 到 B 从 vb 交付，A 到 C 从 eth1 发出，C 回 A 经 va。
缺少 .21/32 后，C 回 A 错走 eth0。全局路由缺少 A 的 /24 时，模型显示返回前缀缺失。
对照第 175 至 177 页和第 185、192 至 193 页。模型不含实际内核过滤、云 API 调用或 ARP。

二  独立测试虚拟机
第 185 页使用 sudo bash cluster/hostgw.sh，要求 iproute2、sysctl、ping 以及网络管理权限。
从没有 ln17-pa、ln17-pb、ln17-a 和 ln17-b 的干净环境开始。脚本自动演示通、断、恢复，
并在退出时清理本轮成功创建的四个网络空间。未模拟腾讯云物理网络。
第 199 页 VXLAN 实验需另起一轮，在 lab 目录使用 vxlan.sh、env.sh 和 down.sh。
不要在工作节点、生产集群或共享主机上做命名空间实验。

三  Kubernetes 专用测试集群
第 167 至 169 页以独立命名空间 nl-study 创建 cluster/demo.yaml 中的 web、probe 和 other。
不要复用已有命名空间。先完成直连、VIP、DNS 三次对照，再测试切片变化与标签恢复。
第 202 页可选策略验证需要网络插件支持 NetworkPolicy。要对比拒绝事件，可配合第 204 页，
在启用 Hubble 的集群中测试。完成后先撤销 cluster/allow.yaml，复测，再按第 169 页清理。
第 192 页云端查询需要只读权限，可用文中的故障样例代替。不要执行云端路由写操作。

page(c2,'邻居状态机如何验证可达性')
body('邻居不可达检测（NUD）管理地址映射和可达性。先看是否已有可用的 MAC，就能区分首次解析和后续探测。',lead=True)
graphic('nud','INCOMPLETE 收到应答后进入 REACHABLE。长期未确认时可转到 STALE，再次发送后进入 DELAY，必要时 PROBE。解析或验证失败则进入 FAILED。')
small('常见动态表项的简化路径。流量、上层协议反馈和收到的邻居更新都可能改变实际转换顺序。')
table(['状态','内核在做什么','对发送的影响'],[
['INCOMPLETE','地址尚未解析，通常发广播 ARP 请求','等待解析，数据包可暂存'],
['REACHABLE','近期已确认邻居可达','直接使用缓存的 MAC'],
['STALE','已有映射，但近期缺乏可达确认','仍可发送，使用时通常转入 DELAY'],
['DELAY','先等待上层协议提供可达确认','可以继续使用原 MAC'],
['PROBE','主动验证已知映射，通常先单播探测','验证期间仍可使用原 MAC'],
['FAILED','本次地址解析或探测失败','后续通信可再次触发解析']
],[92,222,196],monos=(0,),py=3.65,ht=15.1)
small('另有 NONE（初始状态）、NOARP（不需要常规验证）和 PERMANENT（静态永久表项）。')
h('观察状态变化')
lines('ip monitor neigh')
body('在另一个终端访问实验网关，再查看 @ip -4 neigh@。如果有确认可达的 TCP 反馈，内核可能跳过主动探测。@STALE@ 本身不代表故障。')
h('常见计时参数')
body('@base_reachable_time_ms@ 常见为 30000，内核会随机化可达时间，通常约为 15 到 45 秒。@delay_first_probe_time@ 常见为 5 秒。@ucast_solicit@ 常见为 3，@retrans_time_ms@ 常见为 1000。实际值可用下列方式逐项读取。')
lines('sysctl net.ipv4.neigh.eth0.base_reachable_time_ms')

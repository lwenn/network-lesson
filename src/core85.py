new(11,'超时和连接跟踪表容量')
lead('网关上旧连接仍能用，新连接却间歇性失败时，先核对当前条目数、上限、失败计数及时间线。只有一个瞬时使用率，很难说明哪一步出了问题。')
h('读取同一范围的指标')
lines('lab_router sysctl net.netfilter.nf_conntrack_count\nlab_router sysctl net.netfilter.nf_conntrack_max\nlab_router conntrack -S\nlab_router conntrack -C')
body('count 是当前记录数量，max 是容量上限。一个普通连接有两个方向的查找元组，但统计通常算一条记录。散列表桶数影响查找负担，不等于可容纳连接数。某些参数只在初始命名空间可读写。')
two(['证据','解读方法'],[
['count 接近 max','比较多个时间点和连接创建速率，检查短流峰值、单向流与状态分布。'],
['insert_failed、drop','按 CPU 比较两次输出增量。插入冲突也可能产生失败，不能只看历史非零值。'],
['early_drop','出现提前回收压力，结合条目数量及同时段新建失败复核。'],
['table full 日志','与故障时刻、相应网络命名空间及连接统计相互印证。日志可能限速。']
],137,py=4)
h('不同协议各自计时')
lines('lab_router sysctl net.netfilter.nf_conntrack_tcp_timeout_established\nlab_router sysctl net.netfilter.nf_conntrack_udp_timeout\nlab_router sysctl net.netfilter.nf_conntrack_udp_timeout_stream',9.7)
body('例如稳定每秒新增 100 条互不相同的短流，平均驻留 30 秒，稳态约有 3000 条。若驻留延长到 120 秒，就约有 12000 条。计算使用实际平均驻留时间，不能直接把所有连接都按最长超时估算。')
h('处理顺序')
body('定位增长来自哪类业务与状态，先减少无效重试或改进连接复用。评估内存、桶分布和峰值余量后再决定是否调整容量。随意缩短超时会使仍在使用的空闲会话失去映射。直接清表会影响现有状态和 NAT。')
small('若实验环境无相应 sysctl 键，先确认内核模块、命名空间和权限。不要把参数不可见解释成表项数量为零。')

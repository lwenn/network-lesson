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
flow('host3',[['客户端  C','本机产生 SYN','*OUTPUT','POSTROUTING'],['网关  R','PREROUTING','*FORWARD','POSTROUTING'],['服务器  S','PREROUTING','*INPUT','监听套接字']])
flow('ttl3',[['请求  TTL 1','PREROUTING','路由指向 srv0','-TTL 耗尽'],['差错  新包','生成 ICMP','*OUTPUT','POSTROUTING'],['请求  TTL 2','PREROUTING','TTL 减为 1','*FORWARD','POSTROUTING']])
flow('ipt3',[['首个 SYN','INVALID 未中','双向状态未中','*跳入 WEB_IN'],['目的端口 8000','匹配后端与 NEW','*ACCEPT'],['目的端口 8001','端口不符','+RETURN','-链尾 DROP']])
flow('sock3',[['客户端  ss','创建套接字','+SYN-SENT','*ESTAB'],['网关  conntrack','SYN_SENT','+SYN_RECV','*ESTABLISHED'],['服务器  ss','监听套接字','+SYN-RECV','*ESTAB']])
flow('idle3',[['应用视角','建立 TCP','*两端空闲','写入数据'],['网关视角','建立跟踪记录','-计时归零','尝试重新跟踪'],['过滤视角','首次匹配 NEW','没有包可检查','+重新进行判决']])
flow('double3',[['去程','C → R 外侧','*C → S','+R 内侧 → S'],['位置','lan0 入口','路由与 FORWARD','srv0 出口'],['回程','S → R 内侧','*S → C','+R 外侧 → C']])
flow('nft3',[['基础链 A','priority -5','*计数并接受'],['基础链 B','priority 0','不在允许集合','-默认丢弃'],['结果','A 中有命中','-出口无此包']])
flow('fw3',[['临时变更','运行时配置','*新连接立即验证','-超时后撤销'],['持久变更','永久配置','配置检查','计划重载'],['重载后','按永久配置运行','*重测业务与管理入口']])
def hand(name):
    start(169)
    for x,t,v in [(66,'客户端 C','192.0.2.10'),(254,'网关 R','lan0    /    srv0'),(444,'服务器 S','198.51.100.20')]:
        rect(x-61,1,122,34,light if x!=254 else navy,5)
        txt(x,11,t,10,teal if x!=254 else white)
        txt(x,26,v,8.7,teal if x!=254 else white,False,m=True)
        ln([(x,35),(x,166)])
    for i,(labels,reverse) in enumerate([(['SYN   seq 100','SYN   seq 100'],False),(['SYN+ACK   ack 101','SYN+ACK   ack 101'],True),(['ACK   ack 701','ACK   ack 701'],False)]):
        y=[61,104,147][i]
        c=rust if reverse else teal
        for j,(x1,x2) in enumerate([(66,254),(254,444)]):
            y1=y+(6 if j!=reverse else 0)
            ln([(x2,y1),(x1,y1)] if reverse else [(x1,y1),(x2,y1)],c,1.25,True)
            txt((x1+x2)/2,y1-10,labels[j],9.3,c,True,m=True)
        rect(241,y-3,26,12,white,1);txt(254,y+3,'转发',8.2,c)
    save(name)
hand('hand3')

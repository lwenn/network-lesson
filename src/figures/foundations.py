from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
P=Path(__file__).resolve().parent
K=5
W=510
navy='#143850'; teal='#006C69'; light='#DAF0EF'; blue='#E7F0F6'; ink='#152D3C'; grey='#475F6E'; line='#B3C8D3'; faint='#F3F6F8'; white='#FFFFFF'; rust='#9C4D25'; amber='#FCF0E5'
def start(h):
    global canvas,d
    canvas=Image.new('RGB',(W*K,h*K),white)
    d=ImageDraw.Draw(canvas)
def font(size,bold=False,mono=False):
    if mono:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono'+('-Bold' if bold else '')+'.ttf',round(size*K))
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',round(size*K),index=2)
def txt(x,y,s,sz=10,c=ink,b=True,align='center',m=False):
    f=font(sz,b,m); x*=K; y*=K
    a,h,z,t=d.textbbox((0,0),s,font=f)
    x-={'center':(a+z)/2,'left':a,'right':z}[align]; y-=(h+t)/2
    assert x+a>=-1 and x+z<W*K+1 and y+h>=-2 and y+t<=canvas.height+2,(x/K,y/K,s)
    d.text((x,y),s,c,font=f)
def rect(x,y,w,h,c,r=0,edge=None):
    d.rounded_rectangle((round(x*K),round(y*K),round((x+w)*K),round((y+h)*K)),round(r*K),c,outline=edge,width=K)
def ln(ps,c=line,t=1,arrow=False):
    d.line([(round(x*K),round(y*K)) for x,y in ps],fill=c,width=round(t*K),joint='curve')
    if arrow:
        (a,b),(x,y)=ps[-2:];ang=math.atan2(y-b,x-a)
        d.polygon([(round(x*K),round(y*K))]+[(round((x-6*math.cos(ang+phi))*K),round((y-6*math.sin(ang+phi))*K)) for phi in [-.48,.48]],fill=c)
def dot(x,y,r=2.5,c=teal):
    d.ellipse(((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K),fill=c)
def save(name):
    canvas.save(P/(name+'.png'),dpi=(360,360))
def computer(x,y):
    rect(x-23,y-17,46,30,navy,3)
    rect(x-20,y-14,40,23,blue,1)
    rect(x-3,y+13,6,4,navy)
    rect(x-12,y+17,24,2,navy,1)
    ln([(x-13,y-7),(x-9,y-3),(x-13,y+1)],teal,1.7)
    ln([(x-6,y+1),(x+3,y+1)],teal,1.7)
def router(x,y):
    rect(x-30,y-14,60,29,navy,5)
    rect(x-27,y-11,54,23,blue,3)
    ln([(x-17,y-4),(x+17,y-4)],teal,1.7,True)
    ln([(x+17,y+5),(x-17,y+5)],teal,1.7,True)
def server(x,y):
    for y0 in (y-16,y-4,y+8):
        rect(x-21,y0,42,10,navy,2)
        rect(x-17,y0+3,16,4,light,1)
        dot(x+13,y0+5,2,'#50CCB9')
def overview():
    start(102)
    computer(59,32);router(255,32);server(449,32)
    for a,b,s,u in [(90,217,'第一跳','ARP 解析网关'),(293,420,'后续路径','路由器继续转发')]:
        t=(a+b)/2
        ln([(a,32),(b,32)],teal,1.6,True)
        txt(t,17,s,10,teal);txt(t,45,u,9,grey,False)
    for x,t,v in [(59,'主机 A','192.168.1.10'),(255,'默认网关','192.168.1.1'),(449,'远端主机','8.8.8.8')]:
        txt(x,69,t,11);txt(x,87,v,10,grey,False,m=True)
    save('overview')
def frame():
    start(106)
    for i,(x,y,w,h,col,c,s) in enumerate([(0,0,510,106,navy,white,'以太网帧'),(125,8,377,90,'#225B71',white,'IP 包'),(242,16,252,74,teal,white,'TCP 段'),(359,24,127,58,light,ink,'应用数据')]):
        rect(x,y,w,h,col,5)
        mid=x+(62 if i in (0,3) else 58)
        txt(mid,42,s,12,c)
        txt(mid,64,['源与目的 MAC','源与目的 IP','源与目的端口','例如 HTTP 请求'][i],9.6,c,False)
    save('frame')
def bands():
    start(129)
    x0=51; w=456
    for i,p in enumerate([24,25,26]):
        y=26+35*i; blocks=2**i; n=256//blocks
        txt(2,y+13,'/'+str(p),11,navy,True,'left',True)
        for k in range(blocks):
            x=x0+w*k/blocks; width=w/blocks-2.5
            rect(x,y,width,26,light if k==0 else blue,2)
            txt(x+width/2,y+13,'%d – %d'%(n*k,n*(k+1)-1),10,teal if k==0 else navy)
    for i,ip in enumerate((20,100)):
        x=x0+w*(ip+.5)/256
        c=(teal,rust)[i]
        txt(x,7,('A  .20','B  .100')[i],10,c)
        for row in range(3):
            y=26+row*35
            ln([(x,y-6 if row else 15),(x,y+2)],c,1.1);dot(x,y+2,2.3,c)
    save('blocks')
def arp():
    start(161)
    for x,s,ip in [(69,'主机 A','192.168.1.10'),(440,'目标主机 B','192.168.1.20')]:
        txt(x,8,s,11);txt(x,26,ip,10,grey,False,m=True)
        ln([(x,38),(x,157)],line,1.2)
    for y,forward,s,col in [(61,1,'广播请求    谁拥有 192.168.1.20',navy),(92,0,'单播应答    .20 的 MAC 是 02:00:00:00:00:20',teal),(123,1,'ICMP Echo Request',navy),(154,0,'ICMP Echo Reply',teal)]:
        a,b=(69,440) if forward else (440,69)
        ln([(a,y),(b,y)],col,1.35,True);dot(a,y,2.4,col)
        txt(255,y-11,s,10,col,b=True)
    save('arp')
def nud():
    start(144)
    def state(x,y,s,via,fill=blue,c=navy):
        rect(x,y,103,42,fill,4)
        txt(x+51.5,y+13,s,10.6,c,True,m=True)
        txt(x+51.5,y+29,via,9.3,c,False)
    state(0,9,'INCOMPLETE','等待解析')
    state(202,9,'REACHABLE','近期可达',light,teal)
    state(406,9,'STALE','映射可用')
    state(406,98,'DELAY','等待确认')
    state(202,98,'PROBE','主动验证')
    state(0,98,'FAILED','本次失败',amber,rust)
    for pts,xx,yy,t,c in [
       ([(103,30),(202,30)],152,19,'收到应答',teal), ([(305,30),(406,30)],354,19,'确认过期',grey),
       ([(457,51),(457,98)],420,75,'再次发送',grey),
       ([(406,119),(305,119)],355,108,'等待超时',grey),
       ([(202,119),(103,119)],152,108,'探测失败',rust),
       ([(51,51),(51,98)],87,75,'解析失败',rust),
       ([(253,98),(253,51)],217,75,'探测成功',teal),
       ([(420,98),(420,88),(292,88),(292,51)],345,77,'上层已确认',teal)]:
        ln(pts,c,1.25,True);txt(xx,yy,t,9.1,c,False)
    save('nud')
def paths():
    start(119)
    rows=[('本机收包',['PREROUTING','路由判断','INPUT','本机服务']),('本机发包',['本机进程','初始选路','OUTPUT','POSTROUTING']),('网关转发',['PREROUTING','路由判断','FORWARD','POSTROUTING'])]
    for idx,(s,steps) in enumerate(rows):
        y=idx*41+1
        txt(1,y+17,s,10.6,navy,True,'left')
        for k,mark in enumerate(steps):
            x=66+k*114
            a=mark in ['INPUT','OUTPUT','FORWARD']
            rect(x,y,101,33,teal if a else blue,4)
            txt(x+50.5,y+16.5,mark,9.8,white if a else navy,b=True)
            if k:ln([(x-11,y+16.5),(x-2,y+16.5)],grey,1,True)
    save('paths')
if __name__=='__main__':
    overview();frame();bands();arp();nud();paths()

def seq(name,who,whom,messages):
    n=len(messages)
    start(39+31*n)
    for x,label in [(62,who),(448,whom)]:
        txt(x,10,label,10.5,navy)
        ln([(x,25),(x,32+31*n)],line)
    for i,(sign,s) in enumerate(messages):
        y=31*i+59
        a,b,c=(62,448,navy) if sign>0 else (448,62,teal)
        if sign==0:
            ln([(62,y),(245,y)],rust,1.3)
            ln([(246,y-3),(252,y+3)],rust,1.3)
            ln([(246,y+3),(252,y-3)],rust,1.3)
            txt(255,y-12,s,10,rust)
        else:
            ln([(a,y),(b,y)],c,1.35,True);dot(a,y,2.2,c)
            txt(255,y-12,s,10,c)
    save(name)
def strip(name,items):
    start(85)
    sp=17; w=(509-sp*(len(items)-1))/len(items)
    for i,(a,b,c) in enumerate(items):
        x=i*(w+sp); mid=x+w/2
        rect(x,3,w,53,light if i%2 else blue,4)
        txt(mid,18,a,10.5,teal if i%2 else navy)
        txt(mid,40,b,9.6,ink,False)
        txt(mid,72,c,9.2,grey,False)
        if i:ln([(x-sp+2,29),(x-2,29)],teal,1.4,True)
    save(name)
def lab():
    start(131)
    computer(54,37);router(254,37);server(454,37)
    for a,b,s,t in [(87,216,'192.0.2.0/24','c0         lan0'),(292,421,'198.51.100.0/24','srv0        s0')]:
        ln([(a,37),(b,37)],teal,1.4)
        dot(a,37,2.5);dot(b,37,2.5)
        txt((a+b)/2,19,s,9.5,navy,True,m=True);txt((a+b)/2,51,t,9.4,teal,False,m=True)
    for x,t,a,b in [(54,'客户端  nl-c','192.0.2.10','lab_client'),(254,'网关  nl-r','192.0.2.1  /  198.51.100.1','lab_router'),(454,'服务器  nl-s','198.51.100.20','lab_server')]:
        txt(x,76,t,11);txt(x,96,a,9.6,grey,False,m=True);txt(x,116,b,9.8,teal,True,m=True)
    save('lab')
def frag():
    start(113)
    for y,data in [(2,[(100,'IP 20',navy),(407,'原始 IP 负载  1980 B',blue)]),(43,[(100,'IP 20',navy),(304,'第 1 片  1480 B',light),(100,'MF 1',white)]),(84,[(100,'IP 20',navy),(114,'第 2 片  500 B',light),(287,'MF 0     偏移 185 × 8 = 1480 B',white)])]:
        left=0
        for w,s,c in data:
            rect(left,y,w,27,c,3)
            txt(left+w/2,y+13.5,s,10,white if c==navy else navy)
            left+=w+1
    save('frag')
def wnd():
    start(100)
    for x,w,c,t,n in [(0,139,blue,'已确认','发送缓冲可回收'),(141,142,light,'已发未确认','在途  12 KiB'),(285,109,teal,'现在可发','剩余  8 KiB'),(396,113,faint,'暂缓','超出当前上限')]:
        rect(x,30,w,37,c,3)
        txt(x+w/2,48,t,10.5,white if c==teal else ink)
        txt(x+w/2,84,n,9.5,grey,False)
    ln([(141,26),(141,20),(394,20),(394,26)],navy,1.2)
    txt(267,8,'本例发送上限  20 KiB',10,navy)
    save('wnd')
def nat():
    start(122)
    for y,a,b,c in [(24,'192.0.2.10:53000','192.0.2.1:8080','请求进入网关'),(62,'192.0.2.10:53000','198.51.100.20:8000','DNAT 后发出'),(100,'192.0.2.1:8080','192.0.2.10:53000','回包离开网关')]:
        txt(1,y,c,10,navy,True,'left')
        for i,t in enumerate([a,b]):
            x=99+i*218
            rect(x,y-15,187,30,light if t.startswith('192.0.2.1:') else blue,3)
            txt(x+93.5,y,t,10.4,ink,True,m=True)
        ln([(290,y),(313,y)],teal,1.6,True)
    save('nat')
if __name__=='__main__':
    lab();frag();wnd();nat()
    seq('open','客户端','服务器',[(1,'SYN     seq 1000'),(-1,'SYN + ACK     seq 7000     ack 1001'),(1,'ACK     seq 1001     ack 7001'),(1,'数据 100 B     seq 1001     ack 7001'),(-1,'ACK     seq 7001     ack 1101')])
    seq('close','主动关闭端 A','对端 B',[(1,'FIN + ACK     A 进入 FIN_WAIT_1'),(-1,'ACK     B 进入 CLOSE_WAIT'),(-1,'FIN + ACK     B 进入 LAST_ACK'),(1,'ACK     A 进入 TIME_WAIT')])
    seq('loss','发送端','接收端',[(1,'数据  1 到 1000'),(0,'数据  1001 到 2000  丢失'),(1,'数据  2001 到 3000'),(-1,'累计 ACK 1001     SACK [2001, 3001)'),(1,'补发  1001 到 2000'),(-1,'累计 ACK 3001')])
    seq('dhcp','客户端 UDP 68','服务器 UDP 67',[(1,'Discover    寻找可用服务器'),(-1,'Offer    提供地址与配置'),(1,'Request    请求选定的租约'),(-1,'ACK    确认租约')])
    seq('ct','发起端','应答端',[(1,'SYN    ct state new'),(-1,'SYN + ACK    ct state established'),(1,'ACK    ct state established')])
    strip('dns',[('应用','getaddrinfo','按名称请求地址'),('NSS','hosts 顺序','files 或 resolve'),('解析服务','本地缓存','必要时向上游查询'),('DNS 服务器','资源记录','按 TTL 缓存结果')])
    strip('prerouting',[('raw','−300','可指定不跟踪'),('conntrack','−200','查找或建立条目'),('mangle','−150','可修改报文标记'),('目的 NAT','−100','首包决定映射'),('路由判断','查新目的','本地或转发')])
    strip('socket',[('socket','创建套接字','内核分配对象'),('bind','本地地址和端口','指定监听范围'),('listen','进入监听状态','等待完成连接'),('accept','取出连接','获得新的描述符')])
    strip('pmtu',[('客户端','MTU 1500','发出带 DF 的包'),('网关入站','接收 1500 B','查询转发路径'),('网关出站','MTU 1400','无法原样通过'),('返回 ICMP','通告 1400','发送端降低包长')])
    strip('iptr',[('FORWARD','检查连接状态','新连接继续匹配'),('入口条件','客户端和接口','匹配后跳转'),('WEB_IN','检查地址与端口','匹配则 ACCEPT'),('RETURN','回到调用点后','最终应用默认策略')])
    strip('lookup',[('优先级 0','查 local','本机地址优先'),('优先级 100','查表 100','仅匹配指定源'),('优先级 32766','查 main','常规直连和网关'),('优先级 32767','查 default','通常是空表')])
    strip('udp',[('报文一','AA','2 个字节'),('报文二','BCD','3 个字节'),('第一次接收','取出 AA','不合并下一报文'),('第二次接收','取出 BCD','独立的数据报')])

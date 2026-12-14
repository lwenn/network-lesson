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
def bridge():
    start(122)
    for x,w,a,b in [(1,122,'nl-c','192.0.2.10'),(152,206,'nl-r','br0    VID 10'),(387,122,'nl-s','192.0.2.20')]:
        rect(x,3,w,112,light if x==152 else blue,6)
        txt(x+w/2,19,a,11,navy)
        txt(x+w/2,97,b,10,ink,True,m=True)
    for x,s in [(80,'c0'),(168,'lan0'),(298,'srv0'),(404,'s0')]:
        rect(x,43,41,30,navy,3);txt(x+20,58,s,9.5,white,True,m=True)
    computer(37,58);server(473,58)
    for a,b in [(121,168),(339,404)]:
        ln([(a,58),(b,58)],teal,1.9);txt((a+b)/2,39,'veth',8.6,teal)
    ln([(209,58),(298,58)],teal,1.9);router(254,58)
    save('br_lab')
def dual():
    start(127)
    computer(47,61);router(221,61);server(458,61)
    txt(47,20,'客户端 nl-c',11,navy)
    txt(222,16,'网关 nl-r',11,navy)
    txt(457,16,'服务器 nl-s',11,navy)
    ln([(74,60),(188,60)],navy,1.7)
    txt(130,44,'192.0.2.0/24',10,navy,True,m=True)
    txt(47,101,'192.0.2.10',10,ink,False,m=True)
    for y,a,b,s,c in [(32,'srv0','s0','198.51.100.0/24',navy),(96,'alt0','s1','203.0.113.0/24',teal)]:
        ln([(252,60),(271,y),(413,y),(436,60)],c,1.6)
        txt(343,y-11 if y<50 else y+13,s,10,c,True,m=True)
        for x,z in [(290,a),(398,b)]:txt(x,y+12 if y<50 else y-12,z,9,c,True,m=True)
    txt(208,107,'网关地址均以 .1 结尾',9,grey,False)
    txt(456,106,'两个地址均为 .20',9,grey,False)
    save('dual')
def encaps():
    start(111)
    txt(0,11,'外层 IPv4 的 IP 包长度上限为 1500 字节',10.5,navy,True,'left')
    x=0
    for s,a,l,c in [('外层 IP','20',78,blue),('UDP','8',63,blue),('VXLAN','8',73,light),('内层以太网','14',94,light),('内层 IP 包','最多 1450',189,teal)]:
        rect(x,31,l,49,c,3);col=white if c==teal else navy
        txt(x+l/2,45,s,10,col);txt(x+l/2,65,a,10,col,False);x+=l+3
    ln([(2,84),(2,90),(316,90),(316,84)],grey,1.1)
    txt(158,103,'新增开销共 50 字节',9.6,grey)
    txt(412,101,'以字节为单位，图宽不按比例',9.2,grey,False)
    save('vx')
def timechart():
    start(122)
    for y,lab,val in [(17,'正常请求',10),(55,'请求 19',210),(93,'请求 20',250)]:
        txt(0,y,lab,10,navy,True,'left')
        length=(val-9)*1.47
        rect(83,y-11,length,22,teal,1)
        rect(83+length,y-11,13.2,22,blue,1)
        txt(106+length,y,str(val)+' ms',9.6,navy,True,'left')
        if length>40: txt(83+length/2,y,'排队 '+str(val-9)+' ms',9.6,white)
    txt(83,115,'响应头等待时间    深色为服务端排队，浅色为其余时间',9.2,grey,False,'left')
    save('timecase')
def flow():
    start(132)
    for i,(a,label,detail) in enumerate([('DNS','查询名称','解析为 ClusterIP'),('Service','虚拟入口','8080 / TCP'),('数据平面','选取就绪后端','按实际实现转发'),('Pod','应用监听','80 / TCP')]):
        x=i*132
        rect(x,2,112,60,blue if i!=2 else light,4)
        txt(x+56,17,a,10.4,navy);txt(x+56,35,label,9.5,ink,False)
        txt(x+56,51,detail,9,ink,False)
        if i:ln([(x-18,30),(x-2,30)],teal,1.4,True)
    rect(113,88,151,37,light,4);txt(188,106,'EndpointSlice 就绪地址',10,teal)
    ln([(264,107),(320,107),(320,65)],teal,1.3,True)
    txt(344,106,'控制面更新后端集合',9.8,grey,False,'left')
    save('svc')
bridge();dual();encaps();timechart();flow()
strip('pair',[('进程','查看所在空间','/proc/PID/ns/net'),('网络命名空间','选择路由表','ip route'),('出口设备','查找邻居','ip neigh'),('对端设备','进入另一个空间','veth peer')])
strip('dockerpath',[('应用容器','eth0','容器内路由'),('宿主机','veth 的对端','网桥端口'),('Linux 网桥','按目的 MAC 转发','查询 FDB'),('服务容器','eth0','TCP 8000')])
strip('napi',[('网卡','DMA 写入','RX 描述符'),('驱动','中断调度','触发 NAPI'),('NAPI','批量轮询','可做 GRO'),('协议栈','IP 与 TCP','路由及过滤'),('应用','读取数据','套接字队列')])
strip('qdiscs',[('出接口','包准备发送','已选择设备'),('分类','匹配流量','可选过滤器'),('排队和调度','限速或公平排队','可观察积压'),('驱动和网卡','提交发送','查看 TX 计数')])
strip('bpfpath',[('原生 XDP','驱动接收路径','通常早于 skb'),('TC ingress','入站 skb','可观察元数据'),('网络层','路由与过滤','本地或转发'),('TC egress','出站 skb','转发时可见')])
strip('diag',[('解析','名称到地址','getent'),('第一跳','路由与邻居','ip route get'),('传输','握手与重传','ss / tcpdump'),('服务','读取与响应','curl / 日志')])

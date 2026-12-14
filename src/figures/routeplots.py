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
start(102)
txt(5,10,'192.168.10.0/24',10,navy,True,'left',True)
txt(504,10,'每个 /26 含 64 个地址',10,grey,False,'right')
for i in range(4):
    x=2+i*127
    rect(x,26,122,34,teal if i==2 else blue,4)
    txt(x+61,43,['.0 – .63','.64 – .127','.128 – .191','.192 – .255'][i],10.5,white if i==2 else navy,True,m=True)
for x,y,name,c in [(268,82,'本机 .130',teal),(365,82,'目标 .190',teal),(442,82,'目标 .200',navy)]:
    ln([(x,60),(x,72)],c,1.2);dot(x,61,2.1,c);txt(x,y+3,name,10,c)
save('mask26')
start(123)
for x,a,b,w in [(2,'客户端   nl-c','c0   .10',100),(175,'网关   nl-r','lan0   .1      srv0   .1',160),(408,'服务器   nl-s','s0   .20',100)]:
    rect(x,33,w,56,blue if x!=175 else light,4)
    txt(x+w/2,49,a,11,navy)
    txt(x+w/2,72,b,9.9,teal if x==175 else ink,True,m=True)
for startx,endx in [(102,175),(335,408)]:
    ln([(startx+2,47),(endx-3,47)],teal,1.7,True)
    ln([(endx-2,74),(startx+3,74)],navy,1.6,True)
txt(138,15,'①   经 192.0.2.1',10,teal)
txt(370,15,'②   直连 198.51.100.20',10,teal)
txt(370,106,'③   经 198.51.100.1',10,navy)
txt(138,106,'④   直连 192.0.2.10',10,navy)
save('routecycle')

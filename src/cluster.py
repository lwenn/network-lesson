import kmeta as km
from collections import defaultdict
assert len(pages)==157
new(17,'Kubernetes 网络学习指南')
lead('一条请求从客户端发往 Service，先要找到后端，再要把包送到那个 Pod。先沿着请求查转发，再用回包验证。点击小节名进入正文。')
for j,(p0,t0) in enumerate(zip(km.starts,km.titles),1):
    if j in km.groups:
        put(fmt(D.add_paragraph(style='Heading 3'),6,1.5,20,True),km.groups[j],12.8,True,black)
    end=(km.starts+[206])[j]-1
    linkrow(p0,'17.'+str(j)+'    '+t0,str(p0) if end==p0 else f'{p0} – {end}')
    fmt(D.paragraphs[-1],0,0,19.5)
small('黑体小标题按章、节、主题三级编号。网络地址、命令输出及事件时间均为教学样例。实验从配套包的 lab 目录开始，未连接集群时可先做第 177 页的离线推演。',6)
kn=defaultdict(int)
def load_kpages(f):
    for text in (P/f).read_text().strip().split('@@')[1:]:
        first,*blocks=text.strip().split('\n\n')
        p,*other=first.strip().split(' ',1)
        p=int(p); j=km.parent(p)
        assert len(pages)==p-1,(p,len(pages))
        is_start=p in km.starts
        title=km.titles[j-1] if is_start else other[0]
        assert bool(other)!=is_start,(p,other)
        page('第十七章    Kubernetes 网络    '+km.module(j).split('    ')[0],title)
        if not is_start:
            h2=D.paragraphs[-1]
            h2._p.get_or_add_pPr().append(o('outlineLvl',val=9))
        for k,b in enumerate(blocks):
            b=b.strip()
            if not b:continue
            if b.startswith('#'):
                kn[j]+=1; h('17.%d.%d　%s'%(j,kn[j],b[1:]))
            elif b.startswith('>'):
                code=b[1:];mx=max(len(x) for x in code.splitlines())
                lines(code,9.9 if mx<82 else 9.45 if mx<=87 else 8.9)
                if mx>=91:print('LONG',p,mx)
            elif b.startswith('!'):small(b[1:])
            elif b.startswith('%'):fig(*b[1:].split('|'))
            elif b.startswith('~'):
                for l in b.splitlines():
                    k0,v0=l[1:].split(' ',1)
                    web(v0,'https://cloud.tencent.com/document/product/457/'+k0 if k0.isdigit() else k0)
            elif b.startswith('|'):
                dims,*rows=b[1:].splitlines()
                cols=list(map(int,dims.split()));cols+=[510-sum(cols)]
                heads,*rs=[l.split('|') for l in rows]
                table(heads,rs,cols,py=4.0)
            elif k==0:lead(b)
            else:body(b,3 if k and blocks[k-1].startswith('|') else 0)
for kf in ('k1.txt','k2.txt','k3.txt','k4.txt'):load_kpages(kf)
print('Section counts',dict(kn))
assert [kn[n] for n in range(9,19)]==[6,7,12,10,7,8,7,7,10,11]
assert len(pages)==205

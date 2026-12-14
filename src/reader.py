import kmeta as km
from catalog import bounds,where,mapping,num
from pathlib import Path
from html import escape as esc
import re,hashlib,io,json
from PIL import Image
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.hyperlink import Hyperlink
P=Path(__file__).resolve().parent
name='linux-network-01-20'
images = {hashlib.sha256(q.read_bytes()).digest():q.name for q in P.glob('*.png')}
doc=Document(P/(name+'.docx'))
pages={int(i):(s,t) for i,s,t in [l.split('|') for l in (P/'sections.txt').read_text().splitlines()]}
# Preserve the section URLs of the original 101-page edition.
previous={i:i for i in range(1,13)}
previous.update({13:15,14:17,15:19,16:22,17:26})
previous.update({n:n+14 for n in range(18,102)})
ids={v:'p'+str(k) for k,v in previous.items()}
ids.update({13:'route-addr',14:'route-neigh',16:'route-mask',18:'route-local',20:'route-source',21:'route-policy',23:'route-capture',24:'route-forward',25:'route-arp',27:'route-return',28:'route-nat',29:'route-diagnosis',30:'route-quiz',31:'route-key'})
ids={mapping[k]:v for k,v in ids.items()}
previous={k:mapping[v] for k,v in previous.items()}
def alias(n):
    if n==158:return "kubernetes"
    if 159<=n<=205 and n not in km.starts:return 'k17-page-'+str(n-16)
    return 's'+num(n).replace('.','-')
for n in range(158,206):ids.setdefault(n,alias(n))
for n in range(55,125):ids.setdefault(n,alias(n))
for n in range(41,49):ids[n]=alias(n)
for n in range(125,133):ids[n]='a-'+str(n-124)
assert set(ids)==set(pages)
assert len(set(ids.values()))==len(ids)

def current(n,txt,cl=""):return '<a class="'+cl+'" href="#'+ids[n]+'">'+txt+'</a>'
chapters=[3,7,12,18,21,24,27,30,33,36,39,42,45,61,66,70,74,80,85,89]
index={1:'学习导读',2:'上册目录',**{n:pages[previous[n]][0].split('    ')[-1] for n in chapters},49:'分章练习',53:'参考答案',57:'实验附录',59:'参考资料',60:'下册目录',94:'进阶练习',97:'进阶答案',100:'实验索引',101:'进阶资料'}
stages={3:'第一阶段 · Linux 网络基础',21:'第二阶段 · 传输层与应用层',33:'第三阶段 · Netfilter 与防火墙',49:'上册练习与附录',60:'下册 · 第十四至二十章',61:'第四阶段 · 虚拟网络与多出口路由',70:'第五阶段 · 容器与集群网络',80:'第六阶段 · 性能分析与故障排查',94:'下册练习与附录'}
index[102]='网络内核参数'
g=lambda n:102 if 125<=n<=132 else max(k for k in index if k!=102 and previous[k]<=n)
icons={
'book':'M12 6c-3-2-6-2-10-1v14c4-1 7-1 10 1 3-2 6-2 10-1V5c-4-1-7-1-10 1v14',
'menu':'M3 6h18M3 12h18M3 18h18',
'list':'M9 6h12M9 12h12M9 18h12M3 6h1M3 12h1M3 18h1',
'search':'M18.5 10.5a8 8 0 1 0-16 0 8 8 0 1 0 16 0M16.5 16.5 22 22',
'copy':'M9 9h12v12H9zM15 6V3H3v12h3',
'download':'M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5',
'arrow':'M4 12h16m-6-6 6 6-6 6','back':'M20 12H4m6-6-6 6 6 6',
'close':'M5 5l14 14M5 19 19 5','top':'M5 12l7-7 7 7M12 5v15',
'down':'M6 9l6 6 6-6','upRight':'M6 18 18 6H8m10 0v10',
'plus':'M10 4H4v6m10-6h6v6m0 4v6h-6m-4 0H4v-6',
'edit':'M4 20h5L21 8l-5-5L4 15zM13 6l5 5',
'check':'M4 12l5 5L20 6','lab':'M9 3h6m-5 0v7L4 20q0 1 1 1h14q1 0 1-1l-6-10V3M8 14h8',
'file':'M5 2h10l5 5v15H5zM14 2v6h6M9 13h7M9 17h6',
'pin':'M6 3h12v18l-6-4-6 4z',
'moon':'M20.9 13.3A9.2 9.2 0 0 1 10.7 3.1 9.1 9.1 0 1 0 20.9 13.3z',
'sun':'M12 2v2M12 20v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0'
}
def ic(a):return '<svg class="ic" aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[a]+'"/></svg>'
def href(n,s,cl=''):return '<a class="'+cl+'" href="#p'+str(n)+'">'+s+'</a>'
def intext(s):
    s=esc(s).replace('\n','<br>')
    return re.sub(r'第\s*(\d{1,3})(?:\s*至\s*(\d{1,3}))?\s*页',lambda m:current(int(m.group(1)),m.group(0),'cross') if int(m.group(1)) in pages else m.group(0),s)
def fmt(p):
    out=''
    for r in p.iter_inner_content():
        if isinstance(r,Hyperlink):
            assert r.url.startswith('https://')
            out+='<a class="ref" rel="noreferrer noopener" target="_blank" href="'+esc(r.url)+'">'+esc(r.text)+ic('upRight')+'</a>'
        elif r.font.name=='Liberation Mono':out+='<code>'+esc(r.text)+'</code>'
        else:
            val=intext(r.text)
            out+=('<strong>'+val+'</strong>' if r.bold else val)
    return out
imgCt=0
def fig(p):
    global imgCt
    imgCt+=1
    rel=p._p.xpath('.//a:blip')[0].get(qn('r:embed'))
    data=doc.part.related_parts[rel].blob
    w,h=Image.open(io.BytesIO(data)).size
    alt=esc(p._p.xpath('.//wp:docPr')[0].get('descr'))
    img='<img width="%d" height="%d" alt="%s" src="assets/images/%s">'%(w,h,alt,images[hashlib.sha256(data).digest()])
    if imgCt==1:label='三节点实验拓扑'
    else:label=esc(pages[n][1].split('　',1)[-1])
    return f'<figure><button class="figure" aria-label="放大图 {imgCt}">{img}</button><figcaption><span>图 {imgCt:02d}</span>{label}<button class="expand" title="放大图示">{ic("plus")}放大</button></figcaption></figure>'
def table(t,n):
    rs=[[c.paragraphs[0] for c in r.cells] for r in t.rows]
    s='<div class="scroll-table" role="region" aria-label="'+esc(pages[n][1])+'表格" tabindex="0"><table'+(' id="routes"' if n==134 else '')+'><thead><tr>'
    s+=''.join('<th scope="col">'+esc(c.text)+'</th>' for c in rs[0])+'</tr></thead><tbody>'
    for i,row in enumerate(rs[1:]):
        s+='<tr>'
        for j,c in enumerate(row):
            x=fmt(c)
            if n==134 and j:
                assert not x
                x=f'<input id="r{i}-{j}" aria-label="{row[0].text} 的{rs[0][j].text}" autocomplete="off" spellcheck="false" maxlength="24">'
            s+='<td data-key="'+esc(rs[0][j].text)+'"><div>'+x+'</div></td>' 
        s+='</tr>'
    s+='</tbody></table></div>'
    if n==134:
        s+='<div class="practice"><button class="primary" id="check">核对选路结果</button><span id="feedback" aria-live="polite">填好后可逐项核对。</span></div>'
    return s
def clink(p):
    u=p.hyperlinks[0]
    k=int(u.fragment.removeprefix('part'))
    txt,pg=u.text.split('\t')
    parts=re.split(' {3,}',txt)
    if n==158:
        return '<a class="rowlink" href="#'+alias(k)+'"><span><b>'+esc(parts[0])+'</b><small>'+esc(parts[-1])+'</small></span><em>'+esc(pg)+'</em></a>' 
    return current(k,'<span><b>'+esc('  '.join(parts[:-1]))+'</b><small>'+esc(parts[-1])+'</small></span><em>'+esc(pg)+'</em>','rowlink')
answer_table=next(t for t in doc.tables if len(t.rows)==8 and [c.text for c in t.rows[0].cells]==['目标 IP','命中前缀','出口接口','下一跳 IP'] and t.cell(1,1).text)
answers=[[c.text for c in r.cells][1:] for r in answer_table.rows[1:]]
assert len(answers)==7 and all(len(x)==3 for x in answers)
nav=[]
for i,title in sorted(index.items()):
    if i==102:continue
    if i==49:
        nav.append('<div class="chapRow appendix" data-ch="A"><a class="chapter" href="#a-1"><span class="number">A</span><span>附录 · 网络内核参数</span></a><button class="unfold" aria-expanded="false" aria-label="附录 A 小节" aria-controls="listA">'+ic('down')+'</button></div><div class="subs" id="listA" hidden>')
        for ap in range(125,133):
            title_a=pages[ap][1].split('　',1)[1]
            nav.append(f'<a data-n="{ap}" href="#{ids[ap]}"><b>{num(ap)}</b><span>{esc(title_a)}</span></a>')
        nav.append('</div>')
    if i in stages:nav.append('<div class="stage">'+stages[i]+'</div>')
    if i not in chapters:
        icon=ic({1:'book',2:'list',49:'edit',53:'check',57:'lab',59:'file',60:'list',94:'edit',97:'check',100:'lab',101:'file'}[i])
        nav.append(href(i,icon+'<span>'+title+'</span>','chapter'))
        continue
    ch=chapters.index(i)+1
    start,end=bounds[ch-1]
    assert previous[i]==start
    active=href(i,f'<span class="number">{ch}</span><span>{esc(title)}</span>','chapter')
    nav.append(f'<div class="chapRow" data-ch="{ch}">{active}<button class="unfold" aria-expanded="false" aria-label="第 {ch} 章小节" aria-controls="list{ch}">{ic("down")}</button></div><div class="subs" id="list{ch}" hidden>')
    for n0 in (km.starts if ch==17 else range(start,end+1)):
        if ch==17 and km.parent(n0) in km.groups:
            j=km.parent(n0)
            nav.append('<div class="kmh">'+{1:'模块一　Service 与代理',9:'模块二　腾讯云 VPC-CNI',13:'模块三　全局路由',19:'模块四　Cilium 与 eBPF'}[j]+'</div>')
        no,topic=pages[n0][1].split('　',1)
        assert no==num(n0),(no,num(n0))
        subclass=' class="nested"' if 42<=n0<=48 else ''
        nav.append(f'<a{subclass} data-n="{n0}" href="#{alias(n0)}"><b>{no}</b><span>{esc(topic)}</span></a>')
    nav.append('</div>')
nav='\n'.join(nav)
n=1
sections=[]
o=[]
for p in doc.iter_inner_content():
    if isinstance(p,Table):
        o.append(table(p,n))
        continue
    style=p.style.name
    if style=='Chapter label':
        n+=1
        continue
    if style in ['Title','Heading 1','Heading 2']:
        label,title=pages[n]
        assert p.text==title,(n,p.text,title)
        subsection=0
        if n>1:o.append('</section>')
        if n in (1,2):breadcrumb='导读'
        elif where(n)[0]:breadcrumb=stages[max(k for k in stages if previous[k]<=n)].split(' · ')[0]+'    '+label
        else:breadcrumb=label
        parts=breadcrumb.split('    ')
        path='<i>/</i>'.join(esc(x) for x in parts)
        if n==1:path=ic('book')+'学习导读<i>/</i>第 1 至 20 章'
        tag='h1' if n==1 else 'h2'
        ch,sec=where(n)
        node=f'<span class="secAlias" id="{alias(n)}" aria-hidden="true"></span>' if ch and ids[n]!=alias(n) else ''
        o.append(f'<section id="{ids[n]}" data-ch="{ch}" data-sec="{sec}" data-page="{n}" data-group="{g(n)}">{node}<div class="crumb">{path}<a href="#{ids[n]}" aria-label="第 {n} 页">P. {n:02d}</a></div><{tag}>{esc(title)}</{tag}>')
        sections.append([n,g(n),index[g(n)],title])
        if n==158:
            o.append('<div class="jump3"><a href="#s17-1">开始学习</a><a href="#pathLab">Service 报文</a><a href="#eniLab">策略路由推演</a><a href="#grLab">全局路由推演</a><a href="#s17-23-4">综合练习</a></div>')
        if ch==17 and sec in (1,9,13,19) and n in km.starts:
            ks={1:[('pathLab','Service 报文对照'),('s17-8','开始实验')],9:[('eniLab','选择出口网卡'),('s17-11-12','双端抓包')],13:[('grLab','改变路由'),('s17-14-8','四节点实验')],19:[('s17-21','Socket LB'),('s17-22','策略实验')]}
            o.append('<div class="jump3"><a href="#p74">第十七章目录</a>'+''.join('<a href="#'+a+'">'+b+'</a>' for a,b in ks[sec])+'</div>')
        if 9<=ch<=13 and sec==1:
            addr,topic={9:('hook-view','三台主机看握手'),10:('ipt-view','逐条匹配规则'),11:('ct-view','模拟空闲过期'),12:('nat-view','双侧抓包回放'),13:('nft-view','对照两种入口')}[ch]
            o.append(f'<div class="jump3"><a href="#{addr}">{topic}</a><a href="#s{ch}-13">诊断练习</a><a href="#s{ch}-14">查看解析</a></div>')
        if 9<=ch<=13 and sec>=13:o.append(current(n+1 if sec==13 else n-1,('查看本节答案' if sec==13 else '返回对应练习')+ic('arrow'),'paired'))
        if n in (35,38,41):
            o.append('<div class="jump3"><a href="assets/stage2.html">第二阶段补讲提纲</a><a href="#s6-4">TCP 攻击与防护</a><a href="#tcpClinic">诊断练习</a><a href="#a-3">握手参数</a></div>')
        if 42<=n<=48:
            dest=[127,127,127,129,128,131,125][n-42]
            o.append('<div class="jump3"><a href="#s6-4">专题导读</a>'+current(dest,'查参数 '+num(dest))+'<a href="#tcpClinic">诊断练习</a></div>')
        if n==124:
            o.append('<div class="jump3"><a href="#a-1">继续阅读附录 A　网络内核参数</a></div>')
        if 125<=n<=132:
            o.append('<div class="jump3"><a href="#a-1">附录索引</a><a href="#s6-4">TCP 专题</a><a href="#s11-1">连接跟踪</a><a href="#a-8">查阅原文</a></div>')
        if n==12:
            o.append('<div class="jump3">'+''.join('<a href="#'+i+'">'+t+'</a>' for i,t in [('route-sim','选路推演'),('route-replay','逐帧读包'),('route-quiz','诊断练习')])+'</div>')
        if n in (30,31):o.append(current(61-n,('查看本页答案' if n==30 else '返回对应练习')+ic('arrow'),'paired'))
        if n in (25,27):o.append('<a class="paired" href="#route-replay" data-scene="'+('direct' if n==25 else 'return')+'">对照本例抓包'+ic('arrow')+'</a>')
    elif style=='Heading 3':
        subsection+=1
        k=ids[n]+'-s'+str(subsection)
        if 159<=n<=205: k='s'+p.text.split('　')[0].replace('.','-')
        o.append('<h3 id="'+k+'"><a href="#'+k+'">'+esc(p.text)+'</a></h3>')
    elif style=='Contents link':o.append(clink(p))
    elif style=='Sample code':
        o.append('<div class="snippet"><button class="copy" title="复制本段" aria-label="复制本段">'+ic('copy')+'<span>复制</span></button><pre tabindex="0"><code>'+esc(p.text)+'</code></pre></div>')
    elif p._p.xpath('.//a:blip'):
        o.append(fig(p))
        if n==1:
            o.append('<div class="start">'+href(3,'从第一章开始'+ic('arrow'),'primary')+href(61,'继续第十四章'+ic('arrow'),'secondary')+href(12,'第三章精讲','cross')+current(41,'TCP 攻击与防护','cross')+current(125,'内核参数','cross')+href(33,'第三阶段精讲','cross')+href(74,'Kubernetes 专题','cross')+'</div>')
    else:
        c='note' if style=='Description' else 'lead' if p.runs and p.runs[0].font.size and p.runs[0].font.size.pt>11.2 else 'reference' if p.hyperlinks else ''
        if fmt(p):o.append(f'<p class="{c}">'+fmt(p)+'</p>')
    if 133<=n<=140 and (style in ['Heading 1']):
        o.append(current(n+4 if n<137 else n-4,('查看本页答案' if n<137 else '返回对应练习')+ic('arrow'),'paired'))
    if 220<=n<=225 and style=='Heading 1':
        o.append(current(n+3 if n<223 else n-3,('查看本页答案' if n<223 else '返回对应练习')+ic('arrow'),'paired'))
assert n==227 and imgCt==62 and len(sections)==227
o.append('</section><footer>'+href(1,ic('top')+'回到导读')+'<a href="#p94">回顾进阶练习'+ic('arrow')+'</a></footer>')
contents='\n'.join(o)
def after(num,html):
    global contents
    start=contents.index('<section id="'+ids[num]+'"')
    end=contents.index('</section>',start)
    contents=contents[:end]+html+contents[end:]
# Put the interactive quiz above the printed answer key.
quiz_marker = '<h3 id="s6-4-7-s1"'
assert contents.count(quiz_marker)==1
contents=contents.replace(quiz_marker,(P/'tcp_clinic.html').read_text()+quiz_marker)
after(16,(P/'prefix.html').read_text())
after(19,(P/'rules.html').read_text())
after(23,(P/'capture.html').read_text())
for page,code in [(57,'hook'),(73,'ipt'),(90,'ct'),(101,'nat'),(117,'nft')]:
    after(page,(P/(code+'.html')).read_text())
for num0,addr,title,sel in [
 (165,"path","一次连接在不同位置长什么样",'<label>发起与改写位置<select id="pathStyle"><option value="pod">Pod · iptables</option><option value="node">节点本机 · iptables</option><option value="bpf">Pod · Cilium Socket LB</option></select></label><label>报文方向<select id="pathDir"><option value="syn">请求 SYN</option><option value="reply">回复 SYN+ACK</option></select></label>'),
 (175,"eni","改一个目的地址，出口会变吗",'<label>数据包<select id="eniCase"><option value="0">A 到 B · 同节点</option><option value="1">A 到 C · 跨节点</option><option value="2" selected>C 回 A · 入向</option><option value="3">A 到 CVM · 跨子网</option></select></label><label class="toggle"><input id="eniMissing" type="checkbox">移除 main 的 .21/32</label>'),
 (193,"gr","逐跳验证一条跨节点连接",'<label>云端路由状态<select id="grFault"><option value="normal">去程和回程都正常</option><option value="dst">缺少到节点 B 的前缀</option><option value="src">缺少返回节点 A 的前缀</option><option value="stale">去程仍指向旧节点 .19</option></select></label>')]:
    cap={"path":"单后端，无额外 SNAT。对比客户端视角与节点视角。","eni":"沿用第 175 页的教学规则，观察节点 A 的查表顺序。","gr":"假设服务正常、策略允许且没有备用路由。"}[addr]
    after(num0,'<div class="walk kflow"><h4 id="'+addr+'Lab">'+title+'</h4><p>'+cap+'</p><div class="settings '+('single' if addr=='gr' else '')+'">'+sel+'</div><div id="'+addr+'Result" aria-live="polite"></div></div>')
template=(P/'template.html').read_text()
template=re.sub(r'ICON\((\w+)\)',lambda m:ic(m.group(1)),template)
params=dict(NAME=name,CONTENTS=contents,NAV=nav)
data=re.sub(r'\{\{(\w+)\}\}',lambda m:params[m.group(1)],template)
(P/'index.html').write_text(data,encoding='utf-8')
values={'info': sections,'keys':answers,'TCP_DATA':json.loads((P/'tcp.json').read_text()),
        'SAMPLE_FRAMES':json.loads((P/'frames.json').read_text())}
text='// Auto-generated by build.py. Edit the courses or JSON data in src/.\n'
for key,value in values.items():
    text+='const '+key+' = '+json.dumps(value,ensure_ascii=False,indent=2)+';\n'
(P/'data.js').write_text(text,encoding='utf-8')
print('Created index.html and data.js:',len(sections),'pages',imgCt,'illustrations')

import kmeta as km,re
from catalog import bounds,where,mapping,num
import fitz,io,shutil,ipaddress
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject as N, TextStringObject as S, ArrayObject,BooleanObject
from docx import Document
from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageChops
P=Path(__file__).resolve().parent
original=P/'full/linux-network-01-20.pdf'
book=fitz.open(original)
assert len(book)==227
ex=book[133].find_tables().tables[0]
targets=ex.extract()[1:]
solutions=book[137].find_tables().tables[0].extract()[1:]
assert len(solutions)==len(targets)==7
assert [x[0] for x in solutions]==[x[0] for x in targets]
candidates=[(ipaddress.ip_network(d),m,i,g) for d,m,i,g in [
('0.0.0.0/0',100,'eth0','192.168.1.1'),('0.0.0.0/0',200,'eth1','10.0.0.1'),
('192.168.1.0/24',0,'eth0',''),('10.0.0.0/24',0,'eth1',''),
('172.16.0.0/12',50,'eth1','10.0.0.1'),('172.16.0.0/16',100,'eth0','192.168.1.2'),
('172.16.10.0/24',500,'eth1','10.0.0.2'),('172.16.10.100/32',1000,'eth0','192.168.1.3')]]
for dest,net,iface,ip in solutions:
    match=max((r for r in candidates if ipaddress.ip_address(dest) in r[0]),key=lambda r:(r[0].prefixlen,-r[1]))
    assert (str(match[0]),match[2],match[3] or dest)==(net,iface,ip)
print('Seven answers independently checked')
out=io.BytesIO()
c=Canvas(out,pagesize=(612,792))
fields={}
for i,row in enumerate(ex.rows[1:],1):
    for j,cell in enumerate(row.cells[1:],1):
        x0,y0,x1,y1=cell
        field=['prefix','interface','nexthop'][j-1]
        name='route_%02d_%s'%(i,field)
        fields[name]=solutions[i-1][j]
        c.acroForm.textfield(name=name,tooltip=targets[i-1][0]+' '+['命中前缀','出口接口','下一跳 IP'][j-1],
            x=x0+3,y=792-y1+4,width=x1-x0-6,height=y1-y0-8,
            fillColor=HexColor('#FFFFFF' if i%2 else '#F3F7F9'),textColor=HexColor('#005D5B'),
            borderWidth=0,forceBorder=False,fontName='Courier',fontSize=10.5,maxlen=[19,10,15][j-1])
c.showPage();c.save()
out.seek(0)
formDoc=PdfReader(out)
src=fitz.open(original)
nav=[[1,'学习导读',1],[1,'上册目录',2]]
groups={3:'第一阶段  Linux 网络基础',35:'第二阶段  传输层与应用层',55:'第三阶段  Netfilter 与防火墙',125:'附录 A  网络内核参数',133:'分章练习',137:'参考答案',141:'上册实验与资料',144:'下册目录',145:'第四阶段  虚拟网络与多出口路由',154:'第五阶段  容器与集群网络',206:'第六阶段  性能分析与故障排查',220:'进阶练习',223:'进阶答案',226:'下册实验与资料'}
for line in (P/'sections.txt').read_text().splitlines()[2:]:
    i,s,t=line.split('|')
    i=int(i)
    if i in groups: nav.append([1,groups[i],i])
    if i==158:
        nav.append([2,'第十七章  Kubernetes 网络',158])
        continue
    if 159<=i<=205:
        j=km.parent(i)
        if i in km.starts:
            if j in km.groups:nav.append([3,km.groups[j],i])
            nav.append([4,t,i])
        for x in src[i-1].get_text().splitlines():
            if re.match(r'^17[.]\d+[.]\d+\s+',x):nav.append([5,x,i])
        continue
    if where(i)[0] and where(i)[1]==1:
        nav.append([2,' '.join(s.split()),i])
    if 42<=i<=48:
        nav.append([4,t,i])
        continue
    if i!=144:nav.append([3 if where(i)[0] else 2,t,i])
assert len([row for row in nav if row[0]==3])==146
assert len([r for r in nav if r[0]==5])==141,len([r for r in nav if r[0]==5])
src.set_toc(nav,collapse=2)
src.save(P/'nav.pdf')
master=PdfWriter(clone_from=P/'nav.pdf')
form=formDoc.root_object['/AcroForm'].clone(master,ignore_fields=['/P'])
master.root_object[N('/AcroForm')]=form.indirect_reference
master.root_object[N('/Lang')]=S('zh-CN')
form[N('/NeedAppearances')]=BooleanObject(False)
targetpage=master.pages[133]
targetpage[N('/Annots')]=ArrayObject()
for fd in form['/Fields']:
    f=fd.get_object()
    f[N('/P')]=targetpage.indirect_reference
    targetpage['/Annots'].append(fd)
assert len(targetpage['/Annots'])==21
master.add_metadata({'/Title':'Linux 网络原理与实战','/Subject':'第一至二十章  网络基础、防火墙、虚拟网络、集群与性能诊断','/Author':'Linux 网络原理与实战'})
cp=P/'linux-network-01-20.pdf'
master.write(cp)
f=PdfReader(cp)
assert len(f.get_fields())==21 and all(not g.get('/V') for g in f.get_fields().values())
assert all(g.get_object().get('/AP') and g.get_object().get('/Subtype')=='/Widget' for g in f.pages[133]['/Annots'])
test=PdfWriter(clone_from=cp);test.update_page_form_field_values(test.pages[133],fields,auto_regenerate=False)
test.write(P/'tested.pdf')
assert {k:v['/V'] for k,v in PdfReader(P/'tested.pdf').get_fields().items()}==fields
sample=fitz.open(P/'tested.pdf')
sample[133].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(P/'test-fill.png')
pdf=fitz.open(cp)
assert len(pdf)==227
assert [x['page']+1 for x in sorted(pdf[1].get_links(),key=lambda i:i['from'].y0)]==[x[0] for x in bounds[:13]]+[125,133,137,141,143,144]
assert len(pdf[142].get_links())==16 and len(pdf[226].get_links())==17
advanced=[145,150,154,158,206,211,215,220,223,226,227]
assert sorted(x['page']+1 for x in pdf[143].get_links())==advanced
assert len(pdf.get_toc())>=15 and len(list(pdf[133].widgets()))==21
for i in range(227):
    assert pdf[i].get_text()==book[i].get_text()
    assert '\ufffd' not in pdf[i].get_text()
    pix=pdf[i].get_pixmap(matrix=fitz.Matrix(1,1))
    prev=book[i].get_pixmap(matrix=fitz.Matrix(1,1))
    if i!=133:assert prev.samples==pix.samples
    else:
        p1=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        p2=Image.frombytes('RGB',(pix.width,pix.height),prev.samples)
        dif=ImageChops.difference(p1,p2);print('Form overlay region',dif.getbbox(),'max delta',dif.getextrema())
print('Form values, links, visuals, bookmarks and text checked')
doc=P/'linux-network-01-20.docx'
v=Document(doc)
assert len(v.inline_shapes)==62
assert ZipFile(doc).testzip() is None
print('DOCX tables',len(v.tables),'pictures',len(v.inline_shapes))
for i,k in enumerate(pdf):
    label=k.get_text()
    assert str(i+1) in label
    if num(i+1) and i!=157:assert num(i+1) in label[:220],(i,label[:166])
    assert len(k.get_text())>90,(i,k.get_text()[:136])
advance=fitz.open()
advance.insert_pdf(src,from_page=143,to_page=226,links=True)
advance.set_toc([[depth,t,i-143] for depth,t,i in nav if i>=144],collapse=2)
advance.set_page_labels([dict(startpage=0,prefix='',style='D',firstpagenum=144)])
advance.set_metadata({'title':'Linux 网络进阶与实战  第十四至二十章','author':'Linux 网络原理与实战'})
file=P/'linux-network-14-20.pdf'
advance.save(file,garbage=4,deflate=True)
a=fitz.open(file)
assert len(a)==84 and len(a[-1].get_links())==17
assert a[0].get_label()=='144' and a[-1].get_label()=='227'
assert sorted(x['page']+144 for x in a[0].get_links())==advanced
for i in range(84):
    assert a[i].get_text()==pdf[i+143].get_text()
    assert a[i].get_pixmap().samples==pdf[i+143].get_pixmap().samples
print('Validated both tables of contents, page labels and full/part visual parity')

unit=fitz.open()
unit.insert_pdf(src,from_page=157,to_page=204,links=True)
unit.set_toc([[dep-2,t,i-157] for dep,t,i in nav if dep>=3 and 159<=i<=205],collapse=2)
unit.set_page_labels([dict(startpage=0,prefix='',style='D',firstpagenum=158)])
unit.set_metadata({'title':'第十七章  Kubernetes 网络学习指南','author':'Linux 网络原理与实战'})
for pg in unit:
    raw=pg.read_contents()
    pg.clean_contents()
    unit.update_stream(pg.get_contents()[0],raw)
unit.save('linux-network-kubernetes.pdf',garbage=4,deflate=True)
u=fitz.open('linux-network-kubernetes.pdf')
assert len(u)==48 and sorted(l['page']+158 for l in u[0].get_links())==km.starts
assert len(u.get_toc())==168 and u[-1].get_label()=='205'
for j,pg in enumerate(u):
    other=pdf[j+157]
    assert pg.get_text()==other.get_text()
    assert pg.read_contents()==other.read_contents()
    assert len(pg.get_links())==len(other.get_links())
    a1,b1=[p.get_pixmap() for p in (pg,other)]
    a2,b2=[Image.frombytes('RGB',(im.width,im.height),im.samples) for im in (a1,b1)]
    # Pruning unused transparent XObjects can change raster rounding.
    assert max(x[1] for x in ImageChops.difference(a2,b2).getextrema())<=3

print('Ch17 48 pages, 23 TOC links verified')
ch=fitz.open()
ch.insert_pdf(src,from_page=11,to_page=30)
toc=[[1,t,i-11] for level,t,i in nav if 12<=i<=31 and level==3]
assert len(toc)==20
ch.set_toc(toc,collapse=1)
ch.set_page_labels([dict(startpage=0,prefix='',style='D',firstpagenum=12)])
ch.set_metadata({'title':'第三章  路由与转发','subject':'Linux 网络原理与实战  选路、逐跳抓包与回程诊断','author':'Linux 网络原理与实战'})
chapterfile=P/'linux-network-routing.pdf'
ch.save(chapterfile,garbage=4,deflate=True)
c=fitz.open(chapterfile)
assert len(c.get_toc())==20 and len(c)==20 and c[0].get_label()=='12' and c[-1].get_label()=='31'
for i in range(20):
    assert c[i].get_pixmap().samples==pdf[i+11].get_pixmap().samples
print('Chapter PDF matches pp. 12–31')

part=fitz.open()
part.insert_pdf(src,from_page=54,to_page=131)
toc=[[level-1,t,i-54] for level,t,i in nav if 55<=i<=124 and level>=2]
toc += [[level,t,i-54] for level,t,i in nav if 125<=i<=132]
assert len(toc)==84
part.set_toc(toc,collapse=1)
part.set_page_labels([dict(startpage=0,prefix='',style='D',firstpagenum=55)])
part.set_metadata({'title':'第三阶段  Netfilter 与防火墙  第九至十三章及附录 A','author':'Linux 网络原理与实战'})
part.save('linux-network-netfilter.pdf',garbage=4,deflate=True)
phase=fitz.open('linux-network-netfilter.pdf')
assert len(phase)==78 and phase[0].get_label()=='55' and phase[-1].get_label()=='132'
assert len(phase.get_toc())==84
for j,p in enumerate(phase):
    assert p.get_pixmap().samples==pdf[j+54].get_pixmap().samples
print('Third stage pages and 84 bookmarks verified')

# Standalone reading copy of the two new units with the full book's page labels.
comp=fitz.open()
comp.insert_pdf(src,from_page=40,to_page=47)
comp.insert_pdf(src,from_page=124,to_page=131)
tc=[[level-2,t,i-40] for level,t,i in nav if 41<=i<=48]
tc += [[level,t,i-116] for level,t,i in nav if 125<=i<=132]
comp.set_toc(tc,collapse=2)
comp.set_page_labels([dict(startpage=0,prefix='',style='D',firstpagenum=41),dict(startpage=8,prefix='',style='D',firstpagenum=125)])
comp.set_metadata({'title':'TCP 攻击与内核防护  附录 A 网络内核参数','author':'Linux 网络原理与实战'})
# Release shared images used elsewhere in the full book.
for pg in comp:
    raw=pg.read_contents()
    pg.clean_contents()
    comp.update_stream(pg.get_contents()[0],raw)
comp.save('linux-network-tcp-sysctl.pdf',garbage=4,deflate=True)
ct=fitz.open('linux-network-tcp-sysctl.pdf')
assert len(ct)==16 and len(ct.get_toc())==17 and ct[8].get_label()=='125'
for n,k in enumerate([*range(40,48),*range(124,132)]):
    assert ct[n].get_text()==pdf[k].get_text()
    assert ct[n].read_contents()==pdf[k].read_contents()
    imgs=[p.get_pixmap() for p in (ct[n],pdf[k])]
    b1,b2=[Image.frombytes('RGB',(im.width,im.height),im.samples) for im in imgs]
    assert max(v[1] for v in ImageChops.difference(b1,b2).getextrema())<=3
assert len(ct[-1].get_links())==8
print('TCP and sysctl: 16 pages and 17 bookmarks verified')

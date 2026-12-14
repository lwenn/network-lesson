from catalog import where,num
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL,WD_TAB_ALIGNMENT as TAB
from docx.enum.table import WD_TABLE_ALIGNMENT as TL, WD_CELL_VERTICAL_ALIGNMENT as VA
from docx.enum.style import WD_STYLE_TYPE
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET
import re
D=Document()
P=Path(__file__).resolve().parent
DEST=P/'linux-network-01-20.docx'
sec=D.sections[0]; sec.page_width=Pt(612);sec.page_height=Pt(792)
sec.top_margin=Pt(47);sec.bottom_margin=Pt(45)
sec.left_margin=Pt(51);sec.right_margin=Pt(51)
sec.header_distance=Pt(18);sec.footer_distance=Pt(22)
black='000000';ink='182D38';navy='193F56';teal='006966';gray='455F6B';wh='FFFFFF'
cn='Noto Sans CJK SC';latin='Liberation Sans';mono='Liberation Mono'
def o(tag,**atts):
    e=OxmlElement('w:'+tag)
    for k,v in atts.items():e.set(qn('w:'+k),str(v))
    return e
def face(r,size=11,bold=False,color=ink,font=latin):
    r.font.name=font;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string(color);r.font.bold=bold
    r.font.italic=False
    pr=r._element.get_or_add_rPr()
    fs=pr.find(qn('w:rFonts'))
    for k in list(fs.attrib.keys()):
        if 'theme' in k.lower():fs.attrib.pop(k)
    fs.set(qn('w:eastAsia'),cn)
    pr.append(o('lang',val='en-US',eastAsia='zh-CN'))
    return r
def fmt(p,pre=0,post=5.6,lh=18.5,keep=False,align=AL.LEFT):
    pp=p.paragraph_format;pp.line_spacing=Pt(lh);pp.space_before=Pt(pre); pp.space_after=Pt(post)
    pp.keep_together=True;pp.keep_with_next=keep;pp.widow_control=True
    p.alignment=align
    pr=p._p.get_or_add_pPr()
    pr.append(o('snapToGrid',val=0));pr.append(o('autoSpaceDE',val=0));pr.append(o('autoSpaceDN',val=0))
    return p
def put(p,s,siz=11,b=False,c=ink,f=latin):
    for t in re.split(r'(@[^@]+@|\*\*[^*]+\*\*)',s):
        if not t:continue
        code=t.startswith('@') and t.endswith('@')
        em=t.startswith('**') and t.endswith('**')
        if code:t=t[1:-1]
        if em:t=t[2:-2]
        face(p.add_run(t),siz if not code else siz-.6,b or em,c if not code else teal,f if not code else mono)
    return p
for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Subtitle','Footer']:
    st=D.styles[name]
    h=name.startswith('Heading') or name=='Title'
    face(st,11,h,black if h else ink)
    for el in list(st.element.iter()):
        if el.tag in (qn('w:pBdr'),qn('w:spacing'),qn('w:contextualSpacing'),qn('w:ind')):
            el.getparent().remove(el)
    st.paragraph_format.space_before=Pt(0);st.paragraph_format.space_after=Pt(0)
for name in ['Sample code','Chapter label','Description','Contents link']:
    st=D.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH);st.base_style=D.styles['Normal']
D.core_properties.title='Linux 网络原理与实战'
D.core_properties.subject='第一至二十章  从网络基础到容器网络与性能排障'
D.core_properties.author='Linux 网络原理与实战'
D.core_properties.keywords='Linux, ARP, CIDR, ip route, NUD, tcpdump, Netfilter, TCP, iptables, nftables, NAT, VLAN, VXLAN, Kubernetes, XDP'
def field(p,k):
    r=face(p.add_run(),9,True,navy)
    r._r.append(o('fldChar',fldCharType='begin'))
    x=o('instrText');x.set(qn('xml:space'),'preserve');x.text=' '+k+' '
    r._r.append(x);r._r.append(o('fldChar',fldCharType='separate'))
    t=o('t');t.text='1';r._r.append(t);r._r.append(o('fldChar',fldCharType='end'))
sec.footer.paragraphs[0].style=D.styles['Normal']
foot=fmt(sec.footer.paragraphs[0],0,0,14)
foot.paragraph_format.tab_stops.add_tab_stop(Pt(509),TAB.RIGHT)
put(foot,'Linux 网络原理与实战     /     第一至二十章',9,False,gray)
foot.add_run('\t');field(foot,'PAGE');put(foot,'   /   ',9,False,gray);field(foot,'NUMPAGES')
pages=[]
def anchor(p,n):
    p._p.insert(1,o('bookmarkStart',id=n,name='part'+str(n)))
    p._p.append(o('bookmarkEnd',id=n))
def page(label,title):
    n=len(pages)+1
    ch,part=where(n)
    if ch:
        title=re.sub(r'^\d+(\.\d+)+( (练习|答案))?　','',title)
        if n==30:title='诊断练习　从选路推到报文'
        if n==31:title='答案　用证据检查每一步推断'
        title=(num(n)+'　' if n!=158 else '')+title
    if 125<=n<=132:title=num(n)+'　'+title
    pages.append((label,title))
    if ch:
        ch=next(i+1 for i,(f,l) in enumerate(bounds) if f<=n<=l)
        label=stages[0 if ch<=4 else 1 if ch<=8 else 2 if ch<=13 else 3 if ch<=15 else 4 if ch<=17 else 5].split('  ')[0]+'     /     '+label
    if n>1:
        tag=fmt(D.add_paragraph(style='Chapter label'),0,3,15,True);tag.paragraph_format.page_break_before=True
        if ch and (part==1 and ch!=17 or n==158):tag._p.get_or_add_pPr().append(o('outlineLvl',val=0))
        put(tag,label,10,True,black)
    t=fmt(D.add_paragraph(style='Title' if n==1 else 'Heading 2' if ch else 'Heading 1'),0,9,42 if n==1 else 32,True)
    if 42<=n<=48 or 126<=n<=132:
        t.style=D.styles['Heading 2']
        if n<50:t._p.get_or_add_pPr().append(o('outlineLvl',val=2))
    if n==125: t.style=D.styles['Heading 1']
    put(t,title,27 if n==1 else 18.8 if len(title)>=24 else 20,True,black)
    anchor(t,n)
def h(s):
    p=fmt(D.add_paragraph(style='Heading 3'),10,4,22,True);put(p,s,13.5,True,black)
def body(s,pre=0,post=5.5,lead=False):
    a=fmt(D.add_paragraph(),pre,post,19 if lead else 18.5)
    return put(a,s,11.5 if lead else 11,False,ink)
def small(s,pre=4,post=4):
    p=fmt(D.add_paragraph(style='Description'),pre,post,15.6);put(p,s,9.8,False,gray);return p
def lines(s,sz=10.3,pre=3,post=6):
    p=fmt(D.add_paragraph(style='Sample code'),pre,post,13.5 if len(pages)==141 else 14.2 if len(pages)==142 else 14.9 if len(pages)>=55 or 12<=len(pages)<=31 else 15.7);p.paragraph_format.left_indent=Pt(8)
    face(p.add_run(s),sz,False,teal,mono)
def graphic(name,alt):
    p=D.add_paragraph();p.alignment=AL.CENTER
    fmt(p,5,7,14,False,AL.CENTER);p.paragraph_format.line_spacing=1.0
    p.alignment=AL.LEFT
    p.paragraph_format.left_indent=Pt(0)
    shape=p.add_run().add_picture(str(P/(name+'.png')),width=Pt(496))
    shape._inline.docPr.set('descr',alt);shape._inline.docPr.set('title',alt[:32])
def linkrow(num,t,pg):
    p=fmt(D.add_paragraph(style='Contents link'),1,0,20 if len(pages)==2 else 21)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(507),TAB.RIGHT)
    el=o('hyperlink',anchor='part'+str(num),history='1')
    for text,b,c in [(t,False,teal),('\t'+pg,True,navy)]:
        r=face(p.add_run(text),10.5,b,c);el.append(r._r)
    p._p.append(el)
def table(cols,rows,w,center=(),monos=(),sz=10.15,ht=15.2,py=4,tint=False,pad=6):
    assert abs(sum(w)-510)<.1, (cols,w)
    tb=D.add_table(rows=0,cols=len(cols));tb.alignment=TL.CENTER;tb.autofit=False
    for i,v in enumerate(w):tb.columns[i].width=Pt(v)
    pr=tb._tbl.tblPr
    for tag in ['tblBorders','tblCellMar']: 
        for child in pr.findall(qn('w:'+tag)):pr.remove(child)
    borders=o('tblBorders')
    for side in ('top','bottom','left','right','insideH','insideV'):borders.append(o(side,val='single',sz=5,color='D9D9D9'))
    pr.append(borders)
    margin=o('tblCellMar')
    for side,v in zip(['top','bottom','left','right'],[py,py,pad,pad]):margin.append(o(side,w=round(v*20),type='dxa'))
    pr.append(margin)
    for i,vs in enumerate([cols]+rows):
        row=tb.add_row();tr=row._tr.get_or_add_trPr();tr.append(o('cantSplit'))
        if i==0:tr.append(o('tblHeader',val='true'))
        assert len(vs)==len(cols)
        for j,cell in enumerate(row.cells):
            cell.width=Pt(w[j]);cell.vertical_alignment=VA.CENTER
            cp=cell._tc.get_or_add_tcPr()
            cp.append(o('shd',fill=('DBEAF1' if tint else navy) if i==0 else ('FFFFFF' if i%2 else 'F3F7F9')))
            p=fmt(cell.paragraphs[0],0,0,ht,False,AL.CENTER if j in center else AL.LEFT)
            cellmono=(j in monos and i>0)
            col=(black if tint else wh) if i==0 else (navy if cellmono else ink)
            put(p,vs[j],sz-.35 if cellmono else sz,i==0,col,mono if cellmono else latin)
    return tb
def q(code,question):
    name=fmt(D.add_paragraph(),4,3.3,18)
    put(name,code+'   ',10.5,True,teal)
    put(name,question,11)
def finish():
    D.save(DEST)
    (P/'sections.txt').write_text('\n'.join(str(i)+'|'+a+'|'+b for i,(a,b) in enumerate(pages,1)))
    print(len(pages),DEST)

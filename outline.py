"""Render the chapter planning notes as an offline, linked outline."""
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
def build_outline():
    blocks=(ROOT/'STAGE2.md').read_text(encoding='utf-8').strip().split('\n\n')
    html=[]
    section=0
    for block in blocks[3:]:
        if block.startswith('## '):
            if section: html.append('</section>')
            section+=1
            name=escape(block[3:])
            html.append(f'<section id="unit{section}"><h2>{name}</h2>')
        elif block.startswith('|'):
            rows=[[escape(t.strip()) for t in row.strip('|').split('|')] for row in block.splitlines()]
            for row in rows[2:]:
                key=row[0]
                found=re.match(r'(\d+)\.(\d+) ',key)
                link=''
                if found and (int(found[2])<=3 or key.startswith('6.4 ')):
                    label='阅读专题' if key.startswith('6.4 ') else '现有讲义'
                    link=f'<a href="../index.html#s{found[1]}-{found[2]}">{label} →</a>'
                html.append('<article><div class="rowhead"><h3>'+key+'</h3>'+link+'</div><dl>')
                for head,value in zip(rows[0][1:],row[1:]):
                    if head=='具体补讲内容':
                        value=re.sub(r'(?:^|(?<=。))([5-7]\.\d+\.\d+) ',r'<br><b>\1</b> ',value).removeprefix('<br>')
                    html.append(f'<dt>{head}</dt><dd>{value}</dd>')
                html.append('</dl></article>')
        else:
            html.append('<p>'+escape(block).replace('**配套练习**','<strong>配套练习</strong>')+'</p>')
    html.append('</section>')
    fields={'details':'\n'.join(html),'intro':escape(blocks[1]),'scope':escape(blocks[2])}
    page=(ROOT/'src/outline.html').read_text(encoding='utf-8')
    for key,value in fields.items():page=page.replace('{{'+key+'}}',value)
    return page

if __name__=='__main__':
    (ROOT/'site/assets/stage2.html').write_text(build_outline(),encoding='utf-8')

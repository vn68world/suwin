"""Extract the supplied article DOCX files into a read-only JSON content model.
The source DOCX files are never modified.
Run with a Python environment that has python-docx installed.
"""
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
from html import escape
import json, re
from link_utils import clean_tracking_links
from quote_styles import is_quote_style

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'article'
OUT = ROOT / 'work' / 'article_content.json'
FILES = {
    'sunwin.docx': 'index.html', 'game-bai.docx': 'game-bai.html',
    'no-hu.docx': 'no-hu.html', 'ban-ca.docx': 'ban-ca.html',
    'tai-xiu.docx': 'tai-xiu.html', 'xoc-dia.docx': 'xoc-dia.html',
    'huong-dan.docx': 'huong-dan.html', 'gioi-thieu.docx': 'gioi-thieu.html',
    'lien-he.docx': 'lien-he.html', 'chinh-sach-bao-mat.docx': 'chinh-sach-bao-mat.html',
    'choi-co-trach-nhiem.docx': 'choi-co-trach-nhiem.html',
    'tai-sunwin.docx': 'tai-sunwin.html',
    'tien-len-mien-nam.docx': 'tien-len-mien-nam.html',
    'bai-lieng.docx': 'bai-lieng.html',
    'dieu-khoan-dieu-kien.docx': 'dieu-khoan-dieu-kien.html',
}


def plain_paragraph(p):
    return ''.join(t.text or '' for t in p._p.iter(qn('w:t')))


def paragraph_html(p, doc):
    out=[]
    for child in p._p:
        if child.tag == qn('w:r'):
            text=[]
            for node in child:
                if node.tag == qn('w:t'): text.append(escape(node.text or ''))
                elif node.tag == qn('w:tab'): text.append('&#9;')
                elif node.tag in (qn('w:br'), qn('w:cr')): text.append('<br>')
            value=''.join(text)
            if not value: continue
            rpr=child.find(qn('w:rPr'))
            if rpr is not None:
                if rpr.find(qn('w:b')) is not None: value=f'<strong>{value}</strong>'
                if rpr.find(qn('w:i')) is not None: value=f'<em>{value}</em>'
                if rpr.find(qn('w:u')) is not None: value=f'<u>{value}</u>'
            out.append(value)
        elif child.tag == qn('w:hyperlink'):
            rid=child.get(qn('r:id'))
            href=doc.part.rels[rid].target_ref if rid and rid in doc.part.rels else ''
            value=''.join((t.text or '') for t in child.iter(qn('w:t')))
            if href.startswith('https://sunwingame.co.com/'):
                path=href[len('https://sunwingame.co.com/'):].strip('/')
                href='https://sunwingame.co.com/' + path if path else 'https://sunwingame.co.com/'
            if value:
                v=escape(value)
                out.append(f'<a href="{escape(href, quote=True)}">{v}</a>' if href else v)
    html=''.join(out) or escape(p.text or '')
    # Word may split a single visible hyperlink into adjacent hyperlink runs,
    # including a whitespace-only run. Keep one useful anchor in the HTML.
    html=re.sub(
        r'<a href="([^"]+)">(\s*)</a><a href="\1">',
        lambda match: match.group(2)+f'<a href="{match.group(1)}">',
        html,
    )
    return clean_tracking_links(html)


def paragraph_indent(p):
    ppr=p._p.find(qn('w:pPr'))
    ind=ppr.find(qn('w:ind')) if ppr is not None else None
    if ind is None: return {}
    result={}
    for name in ('left','right','firstLine','hanging'):
        value=ind.get(qn('w:'+name))
        if value is not None:
            # Word stores indentation in twips; convert to CSS pixels at 96 dpi.
            result[name]=round(int(value)*96/1440,2)
    return result


def num_info(p):
    np=p._p.find('.//' + qn('w:numPr'))
    if np is None: return None
    ilvl=np.find(qn('w:ilvl')); numid=np.find(qn('w:numId'))
    if numid is None: return None
    return {'numId':numid.get(qn('w:val')), 'level':int(ilvl.get(qn('w:val'),'0')) if ilvl is not None else 0}


def list_kind_map(doc):
    abstract={}
    numbering=doc.part.numbering_part.element
    for a in numbering.findall(qn('w:abstractNum')):
        aid=a.get(qn('w:abstractNumId'))
        for lvl in a.findall(qn('w:lvl')):
            ilvl=lvl.get(qn('w:ilvl'),'0')
            fmt=lvl.find(qn('w:numFmt'))
            abstract[(aid,ilvl)]=fmt.get(qn('w:val')) if fmt is not None else 'bullet'
    nums={}
    for n in numbering.findall(qn('w:num')):
        nid=n.get(qn('w:numId')); aid=n.find(qn('w:abstractNumId'))
        if aid is not None: nums[nid]=aid.get(qn('w:val'))
    return {(nid,level):('ol' if abstract.get((nums.get(nid),str(level))) in {'decimal','upperRoman','lowerRoman','upperLetter','lowerLetter'} else 'ul') for nid in nums for level in range(9)}


def get_meta(doc):
    paras=doc.paragraphs
    def after(prefix):
        for i,p in enumerate(paras[:-1]):
            if p.text.strip().lower().startswith(prefix.lower()):
                return paras[i+1].text.strip()
        return ''
    return {'title':after('3、title'), 'description':after('4、description')}


def image_specs(doc):
    # Read only the pre-正文 SEO/image planning section.
    nodes=[]
    for child in doc.element.body.iterchildren():
        if child.tag==qn('w:p'):
            p=Paragraph(child,doc); t=p.text.strip()
            if '正文' in t and '----' in t: break
            nodes.append(('p',p,t))
        elif child.tag==qn('w:tbl'):
            nodes.append(('tbl',Table(child,doc),''))
    entries=[]; current=None; pending=None
    def finish():
        if not current: return
        if current.get('src'):
            current.setdefault('alt',current.get('title') or current['src'].removesuffix('.webp').replace('-',' '))
            current.setdefault('title',current.get('alt') or current['src'])
            current.setdefault('subject',current.get('title') or current['src'])
            entries.append(current.copy())
    def clean(value):
        return re.sub(r'\s*[（(]\s*\d+\s*字符\s*[）)]\s*$', '', value.strip(), flags=re.I)
    for typ,obj,text in nodes:
        marker = typ=='p' and re.match(r'图片\s*[1-9一二三四五六七八九]',text)
        if marker:
            finish(); current={'caption':text, 'anchor':'h1'}; pending=None; continue
        if current is None: continue
        if typ=='p':
            m=re.search(r'建议位置\s*[:：]\s*(.*)',text)
            if m:
                val=m.group(1)
                target=re.search(r'[【\[]([^】\]]+)[】\]]',val)
                if target: current['anchor']=target.group(1).strip()
                continue
            m=re.search(r'([\w-]+\.webp)',text,re.I)
            if m: current['src']=m.group(1)
            m=re.match(r'\s*(ALT|Title|TITLE|Alt|主题|图片主题|圖片主题|图片名称|文件名|文件名称|名称)(?:[（(][^）)]*[）)])?\s*[：:]?\s*(.*)',text,re.I)
            if m:
                key=m.group(1).lower(); val=clean(m.group(2))
                field='alt' if key=='alt' else 'title' if key=='title' else 'subject' if '主题' in key else 'src'
                if val:
                    if field=='src':
                        found=re.search(r'([\w-]+\.webp)',val,re.I)
                        if found: current[field]=found.group(1)
                    else: current[field]=val
                    pending=None
                else: pending=field
            elif pending and text:
                val=clean(text)
                if pending=='src':
                    found=re.search(r'([\w-]+\.webp)',val,re.I)
                    if found: current['src']=found.group(1)
                else: current[pending]=val
                pending=None
        else:
            for row in obj.rows:
                cells=[c.text.strip().replace('\n',' ') for c in row.cells]
                if len(cells)<2: continue
                key,val=cells[0].strip().lower(),cells[1].strip()
                if re.search(r'图片名称|文件名|文件名称|名称',key):
                    m=re.search(r'([\w-]+\.webp)',val,re.I)
                    if m: current['src']=m.group(1)
                elif key=='alt': current['alt']=clean(val)
                elif key=='title': current['title']=clean(val)
                elif '主题' in key: current['subject']=clean(val)
    finish()
    # The source gives one generic location for both later homepage images; map them to the matching H2 topics.
    for item in entries:
        if item.get('src') == 'sunwin-icann-domain-lookup.webp': item['anchor']='Cách Kiểm Tra Tên Miền Và Đơn Vị Quản Lý Website SUNWIN'
        elif item.get('src') == 'sunwin-apk-security-warning.webp': item['anchor']='Gặp File Tự Xưng Là SUNWIN APK Thì Nên Làm Gì?'
    return entries


def body_blocks(doc):
    blocks=[]; started=False; listmap=list_kind_map(doc)
    for child in doc.element.body.iterchildren():
        if child.tag==qn('w:p'):
            p=Paragraph(child,doc); text=p.text.strip()
            if not started:
                if '正文' in text and '----' in text: started=True
                continue
            if not text and not child.xpath('.//w:drawing'): continue
            style=p.style.name if p.style else 'Normal'
            tag='h1' if style=='Heading 1' else 'h2' if style=='Heading 2' else 'h3' if style=='Heading 3' else 'p'
            ni=num_info(p)
            item={'type':'list' if ni else 'paragraph','tag':tag,'html':paragraph_html(p,doc),'text':p.text}
            indent=paragraph_indent(p)
            if ni:
                item.update(ni, listTag=listmap.get((ni['numId'],ni['level']),'ul'))
            # Indentation alone does not identify a quotation in Word.
            elif tag=='p' and is_quote_style(style):
                item.update(type='quote',tag='blockquote')
            elif p.alignment is not None:
                item['align']=str(p.alignment).split('.')[-1].lower()
            if indent and item['type']!='quote': item['indent']=indent
            blocks.append(item)
        elif started and child.tag==qn('w:tbl'):
            t=Table(child,doc); rows=[]
            for row in t.rows:
                rows.append([[{'html':paragraph_html(p,doc),'text':p.text} for p in c.paragraphs] for c in row.cells])
            blocks.append({'type':'table','rows':rows})
    return blocks


def extract(path, page):
    doc=Document(path)
    return {'source':path.name,'page':page,**get_meta(doc),'images':image_specs(doc),'blocks':body_blocks(doc)}

articles={}
for source,page in FILES.items():
    f=SOURCE/source
    if not f.exists(): raise FileNotFoundError(f)
    articles[page]=extract(f,page)
OUT.write_text(json.dumps(articles,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Wrote {len(articles)} article models to {OUT}')

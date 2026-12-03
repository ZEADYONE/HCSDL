"""Read Word paragraphs, tables AND editable OMML without changing the source."""
from pathlib import Path
import hashlib
import json
import re
from zipfile import ZipFile
import xml.etree.ElementTree as E
from PIL import Image,ImageOps,ImageDraw

OUT=Path(__file__).resolve().parents[1]
SOURCE=Path('C:/Users/ZEADYONE/Downloads/btl-nhom-18 (1).docx')
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
def local(e): return e.tag.rsplit('}',1)[-1]
def val(e,default=''):
    return default if e is None else e.get('{'+NS['m']+'}val',default)
def math(e):
    if e is None:return ''
    tag=local(e)
    if tag.endswith('Pr'):return ''
    child=lambda name: math(e.find('m:'+name,NS))
    if tag=='t':return e.text or ''
    if tag=='f':return '('+child('num')+')/('+child('den')+')'
    if tag=='sSub':return child('e')+'_{'+child('sub')+'}'
    if tag=='sSup':return child('e')+'^{'+child('sup')+'}'
    if tag=='sSubSup':return child('e')+'_{'+child('sub')+'}^{'+child('sup')+'}'
    if tag=='rad':return ('root['+child('deg')+']' if child('deg') else 'sqrt')+'('+child('e')+')'
    if tag=='nary':
        op=val(e.find('m:naryPr/m:chr',NS),'∑')
        return op+'_{'+child('sub')+'}^{'+child('sup')+'}('+child('e')+')'
    if tag=='d':return val(e.find('m:dPr/m:begChr',NS),'(')+''.join(math(c) for c in e if local(c)!='dPr')+val(e.find('m:dPr/m:endChr',NS),')')
    if tag in ('limLow','limUpp'):return child('e')+('_{' if tag=='limLow' else '^{')+child('lim')+'}'
    if tag=='bar':return 'bar('+child('e')+')'
    if tag=='acc':return 'accent('+child('e')+')'
    if tag=='m':return '['+'; '.join(math(c) for c in e if local(c)=='mr')+']'
    if tag=='mr':return ','.join(math(c) for c in e if local(c)=='e')
    if tag=='eqArr':return '; '.join(math(c) for c in e if local(c)=='e')
    return ''.join(math(c) for c in e)

def main():
    target=OUT/'source_word';target.mkdir(parents=True,exist_ok=True)
    equations=[];blocks=[];section='';lines=[]
    def inline(node,block_id):
        if node.tag=='{'+NS['m']+'}oMath':
            ident=f'EQ{len(equations)+1:03d}';linear=math(node)
            equations.append(dict(id=ident,block=block_id,section=section,linear=linear,omml=E.tostring(node,encoding='unicode')))
            return f' ⟦{ident}: {linear}⟧ '
        if node.tag=='{'+NS['w']+'}t':return node.text or ''
        if local(node) in ('tab','br'):return ' '
        return ''.join(inline(c,block_id) for c in node)
    with ZipFile(SOURCE) as archive:
        root=E.fromstring(archive.read('word/document.xml'))
        body=root.find('w:body',NS)
        for index,node in enumerate(body):
            ident=f'B{index+1:04d}'
            if local(node)=='p':
                text=inline(node,ident).strip()
                if not text:continue
                if re.match(r'^(CHƯƠNG|Chương|[12]\.\d)',text):section=text[:180]
                style=node.find('w:pPr/w:pStyle',NS)
                blocks.append(dict(id=ident,type='paragraph',section=section,text=text,
                    style=style.get('{'+NS['w']+'}val','') if style is not None else ''))
                lines.append(f'[{ident}] {text}\n')
            elif local(node)=='tbl':
                rows=[]
                for row in node.findall('w:tr',NS):
                    rows.append([' / '.join(inline(p,ident).strip() for p in cell.findall('w:p',NS)) for cell in row.findall('w:tc',NS)])
                blocks.append(dict(id=ident,type='table',section=section,rows=rows))
                lines.append(f'[{ident}] TABLE\n'+'\n'.join(' | '.join(row) for row in rows)+'\n')
        media=[];thumbs=[];media_dir=target/'media';media_dir.mkdir(exist_ok=True)
        for name in archive.namelist():
            if not name.startswith('word/media/'):continue
            path=media_dir/Path(name).name;path.write_bytes(archive.read(name))
            record={'name':path.name,'bytes':path.stat().st_size}
            try:
                with Image.open(path) as im:
                    record.update(size=list(im.size),format=im.format)
                    thumb=ImageOps.contain(im.convert('RGB'),(240,170))
                    panel=Image.new('RGB',(260,200),'white');panel.paste(thumb,((260-thumb.width)//2,0))
                    ImageDraw.Draw(panel).text((6,177),path.name,fill='black');thumbs.append(panel)
            except Exception as exc:record['preview_error']=type(exc).__name__
            media.append(record)
        if thumbs:
            cols=4;sheet=Image.new('RGB',(cols*260,((len(thumbs)+cols-1)//cols)*200),'#dddddd')
            for i,panel in enumerate(thumbs):sheet.paste(panel,((i%cols)*260,(i//cols)*200))
            sheet.save(target/'media_contact_sheet.png')
        meta={'source':str(SOURCE),'sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'paragraphs':sum(b['type']=='paragraph' for b in blocks),'tables':sum(b['type']=='table' for b in blocks),
            'equations':len(equations),'media':media,
            'styles_xml':archive.read('word/styles.xml').decode('utf-8') if 'word/styles.xml' in archive.namelist() else ''}
    for name,value in [('blocks.json',blocks),('equations.json',equations),('audit.json',meta)]:
        (target/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    (target/'extracted.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({k:meta[k] for k in ('paragraphs','tables','equations')}))
    print('Media:',len(meta['media']))
if __name__=='__main__':main()

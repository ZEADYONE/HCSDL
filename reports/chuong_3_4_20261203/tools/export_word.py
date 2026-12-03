"""Export Markdown to Times New Roman DOCX with editable native OMML math."""
from pathlib import Path
import sys,re,json,zipfile
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT/'tools/vendor'))
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from lxml import etree as E
import latex2mathml.converter

M='http://schemas.openxmlformats.org/officeDocument/2006/math'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def el(tag,text=None,**attrs):
    n=E.Element('{'+M+'}'+tag)
    for k,v in attrs.items():n.set('{'+M+'}'+k,str(v))
    if text is not None:n.text=text
    return n


def run(text,plain=False):
    r=el('r')
    if plain:
        pr=el('rPr');pr.append(el('sty',val='p'));r.append(pr)
    t=el('t',text);t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');r.append(t)
    return r


def group(tag,nodes):
    g=el(tag)
    for n in nodes:g.append(n)
    return g


def convert(n):
    tag=E.QName(n).localname;ch=list(n)
    if tag in ['mi','mn','mo','mtext','ms']:return [run(''.join(n.itertext()),plain=tag in ['mn','mo','mtext'])]
    if tag=='mspace':return [run(' ')]
    if tag in ['math','mrow','mstyle','semantics','mpadded','mphantom']:
        return [q for c in ch if E.QName(c).localname!='annotation' for q in convert(c)]
    if tag=='mfrac':
        f=el('f');f.append(group('num',convert(ch[0])));f.append(group('den',convert(ch[1])));return [f]
    if tag in ['msup','msub','msubsup']:
        o=el({'msup':'sSup','msub':'sSub','msubsup':'sSubSup'}[tag]);o.append(group('e',convert(ch[0])))
        if tag in ['msub','msubsup']:o.append(group('sub',convert(ch[1])))
        if tag in ['msup','msubsup']:o.append(group('sup',convert(ch[2] if tag=='msubsup' else ch[1])))
        return [o]
    if tag in ['msqrt','mroot']:
        o=el('rad');pr=el('radPr')
        if tag=='msqrt':pr.append(el('degHide',val='1'))
        o.append(pr);o.append(group('deg',convert(ch[1]) if tag=='mroot' else []));o.append(group('e',convert(ch[0]) if tag=='mroot' else [v for c in ch for v in convert(c)]));return [o]
    if tag in ['munder','mover','munderover']:
        # Native lower/upper limits; these preserve ∑ and operator labels as editable math.
        base=convert(ch[0])
        if tag in ['munder','munderover']:
            lo=el('limLow');lo.append(group('e',base));lo.append(group('lim',convert(ch[1])));base=[lo]
        if tag in ['mover','munderover']:
            top=ch[2] if tag=='munderover' else ch[1]
            accent=''.join(top.itertext())
            if accent in ['^','ˆ','~','˜','¯','‾','→']:
                o=el('acc');pr=el('accPr');pr.append(el('chr',val={'^':'̂','ˆ':'̂','~':'̃','˜':'̃','¯':'̅','‾':'̅','→':'⃗'}[accent]));o.append(pr);o.append(group('e',base));base=[o]
            else:
                hi=el('limUpp');hi.append(group('e',base));hi.append(group('lim',convert(top)));base=[hi]
        return base
    if tag=='mfenced':
        o=el('d');pr=el('dPr');pr.append(el('begChr',val=n.get('open','(')));pr.append(el('endChr',val=n.get('close',')')));o.append(pr)
        for c in ch:o.append(group('e',convert(c)))
        return [o]
    if tag=='mtable':
        mat=el('m')
        for rr in ch:
            row=el('mr')
            for cc in rr:row.append(group('e',convert(cc)))
            mat.append(row)
        return [mat]
    if tag in ['mtr','mtd','menclose']:return [q for c in ch for q in convert(c)]
    raise ValueError('Unsupported MathML element: '+tag)


def math(latex):
    o=el('oMath')
    # Multiple related expressions share an equation ID but wrap into native rows.
    pieces=re.split(r',\\quad\s*',latex) if len(latex)>100 else [latex]
    if len(pieces)>1:
        arr=el('eqArr')
        for piece in pieces:
            xml=latex2mathml.converter.convert(piece)
            arr.append(group('e',convert(E.fromstring(xml.encode()))))
        o.append(arr)
    else:
        xml=latex2mathml.converter.convert(latex);o.extend(convert(E.fromstring(xml.encode())))
    for r in o.findall('.//{'+M+'}r'):
        pr=E.Element('{'+W+'}rPr');sz=E.SubElement(pr,'{'+W+'}sz');sz.set('{'+W+'}val','24')
        fonts=E.SubElement(pr,'{'+W+'}rFonts');fonts.set('{'+W+'}ascii','Cambria Math');fonts.set('{'+W+'}hAnsi','Cambria Math')
        r.insert(1 if len(r) and E.QName(r[0]).localname=='rPr' else 0,pr)
    return o


def text_runs(p,txt):
    for s in re.split(r'(`[^`]+`|\*\*[^*]+\*\*)',txt):
        if not s:continue
        bold=s.startswith('**');code=s.startswith('`');s=s[2:-2] if bold else s[1:-1] if code else s
        # Markdown links in body become readable labels; URLs remain in the Markdown original.
        s=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',s)
        r=p.add_run(s);r.bold=bold
        if code:r.font.size=Pt(10)
        r.font.name='Times New Roman';r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')


def main():
    d=Document();sec=d.sections[0];sec.page_height=Cm(29.7);sec.page_width=Cm(21);sec.top_margin=Cm(2);sec.bottom_margin=Cm(2);sec.left_margin=Cm(2.2);sec.right_margin=Cm(1.8)
    for name in ['Normal','Body Text','Title','Subtitle','Heading 1','Heading 2','Heading 3','Heading 4','Caption']:
        st=d.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0);st.font.size=Pt(13 if name in ['Normal','Body Text'] else 14)
        st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
    normal=d.styles['Normal'];normal.paragraph_format.line_spacing=1.25;normal.paragraph_format.space_after=Pt(6)
    for name in ['Heading 1','Heading 2','Heading 3','Heading 4']:
        d.styles[name].font.bold=True;d.styles[name].paragraph_format.space_before=Pt(12);d.styles[name].paragraph_format.keep_with_next=True
    d.styles['Heading 1'].font.size=Pt(16)
    d.core_properties.title='Chương 3–4: Triển khai và truy xuất ảnh chim CBIR'
    d.core_properties.subject='BIRD_CBIR_CLEAN — v10-224-exif — 224×224'
    d.core_properties.author='Nhóm thực hiện — bản đối chiếu mã nguồn và minh chứng'
    # Simple page number field, no automatic TOC claiming nonexistent pagination.
    footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    lines=(OUT/'BAO_CAO_CHUONG_3_4.md').read_text(encoding='utf-8').splitlines();i=0;eq_count=0;images=0;tables=0;math_errors=[]
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line=='$$':
            i+=1;parts=[]
            while i<len(lines) and lines[i].strip()!='$$':parts.append(lines[i]);i+=1
            latex=' '.join(parts);p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            try:
                o=math(latex);mp=el('oMathPara');mp.append(o);p._p.append(mp);eq_count+=1
            except Exception as exc:
                math_errors.append(dict(latex=latex,error=str(exc)));raise
            i+=1;continue
        if line.startswith('```'):
            i+=1
            while i<len(lines) and not lines[i].startswith('```'):
                p=d.add_paragraph();p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(0);r=p.add_run(lines[i]);r.font.name='Times New Roman';r.font.size=Pt(9);i+=1
            i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c) for c in row):rows.append(row)
                i+=1
            count=max(len(r) for r in rows);tab=d.add_table(rows=1,cols=count);tab.style='Table Grid';tab.autofit=True
            for ri,row in enumerate(rows):
                cells=tab.rows[0].cells if ri==0 else tab.add_row().cells
                for ci,value in enumerate(row):
                    p=cells[ci].paragraphs[0];p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2);p.paragraph_format.line_spacing=1
                    text_runs(p,value)
                    for run_ in p.runs:run_.font.size=Pt(9 if count>=7 else 10);run_.bold=run_.bold or ri==0
                # Keep a single table row together; repeat column headers on page break.
                trpr=tab.rows[ri]._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
                if ri==0:trpr.append(OxmlElement('w:tblHeader'))
            tables+=1;d.add_paragraph();continue
        m=re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)',line)
        if m:
            p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(OUT/m[2]),width=Cm(16.5));p.paragraph_format.keep_with_next=True
            cap=d.add_paragraph(m[1],style='Caption');cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
            for rr in cap.runs:rr.font.size=Pt(11);rr.italic=True
            images+=1;i+=1;continue
        m=re.match(r'^(#{1,4})\s+(.+)',line)
        if m:
            level=len(m[1]);p=d.add_paragraph(style='Heading '+str(level));text_runs(p,m[2]);
            if level==1 and m[2].startswith('CHƯƠNG 4'):p.paragraph_format.page_break_before=True
            i+=1;continue
        p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY;text_runs(p,line);i+=1
    dest=OUT/'BAO_CAO_CHUONG_3_4.docx';d.save(dest)
    with zipfile.ZipFile(dest) as z:
        root=E.fromstring(z.read('word/document.xml'));ns={'m':M,'w':W}
        counts=dict(equations=len(root.findall('.//m:oMath',ns)),fractions=len(root.findall('.//m:f',ns)),radicals=len(root.findall('.//m:rad',ns)),superscripts=len(root.findall('.//m:sSup',ns)),subscripts=len(root.findall('.//m:sSub',ns)),tables=len(root.findall('.//w:tbl',ns)),images=len([p for p in z.namelist() if p.startswith('word/media/')]))
        assert counts['equations']==eq_count==26
        assert counts['fractions']>0 and counts['subscripts']>0 and counts['radicals']>0
        assert z.testzip() is None
    audit=dict(file=str(dest),editable_omml=True,formula_count=eq_count,table_count=tables,figure_count=images,counts=counts,errors=math_errors,font='Times New Roman, 13pt body; black headings; Table Grid',photos='Giữ màu ảnh thật để không phá minh họa HSV; sơ đồ/biểu đồ và kiểu chữ đen trắng.',visual_pagination_review='Chưa render qua Microsoft Word; kiểm cấu trúc ZIP/XML và nội dung, không khẳng định đã duyệt mọi trang in.')
    (OUT/'evidence/docx_validation.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(audit,ensure_ascii=False))


if __name__=='__main__':main()

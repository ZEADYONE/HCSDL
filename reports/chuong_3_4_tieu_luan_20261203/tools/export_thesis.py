"""Academic DOCX: 13pt, justified prose, native editable mathematics, plain tables."""
from pathlib import Path
import sys,re,json,zipfile,importlib.util
OUT=Path(__file__).resolve().parents[1]
OLD=OUT.parent/'chuong_3_4_20261203'
sys.path.insert(0,str(OLD/'tools/vendor'))
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from lxml import etree as E
import latex2mathml.converter
from PIL import Image
spec=importlib.util.spec_from_file_location('previous_converter',OLD/'tools/export_word.py')
converter=importlib.util.module_from_spec(spec);spec.loader.exec_module(converter)
M=converter.M;W=converter.W
BASE='BAO_CAO_CHUONG_3_4_TIEU_LUAN'
FONT='Times New Roman';SIZE=13
original_convert=converter.convert


def enhanced_convert(node):
    tag=E.QName(node).localname;children=list(node)
    # Stretchy brackets (particularly the left brace of a piecewise definition).
    if tag=='mrow' and len(children)>=2 and E.QName(children[0]).localname=='mo' and children[0].get('fence')=='true':
        first=children[0];last=children[-1]
        closed=E.QName(last).localname=='mo' and last.get('form')=='postfix'
        content=children[1:-1] if closed else children[1:]
        obj=converter.el('d');pr=converter.el('dPr')
        pr.append(converter.el('begChr',val=''.join(first.itertext())))
        pr.append(converter.el('endChr',val=''.join(last.itertext()) if closed else ''))
        obj.append(pr);obj.append(converter.group('e',[v for child in content for v in enhanced_convert(child)]))
        return [obj]
    return original_convert(node)

converter.convert=enhanced_convert


def set_font(run,bold=None,italic=None):
    run.font.name=FONT;run.font.size=Pt(SIZE);run.font.color.rgb=RGBColor(0,0,0)
    fonts=run._element.get_or_add_rPr().rFonts
    for attr in ['ascii','hAnsi','eastAsia','cs']:fonts.set(qn('w:'+attr),FONT)
    if bold is not None:run.bold=bold
    if italic is not None:run.italic=italic


def write_text(p,txt,bold=False):
    txt=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',txt)
    for piece in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)',txt):
        if not piece:continue
        strong=piece.startswith('**');code=piece.startswith('`')
        value=piece[2:-2] if strong else piece[1:-1] if code else piece
        # Typeset mathematical subscripts without corrupting database identifiers.
        pat=r'\b([abcfhdWHCPSqδμσηφρℓθ]|p95)_([A-Za-z0-9δ]+)(?![A-Za-z0-9_])|\b([mηφμz])([0-9]{1,2})\b|\b([GIHM])([xy]|128)\b'
        pos=0
        for match in re.finditer(pat,value):
            if match.start()>pos:set_font(p.add_run(value[pos:match.start()]),bold or strong)
            base=match[1] or match[3] or match[5];sub=match[2] or match[4] or match[6]
            set_font(p.add_run(base),bold or strong)
            rr=p.add_run(sub);set_font(rr,bold or strong);rr.font.subscript=True
            pos=match.end()
        if pos<len(value):set_font(p.add_run(value[pos:]),bold or strong)


def equation_rows(latex):
    # Explicit row breaks used by the numeric examples. Preserve the matrix in cases.
    if r'\begin' in latex:
        if latex.startswith('q_A='):
            left,right=latex.split(r',\quad q_C=',1)
            return [left,r'q_C='+right]
        return [latex]
    rows=re.split(r'\\{2,}\s*',latex)
    result=[]
    for row in rows:
        row=row.strip()
        if not row:continue
        if len(row)>115 and r',\quad' in row:
            result.extend(re.split(r',\s*\\quad\s*',row))
        elif len(row)>125 and r'+\frac{1-b}{2}' in row:
            a,b=row.rsplit(r'+\frac{1-b}{2}',1)
            result.extend([a,r'+\frac{1-b}{2}'+b])
        elif len(row)>75 and row.startswith('d_S='):
            parts=row.rsplit(r'+0.18',1);result.extend([parts[0],'+0.18'+parts[1]])
        elif len(row)>75 and row.startswith('D=') and '+0.30' in row:
            parts=row.rsplit(r'+0.30',1);result.extend([parts[0],'+0.30'+parts[1]])
        else:result.append(row)
    return result


def native_math(latex):
    result=converter.el('oMath');rows=equation_rows(latex)
    if len(rows)>1:
        arr=converter.el('eqArr')
        pr=converter.el('eqArrPr');pr.append(converter.el('baseJc',val='center'));arr.append(pr)
        for row in rows:
            xml=latex2mathml.converter.convert(row)
            arr.append(converter.group('e',converter.convert(E.fromstring(xml.encode('utf-8')))))
        result.append(arr)
    else:
        xml=latex2mathml.converter.convert(rows[0])
        result.extend(converter.convert(E.fromstring(xml.encode('utf-8'))))
    for rr in result.findall('.//{'+M+'}r'):
        pr=E.Element('{'+W+'}rPr')
        fonts=E.SubElement(pr,'{'+W+'}rFonts')
        for key in ['ascii','hAnsi','eastAsia','cs']:fonts.set('{'+W+'}'+key,'Cambria Math')
        for key in ['sz','szCs']:
            sz=E.SubElement(pr,'{'+W+'}'+key);sz.set('{'+W+'}val',str(SIZE*2))
        color=E.SubElement(pr,'{'+W+'}color');color.set('{'+W+'}val','000000')
        rr.insert(1 if len(rr) and E.QName(rr[0]).localname=='rPr' else 0,pr)
    return result


def pformat(p,kind='body'):
    f=p.paragraph_format;f.widow_control=True
    f.space_after=Pt(6);f.space_before=Pt(0);f.line_spacing=1.25
    if kind=='body':
        p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY;f.first_line_indent=Cm(.8)
    elif kind=='table':
        f.line_spacing=1.05;f.space_after=Pt(3);f.space_before=Pt(3)
        p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    elif kind=='caption':
        p.alignment=WD_ALIGN_PARAGRAPH.CENTER;f.line_spacing=1.1;f.space_before=Pt(4);f.space_after=Pt(6)
    elif kind=='math':
        p.alignment=WD_ALIGN_PARAGRAPH.CENTER;f.line_spacing=1;f.space_before=Pt(4);f.space_after=Pt(4)


def borders(table,visible=True):
    pr=table._tbl.tblPr;bd=OxmlElement('w:tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:
        el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single' if visible else 'nil')
        el.set(qn('w:sz'),'4');el.set(qn('w:color'),'000000');bd.append(el)
    pr.append(bd)
    margins=OxmlElement('w:tblCellMar')
    for key,val in [('top',45),('left',65),('bottom',45),('right',65)]:
        e=OxmlElement('w:'+key);e.set(qn('w:w'),str(val));e.set(qn('w:type'),'dxa');margins.append(e)
    pr.append(margins)


def add_equation(d,latex,label):
    table=d.add_table(rows=1,cols=2);table.autofit=False;table.alignment=WD_TABLE_ALIGNMENT.CENTER
    table.columns[0].width=Cm(15.05);table.columns[1].width=Cm(1.45)
    borders(table,False)
    for j,cell in enumerate(table.rows[0].cells):
        cell.width=Cm([15.05,1.45][j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p=table.cell(0,0).paragraphs[0];pformat(p,'math')
    mp=converter.el('oMathPara');pr=converter.el('oMathParaPr');pr.append(converter.el('jc',val='center'));mp.append(pr);mp.append(native_math(latex));p._p.append(mp)
    p=table.cell(0,1).paragraphs[0];pformat(p,'math');p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;write_text(p,'('+label+')')
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    table_separator(d)


def table_separator(d):
    # Word otherwise merges consecutive tables, spreading headers into equations.
    p=d.add_paragraph();p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0)
    p.paragraph_format.line_spacing=Pt(2)


def add_data_table(d,rows):
    ncols=max(map(len,rows));table=d.add_table(rows=0,cols=ncols);table.autofit=False;table.alignment=WD_TABLE_ALIGNMENT.CENTER
    if ncols==5:widths=[4.1,3.1,3.1,3.1,3.1]
    elif ncols==4:widths=[4.5,4,4,4]
    elif ncols==3:widths=[4.2,4.0,8.3]
    else:widths=[16.5/ncols]*ncols
    # Numeric comparison tables need four equally readable numeric columns.
    if ncols==5 and 'Thành phần' in rows[0][0]:widths=[4.1,3.1,3.1,3.1,3.1]
    if ncols==5 and 'Hạng' in rows[0][0]:widths=[3.2,3.325,3.325,3.325,3.325]
    if ncols==5 and 'Vùng' in rows[0][0]:widths=[1.5,2.5,3.5,3.5,5.5]
    if ncols==5 and rows[0][0]=='i':widths=[1.0,3.7,3.7,3.7,4.4]
    for col,width in zip(table.columns,widths):col.width=Cm(width)
    borders(table,True)
    for ri,row in enumerate(rows):
        cells=table.add_row().cells
        for ci,cell in enumerate(cells):
            cell.width=Cm(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p=cell.paragraphs[0];pformat(p,'table');write_text(p,row[ci] if ci<len(row) else '',ri==0)
            if ri==0 or (len(rows)<=13 and ri<len(rows)-1):p.paragraph_format.keep_with_next=True
        trpr=table.rows[ri]._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
        if ri==0:trpr.append(OxmlElement('w:tblHeader'))
    table_separator(d)
    return table


def main():
    d=Document();sec=d.sections[0]
    sec.page_height=Cm(29.7);sec.page_width=Cm(21)
    sec.top_margin=Cm(2);sec.bottom_margin=Cm(2);sec.left_margin=Cm(2.5);sec.right_margin=Cm(2)
    sec.footer_distance=Cm(.8);sec.header_distance=Cm(.8)
    for st in d.styles:
        if not hasattr(st,'font'):continue
        st.font.name=FONT;st.font.size=Pt(SIZE);st.font.color.rgb=RGBColor(0,0,0)
        ff=st.element.get_or_add_rPr().rFonts
        for key in list(ff.attrib):
            if key.endswith('Theme'):del ff.attrib[key]
        for key in ['ascii','hAnsi','eastAsia','cs']:ff.set(qn('w:'+key),FONT)
    normal=d.styles['Normal'];normal.paragraph_format.line_spacing=1.25
    for name in ['Heading 1','Heading 2','Heading 3','Heading 4']:
        st=d.styles[name];st.font.bold=True;st.paragraph_format.keep_with_next=True
        st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(6)
    settings=d.settings.element
    mathpr=OxmlElement('m:mathPr');mf=OxmlElement('m:mathFont');mf.set(qn('m:val'),'Cambria Math');mathpr.append(mf);settings.append(mathpr)
    d.core_properties.title='Chương 3 và Chương 4 — Trích xuất, quản trị và tìm kiếm ảnh chim'
    d.core_properties.author='Nhóm thực hiện'
    d.core_properties.subject='Hệ cơ sở dữ liệu đa phương tiện — CBIR'
    footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE')
    rr=OxmlElement('w:r');pr=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'26');pr.append(sz)
    ff=OxmlElement('w:rFonts');ff.set(qn('w:ascii'),FONT);ff.set(qn('w:hAnsi'),FONT);pr.append(ff);rr.append(pr)
    tt=OxmlElement('w:t');tt.text='1';rr.append(tt);field.append(rr);footer._p.append(field)
    lines=(OUT/(BASE+'.md')).read_text(encoding='utf-8').splitlines()
    i=0;counts=dict(equations=0,data_tables=0,images=0,body_paragraphs=0);eq_info=[]
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line=='$$':
            i+=1;pieces=[]
            while i<len(lines) and lines[i].strip()!='$$':pieces.append(lines[i]);i+=1
            i+=1
            while i<len(lines) and not lines[i].strip():i+=1
            match=re.fullmatch(r'\((\d+\.\d+)\)',lines[i].strip());assert match,(i,lines[i])
            latex=' '.join(pieces);add_equation(d,latex,match[1]);eq_info.append(dict(label=match[1],rows=equation_rows(latex)))
            counts['equations']+=1;i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',x) for x in row):rows.append(row)
                i+=1
            add_data_table(d,rows);counts['data_tables']+=1;continue
        match=re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)',line)
        if match:
            imagepath=OUT/match[2]
            with Image.open(imagepath) as im:w,h=im.size
            width=min(16.5,20*w/h)
            p=d.add_paragraph();pformat(p,'caption');p.paragraph_format.keep_with_next=True
            p.add_run().add_picture(str(imagepath),width=Cm(width))
            p=d.add_paragraph(style='Caption');pformat(p,'caption');write_text(p,match[1])
            # Keep each query illustration and its short score table together.
            p.paragraph_format.keep_with_next='ket_qua_' in match[2]
            counts['images']+=1;i+=1;continue
        match=re.match(r'^(#{1,4})\s+(.+)',line)
        if match:
            level=len(match[1]);p=d.add_paragraph(style='Heading '+str(level));write_text(p,match[2],True)
            if level==1:
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                if match[2].startswith('CHƯƠNG 4'):p.paragraph_format.page_break_before=True
            i+=1;continue
        p=d.add_paragraph()
        if line.startswith('**Bảng '):
            pformat(p,'caption');p.paragraph_format.keep_with_next=True;write_text(p,line)
        elif re.fullmatch(r'\*\*.+\*\*',line):
            pformat(p);p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.keep_with_next=True;write_text(p,line)
        else:pformat(p);write_text(p,line);counts['body_paragraphs']+=1
        i+=1
    dest=OUT/(BASE+'.docx');d.save(dest)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        root=E.fromstring(z.read('word/document.xml'));ns={'w':W,'m':M}
        assert len(root.findall('.//m:oMath',ns))==counts['equations']==47
        sizes=sorted(set(x.get('{'+W+'}val') for x in root.findall('.//w:sz',ns)))
        assert sizes==['26'],sizes
        assert not root.findall('.//w:shd',ns)
        assert len(root.findall('.//m:f',ns))>20
        assert len(root.findall('.//m:rad',ns))>10
        counts['fractions']=len(root.findall('.//m:f',ns));counts['radicals']=len(root.findall('.//m:rad',ns))
    audit=dict(file=str(dest),font=FONT,size=SIZE,equation_font='Cambria Math 13pt',body_justified=True,
               a4=True,margins_cm=dict(left=2.5,right=2,top=2,bottom=2),counts=counts,equation_layout=eq_info,
               render_status='Awaiting real Word/PDF layout review')
    (OUT/'evidence/docx_validation.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in audit.items() if k!='equation_layout'},ensure_ascii=False))


if __name__=='__main__':main()

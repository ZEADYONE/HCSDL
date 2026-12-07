"""Render revised academic report with exact code excerpts, editable OMML and 13pt text."""
from pathlib import Path
import sys,re,json,zipfile,importlib.util
OUT=Path(__file__).resolve().parents[1];PREV=OUT.parent/'chuong_3_4_tieu_luan_20261203'
spec=importlib.util.spec_from_file_location('academic_export',PREV/'tools/export_thesis.py')
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from lxml import etree as X
from PIL import Image
BASE='BAO_CAO_CHUONG_3_4_KHAC_PHUC';W=e.W;M=e.M
DEST_BASE=sys.argv[sys.argv.index('--output-base')+1] if '--output-base' in sys.argv else BASE
CHECK_DIR=sys.argv[sys.argv.index('--check-dir')+1] if '--check-dir' in sys.argv else '_kiem_tra_sau_sua'
original_write=e.write_text

def write_text(p,txt,bold=False):
    # Code identifiers must remain literal: m00, _joint_hsv_histogram and array slices.
    for fragment in re.split(r'(`[^`]+`)',txt):
        if fragment.startswith('`') and fragment.endswith('`'):
            e.set_font(p.add_run(fragment[1:-1]),bold)
        else:original_write(p,fragment,bold)

e.write_text=write_text
original_pformat=e.pformat
def compact_pformat(p,kind='body'):
    original_pformat(p,kind)
    if kind=='body':
        p.paragraph_format.line_spacing=1.15
        p.paragraph_format.space_after=Pt(4)
e.pformat=compact_pformat

def add_code(d,lines):
    t=d.add_table(rows=1,cols=1);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False;t.columns[0].width=Cm(16.5)
    e.borders(t,True);cell=t.cell(0,0);cell.width=Cm(16.5)
    for i,line in enumerate(lines):
        p=cell.paragraphs[0] if i==0 else cell.add_paragraph()
        p.alignment=WD_ALIGN_PARAGRAPH.LEFT
        pf=p.paragraph_format;pf.space_after=Pt(0);pf.space_before=Pt(0);pf.line_spacing=1
        pf.left_indent=Cm(.12);pf.right_indent=Cm(.12);pf.keep_with_next=i<len(lines)-1
        e.set_font(p.add_run(line))
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    e.table_separator(d)

def add_table(d,rows):
    t=e.add_data_table(d,rows)
    if len(rows[0])==5 and rows[0][1]=='Q1 thô':widths=[1.2,3.8,3.8,3.8,3.9]
    elif len(rows[0])==6 and rows[0][0] in {'Nhãn nguồn','Loài'}:widths=[6.0,1.1,2.3,2.5,2.3,2.3]
    elif len(rows[0])==6 and rows[0][0]=='Cấu hình':widths=[4.0,1.4,2.7,2.8,2.8,2.8]
    elif len(rows[0])==6 and rows[0][0] in {'Cohort truy vấn','Tập truy vấn'}:widths=[4.5,1.4,2.6,2.8,2.6,2.6]
    elif len(rows[0])==4 and rows[0][0]=='Số công thức':widths=[2.1,4.1,5.1,5.2]
    elif len(rows[0])==6 and rows[0][0]=='Khoảng cách':widths=[4.0,2.5,2.5,2.5,2.5,2.5]
    elif len(rows[0])==5 and rows[0][0]=='Nhóm':widths=[1.5,7,1.3,3.3,3.4]
    elif len(rows[0])==3 and rows[0][0]=='Phạm vi':widths=[7,3.5,6]
    elif len(rows[0])==4 and rows[0][0]=='Công đoạn':widths=[4.2,2.1,3,7.2]
    elif len(rows[0])==3 and rows[0][0]=='Khối':widths=[3.5,6,7]
    elif len(rows[0])==4 and rows[0][0]=='Bộ đặc trưng':widths=[3.0,2.0,6.4,5.1]
    elif len(rows[0])==4 and rows[0][0]=='Khối':widths=[2.2,3.5,6.6,4.2]
    elif len(rows[0])==4 and rows[0][0]=='i':widths=[1.0,5.0,5.2,5.3]
    elif len(rows[0])==4 and rows[0][0]=='λ':widths=[2,2.5,6,6]
    else:return t
    for col,width in zip(t.columns,widths):col.width=Cm(width)
    for row in t.rows:
        for cell,width in zip(row.cells,widths):cell.width=Cm(width)
    return t

def new_document():
    d=Document();sec=d.sections[0]
    sec.page_height=Cm(29.7);sec.page_width=Cm(21);sec.left_margin=Cm(2.5);sec.right_margin=Cm(2)
    sec.top_margin=Cm(2);sec.bottom_margin=Cm(2);sec.footer_distance=Cm(.8);sec.header_distance=Cm(.8)
    for st in d.styles:
        if not hasattr(st,'font'):continue
        st.font.name='Times New Roman';st.font.size=Pt(13);st.font.color.rgb=RGBColor(0,0,0)
        ff=st.element.get_or_add_rPr().rFonts
        for key in list(ff.attrib):
            if key.endswith('Theme'):del ff.attrib[key]
        for key in ['ascii','hAnsi','eastAsia','cs']:ff.set(qn('w:'+key),'Times New Roman')
    d.styles['Normal'].paragraph_format.line_spacing=1.25
    for name in ['Heading 1','Heading 2','Heading 3','Heading 4']:
        st=d.styles[name];st.font.bold=True;st.paragraph_format.keep_with_next=True
        st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(6)
    mp=OxmlElement('m:mathPr');mf=OxmlElement('m:mathFont');mf.set(qn('m:val'),'Cambria Math');mp.append(mf);d.settings.element.append(mp)
    from docx.enum.style import WD_STYLE_TYPE
    for name in ['FigureCaption','TableCaption','ReportIndexTitle']:
        st=d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH);st.base_style=d.styles['Normal']
        st.font.name='Times New Roman';st.font.size=Pt(13)
        st.paragraph_format.keep_with_next=name!='FigureCaption'
    for level in range(1,5):
        name=f'TOC {level}'
        if name not in d.styles:d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
        st=d.styles[name];st.font.size=Pt(13);st.font.name='Times New Roman'
        st.paragraph_format.left_indent=Cm((level-1)*.4);st.paragraph_format.first_line_indent=Cm(0)
        st.paragraph_format.space_after=Pt(3);st.paragraph_format.line_spacing=1.1
    if 'Hyperlink' not in d.styles:d.styles.add_style('Hyperlink',WD_STYLE_TYPE.CHARACTER)
    d.styles['Hyperlink'].font.color.rgb=RGBColor(0,0,0);d.styles['Hyperlink'].font.underline=False
    d.core_properties.title='Chương 3–4 khắc phục — Hệ CSDL lưu trữ và tìm kiếm ảnh chim'
    d.core_properties.author='Nhóm thực hiện';d.core_properties.subject='Hệ cơ sở dữ liệu đa phương tiện — CBIR'
    p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE')
    r=OxmlElement('w:r');rp=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'26');rp.append(sz)
    ff=OxmlElement('w:rFonts');ff.set(qn('w:ascii'),'Times New Roman');ff.set(qn('w:hAnsi'),'Times New Roman');rp.append(ff);r.append(rp)
    tt=OxmlElement('w:t');tt.text='1';r.append(tt);fld.append(r);p._p.append(fld)
    return d

def front_matter(d):
    items=[('MỤC LỤC',r'TOC \o "1-4" \h \z \u'),
        ('DANH MỤC HÌNH VẼ',r'TOC \h \z \t "FigureCaption,1"'),
        ('DANH MỤC BẢNG BIỂU',r'TOC \h \z \t "TableCaption,1"')]
    for i,(title,instruction) in enumerate(items):
        p=d.add_paragraph(style='ReportIndexTitle');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(12)
        p.paragraph_format.page_break_before=i>0;e.set_font(p.add_run(title),True)
        p=d.add_paragraph();p.paragraph_format.first_line_indent=Cm(0)
        r=OxmlElement('w:r');begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');r.append(begin);p._p.append(r)
        r=OxmlElement('w:r');instr=OxmlElement('w:instrText');instr.set(qn('xml:space'),'preserve');instr.text=' '+instruction+' ';r.append(instr);p._p.append(r)
        r=OxmlElement('w:r');sep=OxmlElement('w:fldChar');sep.set(qn('w:fldCharType'),'separate');r.append(sep);p._p.append(r)
        e.set_font(p.add_run('Đang cập nhật danh mục bằng Microsoft Word.'))
        r=OxmlElement('w:r');end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');r.append(end);p._p.append(r)

def main():
    d=new_document();front_matter(d);lines=(OUT/(BASE+'.md')).read_text(encoding='utf-8').splitlines()
    i=0;counts=dict(equations=0,code_blocks=0,data_tables=0,figures=0);equation_rows=[]
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('```'):
            i+=1;code=[]
            while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
            add_code(d,code);counts['code_blocks']+=1;i+=1;continue
        if line=='$$':
            i+=1;latex=[]
            while i<len(lines) and lines[i].strip()!='$$':latex.append(lines[i]);i+=1
            i+=1
            while i<len(lines) and not lines[i].strip():i+=1
            match=re.fullmatch(r'\(([34]\.\d+)\)',lines[i].strip());assert match
            latex=' '.join(latex);e.add_equation(d,latex,match[1]);equation_rows.append(dict(label=match[1],rows=e.equation_rows(latex)))
            counts['equations']+=1;i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',v) for v in row):rows.append(row)
                i+=1
            add_table(d,rows);counts['data_tables']+=1;continue
        match=re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)',line)
        if match:
            path=(OUT/match[2]).resolve()
            with Image.open(path) as im:ww,hh=im.size
            p=d.add_paragraph();e.pformat(p,'caption');p.paragraph_format.keep_with_next=True
            max_height=21.5 if path.name.startswith('web_results_') else 20
            p.add_run().add_picture(str(path),width=Cm(min(16.5,max_height*ww/hh)))
            p=d.add_paragraph(style='FigureCaption');e.pformat(p,'caption');write_text(p,match[1]);p.paragraph_format.keep_with_next='ket_qua_' in match[2]
            counts['figures']+=1;i+=1;continue
        match=re.match(r'^(#{1,4})\s+(.+)',line)
        if match:
            p=d.add_paragraph(style='Heading '+str(len(match[1])));write_text(p,match[2],True)
            if len(match[1])==1:
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.page_break_before=True
            i+=1;continue
        p=d.add_paragraph()
        if line.startswith(('**Bảng ','**Đoạn mã ','**Đoạn SQL ')):
            if line.startswith('**Bảng '):p.style='TableCaption'
            e.pformat(p,'caption');p.paragraph_format.keep_with_next=True;write_text(p,line)
        elif re.fullmatch(r'\*\*.+\*\*',line):
            e.pformat(p);p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.keep_with_next=True;write_text(p,line)
        else:e.pformat(p);write_text(p,line)
        i+=1
    expected=json.loads((OUT/'evidence/composition.json').read_text(encoding='utf-8'))
    assert counts['equations']==expected['equations'] and counts['code_blocks']==expected['code_blocks'] and counts['figures']==expected['figures'] and counts['data_tables']==expected['tables'],counts
    dest=OUT/(DEST_BASE+'.docx');d.save(dest)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        root=X.fromstring(z.read('word/document.xml'));ns={'w':W,'m':M}
        assert len(root.findall('.//m:oMath',ns))==expected['equations']
        assert {n.get('{'+W+'}val') for n in root.findall('.//w:sz',ns)}=={'26'}
        assert not root.findall('.//w:shd',ns)
    audit=dict(font='Times New Roman',size_pt=13,equation_font='Cambria Math',a4=True,body_justified=True,counts=counts,equation_layout=equation_rows,render_status='Pending real Microsoft Word/PDF inspection')
    checks=OUT/CHECK_DIR;checks.mkdir(exist_ok=True)
    (checks/'docx_validation.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(file=str(dest),counts=counts),ensure_ascii=False))

if __name__=='__main__':main()

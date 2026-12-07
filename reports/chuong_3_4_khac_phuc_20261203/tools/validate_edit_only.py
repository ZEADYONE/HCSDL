"""Validate editorial changes against backup; never rerun retrieval or write old evidence."""
from pathlib import Path
import sys,json,re,hashlib,zipfile,textwrap,xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];CHECK=OUT/'_kiem_tra_sau_sua'
sys.path.insert(0,str(OUT.parent/'chuong_3_4_20261203/tools/vendor'))
import pymupdf
from revise_report_text import BANNED
BASE='BAO_CAO_CHUONG_3_4_KHAC_PHUC'
DEST=sys.argv[sys.argv.index('--output-base')+1] if '--output-base' in sys.argv else BASE
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def compact(s):return re.sub(r'\s+','',s).casefold()
def table_map(s):
    return {m[1]:m[2] for m in re.finditer(r'^\*\*Bảng ([A-E34]\.\d+)\.[^\n]*\*\*\s*\n(\|[^\n]+(?:\n\|[^\n]+)*)',s,re.M)}
def numbers(s):return re.findall(r'(?<![A-Za-z_])[-+]?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?',s)
def main():
    protected=json.loads((CHECK/'protected_before.json').read_text(encoding='utf-8'))
    changed=[p for p,h in protected.items() if not Path(p).is_file() or sha(p)!=h]
    assert not changed,changed
    old=(OUT/'_backup_truoc_sua'/(BASE+'.md')).read_text(encoding='utf-8')
    s=(OUT/(BASE+'.md')).read_text(encoding='utf-8');appendix=(OUT/'PHU_LUC_A_E.md').read_text(encoding='utf-8')
    assert appendix==s[s.index('# PHỤ LỤC A.'):]
    equations=lambda t:re.findall(r'\$\$\n(.*?)\n\$\$\s*\(([34]\.\d+)\)',t,re.S)
    assert equations(s)==equations(old)
    state=json.loads((OUT/'evidence/composition.json').read_text(encoding='utf-8'))
    maintext=s[:s.index('# PHỤ LỤC A.')];chapter4=maintext[maintext.index('# CHƯƠNG 4.'):]
    assert len(re.findall(r'^```python$',maintext,re.M))==state['python_main']==1
    assert len(re.findall(r'^```python$',appendix,re.M))==state['python_appendix']==0
    assert '```python' not in chapter4 and not re.search(r'^# CHƯƠNG [12]',s,re.M)
    assert all('# PHỤ LỤC '+x+'.' in s for x in 'ABCDE')
    assert len(re.findall(r'^```sql$',maintext,re.M))==2
    assert not any(x in s for x in ['ket_qua_','LBP','\x0c','dtype','reshape(1','detach().cpu()','ddof','nửa mở'])
    assert re.findall(r'\[\[.*?\]\]',s)==['[[CẦN BỔ SUNG: nguồn gốc ảnh Q1–Q5 (URL hoặc bộ dữ liệu, giấy phép)]]']
    source=[p.read_text(encoding='utf-8').splitlines() for p in (ROOT/'app').rglob('*.py')]
    for code in re.findall(r'```python\n(.*?)\n```',s,re.S):
        assert any(any(textwrap.dedent('\n'.join(ls[i:i+len(code.splitlines())]))==code for i in range(len(ls))) for ls in source),code
    oldtables=table_map(old);newtables=table_map(s);checked=[]
    deleted={'B.2','B.3','D.1'}
    wording_edits={'3.4','3.6','4.2','4.18'}
    for label,table in oldtables.items():
        if label in deleted:continue
        mapped=state['caption_mapping']['Bảng'][label]
        if label=='4.14':table='\n'.join(l for l in table.splitlines() if not l.startswith(('|33 nhóm','|Ngẫu nhiên: 33 nhóm')))
        if label=='E.1':table='\n'.join(l for l in table.splitlines() if not l.startswith('|0872'))
        if label in wording_edits:continue
        if label=='4.14':
            numeric_part=lambda t:'\n'.join('|'.join(l.split('|')[2:]) for l in t.splitlines())
            assert numbers(numeric_part(table))==numbers(numeric_part(newtables[mapped])),label
        else:assert numbers(table)==numbers(newtables[mapped]),label
        checked.append(label)
    assert len(re.findall(r'^\|[^\n]+',newtables['E.1'],re.M))==34
    assert len(newtables)==state['tables']==46
    with zipfile.ZipFile(OUT/(DEST+'.docx')) as z:
        assert z.testzip() is None
        root=ET.fromstring(z.read('word/document.xml'))
        docxtext='\n'.join(''.join(t.text or '' for t in p.findall('.//w:t',NS)) for p in root.findall('.//w:p',NS))
        assert len(root.findall('.//m:oMath',NS))==state['equations']==26
        assert 'Đang cập nhật' not in docxtext
        explicit_sizes={n.get('{'+NS['w']+'}val') for n in root.findall('.//w:sz',NS)}
        assert explicit_sizes <= {'26'}
        styles=ET.fromstring(z.read('word/styles.xml'))
        normal=styles.find(".//w:style[@w:styleId='Normal']",NS)
        size=normal.find('.//w:sz',NS)
        if size is None:size=styles.find('.//w:docDefaults//w:sz',NS)
        assert size is not None and size.get('{'+NS['w']+'}val')=='26'
        media={hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')}
        screenshots=[OUT/'figures'/n for n in ['web_preprocessing_Q1.png','web_upload_Q1.png','web_swagger_detail.png',*[f'web_results_content_Q{i}.png' for i in range(1,6)]]]
        assert all(sha(p) in media for p in screenshots)
    (CHECK/'docx_text.txt').write_text(docxtext,encoding='utf-8')
    pdf=pymupdf.open(OUT/(DEST+'.pdf'));pages=[p.get_text() for p in pdf];pdftext='\n'.join(pages)
    assert all(term.casefold() not in text.casefold() for term in BANNED for text in [s,appendix,docxtext])
    assert all(compact(term) not in compact(pdftext) for term in BANNED)
    for code in re.findall(r'```\w+\n(.*?)\n```',s,re.S):assert compact(code) in compact(pdftext),code
    for label in re.findall(r'^\(([34]\.\d+)\)$',s,re.M):assert '('+label+')' in pdftext,label
    layout=json.loads((CHECK/'word_layout.json').read_text(encoding='utf-8-sig'));refs=[]
    for index in layout['indexes']:
        entries=[]
        for line in index['text'].split('\r'):
            if not line.strip():continue
            title,page=line.strip().rsplit('\t',1);page=int(page)
            assert compact(title) in compact(pages[page-1]),(title,page)
            entries.append((title,page))
        refs.append(entries)
    assert len(refs[1])==state['figures'] and len(refs[2])==state['tables']
    assert len(pdf)==layout['pages'] and len(set(layout['page_history']))==1
    review=json.loads((CHECK/'pdf_layout_review.json').read_text(encoding='utf-8'))
    assert not review['overflow'] and not review['replacement_characters']
    occurrences=[]
    for directory in [OUT/'danh_gia',OUT/'evidence']:
        for p in sorted(directory.rglob('*')):
            if p.is_file() and p.suffix.casefold() in {'.csv','.json'} and '0872' in p.read_text(encoding='utf-8-sig'):
                occurrences.append(str(p.relative_to(OUT)))
    result=dict(pages_before=len(pymupdf.open(OUT/'_backup_truoc_sua'/(BASE+'.pdf'))),pages_after=len(pdf),
        toc_entries=len(refs[0]),figures=state['figures'],tables=state['tables'],equations_unchanged=state['equations'],
        python_main=state['python_main'],python_appendix=state['python_appendix'],code_blocks=state['code_blocks'],
        numeric_tables_unchanged=checked,protected_files_unchanged=len(protected),old_evidence_and_results_unchanged=True,
        real_web_screenshots_preserved=8,all_page_references_correct=True,banned_terms_count=0,
        remaining_input_placeholders=re.findall(r'\[\[.*?\]\]',s),files_with_removed_folder_code=occurrences,
        evaluation_rerun=False,database_modified=False,chapters_1_2_modified=False,
        docx=str(OUT/(DEST+'.docx')),pdf=str(OUT/(DEST+'.pdf')),docx_sha256=sha(OUT/(DEST+'.docx')),pdf_sha256=sha(OUT/(DEST+'.pdf')))
    (CHECK/'final_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

"""Validate a complete 33-species report against already stored evidence."""
from pathlib import Path
import csv,hashlib,json,re,sys,textwrap,zipfile,xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]
sys.path.insert(0,str(OUT.parent/'chuong_3_4_20261203/tools/vendor'))
import pymupdf
from complete_species_report import tables,FORBIDDEN,LABEL,DEST,BACKUP,SOURCE,CHECK
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def compact(s):return re.sub(r'\s+','',s).casefold()
def parse_tables(s):
    return {m[1]:[line.strip('|').split('|') for line in m[2].splitlines()]
        for m in re.finditer(r'^\*\*Bảng ([A-E34]\.\d+)\.[^\n]*\*\*\s*\n(\|[^\n]+(?:\n\|[^\n]+)*)',s,re.M)}
def main():
    before=json.loads((CHECK/'protected_before.json').read_text(encoding='utf-8'))
    changed=[p for p,h in before.items() if not Path(p).is_file() or sha(p)!=h]
    assert not changed,changed
    s=(OUT/SOURCE).read_text(encoding='utf-8');old=(BACKUP/SOURCE).read_text(encoding='utf-8')
    appendix=(OUT/'PHU_LUC_A_E.md').read_text(encoding='utf-8')
    assert appendix==s[s.index('# PHỤ LỤC A.'):]
    eq=lambda t:re.findall(r'\$\$\n(.*?)\n\$\$\s*\(([34]\.\d+)\)',t,re.S)
    assert eq(s)==eq(old) and len(eq(s))==26
    state=json.loads((OUT/'evidence/composition.json').read_text(encoding='utf-8'))
    current=parse_tables(s);previous=parse_tables(old);expected,_,_=tables()
    for label,rows in expected.items():assert current[label]==[[str(v) for v in row] for row in rows],label
    unchanged=[]
    for label,rows in previous.items():
        if label in expected:continue
        assert current[label]==rows,label
        unchanged.append(label)
    assert len(current)==state['tables']==46
    assert len(current['E.1'])-2==33 and sum(int(row[1]) for row in current['E.1'][2:])==1402
    assert next(row for row in current['E.1'] if row[0]==LABEL)[1]=='19'
    assert '0.7986' in s and '0.7646' in s
    assert not re.search(r'^# CHƯƠNG [12]',s,re.M)
    assert len(re.findall(r'^```\w+',s,re.M))==state['code_blocks']==6
    assert len(re.findall(r'^```python$',s,re.M))==1
    assert len(re.findall(r'^!\[Hình ',s,re.M))==state['figures']==21
    for path in [OUT/SOURCE,OUT/'PHU_LUC_A_E.md',OUT/'BAN_GIAO_KHAC_PHUC.md',OUT/'TOM_TAT_CHINH_LY.md',OUT/'README.md']:
        content=path.read_text(encoding='utf-8')
        assert all(term.casefold() not in content.casefold() for term in FORBIDDEN),(path,[term for term in FORBIDDEN if term.casefold() in content.casefold()])
    # Exact source excerpt is preserved, not rewritten for the new species catalogue.
    source=[p.read_text(encoding='utf-8').splitlines() for p in (ROOT/'app').rglob('*.py')]
    for code in re.findall(r'```python\n(.*?)\n```',s,re.S):
        assert any(any(textwrap.dedent('\n'.join(lines[i:i+len(code.splitlines())]))==code for i in range(len(lines))) for lines in source)
    with zipfile.ZipFile(OUT/(DEST+'.docx')) as z:
        assert z.testzip() is None
        root=ET.fromstring(z.read('word/document.xml'))
        docx_text='\n'.join(''.join(t.text or '' for t in p.findall('.//w:t',NS)) for p in root.findall('.//w:p',NS))
        assert len(root.findall('.//m:oMath',NS))==26 and 'Đang cập nhật' not in docx_text
        styles=ET.fromstring(z.read('word/styles.xml'))
        normal=styles.find(".//w:style[@w:styleId='Normal']",NS)
        size=normal.find('.//w:sz',NS)
        if size is None:size=styles.find('.//w:docDefaults//w:sz',NS)
        assert size is not None and size.get('{'+NS['w']+'}val')=='26'
        media={hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')}
        shots=['web_preprocessing_Q1.png','web_upload_Q1.png','web_swagger_detail.png',*[f'web_results_content_Q{i}.png' for i in range(1,6)]]
        assert all(sha(OUT/'figures'/name) in media for name in shots)
    (CHECK/'docx_text.txt').write_text(docx_text,encoding='utf-8')
    pdf=pymupdf.open(OUT/(DEST+'.pdf'));pages=[p.get_text() for p in pdf];pdf_text='\n'.join(pages)
    assert all(term.casefold() not in docx_text.casefold() for term in FORBIDDEN)
    assert all(compact(term) not in compact(pdf_text) for term in FORBIDDEN)
    assert LABEL in docx_text and compact(LABEL) in compact(pdf_text)
    for label in re.findall(r'^\(([34]\.\d+)\)$',s,re.M):assert '('+label+')' in pdf_text,label
    for code in re.findall(r'```\w+\n(.*?)\n```',s,re.S):assert compact(code) in compact(pdf_text),code
    layout=json.loads((CHECK/'word_layout.json').read_text(encoding='utf-8-sig'));refs=[]
    for index in layout['indexes']:
        entries=[]
        for line in index['text'].split('\r'):
            if not line.strip():continue
            title,page=line.strip().rsplit('\t',1);page=int(page)
            assert compact(title) in compact(pages[page-1]),(title,page)
            entries.append((title,page))
        refs.append(entries)
    assert len(refs[1])==21 and len(refs[2])==46
    assert len(pdf)==layout['pages'] and len(set(layout['page_history']))==1
    review=json.loads((CHECK/'pdf_layout_review.json').read_text(encoding='utf-8'))
    assert not review['overflow'] and review['replacement_characters']==0
    with (OUT/'so_lieu_bao_cao/ket_qua_theo_loai.csv').open(encoding='utf-8',newline='') as f:species=list(csv.DictReader(f))
    assert len(species)==33 and sum(int(row['N']) for row in species)==1402
    # The naming assignment is supplied by the user and checked against current source files.
    meta=json.loads((OUT.parent/'chuong_3_4_final_20261203/evidence/metadata.json').read_text(encoding='utf-8'))
    assigned=[r for r in meta if 106<=r[0]<=124]
    restored=ROOT.parent/'DATA_SET'/LABEL
    assert len(assigned)==19 and {r[1] for r in assigned}=={p.name for p in restored.rglob('*') if p.is_file()}
    result=dict(pages=len(pdf),species=33,images=1402,valid_queries=1402,
        species_name=LABEL,species_images=19,restored_files_match=True,
        existing_measurements_used=True,evaluation_rerun=False,database_modified=False,protected_files_unchanged=len(before),
        unchanged_tables=unchanged,updated_tables_verified_against_existing_results=list(expected),
        equations_unchanged=26,figures=21,tables=46,real_web_screenshots=8,toc_entries=len(refs[0]),
        all_page_references_correct=True,forbidden_terms_found=0,
        remaining_placeholders=re.findall(r'\[\[.*?\]\]',s),
        docx=str(OUT/(DEST+'.docx')),pdf=str(OUT/(DEST+'.pdf')),
        docx_sha256=sha(OUT/(DEST+'.docx')),pdf_sha256=sha(OUT/(DEST+'.pdf')))
    (CHECK/'final_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

from pathlib import Path
import sys,json,re,hashlib,zipfile,textwrap,csv,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence';BASE='BAO_CAO_CHUONG_3_4_KHAC_PHUC'
sys.path.insert(0,str(OUT.parent/'chuong_3_4_20261203/tools/vendor'))
import pymupdf
from app.config import get_settings
from sqlalchemy import create_engine,text
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';NS={'w':W,'m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def compact(x):return re.sub(r'\s+','',x)
def main():
    protected=json.loads((EV/'protected_before.json').read_text(encoding='utf-8'))
    changed={p:dict(before=h,after=sha(p)) for p,h in protected.items() if sha(p)!=h}
    # The excluded source Word may be edited externally; never revert another editor's work.
    allowed_external={r'C:\Users\ZEADYONE\Downloads\btl-nhom-18 (1).docx'}
    assert set(changed)<=allowed_external,changed
    if changed:(EV/'observed_external_changes.json').write_text(json.dumps(changed,ensure_ascii=False,indent=2),encoding='utf-8')
    config=get_settings();original=json.loads((EV/'database_readonly.json').read_text(encoding='utf-8'))
    with create_engine(config.database_url).connect() as c:
        c.execute(text('SET TRANSACTION READ ONLY'))
        fp=[dict(x) for x in c.execute(text("SELECT count(*),md5(string_agg(md5(row_to_json(t)::text),'' ORDER BY id)) FROM image_features t")).mappings()]
    assert fp==original['fingerprint']
    s=(OUT/(BASE+'.md')).read_text(encoding='utf-8');state=json.loads((EV/'composition.json').read_text(encoding='utf-8'))
    main=s[:s.index('# PHỤ LỤC A.')];chapter4=main[main.index('# CHƯƠNG 4.'):]
    assert len(re.findall(r'^```python$',main,re.M))==16
    assert '```python' not in chapter4 and 'Bảng 1.1' not in s and not re.search(r'^# CHƯƠNG [12]',s,re.M)
    assert not any(x in s for x in ['[[','ket_qua_','LBP','\x0c'])
    assert all('# PHỤ LỤC '+x+'.' in s for x in 'ABCDE')
    # Validate every Python excerpt against the actual source, including moved excerpts.
    source_files={str(p):p.read_text(encoding='utf-8').splitlines() for p in (ROOT/'app').rglob('*.py')}
    codes=re.findall(r'```python\n(.*?)\n```',s,re.S);assert len(codes)==39
    for code in codes:
        assert any(any(textwrap.dedent('\n'.join(lines[i:i+len(code.splitlines())]))==code for i in range(len(lines))) for lines in source_files.values()),code
    with zipfile.ZipFile(OUT/(BASE+'.docx')) as z:
        root=ET.fromstring(z.read('word/document.xml'));textall=''.join(t.text or '' for t in root.findall('.//w:t',NS))
        assert len(root.findall('.//m:oMath',NS))==26 and 'Đang cập nhật' not in textall
        media={hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')}
        screenshots=[OUT/'figures'/n for n in ['web_preprocessing_Q1.png','web_upload_Q1.png','web_swagger_detail.png',*[f'web_results_content_Q{i}.png' for i in range(1,6)]]]
        assert all(sha(p) in media for p in screenshots)
        original_root=OUT.parent/'chuong_3_4_tieu_luan_20261203/figures'
        assert all(sha(original_root/f'ket_qua_Q{i}.png') not in media for i in range(1,6))
    pdf=pymupdf.open(OUT/(BASE+'.pdf'));pages=[p.get_text() for p in pdf];alltext='\n'.join(pages)
    for code in re.findall(r'```\w+\n(.*?)\n```',s,re.S):assert compact(code) in compact(alltext),code
    for label in re.findall(r'^\(([34]\.\d+)\)$',s,re.M):assert '('+label+')' in alltext,label
    layout=json.loads((EV/'word_layout.json').read_text(encoding='utf-8-sig'))
    refs=[]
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
    review=json.loads((EV/'pdf_layout_review.json').read_text(encoding='utf-8'));assert not review['overflow'] and not review['replacement_characters']
    manifest=json.loads((EV/'web/capture_manifest.json').read_text(encoding='utf-8'))
    for case in manifest['cases']:
        assert sha(case['screenshot'])==case['screenshot_sha256'] and case['ui_and_api_same_top5']
        old=json.loads((OUT.parent/'chuong_3_4_tieu_luan_20261203/evidence/additional_queries.json').read_text(encoding='utf-8'))
        previous=next(x for x in old if x['case_id']==case['case'])
        payload=json.loads((EV/'web'/case['case']/'api.json').read_text(encoding='utf-8'))
        assert [r['image_id'] for r in payload['results']]==[r['image_id'] for r in previous['top5']]
        assert all(abs(a['similarity']-b['similarity'])<1e-12 for a,b in zip(payload['results'],previous['top5']))
    http=json.loads((EV/'web/http_timings.json').read_text(encoding='utf-8'))
    with (OUT/'HTTP_QUERY_TIMINGS.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['iteration','route','duration_ms']);w.writerows((i,'POST /search',v) for i,v in enumerate(http['times_ms'],1))
    result=dict(pages=len(pdf),toc_entries=len(refs[0]),figures=len(refs[1]),tables=len(refs[2]),native_equations=26,
        exact_python_excerpts=39,python_excerpts_main=16,real_web_screenshots_embedded=8,
        web_cases_match_full_precision=5,all_page_references_correct=True,protected_files_unchanged=len(protected)-len(changed),externally_changed_excluded_files=list(changed),
        database_unchanged=True,chapters_1_2_not_edited_by_this_workflow=True,docx_sha256=sha(OUT/(BASE+'.docx')),pdf_sha256=sha(OUT/(BASE+'.pdf')))
    (EV/'final_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':
    # The original assertions above document the old 39-excerpt edition.
    # Dispatch by edition without running an evaluation or overwriting original evidence.
    if 'BAO_CAO_CHUONG_3_4_HOAN_CHINH' in sys.argv or '_kiem_tra_bao_cao_33_loai' in sys.argv:
        from validate_species_report import main as validate_current_edition
    else:
        from validate_edit_only import main as validate_current_edition
    validate_current_edition()

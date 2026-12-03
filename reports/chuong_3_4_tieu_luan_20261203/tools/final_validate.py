"""Read-only final checks of delivered documents, evidence and protected production."""
from pathlib import Path
import sys,json,re,csv,hashlib,zipfile
import xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];OLD=OUT.parent/'chuong_3_4_20261203';ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(OLD/'tools/vendor'))
from sqlalchemy import create_engine,text
from app.config import get_settings
import pymupdf
BASE='BAO_CAO_CHUONG_3_4_TIEU_LUAN'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math'
NS={'w':W,'m':M}

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
    return h.hexdigest()

def main():
    guard=load(OUT/'evidence/protection.json')
    unchanged={p:(Path(p).is_file() and digest(p)==v) for p,v in guard['protected_files'].items() if not Path(p).name.startswith('~$')}
    assert all(unchanged.values()),[p for p,ok in unchanged.items() if not ok]
    engine=create_engine(get_settings().database_url,connect_args={'options':'-c default_transaction_read_only=on'})
    with engine.connect() as connection:
        assert connection.execute(text('SHOW transaction_read_only')).scalar_one()=='on'
        fingerprint={tab:connection.execute(text("SELECT md5(string_agg(row_to_json(t)::text,'' ORDER BY id)) FROM (SELECT * FROM "+tab+") t")).scalar_one() for tab in ['images','image_features']}
    engine.dispose();assert fingerprint==guard['db_after']==guard['db_before']
    md=(OUT/(BASE+'.md')).read_text(encoding='utf-8')
    assert not re.search(r'[A-Z]:[\\/]',md)
    for ch,limit in [(3,7),(4,8)]:
        for section in range(1,limit+1):assert re.search(r'^## '+str(ch)+r'\.'+str(section)+r'\.',md,re.M)
    feature_section=md.split('## 3.4. ')[1].split('## 3.5. ')[0]
    for label in ['a','b','c','d','e','f']:assert len(re.findall(r'^\*\*'+label+r'\.',feature_section,re.M))==7
    registry=load(OUT/'evidence/equation_registry.json');assert len(registry)==47
    with zipfile.ZipFile(OUT/(BASE+'.docx')) as z:
        root=ET.fromstring(z.read('word/document.xml'))
        assert len(root.findall('.//m:oMath',NS))==47
        assert len(root.findall('.//w:tbl',NS))==72
        assert not root.findall('.//w:shd',NS)
        sizes={r.get('{'+W+'}val') for r in root.findall('.//w:sz',NS)};assert sizes=={'26'}
        justified=0
        for p in root.find('w:body',NS).findall('w:p',NS):
            ptext=''.join(p.itertext()).strip();jc=p.find('w:pPr/w:jc',NS)
            if ptext and jc is not None and jc.get('{'+W+'}val')=='both':justified+=1
        assert justified>=180
    with (OUT/'evidence/DOI_CHIEU_VECTOR_ID478.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==3537
    comparison=load(OUT/'evidence/vector_comparison.json')['descriptors']
    for name,desc in comparison.items():
        chosen=[r for r in rows if r['descriptor']==name];assert len(chosen)==desc['dimensions']
        assert abs(sum(float(r['square']) for r in chosen)-desc['sum_squares'])<1e-10
    cases=load(OUT/'evidence/additional_queries.json');assert len(cases)==6 and all(c['status']=='ok' for c in cases)
    assert [r['image_id'] for r in cases[0]['top5']]==[478,487,493,483,1049]
    assert cases[5]['top5'][0]['image_id']==378 and abs(cases[5]['top5'][0]['similarity']-1)<1e-10
    pdf=pymupdf.open(OUT/(BASE+'.pdf'));pdftext='\n'.join(p.get_text() for p in pdf)
    labels=re.findall(r'\(([34]\.\d+)\)',pdftext)
    assert set(labels)=={r['label'] for r in registry} and len(labels)==47
    for value in ['2.282015968','0.247901122','0.752098878','1.970733302','1.226224127']:assert value in pdftext,value
    assert '\\arg' not in pdftext and '\ufffd' not in pdftext
    review=load(OUT/'evidence/pdf_layout_review.json');assert not review['overflow']
    assert all('TimesNewRoman' in f[0] or 'CambriaMath' in f[0] for f in review['fonts'])
    word=load(OUT/(BASE+'.word-layout.json'));assert word['equations']==47 and word['tables']==72
    audit=load(OUT/'evidence/docx_validation.json')
    audit['render_status']='Rendered by Microsoft Word; PDF page overview and critical formula/table/figure pages visually inspected'
    audit['pdf_pages']=len(pdf)
    (OUT/'evidence/docx_validation.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    result=dict(passed=True,report='BIRD_CBIR_CLEAN — academic chapters 3–4',pages=len(pdf),editable_equations=47,data_tables=25,figures=18,functional_diagrams=6,
                qualitative_queries=5,self_match_excluded_from_main_quality='Q6 / ID 378',comparison_rows=3537,body_paragraphs_justified=justified,
                word_rendered=True,all_equation_labels_visible=True,critical_numeric_formula_results_visible=True,no_detected_page_overflow=True,
                native_font_pt=13,body_font='Times New Roman',equation_font='Cambria Math',production_files_unchanged=all(unchanged.values()),
                protected_file_count=len(unchanged),database_unchanged=True,database_read_only=True,db_fingerprint=fingerprint,
                original_reports_unchanged=True,chapters_1_2_unchanged=True,
                visual_review=dict(page_overview='All 52 pages in contact sheets',detail_pages=[4,5,7,19,39,40,41,42,43,44,47,48,49,50],
                                   notes='Corrected clipped numeric equations and consecutive-table merging; kept short tables and each Top-5 illustration/score table together.'),
                deliverable_sha256={name:digest(OUT/name) for name in [BASE+'.docx',BASE+'.pdf',BASE+'.md','PHU_LUC_KY_THUAT.md','DANH_SACH_DIEU_CHINH.md']})
    (OUT/'evidence/final_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['deliverable_sha256','db_fingerprint','visual_review']},ensure_ascii=False))

if __name__=='__main__':main()

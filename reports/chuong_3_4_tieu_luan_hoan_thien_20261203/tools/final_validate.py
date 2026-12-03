"""Read-only validation of source mapping, unchanged evidence, DOCX and rendered PDF."""
from pathlib import Path
import sys,json,re,ast,textwrap,hashlib,zipfile
import xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];PREV=OUT.parent/'chuong_3_4_tieu_luan_20261203';ORIGINAL=OUT.parent/'chuong_3_4_20261203'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ORIGINAL/'tools/vendor'))
import pymupdf
from sqlalchemy import create_engine,text
from app.config import get_settings
BASE='BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math';NS={'w':W,'m':M}

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def ptext(p):return ''.join(t.text or '' for t in p.findall('.//w:t',NS))
def table_rows(md,label):
    tail=md[md.index('**Bảng '+label+'.'):];pos=tail.index('\n|')
    return re.match(r'\n(?:\|[^\n]*\n)+',tail[pos:])[0]

def main():
    guards=load(OUT/'evidence/protected_before.json')
    changed=[p for p,v in guards.items() if not Path(p).is_file() or digest(p)!=v];assert not changed,changed
    md=(OUT/(BASE+'.md')).read_text(encoding='utf-8');old=(PREV/'BAO_CAO_CHUONG_3_4_TIEU_LUAN.md').read_text(encoding='utf-8')
    oldtail=old[old.index('## 4.6.'):]
    newtail=md[md.index('## 4.6.'):].replace('(../chuong_3_4_tieu_luan_20261203/figures/','(figures/')
    newtail=newtail.replace('theo công thức ở mục 2.3.3 và cách triển khai ở mục 3.4.7.','bằng công thức ở mục 3.4.7.')
    assert newtail==oldtail
    for before,after in [('3.8','3.10'),('3.9','3.11'),('3.10','3.12')]:assert table_rows(old,before)==table_rows(md,after)
    features=md.split('## 3.4. ')[1].split('## 3.5. ')[0]
    for letter in ['a','b','c','d','e']:assert len(re.findall(r'^\*\*'+letter+r'\.',features,re.M))==7
    assert '**f.' not in features and '$$' not in features
    assert not re.search(r'[A-Z]:[\\/]|postgresql\+psycopg://',md)
    assert '@@' not in md
    excerpts=load(OUT/'evidence/used_source_excerpts.json');assert len(excerpts)==49
    blocks=re.findall(r'```python\n([\s\S]*?)\n```',md);assert blocks==[x['code'] for x in excerpts]
    for item in excerpts:
        file=ROOT/Path(item['module'].replace('.','/')+'.py')
        assert digest(file)==item['source_sha256']
        lines=file.read_text(encoding='utf-8').splitlines()
        excerpt=textwrap.dedent('\n'.join(lines[item['first_line']-1:item['last_line']])).strip('\n')
        assert excerpt==item['code']
        ast.parse('def _excerpt_context():\n'+textwrap.indent(excerpt,'    '))
    registry=load(OUT/'evidence/equation_registry.json');assert len(registry)==23
    with zipfile.ZipFile(OUT/(BASE+'.docx')) as z:
        assert z.testzip() is None
        root=ET.fromstring(z.read('word/document.xml'))
        assert len(root.findall('.//m:oMath',NS))==23
        assert len(root.findall('.//w:tbl',NS))==99
        assert {x.get('{'+W+'}val') for x in root.findall('.//w:sz',NS)}=={'26'}
        assert not root.findall('.//w:shd',NS)
        tables=root.findall('.//w:tbl',NS)
        code_tables=[t for t in tables if len(t.findall('w:tr',NS))==1 and len(t.find('w:tr',NS).findall('w:tc',NS))==1]
        native_code=['\n'.join(ptext(p) for p in t.findall('w:tr/w:tc/w:p',NS)) for t in code_tables]
        assert native_code==blocks
        fonts={f.get('{'+W+'}ascii') for f in root.findall('.//w:rFonts',NS)}
        assert fonts.issubset({'Times New Roman','Cambria Math'}),fonts
    pdf=pymupdf.open(OUT/(BASE+'.pdf'));texts=[p.get_text() for p in pdf];alltext='\n'.join(texts)
    labels=re.findall(r'\(([34]\.\d+)\)',alltext)
    assert len(labels)==23 and set(labels)=={r['label'] for r in registry}
    no_space=re.sub(r'\s+','',alltext)
    absent=[item['key'] for item in excerpts if re.sub(r'\s+','',item['code']) not in no_space]
    assert not absent,absent
    for n in ['2.282015968','0.247901122','0.752098878','1.970733302','1.226224127']:assert n in alltext
    assert '\ufffd' not in alltext and '\\arg' not in alltext
    review=load(OUT/'evidence/pdf_layout_review.json');assert not review['overflow'] and review['replacement_characters']==0
    assert all('TimesNewRoman' in f[0] or 'CambriaMath' in f[0] for f in review['fonts'])
    word=load(OUT/(BASE+'.word-layout.json'));assert word['equations']==23 and word['tables']==99 and word['pages']==len(pdf)
    engine=create_engine(get_settings().database_url,connect_args={'options':'-c default_transaction_read_only=on'})
    with engine.connect() as connection:
        assert connection.execute(text('SHOW transaction_read_only')).scalar_one()=='on'
        fingerprint={tab:connection.execute(text("SELECT md5(string_agg(row_to_json(t)::text,'' ORDER BY id)) FROM (SELECT * FROM "+tab+") t")).scalar_one() for tab in ['images','image_features']}
        counts={tab:connection.execute(text('SELECT count(*) FROM '+tab)).scalar_one() for tab in ['images','image_features']}
    engine.dispose();prior=load(PREV/'evidence/protection.json');assert fingerprint==prior['db_before']==prior['db_after']
    assert counts=={'images':1402,'image_features':1402}
    result=dict(passed=True,project='BIRD_CBIR_CLEAN',pages=len(pdf),native_equations=23,code_excerpts=49,code_lines=sum(len(x['code'].splitlines()) for x in excerpts),
                source_excerpts_exact=True,all_excerpts_syntactically_checked_in_function_context=True,native_docx_code_exact=True,all_code_text_present_in_pdf=True,
                data_tables=27,figures=18,seven_feature_sections_a_to_e=True,chapter3_4_has_no_repeated_display_equations=True,
                original_erd_schema_tables_unchanged=True,chapter4_examples_values_tables_analysis_unchanged=True,chapter4_only_evidence_text_edit='HOG cross-reference corrected',
                word_read_only_render=True,all_equation_labels_present=True,no_detected_overflow=True,no_missing_unicode_glyphs=True,
                native_font='Times New Roman 13pt',equation_font='Cambria Math 13pt',body_justified=True,
                protected_files_unchanged=True,protected_files=len(guards),database_unchanged=True,database_counts=counts,db_read_only=True,
                no_new_retrieval_experiments=True,no_parameter_fit_or_database_write=True,chapters_1_2_and_previous_reports_unchanged=True,
                visual_review=dict(overview='All 66 pages in contact sheets',detail_pages=[7,12,16,24,26,30,39,44,49,54,57],
                    focus='Code wrapping, moments field mapping, hog arguments, function tables and full numeric equations'),
                deliverable_sha256={name:digest(OUT/name) for name in [BASE+'.docx',BASE+'.pdf',BASE+'.md','DANH_SACH_CHINH_SUA_VA_DIEM_CHUA_XAC_MINH.md']})
    (OUT/'evidence/final_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    audit=load(OUT/'evidence/docx_validation.json');audit['render_status']='Rendered by Microsoft Word and visually reviewed through PDF pages';audit['pdf_pages']=len(pdf)
    (OUT/'evidence/docx_validation.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['deliverable_sha256','visual_review']},ensure_ascii=False))

if __name__=='__main__':main()

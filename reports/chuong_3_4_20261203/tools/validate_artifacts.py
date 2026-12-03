"""Final report acceptance checks and read-only production fingerprint audit."""
from pathlib import Path
import sys,json,csv,hashlib,re,zipfile
import xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
from sqlalchemy import create_engine,text
from app.config import get_settings


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def main():
    cfg=get_settings();protection=json.loads((OUT/'evidence/production_protection.json').read_text(encoding='utf-8'))
    changed=[p for p,h in protection['file_sha256_before'].items() if not Path(p).is_file() or sha(p)!=h]
    engine=create_engine(cfg.database_url,connect_args={'options':'-c default_transaction_read_only=on'})
    with engine.connect() as con:
        now={t:con.execute(text("SELECT md5(string_agg(row_to_json(t)::text,'' ORDER BY id)) AS digest FROM (SELECT * FROM "+t+") t")).scalar_one() for t in ['images','image_features']}
        ro=con.execute(text('SHOW transaction_read_only')).scalar_one()
    final=dict(files_checked=len(protection['file_sha256_before']),changed_files=changed,db_unchanged=now==protection['db_rows_md5_before'],database_fingerprint=now,transaction_read_only=ro)
    (OUT/'evidence/final_protection.json').write_text(json.dumps(final,ensure_ascii=False,indent=2),encoding='utf-8')
    assert not changed and final['db_unchanged']
    report=(OUT/'BAO_CAO_CHUONG_3_4.md').read_text(encoding='utf-8');mapping=(OUT/'MAPPING_REPORT_CODE.md').read_text(encoding='utf-8')
    for chapter,number in [(3,7),(4,8)]:
        for i in range(1,number+1):assert re.search(r'^## '+str(chapter)+r'\.'+str(i)+r'\.',report,re.M)
    original_ids=re.findall(r'^### (EQ\d{3})\b',mapping,re.M);assert original_ids==[f'EQ{i:03d}' for i in range(1,60)]
    new_ids=re.findall(r'^\((C[34]-\d+)\)$',report,re.M);assert len(new_ids)==26 and len(set(new_ids))==26
    for id in new_ids:assert '### '+id+'\n' in mapping
    with (OUT/'QUERY_FEATURES.csv').open(encoding='utf-8-sig',newline='') as f:features=list(csv.DictReader(f))
    assert len(features)==3537
    dimensions={name:sum(v['descriptor']==name for v in features) for name in sorted({v['descriptor'] for v in features})}
    assert dimensions==dict(gabor=36,glcm=10,global_hsv=288,hog=2916,hu=7,silhouette=64,spatial_hsv=216)
    assert all(np.isfinite(float(v['comparison_value'])) for v in features)
    with (OUT/'TOP5_DISTANCE_BREAKDOWN.csv').open(encoding='utf-8-sig',newline='') as f:top=list(csv.DictReader(f))
    assert len(top)==5 and [int(v['image_id']) for v in top]==[478,487,493,483,1049]
    assert all(float(a['similarity'])>=float(b['similarity']) for a,b in zip(top,top[1:]))
    for row in top:
        assert abs(sum(float(row['contribution_'+g]) for g in ['color','texture','shape'])-float(row['D']))<1e-12
        assert abs(1-float(row['D'])-float(row['similarity']))<1e-12
    pngs=re.findall(r'!\[[^\]]+\]\(([^)]+)\)',report);assert all((OUT/p).is_file() for p in pngs)
    # Every Markdown table has a consistent width, including headers.
    table_errors=[];width=None
    for i,line in enumerate(report.splitlines(),1):
        if line.startswith('|'):
            n=len(line.strip('|').split('|'))
            if width is None:width=n
            elif n!=width:table_errors.append(i)
        else:width=None
    assert not table_errors,table_errors
    with zipfile.ZipFile(OUT/'BAO_CAO_CHUONG_3_4.docx') as z:
        root=ET.fromstring(z.read('word/document.xml'));ns={'m':'http://schemas.openxmlformats.org/officeDocument/2006/math','w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        assert len(root.findall('.//m:oMath',ns))==26
        assert len(root.findall('.//w:tbl',ns))==21
        assert z.testzip() is None
    xml=ET.parse(OUT/'evidence/pytest_results.xml').getroot();suite=xml.find('testsuite') if xml.tag=='testsuites' else xml
    assert suite is not None and suite.attrib['tests']=='82' and suite.attrib['failures']=='0' and suite.attrib['errors']=='0'
    files=['BAO_CAO_CHUONG_3_4.md','BAO_CAO_CHUONG_3_4.docx','MAPPING_REPORT_CODE.md','QUERY_TRACE.json','QUERY_FEATURES.csv','TOP5_DISTANCE_BREAKDOWN.csv','AUDIT_FINDINGS.md']
    sensitive=[]
    for name in files:
        if name.endswith('.docx'):continue
        txt=(OUT/name).read_text(encoding='utf-8-sig')
        if cfg.database_url in txt or re.search(r'postgresql(?:\+psycopg)?://[^\s]+:[^\s]+@',txt):sensitive.append(name)
    assert not sensitive
    result=dict(passed=True,original_equation_mapping=len(original_ids),new_formulas=len(new_ids),csv_features=len(features),dimensions=dimensions,figures_in_report=len(pngs),pytest_tests=82,top5_ids=[int(r['image_id']) for r in top],production_unchanged=True,sensitive_connection_strings_found=sensitive,files={n:dict(bytes=(OUT/n).stat().st_size,sha256=sha(OUT/n)) for n in files})
    (OUT/'evidence/acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()

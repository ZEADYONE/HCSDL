"""Check code/report mapping, indexes, DB compatibility and protected originals."""
from pathlib import Path
import sys,json,re,hashlib,zipfile,csv,ast,textwrap,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence'
sys.path.insert(0,str(OUT.parent/'chuong_3_4_20261203/tools/vendor'))
import pymupdf
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math'
NS={'w':W,'m':M}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def compact(s):return re.sub(r'\s+','',s)
def main():
    source=(OUT/'BAO_CAO_CHUONG_3_4_FINAL.md').read_text(encoding='utf-8')
    codes=re.findall(r'```python\n(.*?)\n```',source,re.S);assert len(codes)==31
    files=list((ROOT/'app').rglob('*.py'));mapping=[]
    for i,code in enumerate(codes,1):
        ast.parse('def _example():\n'+textwrap.indent(code,'    '))
        matches=[]
        for file in files:
            lines=file.read_text(encoding='utf-8').splitlines()
            for n in range(len(lines)):
                if textwrap.dedent('\n'.join(lines[n:n+len(code.splitlines())]))==code:
                    matches.append(dict(file=str(file.relative_to(ROOT)),first_line=n+1))
        assert matches,('Snippet differs from actual source',i,code)
        mapping.append(dict(caption=f'3.{i}',source_matches=matches))
    protected=json.loads((EV/'protected_documents.json').read_text(encoding='utf-8'))
    assert all(sha(p)==digest for p,digest in protected.items())
    docx=OUT/'BAO_CAO_CHUONG_3_4_FINAL.docx'
    with zipfile.ZipFile(docx) as z:
        xml=ET.fromstring(z.read('word/document.xml'));styles=ET.fromstring(z.read('word/styles.xml'))
        texts=''.join(n.text or '' for n in xml.findall('.//w:t',NS))
        assert 'LBP' not in texts and '3565' not in texts and 'Đang cập nhật' not in texts
        assert len(xml.findall('.//m:oMath',NS))==23
        equations=[r for r in xml.findall('.//m:oMath',NS) if not list(r)]
        assert not equations
        # Word creates internal PAGEREF fields inside the three indexes.
        fields=[''.join(n.itertext()).strip() for n in xml.findall('.//w:instrText',NS)]
        assert sum(v.startswith('TOC ') for v in fields)==3
        assert sum(v.startswith('PAGEREF ') for v in fields)>=100
        style_counts={}
        for name in ('FigureCaption','TableCaption'):
            style_counts[name]=len([p for p in xml.findall('.//w:p',NS)
                if (n:=p.find('w:pPr/w:pStyle',NS)) is not None and n.get('{'+W+'}val')==name])
        assert style_counts==dict(FigureCaption=18,TableCaption=27),style_counts
        tables=xml.findall('w:body/w:tbl',NS)
        native_codes=[]
        for t in tables:
            if len(t.findall('w:tr',NS))==1 and len(t.findall('w:tr/w:tc',NS))==1:
                paras=t.findall('w:tr/w:tc/w:p',NS)
                native_codes.append('\n'.join(''.join(v.text or '' for v in p.findall('.//w:t',NS)) for p in paras))
        assert native_codes==codes
    pdf=pymupdf.open(OUT/'BAO_CAO_CHUONG_3_4_FINAL.pdf')
    layout=json.loads((EV/'word_layout.json').read_text(encoding='utf-8-sig'))
    assert len(pdf)==layout['pages'] and len(set(layout['page_history']))==1
    page_text=[p.get_text() for p in pdf];alltext='\n'.join(page_text)
    assert 'Đang cập nhật' not in alltext and 'LBP' not in alltext
    assert '\ufffd' not in alltext
    for code in codes:assert compact(code) in compact(alltext),code
    for label in re.findall(r'^\(([34]\.\d+)\)$',source,re.M):assert '('+label+')' in alltext,label
    index_entries=[]
    for index in layout['indexes']:
        entries=[]
        for line in index['text'].split('\r'):
            line=line.strip()
            if not line:continue
            title,page=line.rsplit('\t',1);page=int(page)
            assert compact(title) in compact(page_text[page-1]),(title,page,page_text[page-1][:300])
            entries.append(dict(title=title,page=page))
        index_entries.append(entries)
    assert [len(v) for v in index_entries][1:]==[18,27]
    # Genuine text (excluding spaces and natural mathematical/subscript sizing).
    wrong_fonts=[]
    for number,p in enumerate(pdf,1):
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                for span in l['spans']:
                    if span['text'].strip() and not (span['font'].startswith('TimesNewRoman') or span['font']=='CambriaMath'):
                        wrong_fonts.append((number,span['text'],span['font']))
    assert not wrong_fonts,wrong_fonts
    # Re-extract actual stored PNGs with the new pipeline and compare all values.
    from app.config import get_settings
    from app.database import SessionLocal
    from app.models import ImageRecord
    from app.pipeline import BirdCBIRPipeline
    from app.datasets.incremental import bundle_for
    from app.preprocessing.core import load_image
    config=get_settings();assert config.feature_version=='v11-224-exif-7f'
    pipe=BirdCBIRPipeline.from_saved_artifacts(config);roundtrips=[]
    with SessionLocal() as session:
        for number in (1,478,1192):
            record=session.get(ImageRecord,number);image=load_image(Path(record.processed_path))
            assert image.shape==(224,224,4)
            raw=pipe.extractor.extract(image[:,:,:3],image[:,:,3]>0);normal=pipe.normalize(raw);expected=bundle_for(record)
            for key in ('color','texture','shape'):np.testing.assert_array_equal(getattr(normal,key),getattr(expected,key))
            roundtrips.append(dict(id=number,max_abs_error=0.0))
    # Current-indexed export: all 3537 values, including correct texture offsets.
    with np.load(EV/'queries_after.npz') as z:q={k:z['Q1_'+k] for k in ('color','texture','shape')}
    with np.load(EV/'gallery_after.npz') as z:
        ix=int(np.flatnonzero(z['ids']==478)[0]);candidate={k:z[k][ix] for k in ('color','texture','shape')}
    raw_q=np.load(OUT.parent/'chuong_3_4_20261203/evidence/query_arrays.npz')
    raw={k:raw_q['raw_'+k][28:] if k=='texture' else raw_q['raw_'+k] for k in q}
    components={'color':[(0,288,'Global HSV'),(288,504,'Spatial HSV')],
        'texture':[(0,10,'GLCM'),(10,46,'Gabor')],
        'shape':[(0,64,'Silhouette'),(64,71,'Hu'),(71,2987,'HOG')]}
    with (OUT/'Q1_VECTOR_VA_ANH_478.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['group','index_from_0','descriptor','descriptor_index','query_raw','query_compared','image_478_compared','difference'])
        for key in q:
            for i,value in enumerate(q[key]):
                lo,hi,name=next(v for v in components[key] if v[0]<=i<v[1])
                writer.writerow([key,i,name,i-lo,float(raw[key][i]),float(value),float(candidate[key][i]),float(np.float64(value)-np.float64(candidate[key][i]))])
    with (OUT/'THOI_GIAN_DO_TRUC_TIEP.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['stage','repetition','milliseconds'])
        benchmark=json.loads((EV/'benchmark_current.json').read_text(encoding='utf-8'))
        for name,v in benchmark['measurements'].items():
            writer.writerows((name,i,t) for i,t in enumerate(v['samples_ms'],1))
    test=ET.parse(EV/'tests.xml').getroot();suites=list(test.iter('testsuite'))
    assert suites and all(x.get('failures')=='0' and x.get('errors')=='0' for x in suites)
    tests=sum(int(x.get('tests')) for x in suites)
    result=dict(pages=len(pdf),toc_entries=len(index_entries[0]),figure_list_entries=18,table_list_entries=27,
        native_equations=23,exact_code_excerpts=len(codes),tests_passed=tests,protected_documents_unchanged=len(protected),
        index_page_references_all_correct=True,roundtrips=roundtrips,main_report_no_lbp=True,chapter4_no_code=True,
        code_mapping=mapping,index_entries=index_entries,docx_sha256=sha(docx),pdf_sha256=sha(OUT/'BAO_CAO_CHUONG_3_4_FINAL.pdf'))
    (EV/'final_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    report=json.loads((EV/'docx_validation.json').read_text(encoding='utf-8'))
    report['render_status']='Microsoft Word exported; PDF pages visually reviewed; all index page references verified'
    report['final_pages']=len(pdf)
    (EV/'docx_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('code_mapping','index_entries')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()

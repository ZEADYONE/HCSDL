"""Extra report-only API, stored-vector and library-source checks."""
from pathlib import Path
import os,sys,json,time,hashlib,inspect
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT));os.environ['YOLO_CONFIG_DIR']=str(OUT/'tools/runtime')
(OUT/'tools/runtime').mkdir(parents=True,exist_ok=True)
import numpy as np
from sqlalchemy import create_engine,text
from sqlalchemy.orm import Session
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.config import get_settings
from app.database import get_db
from app.features.extractor import BirdFeatureExtractor,FeatureBundle
from app.pipeline import BirdCBIRPipeline
from app.preprocessing import core
from app.routes import api
from app.retrieval.search import search_similar_images
from skimage.feature import _hog


def save(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v)),encoding='utf-8')


def main():
    cfg=get_settings();engine=create_engine(cfg.database_url,connect_args={'options':'-c default_transaction_read_only=on'})
    arrays=np.load(OUT/'evidence/gallery_vectors.npz');meta=json.loads((OUT/'evidence/gallery_metadata.json').read_text(encoding='utf-8'))
    pipeline=BirdCBIRPipeline.from_saved_artifacts(cfg);extractor=BirdFeatureExtractor(include_lbp=True)
    proof=[]
    for pos in [0,len(meta)//2,len(meta)-1]:
        m=meta[pos];png=core.load_image(m['processed_path']);raw=extractor.extract(png[:,:,:3],png[:,:,3]>0);z=pipeline.normalize(raw)
        delta={group:float(np.max(np.abs(getattr(z,group)-arrays[group][pos]))) for group in ['color','texture','shape']}
        assert max(delta.values())<1e-5
        proof.append(dict(image_id=m['image_id'],file_name=m['file_name'],processed_shape=png.shape,max_abs_error=delta,raw_glcm=raw.texture[28:38],db_glcm=arrays['texture'][pos,28:38],regenerated_glcm=z.texture[28:38],raw_hu=raw.shape[64:71],db_hu=arrays['shape'][pos,64:71]))
    save('evidence/stored_vector_roundtrip.json',proof)
    with engine.connect() as con:
        size=dict(con.execute(text("SELECT pg_database_size(current_database()) AS database_bytes,(SELECT sum(pg_column_size(color_vector)+pg_column_size(texture_vector)+pg_column_size(shape_vector)) FROM image_features) AS vector_storage_column_bytes")).mappings().one())
        size['attributes']=[dict(r) for r in con.execute(text("SELECT attname,attstorage,attcompression FROM pg_attribute WHERE attrelid='image_features'::regclass AND attname IN ('color_vector','texture_vector','shape_vector')")).mappings()]
    save('evidence/storage.json',size)
    # Preserve installed pure-Python HOG implementation as evidence (no download).
    source=inspect.getsource(_hog)
    (OUT/'evidence/installed_skimage_hog.py.txt').write_text(source,encoding='utf-8')
    app=FastAPI();app.include_router(api.router)
    def ro_session():
        with Session(engine) as s:yield s
    app.dependency_overrides[get_db]=ro_session
    # Only artifact destination is redirected; feature/scoring settings are unchanged.
    report_cfg=cfg.model_copy(update={'query_dir':OUT/'evidence/http_queries','debug_dir':OUT/'evidence/http_debug'})
    def report_search(session,image_data,**kwargs):return search_similar_images(session,image_data,settings=report_cfg,**kwargs)
    original_api_search=api.search_similar_images
    api.search_similar_images=report_search
    trace=json.loads((OUT/'QUERY_TRACE.json').read_text(encoding='utf-8'));payload=Path(trace['query']['source']).read_bytes()
    checks=[]
    try:
        with TestClient(app) as client:
            cases=[('missing_image',{},None,422),('wrong_mime',{'image':('a.txt',b'x','text/plain')},None,415),('empty',{'image':('empty.png',b'','image/png')},None,422),('corrupt',{'image':('a.png',b'not image','image/png')},None,422),('invalid_top_k',{'image':('a.png',payload,'image/png')},{'top_k':'7'},422),('too_large',{'image':('a.png',b'0'*(15*1024*1024+1),'image/png')},None,413),('valid_top5',{'image':('cardinal.png',payload,'image/png')},{'top_k':'5'},200)]
            for name,files,data,expected in cases:
                start=time.perf_counter();r=client.post('/api/search',files=files or None,data=data);ms=(time.perf_counter()-start)*1000
                item=dict(test=name,status=r.status_code,expected=expected,passed=r.status_code==expected,elapsed_ms=ms)
                if name=='valid_top5':
                    body=r.json();save('evidence/api_response.json',body)
                    item['top5_ids']=[d['image_id'] for d in body['results']]
                    item['same_top5_as_trace']=item['top5_ids']==[d['image_id'] for d in trace['top5']]
                    assert item['same_top5_as_trace']
                checks.append(item)
            for endpoint in ['/api/health','/api/stats',f'/api/images/{trace["top5"][0]["image_id"]}','/api/images/-1']:
                r=client.get(endpoint);checks.append(dict(test=endpoint,status=r.status_code,passed=r.status_code==(404 if endpoint.endswith('-1') else 200)))
    finally:api.search_similar_images=original_api_search
    save('evidence/api_checks.json',checks);assert all(c['passed'] for c in checks)
    print(json.dumps(dict(roundtrip=proof,storage=size,api_checks=checks),ensure_ascii=False,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v)))


if __name__=='__main__':main()

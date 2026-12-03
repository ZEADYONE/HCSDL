"""Read-only editorial evidence: direct vector arithmetic and additional real queries."""
from pathlib import Path
import sys,os,json,csv,hashlib,time
from dataclasses import asdict
OUT=Path(__file__).resolve().parents[1];OLD=OUT.parent/'chuong_3_4_20261203';ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT))
(OUT/'evidence').mkdir(parents=True,exist_ok=True)
(OUT/'tools/runtime').mkdir(parents=True,exist_ok=True)
os.environ['YOLO_CONFIG_DIR']=str(OUT/'tools/runtime')
import numpy as np
from sqlalchemy import create_engine,text
from app.config import get_settings
from app.pipeline import BirdCBIRPipeline
from app.features.extractor import FeatureBundle
from app.preprocessing.core import load_image,YoloBirdSegmenter,write_image,rgba_image


def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(p,obj):
    Path(p).parent.mkdir(parents=True,exist_ok=True)
    Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v)),encoding='utf-8')
def csvout(p,rows):
    with Path(p).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    t=load(OLD/'QUERY_TRACE.json')
    with np.load(OLD/'evidence/gallery_vectors.npz') as stored:g={key:stored[key] for key in stored.files}
    with np.load(OLD/'evidence/query_arrays.npz') as stored:qa={key:stored[key] for key in stored.files}
    meta=load(OLD/'evidence/gallery_metadata.json')
    cfg=get_settings()
    assert cfg.model_dump(exclude={'database_url'})==t['settings'] or all(str(v)==str(t['settings'][k]) for k,v in cfg.model_dump(exclude={'database_url'}).items())
    prior=load(OLD/'evidence/production_protection.json')
    protected={p:sha(p) for p in prior['file_sha256_before'] if Path(p).is_file() and not Path(p).suffix.lower()=='.png'}
    for p in [*OLD.glob('*.md'),*OLD.glob('*.docx'),*OLD.glob('*.csv'),OLD/'QUERY_TRACE.json',OLD/'evidence/query_arrays.npz',OLD/'evidence/gallery_vectors.npz']:
        protected[str(p)]=sha(p)
    code_index=load(OLD/'evidence/source_index.json')
    changed=[name for name,d in code_index.items() if sha(ROOT/name)!=d['sha256']]
    assert not changed,changed
    engine=create_engine(cfg.database_url,connect_args={'options':'-c default_transaction_read_only=on'})
    def dbprint():
        with engine.connect() as con:
            return {tab:con.execute(text("SELECT md5(string_agg(row_to_json(t)::text,'' ORDER BY id)) FROM (SELECT * FROM "+tab+") t")).scalar_one() for tab in ['images','image_features']}
    db_before=dbprint();assert db_before==prior['db_rows_md5_before'],'DB changed since frozen evidence'
    i=int(np.flatnonzero(g['ids']==478)[0]);comparison={};rows=[]
    descriptors=[('global_hsv','color',0,288),('spatial_hsv','color',288,504),('glcm','texture',28,38),('gabor','texture',38,74),('silhouette','shape',0,64),('hu','shape',64,71),('hog','shape',71,2987)]
    for name,group,lo,hi in descriptors:
        a=qa['normalized_'+group][lo:hi].astype(float);b=g[group][i,lo:hi].astype(float);delta=a-b;square=delta**2
        chi=.5*square/(a+b+1e-10) if name in ['global_hsv','spatial_hsv'] else None
        if name=='global_hsv':dist=float(chi.sum())
        elif name=='spatial_hsv':dist=float(chi.reshape(3,72).sum(1).mean())
        else:dist=float(np.sqrt(square.sum()))
        expected=t['top5'][0]['descriptor_distances'][name];assert abs(dist-expected)<1e-10
        detail=[]
        for j in range(len(a)):
            meaning=''
            if name=='global_hsv':meaning='h,s,v='+str(np.unravel_index(j,(18,4,4)))
            elif name=='spatial_hsv':meaning='region,h,s,v='+str(np.unravel_index(j,(3,12,3,2)))
            elif name=='glcm':meaning=['Contrast','Energy','Homogeneity','Correlation','Entropy'][j//2]+' '+['Mean','Std'][j%2]
            elif name=='gabor':meaning=f'lambda={[4,8,16][j//12]};theta={(j//2)%6*30};'+['Mean','Std'][j%2]
            elif name=='silhouette':meaning=f'row={j//8};col={j%8}'
            elif name=='hu':meaning=f'z_Hu{j+1}'
            else:meaning='block_r,block_c,cell_r,cell_c,k='+str(np.unravel_index(j,(9,9,2,2,9)))
            row=dict(descriptor=name,index=j,meaning=meaning,query=float(a[j]),candidate=float(b[j]),delta=float(delta[j]),square=float(square[j]),chi_term=float(chi[j]) if chi is not None else '')
            detail.append(row);rows.append(row)
        if name in ['glcm','hu']:selected=detail
        elif name=='spatial_hsv':
            ids=[r*72+int(k) for r in range(3) for k in np.argsort(chi[r*72:(r+1)*72])[-2:][::-1]];selected=[detail[j] for j in ids]
        else:
            ids=np.argsort(chi if chi is not None else square)[-4:][::-1];selected=[detail[int(j)] for j in ids]
        comparison[name]=dict(dimensions=len(a),sum_squares=float(square.sum()),distance=dist,selected=selected,region_distances=chi.reshape(3,72).sum(1) if name=='spatial_hsv' else None)
    csvout(OUT/'evidence/DOI_CHIEU_VECTOR_ID478.csv',rows)
    first,second=t['top5'][:2]
    advantage={k:100*(second['group_contributions'][k]-first['group_contributions'][k]) for k in ['color','texture','shape']}
    assert abs(sum(advantage.values())-100*(first['similarity']-second['similarity']))<1e-10
    save(OUT/'evidence/vector_comparison.json',dict(query='Q1',candidate_id=478,descriptors=comparison,advantage_over_rank2_pp=advantage))
    gallery=[FeatureBundle(g['color'][j],g['texture'][j],g['shape'][j]).validate() for j in range(len(g['ids']))]
    seg=YoloBirdSegmenter(cfg);pipe=BirdCBIRPipeline.from_saved_artifacts(cfg,segmenter=seg)
    cases=[]
    primary=dict(case_id='Q1',title='Chim đỏ có mào',source=str(OLD/'source_word/media/image3.png'),status='ok',provenance='Lần truy vấn đã kiểm chứng trong báo cáo trước',top5=t['top5'],quality=t['preprocessing']['quality'],flip_horizontal=False)
    cases.append(primary)
    specs=[('Q2','Chim có màu xanh nổi bật','image2.jpg'),('Q3','Chim có nhiều mảng màu','image4.jpg'),('Q4','Chim có hoa văn sọc','image8.jpg'),('Q5','Chim cổ và chân dài','image7.jpg'),('Q6','Chim thân tròn, hoa văn dày','image13.jpg')]
    for case_id,title,filename in specs:
        source=OLD/'source_word/media'/filename;start=time.perf_counter()
        item=dict(case_id=case_id,title=title,source=str(source),sha256=sha(source),provenance='Media của Word nguồn; truy vấn bổ sung, không phải tập test độc lập',flip_horizontal=False)
        try:
            raw=load_image(source);extracted=pipe.process(raw,already_preprocessed=False,flip_horizontal=False);query=pipe.normalize(extracted.features)
            tick=time.perf_counter();matches=pipe.rank(query,gallery,mask_quality=extracted.processed.quality.quality_score,top_k=5);rank_ms=(time.perf_counter()-tick)*1000
            results=[]
            for rank,m in enumerate(matches,1):
                record=meta[m.candidate_index]
                results.append(dict(rank=rank,**record,similarity=m.similarity,group_similarities=dict(color=m.color_similarity,texture=m.texture_similarity,shape=m.shape_similarity)))
            directory=OUT/'evidence/cases'/case_id;directory.mkdir(parents=True,exist_ok=True)
            write_image(directory/'original.png',raw);write_image(directory/'processed.png',rgba_image(extracted.processed.image,extracted.processed.mask));write_image(directory/'mask.png',extracted.processed.mask.astype(np.uint8)*255)
            np.savez_compressed(directory/'features.npz',color=query.color,texture=query.texture,shape=query.shape)
            item.update(status='ok',top5=results,quality=asdict(extracted.processed.quality),rank_ms=rank_ms,raw_shape=list(raw.shape),processed_shape=list(extracted.processed.image.shape))
        except (ValueError,FileNotFoundError) as exc:item.update(status='failed',error=str(exc))
        item['elapsed_ms']=(time.perf_counter()-start)*1000;cases.append(item)
        print(json.dumps(dict(case=case_id,status=item['status'],top5=[m['image_id'] for m in item.get('top5',[])],ms=item['elapsed_ms']),ensure_ascii=False),flush=True)
    save(OUT/'evidence/additional_queries.json',cases)
    flat=[dict(case_id=c['case_id'],title=c['title'],rank=m['rank'],image_id=m['image_id'],metadata=m['species'],similarity=m['similarity'],**m['group_similarities']) for c in cases if c['status']=='ok' for m in c['top5']]
    csvout(OUT/'evidence/KET_QUA_TRUY_VAN_MINH_HOA.csv',flat)
    after={p:sha(p) for p in protected};db_after=dbprint()
    assert protected==after and db_before==db_after
    save(OUT/'evidence/protection.json',dict(original_files_unchanged=True,protected_files=protected,db_before=db_before,db_after=db_after,read_only=True,source_code_unchanged_since_original_audit=not changed))
    print(json.dumps(dict(cases=len(cases),success=sum(c['status']=='ok' for c in cases),distance_glcm=comparison['glcm']['distance'],distance_hu=comparison['hu']['distance'],production_unchanged=True)))


if __name__=='__main__':main()

"""Measure current extraction, transform, DB read and ranking; never fit."""
from pathlib import Path
import sys,json,time,platform
import numpy as np
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence'
from app.config import get_settings
from app.database import SessionLocal
from app.datasets.incremental import read_records,bundle_for
from app.features.extractor import FeatureBundle
from app.pipeline import BirdCBIRPipeline
def main():
    config=get_settings();pipe=BirdCBIRPipeline.from_saved_artifacts(config)
    d=np.load(OUT.parent/'chuong_3_4_20261203/evidence/query_arrays.npz')
    with np.load(EV/'gallery_after.npz') as archive:
        values={k:archive[k] for k in ('color','texture','shape','ids')}
    gallery=[FeatureBundle(*(values[k][i] for k in ('color','texture','shape'))) for i in range(len(values['ids']))]
    q=np.load(EV/'queries_after.npz');query=FeatureBundle(*(q['Q1_'+k] for k in ('color','texture','shape')))
    raw=pipe.extractor.extract(d['image'],d['mask'])
    def read():
        with SessionLocal() as s:return [bundle_for(r) for r in read_records(s)]
    funcs=dict(extract=lambda:pipe.extractor.extract(d['image'],d['mask']),
        normalize=lambda:pipe.normalize(raw),read_gallery=read,
        rank=lambda:pipe.rank(query,gallery,mask_quality=.9999999999999999,top_k=5))
    result=dict(version=config.feature_version,images=len(gallery),repetitions=10,clock='perf_counter',
        platform=platform.platform(),python=platform.python_version(),measurements={})
    for name,fun in funcs.items():
        fun();samples=[]
        for _ in range(10):
            tick=time.perf_counter();fun();samples.append((time.perf_counter()-tick)*1000)
        result['measurements'][name]=dict(mean_ms=float(np.mean(samples)),median_ms=float(np.median(samples)),
            min_ms=min(samples),max_ms=max(samples),samples_ms=samples)
    (EV/'benchmark_current.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

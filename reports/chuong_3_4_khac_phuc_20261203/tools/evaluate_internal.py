"""Reproduce scores and run explicitly internal, metadata-relevance retrieval."""
from pathlib import Path
import sys,json,csv,time
import numpy as np
from scipy.spatial.distance import cdist
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence';RES=OUT/'danh_gia';RES.mkdir(exist_ok=True)
from app.config import get_settings
from app.features.extractor import FeatureBundle
from app.pipeline import BirdCBIRPipeline
def chi(a,b):
    result=np.zeros((len(a),len(b)),np.float64)
    for i in range(a.shape[1]):
        x=a[:,i,None];y=b[None,:,i];result+=.5*(x-y)**2/(x+y+1e-10)
    return result
def components(a,b):
    return dict(global_hsv=chi(a['color'][:,:288],b['color'][:,:288]),
        spatial_hsv=sum(chi(a['color'][:,288+i*72:288+(i+1)*72],b['color'][:,288+i*72:288+(i+1)*72]) for i in range(3))/3,
        glcm=cdist(a['texture'][:,:10],b['texture'][:,:10]),gabor=cdist(a['texture'][:,10:],b['texture'][:,10:]),
        silhouette=cdist(a['shape'][:,:64],b['shape'][:,:64]),hu=cdist(a['shape'][:,64:71],b['shape'][:,64:71]),
        hog=cdist(a['shape'][:,71:],b['shape'][:,71:]))
def group_dist(c):return dict(color=.9*c['global_hsv']+.1*c['spatial_hsv'],texture=.2*c['glcm']+.8*c['gabor'],shape=.72*c['silhouette']+.1*c['hu']+.18*c['hog'])
def score(c,stats,keys=('color','texture','shape'),quality=1.):
    groups=group_dist(c);weights=dict(color=.4,texture=.3,shape=.3*quality);total=sum(weights[k] for k in keys)
    return 1-sum(weights[k]/total*np.clip(groups[k]/(stats[k]['p95']+1e-10),0,1) for k in keys)
def write_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    old=OUT.parent/'chuong_3_4_final_20261203';config=get_settings();stats=json.loads(config.distance_stats_path.read_text(encoding='utf-8'))
    with np.load(old/'evidence/gallery_after.npz') as z:arrays={k:z[k].astype(np.float64) for k in ('color','texture','shape')};ids=z['ids']
    meta=json.loads((old/'evidence/metadata.json').read_text(encoding='utf-8'));assert [r[0] for r in meta]==ids.tolist()
    assert all(Path(r[2]).parent.name==r[4] for r in meta)
    labels=np.array([r[4] for r in meta]);named=np.array([bool(x) and not x.isdigit() for x in labels]);valid=np.array([(labels==x).sum()>1 for x in labels])
    pipe=BirdCBIRPipeline.from_saved_artifacts(config);gallery=[FeatureBundle(*(arrays[k][i].astype(np.float32) for k in arrays)) for i in range(len(ids))]
    previous=json.loads((old/'evidence/baseline.json').read_text(encoding='utf-8'))['cases'];cases=json.loads((OUT.parent/'chuong_3_4_tieu_luan_20261203/evidence/additional_queries.json').read_text(encoding='utf-8'))
    verify=[];top_distance=[];timings=[]
    with np.load(old/'evidence/queries_after.npz') as z:queries={name:{k:z[name+'_'+k].astype(np.float64)[None,:] for k in arrays} for name in ['Q1','Q2','Q3','Q4','Q5','Q6']}
    for name,a in queries.items():
        comp=components(a,arrays);quality=next(x['quality']['quality_score'] for x in cases if x['case_id']==name)
        s=score(comp,stats,quality=quality)[0];order=np.argsort(-s,kind='stable')[:5];expected=next(x['top5'] for x in previous if x['case']==name)
        matches=pipe.rank(FeatureBundle(*(a[k][0].astype(np.float32) for k in arrays)),gallery,mask_quality=quality,top_k=5)
        assert ids[order].tolist()==[x['id'] for x in expected]==[int(ids[x.candidate_index]) for x in matches]
        for rank,(j,e,m) in enumerate(zip(order,expected,matches),1):
            error=abs(s[j]-m.similarity);assert error<1e-12
            verify.append(dict(query=name,rank=rank,image_id=int(ids[j]),production=m.similarity,independent=float(s[j]),absolute_error=error))
            if name=='Q1':
                row=dict(rank=rank,image_id=int(ids[j]),metadata=labels[j]);row.update({k:float(v[0,j]) for k,v in comp.items()});row.update({k:float(v[0,j]) for k,v in group_dist(comp).items()});row['similarity']=float(s[j]);top_distance.append(row)
        if name=='Q1':
            for _ in range(2):score(components(a,arrays),stats,quality=quality)
            for _ in range(10):
                tick=time.perf_counter();sample=score(components(a,arrays),stats,quality=quality)[0];np.argsort(-sample,kind='stable')[:5];timings.append((time.perf_counter()-tick)*1000)
    write_csv(RES/'kiem_chung_Q1_Q6.csv',verify);write_csv(RES/'Q1_top5_distances.csv',top_distance)
    print('6 queries verified; calculating gallery distances',flush=True)
    c=components(arrays,arrays);summary=[];per_query={}
    def evaluate(name,values,lower=False):
        values=values.copy();np.fill_diagonal(values,np.inf if lower else -np.inf)
        order=np.argsort(values if lower else -values,axis=1,kind='stable')[:,:5]
        rel=labels[order]==labels[:,None];p=rel.mean(axis=1);precision=np.cumsum(rel,axis=1)/np.arange(1,6)
        counts=np.array([(labels==label).sum()-1 for label in labels]);ap=(precision*rel).sum(axis=1)/np.minimum(counts,5)
        h1=rel[:,0].astype(float);h5=rel.any(axis=1).astype(float)
        per_query[name]=dict(p=p,ap=ap,h1=h1,h5=h5)
        for cohort,mask in [('named_metadata',named&valid),('all_metadata_groups',valid)]:
            summary.append(dict(configuration=name,cohort=cohort,N=int(mask.sum()),P5=float(p[mask].mean()),mAP5=float(ap[mask].mean()),Hit1=float(h1[mask].mean()),Hit5=float(h5[mask].mean())))
    configs={'Color':('color',),'Texture':('texture',),'Shape':('shape',),'C+T':('color','texture'),'C+S':('color','shape'),'T+S':('texture','shape'),'C+T+S':('color','texture','shape')}
    for name,keys in configs.items():evaluate(name,score(c,stats,keys));print(name,'done',flush=True)
    for name,value in c.items():evaluate(name,value,lower=True)
    write_csv(RES/'configurations.csv',summary)
    group_rows=[];baseline=per_query['C+T+S']
    for label in sorted(set(labels)):
        mask=labels==label;group_rows.append(dict(metadata=label,n=int(mask.sum()),known_name=not label.isdigit(),
            P5=float(baseline['p'][mask].mean()),mAP5=float(baseline['ap'][mask].mean()),Hit1=float(baseline['h1'][mask].mean()),Hit5=float(baseline['h5'][mask].mean())))
    write_csv(RES/'leave_one_out_theo_nhom.csv',group_rows)
    query_rows=[dict(id=int(ids[i]),metadata=labels[i],valid=bool(valid[i]),named=bool(named[i]),P5=float(baseline['p'][i]),AP5=float(baseline['ap'][i]),Hit1=float(baseline['h1'][i]),Hit5=float(baseline['h5'][i])) for i in range(len(ids))]
    write_csv(RES/'leave_one_out_per_query.csv',query_rows)
    random={name:float(np.mean([(sum(labels==label)-1)/(len(labels)-1) for label in labels[mask]])) for name,mask in [('named_metadata',named&valid),('all_metadata_groups',valid)]}
    result=dict(gallery=len(ids),groups=len(set(labels)),named_groups=len(set(labels[named])),unresolved_groups=[x for x in group_rows if not x['known_name']],
        named_valid_queries=int((named&valid).sum()),all_valid_queries=int(valid.sum()),random_P5=random,
        exact_source_folder_match=True,independent_checks=30,max_score_error=max(x['absolute_error'] for x in verify),
        vectorized_times_ms=timings,vectorized_mean_ms=float(np.mean(timings)),summary=summary,
        protocol='Fixed stored gallery and scaler/p95. Stored-vector leave-one-out; exclude exact ID, q=1 controlled, stable ID ties. Relevance uses supplied metadata, not expert taxonomy or appearance. Primary excludes unresolved numeric query labels only; gallery remains 1402. No fit/tuning or production changes.')
    (RES/'evaluation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('summary','protocol')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()

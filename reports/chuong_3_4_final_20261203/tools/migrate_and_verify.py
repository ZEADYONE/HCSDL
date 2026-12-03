"""Migrate only the verified clone, preserving all seven descriptor values."""
from pathlib import Path
import sys,json,hashlib,gzip,csv,time,zipfile
import numpy as np
import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence'
from app.config import Settings
from app.features.extractor import FeatureBundle
from app.features.normalization import FeatureNormalizers
from app.pipeline import BirdCBIRPipeline
from app.retrieval.similarity import component_distances
VERSION='v11-224-exif-7f'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def conn(url,**kw):return psycopg.connect(dbname=url.database,user=url.username,password=url.password,host=url.host or 'localhost',port=url.port or 5432,**kw)
def fp(c,table):return list(c.execute(f"SELECT count(*),md5(string_agg(md5(row_to_json(t)::text),'' ORDER BY id)) FROM {table} t").fetchone())
def fetch(c):return c.execute('SELECT image_id,color_vector,texture_vector,shape_vector,feature_version FROM image_features ORDER BY image_id').fetchall()
def main():
    base=json.loads((EV/'baseline.json').read_text(encoding='utf-8'));config=Settings();source=make_url(config.database_url)
    # Read the pre-migration URL from the protected local backup, even after activation.
    from dotenv import dotenv_values
    from io import StringIO
    with zipfile.ZipFile(OUT/'backup/source_and_parameters_before.zip') as z:
        original=dotenv_values(stream=StringIO(z.read('.env').decode('utf-8-sig')))
    source=make_url(original['DATABASE_URL']);target=source.set(database=base['target_database'])
    assert source.database==base['source_database'] and target.database!=source.database
    with conn(source) as c:
        c.execute('SET TRANSACTION READ ONLY');assert fp(c,'image_features')==base['source_fingerprint'];source_images=fp(c,'images')
    with conn(target) as c:
        versions=c.execute('SELECT DISTINCT feature_version FROM image_features').fetchall()
        if versions==[(base['version'],)]:
            assert fp(c,'image_features')==base['source_fingerprint']
            count=c.execute('UPDATE image_features SET texture_vector=texture_vector[29:74], feature_version=%s WHERE feature_version=%s AND cardinality(texture_vector)=74',(VERSION,base['version'])).rowcount
            assert count==base['images']
            for name,dim in [('color',504),('texture',46),('shape',2987)]:
                c.execute(sql.SQL('ALTER TABLE image_features ADD CONSTRAINT {} CHECK (array_ndims({})=1 AND cardinality({})={})').format(
                    sql.Identifier('ck_'+name+'_vector_dimensions'),sql.Identifier(name+'_vector'),sql.Identifier(name+'_vector'),sql.Literal(dim)))
        else:assert versions==[(VERSION,)]
    with conn(target,autocommit=True) as c:
        c.execute('VACUUM (FULL, ANALYZE) image_features');c.execute('VACUUM (FULL, ANALYZE) images')
    with conn(target) as c:
        c.execute('SET TRANSACTION READ ONLY');rows=fetch(c);assert fp(c,'images')==source_images
        sizes={t:c.execute('SELECT pg_total_relation_size(%s)',(t,)).fetchone()[0] for t in ('images','image_features')}
        sizes['database']=c.execute('SELECT pg_database_size(current_database())').fetchone()[0]
        bounds=c.execute('SELECT array_lower(texture_vector,1),array_upper(texture_vector,1),count(*) FROM image_features GROUP BY 1,2').fetchall()
        assert bounds==[(1,46,base['images'])]
        allrows=c.execute('SELECT row_to_json(i),row_to_json(f) FROM images i JOIN image_features f ON f.image_id=i.id ORDER BY i.id').fetchall()
    before=np.load(EV/'gallery_before.npz');after={k:np.array([r[i+1] for r in rows],np.float32) for i,k in enumerate(('color','texture','shape'))}
    for key,values in after.items():
        expected=before[key][:,28:] if key=='texture' else before[key]
        np.testing.assert_array_equal(values,expected);assert np.isfinite(values).all()
    assert {r[4] for r in rows}=={VERSION}
    np.savez_compressed(EV/'gallery_after.npz',ids=before['ids'],**after)
    normalizers=FeatureNormalizers.load(config.scaler_dir)
    assert (normalizers.glcm.n_features_in_,normalizers.gabor.n_features_in_,normalizers.hu.n_features_in_)==(10,36,7)
    for name,digest in base['artifact_hashes'].items():assert sha(config.scaler_dir/name)==digest,name
    config=Settings(feature_version=VERSION,database_url=target.render_as_string(hide_password=False))
    pipe=BirdCBIRPipeline.from_saved_artifacts(config)
    gallery=[FeatureBundle(*(after[k][i] for k in after)).validate() for i in range(len(rows))]
    pair=np.load(EV/'pair_distances_before.npz');new=np.array([[*vars(component_distances(gallery[i],gallery[j],config)).values()] for i,j in pair['pairs']])
    np.testing.assert_array_equal(new,pair['distances'])
    oldqueries=np.load(EV/'queries_before.npz');query_arrays={};rankings=[];latencies=[]
    previous=json.loads((OUT.parent/'chuong_3_4_tieu_luan_20261203/evidence/additional_queries.json').read_text(encoding='utf-8'))
    for oldcase in base['cases']:
        name=oldcase['case'];values={k:oldqueries[name+'_'+k][28:] if k=='texture' else oldqueries[name+'_'+k] for k in after}
        query_arrays.update({name+'_'+k:a for k,a in values.items()});query=FeatureBundle(**values).validate()
        quality=next(x['quality']['quality_score'] for x in previous if x['case_id']==name)
        tick=time.perf_counter();matches=pipe.rank(query,gallery,mask_quality=quality,top_k=5);elapsed=(time.perf_counter()-tick)*1000
        case=dict(case=name,top5=[dict(id=int(before['ids'][m.candidate_index]),similarity=m.similarity,
            color=m.color_similarity,texture=m.texture_similarity,shape=m.shape_similarity) for m in matches])
        assert case==oldcase,(name,case,oldcase)
        for m in matches:
            rankings.append(dict(case=name,rank=len([v for v in rankings if v['case']==name])+1,
                image_id=int(before['ids'][m.candidate_index]),similarity=m.similarity,
                color=m.color_similarity,texture=m.texture_similarity,shape=m.shape_similarity))
        latencies.append(dict(case=name,rank_ms=elapsed))
    np.savez_compressed(EV/'queries_after.npz',**query_arrays)
    # Validate new extraction and transform against all frozen retained golden values.
    parity_count=0
    for fixture in ('source_parity.npz','dataset_v2_parity.npz'):
        data=np.load(ROOT/'tests/fixtures'/fixture)
        norms=FeatureNormalizers.load(ROOT/'models' if fixture=='source_parity.npz' else config.scaler_dir)
        for i in range(len(data['ids'])):
            raw=pipe.extractor.extract(data['images'][i],data['masks'][i]);normalized=norms.transform(raw)
            for key in after:
                for prefix,result in [('raw_',raw),('',normalized)]:
                    expected=data[prefix+key][i];expected=expected[28:] if key=='texture' else expected
                    np.testing.assert_array_equal(getattr(result,key),expected)
            parity_count+=1
    with (EV/'top5_before_after.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rankings[0]));w.writeheader();w.writerows(rankings)
    # Portable current-version restore package; original snapshot is never changed.
    snapshot=ROOT/'data/snapshots/gallery_v11_7features.jsonl.gz'
    header=dict(format=1,feature_version=VERSION,dimensions=dict(color=504,texture=46,shape=2987),
        image_count=len(rows),model_artifact_sha256={p.name:sha(p) for p in config.scaler_dir.iterdir() if p.is_file() and p.suffix in ('.joblib','.json')})
    if not snapshot.exists():
        with gzip.open(snapshot,'xt',encoding='utf-8') as f:
            f.write(json.dumps(header,ensure_ascii=False)+'\n')
            for i,feature in allrows:
                path=Path(i['processed_path']);relative=str(path.relative_to(config.processed_dir)).replace('\\','/')
                r=dict(id=i['id'],file_name=i['file_name'],source_path=i['file_path'],processed_relative=relative,
                    processed_sha256=sha(path),folder_metadata=i['species'],width=i['width'],height=i['height'],
                    created_at=i['created_at'],feature_id=feature['id'],feature_created_at=feature['created_at'],
                    color=feature['color_vector'],texture=feature['texture_vector'],shape=feature['shape_vector'])
                f.write(json.dumps(r,ensure_ascii=False)+'\n')
    from app.datasets.snapshot import read_snapshot
    h,restored=read_snapshot(snapshot,config);assert len(restored)==len(rows)
    with conn(source) as c:
        c.execute('SET TRANSACTION READ ONLY');assert fp(c,'image_features')==base['source_fingerprint'];assert fp(c,'images')==source_images
    result=dict(source_database=source.database,target_database=target.database,source_unchanged=True,
        images=len(rows),features=len(rows),version=VERSION,dimensions=[504,46,2987],finite=True,
        retained_values_bit_exact=True,scalers_refit=False,artifacts_unchanged=True,pair_checks=20000,
        maximum_group_distance_difference=float(np.max(abs(new-pair['distances']))),top5_cases_equal=len(base['cases']),
        raw_and_normalized_fixture_images=parity_count,storage_bytes=sizes,theoretical_per_image=3537*4,
        theoretical_total=len(rows)*3537*4,portable_snapshot=str(snapshot),snapshot_sha256=sha(snapshot),latency_samples=latencies,
        note='SQL slices are 1-based. Only the clone was updated; original database and artifacts are unchanged.')
    (EV/'migration_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

"""Read-only baseline, recoverable backup, and isolated database clone."""
from pathlib import Path
import sys, json, hashlib, zipfile, os, subprocess
import numpy as np
import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url

ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence';EV.mkdir(parents=True,exist_ok=True)
BACK=OUT/'backup';BACK.mkdir(exist_ok=True)
from app.config import get_settings
from app.features.extractor import FeatureBundle
from app.pipeline import BirdCBIRPipeline
from app.retrieval.similarity import component_distances

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def connect(url,**kw):
    return psycopg.connect(dbname=url.database,user=url.username,password=url.password,
        host=url.host or 'localhost',port=url.port or 5432,**kw)
def fingerprint(c):
    return c.execute("SELECT count(*), md5(string_agg(md5(row_to_json(t)::text), '' ORDER BY id)) FROM image_features t").fetchone()
def main():
    config=get_settings();url=make_url(config.database_url);target='bird_cbir_clean_v3_7features'
    assert url.database!=target
    archive=BACK/'source_and_parameters_before.zip'
    files=[*ROOT.glob('app/**/*.py'),*ROOT.glob('app/templates/*'),*ROOT.glob('tests/**/*'),
        ROOT/'.env',ROOT/'.env.example',ROOT/'README.md',ROOT/'pyproject.toml',
        *config.scaler_dir.glob('*')]
    hashes={}
    if not archive.exists():
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for p in files:
                if p.is_file() and '__pycache__' not in p.parts:z.write(p,str(p.relative_to(ROOT)))
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            hashes[name.replace('\\','/')]=hashlib.sha256(z.read(name)).hexdigest()
            assert sha(ROOT/name)==hashes[name.replace('\\','/')],name
    protected={str(p):sha(p) for folder in OUT.parent.iterdir() if folder.is_dir() and folder!=OUT
        for p in folder.glob('*.*') if p.is_file() and not p.name.startswith('~$')}
    chapter2=Path(r'C:\Users\ZEADYONE\Downloads\btl-nhom-18 (1).docx');protected[str(chapter2)]=sha(chapter2)
    (EV/'protected_documents.json').write_text(json.dumps(protected,ensure_ascii=False,indent=2),encoding='utf-8')
    with connect(url) as c:
        c.execute('SET TRANSACTION READ ONLY');before=fingerprint(c)
        rows=c.execute('SELECT image_id,color_vector,texture_vector,shape_vector,feature_version FROM image_features ORDER BY image_id').fetchall()
        metadata=c.execute('SELECT id,file_name,file_path,processed_path,species,width,height FROM images ORDER BY id').fetchall()
        assert len(rows)==1402 and {r[4] for r in rows}=={config.feature_version}
        assert {tuple(map(len,r[1:4])) for r in rows}=={(504,74,2987)}
    ids=np.array([r[0] for r in rows]);arrays={k:np.array([r[i+1] for r in rows],np.float32) for i,k in enumerate(('color','texture','shape'))}
    assert all(np.isfinite(a).all() for a in arrays.values())
    np.savez_compressed(EV/'gallery_before.npz',ids=ids,**arrays)
    (EV/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    env=os.environ.copy();env['PGPASSWORD']=url.password or ''
    pg=Path(r'C:\Program Files\PostgreSQL\18\bin');dump=BACK/'original_database.dump'
    args=['-h',url.host or 'localhost','-p',str(url.port or 5432),'-U',url.username,'--no-password']
    if not dump.exists():subprocess.run([str(pg/'pg_dump.exe'),*args,'-Fc','-f',str(dump),url.database],env=env,check=True,capture_output=True)
    with connect(url.set(database='postgres'),autocommit=True) as c:
        exists=bool(c.execute('SELECT 1 FROM pg_database WHERE datname=%s',(target,)).fetchone())
        if not exists:c.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(target)))
    if not exists:subprocess.run([str(pg/'pg_restore.exe'),*args,'--exit-on-error','-d',target,str(dump)],env=env,check=True,capture_output=True)
    with connect(url.set(database=target)) as c:assert fingerprint(c)==before
    gallery=[FeatureBundle(*(arrays[k][i] for k in ('color','texture','shape'))) for i in range(len(ids))]
    pipe=BirdCBIRPipeline.from_saved_artifacts(config);cases=[];queries={}
    old=OUT.parent/'chuong_3_4_20261203/evidence/query_arrays.npz'
    d=np.load(old);queries['Q1']={k:d['normalized_'+k] for k in arrays}
    extra=OUT.parent/'chuong_3_4_tieu_luan_20261203/evidence/cases'
    for directory in sorted(extra.glob('Q*')):
        fs=list(directory.glob('*.npz'))
        if fs:
            data=np.load(fs[0]);print(directory.name,'keys',data.files)
            queries[directory.name]={k:data[k] for k in arrays}
    np.savez_compressed(EV/'queries_before.npz',**{q+'_'+k:a for q,values in queries.items() for k,a in values.items()})
    # All examples have q=1 according to the frozen evidence; verify against source JSON below.
    previous=json.loads((OUT.parent/'chuong_3_4_tieu_luan_20261203/evidence/additional_queries.json').read_text(encoding='utf-8'))
    for name,values in queries.items():
        quality=next(x['quality']['quality_score'] for x in previous if x['case_id']==name)
        query=FeatureBundle(**values);matches=pipe.rank(query,gallery,mask_quality=quality,top_k=5)
        cases.append(dict(case=name,top5=[dict(id=int(ids[m.candidate_index]),similarity=m.similarity,
            color=m.color_similarity,texture=m.texture_similarity,shape=m.shape_similarity) for m in matches]))
    # Preserve a deterministic set of 20,000 pair distances without refitting any artifact.
    rng=np.random.default_rng(42);pairs=set()
    while len(pairs)<20000:
        i,j=map(int,rng.integers(0,len(gallery),2))
        if i!=j:pairs.add((min(i,j),max(i,j)))
    pairs=sorted(pairs);dist=np.array([[*vars(component_distances(gallery[i],gallery[j],config)).values()] for i,j in pairs])
    np.savez_compressed(EV/'pair_distances_before.npz',pairs=np.array(pairs),distances=dist)
    baseline=dict(source_database=url.database,target_database=target,source_fingerprint=before,
        version=config.feature_version,dimensions=[504,74,2987],images=len(rows),backup_sha256=sha(dump),
        backup_archive_sha256=sha(archive),artifact_hashes={p.name:sha(p) for p in config.scaler_dir.iterdir() if p.is_file()},
        protected_source_hashes=hashes,cases=cases,scalers_refit=False)
    (EV/'baseline.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:baseline[k] for k in ('source_database','target_database','images','dimensions')},ensure_ascii=False))
if __name__=='__main__':main()

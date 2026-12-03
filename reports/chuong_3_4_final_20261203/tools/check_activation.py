from pathlib import Path
import sys,json,hashlib,zipfile,io
from dotenv import dotenv_values
import psycopg
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from app.config import get_settings
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence'
b=json.loads((EV/'baseline.json').read_text(encoding='utf-8'))
with zipfile.ZipFile(OUT/'backup/source_and_parameters_before.zip') as z:
    env=dotenv_values(stream=io.StringIO(z.read('.env').decode('utf-8-sig')))
u=make_url(env['DATABASE_URL'])
with psycopg.connect(dbname=u.database,user=u.username,password=u.password,host=u.host,port=u.port) as c:
    c.execute('SET TRANSACTION READ ONLY')
    old=list(c.execute("SELECT count(*),md5(string_agg(md5(row_to_json(t)::text),'' ORDER BY id)) FROM image_features t").fetchone())
    assert old==b['source_fingerprint']
s=get_settings();assert make_url(s.database_url).database==b['target_database']
files=['app/features/'+x+'.py' for x in ['color','gabor','hu','shape','hog']]+['app/preprocessing/core.py','app/preprocessing/orientation.py']
assert all(hashlib.sha256((ROOT/x).read_bytes()).hexdigest()==b['protected_source_hashes'][x] for x in files)
names=['COLOR_JOINT_WEIGHT','COLOR_SPATIAL_WEIGHT','TEXTURE_GLCM_WEIGHT','TEXTURE_GABOR_WEIGHT','SHAPE_SILHOUETTE_WEIGHT','SHAPE_HU_WEIGHT','SHAPE_HOG_WEIGHT','WEIGHT_COLOR','WEIGHT_TEXTURE','WEIGHT_SHAPE']
assert all(getattr(s,n.lower())==float(env[n]) for n in names)
result=dict(source_database_unchanged=True,active_database=make_url(s.database_url).database,
    weights_unchanged=True,other_extractors_and_preprocessing_unchanged=True)
(EV/'activation_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))

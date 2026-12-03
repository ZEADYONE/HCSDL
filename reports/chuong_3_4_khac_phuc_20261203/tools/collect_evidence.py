"""Freeze evidence and inspect PostgreSQL read-only; never migrate or fit."""
from pathlib import Path
import sys,json,hashlib,subprocess,os,platform,ctypes,winreg
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
OUT=Path(__file__).resolve().parents[1];EV=OUT/'evidence';EV.mkdir(parents=True,exist_ok=True)
from app.config import get_settings
from sqlalchemy.engine import make_url
from sqlalchemy import create_engine,text
from sqlalchemy.schema import CreateTable,CreateIndex
from sqlalchemy.dialects.postgresql import dialect
from app.models import ImageRecord,ImageFeature
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    config=get_settings();url=make_url(config.database_url);assert url.database=='bird_cbir_clean_v3_7features'
    old=OUT.parent/'chuong_3_4_final_20261203'
    protect={str(p):sha(p) for p in [*old.glob('*.*'),*ROOT.glob('app/**/*.py'),ROOT/'.env',
        *config.scaler_dir.glob('*'),Path(r'C:\Users\ZEADYONE\Downloads\btl-nhom-18 (1).docx')]
        if p.is_file() and not p.name.startswith('~$')}
    (EV/'protected_before.json').write_text(json.dumps(protect,ensure_ascii=False,indent=2),encoding='utf-8')
    engine=create_engine(config.database_url)
    statements={
      'counts':"SELECT (SELECT count(*) FROM images) AS images, (SELECT count(*) FROM image_features) AS features",
      'layout':"SELECT feature_version, min(cardinality(color_vector)) AS color_min,max(cardinality(color_vector)) AS color_max,min(cardinality(texture_vector)) AS texture_min,max(cardinality(texture_vector)) AS texture_max,min(cardinality(shape_vector)) AS shape_min,max(cardinality(shape_vector)) AS shape_max,count(*) AS records FROM image_features GROUP BY feature_version",
      'groups':"SELECT species,count(*) AS images FROM images GROUP BY species ORDER BY count(*) DESC,species",
      'sample':"SELECT i.id,i.file_name,i.species,f.color_vector[1:5] AS color_first5,f.texture_vector[1:5] AS texture_first5,f.shape_vector[1:5] AS shape_first5 FROM images i JOIN image_features f ON f.image_id=i.id WHERE i.id=1",
      'fingerprint':"SELECT count(*),md5(string_agg(md5(row_to_json(t)::text),'' ORDER BY id)) FROM image_features t",
      'constraints':"SELECT conname,pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE conrelid='image_features'::regclass ORDER BY conname"}
    result={}
    with engine.connect() as c:
        c.execute(text('SET TRANSACTION READ ONLY'))
        for key,query in statements.items():result[key]=[dict(x) for x in c.execute(text(query)).mappings()]
    (EV/'database_readonly.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (EV/'read_only_queries.sql').write_text('\n\n'.join('-- '+k+'\n'+v+';' for k,v in statements.items()),encoding='utf-8')
    # Genuine schema-only dump from the active database, not a hand-copied DDL template.
    env=os.environ.copy();env['PGPASSWORD']=url.password
    args=[r'C:\Program Files\PostgreSQL\18\bin\pg_dump.exe','-h',url.host,'-p',str(url.port or 5432),'-U',url.username,'--no-password','--schema-only','--no-owner','--no-privileges','-t','public.images','-t','public.image_features','-f',str(EV/'actual_schema.sql'),url.database]
    subprocess.run(args,env=env,capture_output=True,check=True)
    ddl=[]
    for model in (ImageRecord,ImageFeature):
        ddl.append(str(CreateTable(model.__table__).compile(dialect=dialect())).strip()+';')
        ddl.extend(str(CreateIndex(i).compile(dialect=dialect()))+';' for i in sorted(model.__table__.indexes,key=lambda x:x.name))
    (EV/'orm_create.sql').write_text('\n\n'.join(ddl),encoding='utf-8')
    key=winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0')
    cpu=winreg.QueryValueEx(key,'ProcessorNameString')[0];winreg.CloseKey(key)
    class MEM(ctypes.Structure):_fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ['total','available','totalpage','availablepage','totalvirtual','availablevirtual','extended']]
    mem=MEM();mem.length=ctypes.sizeof(mem);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    hardware=dict(cpu=cpu,ram_bytes=mem.total,logical_cpus=os.cpu_count(),platform=platform.platform(),python=platform.python_version())
    (EV/'hardware.json').write_text(json.dumps(hardware,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(images=result['counts'],groups=len(result['groups']),unresolved=[x for x in result['groups'] if x['species'].isdigit()],hardware=hardware),ensure_ascii=False))
if __name__=='__main__':main()

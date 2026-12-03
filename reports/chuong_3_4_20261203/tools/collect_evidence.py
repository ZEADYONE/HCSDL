"""Report-only, read-only production audit and independently checked query."""
from __future__ import annotations
import ast
import csv
import hashlib
import importlib.metadata as md
import json
import os
import platform
import sys
import time
from dataclasses import asdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
os.environ['YOLO_CONFIG_DIR'] = str(OUT / 'tools' / 'runtime')
os.environ['MPLCONFIGDIR'] = str(OUT / 'tools' / 'mplcache')
(OUT / 'tools' / 'runtime').mkdir(parents=True, exist_ok=True)
import cv2
import numpy as np
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session, joinedload
from app.config import get_settings
from app.models import ImageRecord, ImageFeature
from app.features.extractor import FeatureBundle
from app.features import color, texture, gabor, shape, hu
from app.pipeline import BirdCBIRPipeline
from app.preprocessing import core
from app.retrieval.similarity import component_distances, effective_weights
from skimage.feature import hog, _hog, _hoghistogram


def serial(v):
    if isinstance(v, np.ndarray): return v.tolist()
    if isinstance(v, np.generic): return v.item()
    if isinstance(v, Path): return str(v)
    if hasattr(v, 'isoformat'): return v.isoformat()
    return str(v)


def save(name, data):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=serial, allow_nan=False), encoding='utf-8')


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()


def write_csv(name, rows):
    with (OUT / name).open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def elapsed(fn):
    t = time.perf_counter(); v = fn()
    return v, (time.perf_counter()-t)*1000


def independent_dist(q, c, cfg, scaling, weights):
    def chi(a,b):
        a,b=np.array(a,dtype=float),np.array(b,dtype=float)
        return float(.5*np.sum((a-b)**2/(a+b+1e-10)))
    def l2(a,b): return float(np.sqrt(np.sum((a.astype(float)-b.astype(float))**2)))
    ds = dict(global_hsv=chi(q.color[:288],c.color[:288]),
        spatial_hsv=float(np.mean([chi(q.color[288+r*72:360+r*72],c.color[288+r*72:360+r*72]) for r in range(3)])),
        glcm=l2(q.texture[28:38],c.texture[28:38]),gabor=l2(q.texture[38:],c.texture[38:]),
        silhouette=l2(q.shape[:64],c.shape[:64]),hu=l2(q.shape[64:71],c.shape[64:71]),hog=l2(q.shape[71:],c.shape[71:]))
    grouped=dict(color=.9*ds['global_hsv']+.1*ds['spatial_hsv'],texture=.2*ds['glcm']+.8*ds['gabor'],
        shape=.72*ds['silhouette']+.10*ds['hu']+.18*ds['hog'])
    normalized={k:float(np.clip(v/(getattr(scaling,k).p95+1e-10),0,1)) for k,v in grouped.items()}
    contribution={k:weights[k]*v for k,v in normalized.items()}
    return ds,grouped,normalized,contribution,float(np.clip(1-sum(contribution.values()),0,1))


def main():
    cfg = get_settings()
    safe_cfg=cfg.model_dump(exclude={'database_url'})
    assert cfg.target_size == 224 and cfg.feature_version == 'v10-224-exif'
    assert [cfg.color_joint_weight,cfg.color_spatial_weight,cfg.texture_glcm_weight,cfg.texture_gabor_weight] == [.9,.1,.2,.8]
    protected=[ROOT/'.env',*sorted((ROOT/'app').rglob('*.py')),*sorted(cfg.scaler_dir.glob('*')),cfg.yolo_model,
        Path(r'C:\Users\ZEADYONE\Downloads\btl-nhom-18 (1).docx')]
    protected=[p for p in protected if p.is_file()]
    before={str(p):sha(p) for p in protected}
    source_index={}
    for p in sorted((ROOT/'app').rglob('*.py')):
        src=p.read_text(encoding='utf-8-sig'); tree=ast.parse(src)
        source_index[str(p.relative_to(ROOT))]={'sha256':sha(p),'lines':len(src.splitlines()),
            'symbols':[{'name':n.name,'line':n.lineno,'end':n.end_lineno,'kind':type(n).__name__} for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]}
    save('evidence/source_index.json',source_index)
    save('evidence/settings_redacted.json',safe_cfg)
    # This connection rejects any non-read-only SQL at PostgreSQL level.
    engine=create_engine(cfg.database_url, connect_args={'options':'-c default_transaction_read_only=on'})
    schema={}
    with engine.connect() as con:
        for key,sql in {
            'server':"SELECT current_database() AS database,version() AS version,current_setting('transaction_read_only') AS read_only",
            'columns':"SELECT table_name,column_name,data_type,udt_name,is_nullable,column_default,character_maximum_length FROM information_schema.columns WHERE table_schema='public' AND table_name IN ('images','image_features') ORDER BY table_name,ordinal_position",
            'constraints':"SELECT c.conrelid::regclass::text AS table_name,c.conname,pg_get_constraintdef(c.oid) AS definition FROM pg_constraint c WHERE c.conrelid IN ('images'::regclass,'image_features'::regclass)",
            'indexes':"SELECT tablename,indexname,indexdef FROM pg_indexes WHERE schemaname='public' AND tablename IN ('images','image_features')",
            'sizes':"SELECT 'images' AS table_name,pg_total_relation_size('images') AS bytes UNION ALL SELECT 'image_features',pg_total_relation_size('image_features')",
            'counts':"SELECT (SELECT count(*) FROM images) AS images,(SELECT count(*) FROM image_features) AS features,(SELECT count(*) FROM images i LEFT JOIN image_features f ON i.id=f.image_id WHERE f.id IS NULL) AS missing_features,(SELECT count(*) FROM image_features f LEFT JOIN images i ON f.image_id=i.id WHERE i.id IS NULL) AS orphan_features",
            'dimensions':"SELECT feature_version,cardinality(color_vector) AS color,cardinality(texture_vector) AS texture,cardinality(shape_vector) AS shape,count(*) AS n FROM image_features GROUP BY 1,2,3,4",
            'metadata_groups':"SELECT species,count(*) AS n FROM images GROUP BY species ORDER BY species",
        }.items(): schema[key]=[dict(r) for r in con.execute(text(sql)).mappings()]
        fingerprint_sql="SELECT md5(string_agg(row_to_json(t)::text,'' ORDER BY id)) AS digest FROM (SELECT * FROM {table}) t"
        db_before={t:con.execute(text(fingerprint_sql.format(table=t))).scalar_one() for t in ['images','image_features']}
    save('evidence/database_schema.json',schema)
    with Session(engine) as session:
        # Same unsorted SQL and joinedload as production search; do not fabricate an ID tie-break.
        records,sql_ms=elapsed(lambda:session.scalars(select(ImageRecord).options(joinedload(ImageRecord.feature)).join(ImageFeature).where(ImageFeature.feature_version==cfg.feature_version)).all())
        gallery=[FeatureBundle(np.array(r.feature.color_vector,dtype=np.float32),np.array(r.feature.texture_vector,dtype=np.float32),np.array(r.feature.shape_vector,dtype=np.float32)).validate() for r in records]
        meta=[dict(image_id=r.id,file_name=r.file_name,file_path=r.file_path,processed_path=r.processed_path,species=r.species,original_width=r.width,original_height=r.height) for r in records]
    # Freeze all actual comparison vectors in a report-owned artifact.
    np.savez_compressed(OUT/'evidence/gallery_vectors.npz',ids=np.array([m['image_id'] for m in meta]),color=np.stack([b.color for b in gallery]),texture=np.stack([b.texture for b in gallery]),shape=np.stack([b.shape for b in gallery]))
    save('evidence/gallery_metadata.json',meta)
    gallery_files={}
    gallery_info=[]
    for m in meta:
        p=Path(m['processed_path']); gallery_files[str(p)]=sha(p)
        im=core.load_image(p)
        gallery_info.append((im.shape[0],im.shape[1],im.shape[2] if im.ndim==3 else 1))
    before.update(gallery_files)
    source_root=Path(r'D:\PROJECT\DATA_SET')
    sources=sorted([p for p in source_root.rglob('*') if p.is_file() and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp','.bmp','.tif','.tiff'}])
    indexed={str(Path(m['file_path']).resolve()).casefold() for m in meta}
    source_audit={'root':str(source_root),'files':len(sources),'top_level_folders':len([p for p in source_root.iterdir() if p.is_dir()]),
        'missing_from_db':[str(p) for p in sources if str(p.resolve()).casefold() not in indexed],
        'processed_shapes':{str(s):gallery_info.count(s) for s in set(gallery_info)},'metadata_groups_are_not_verified_taxonomy':True}
    save('evidence/dataset_audit.json',source_audit)
    query_path=OUT/'source_word/media/image3.png'
    query_data=query_path.read_bytes(); query_hash=sha(query_path)
    hash_matches=[]
    for p in sources:
        if sha(p)==query_hash: hash_matches.append(str(p))
    hash_matches.extend([p for p,h in gallery_files.items() if h==query_hash])
    raw,decode_ms=elapsed(lambda:core.decode_image(query_data))
    segmenter=core.YoloBirdSegmenter(cfg)
    model,model_load_ms=elapsed(segmenter._load)
    class Tap:
        def predict(self,**kwargs):
            self.last_kwargs={k:v for k,v in kwargs.items() if k!='source'}
            value=model.predict(**kwargs); self.result=value[0]; return value
    tap=Tap();segmenter._model=tap
    pipeline,artifact_ms=elapsed(lambda:BirdCBIRPipeline.from_saved_artifacts(cfg,segmenter=segmenter))
    original_mask,yolo_ms=elapsed(lambda:segmenter.segment(raw[:,:,:3]))
    processed,preprocess_ms=elapsed(lambda:core.normalize_bird(raw[:,:,:3],original_mask,settings=cfg,flip_horizontal=False))
    bundle,extract_ms=elapsed(lambda:pipeline.extractor.extract(processed.image,processed.mask))
    query,scaler_ms=elapsed(lambda:pipeline.normalize(bundle))
    ranked,rank_ms=elapsed(lambda:pipeline.rank(query,gallery,mask_quality=processed.quality.quality_score,top_k=5))
    image,mask=processed.image,processed.mask
    weights=effective_weights(processed.quality.quality_score,cfg)
    # Capture every actual model candidate and the selector score.
    yolo_candidates=[]
    result=tap.result
    for idx,(cls,conf,box,rm) in enumerate(zip(result.boxes.cls.cpu().numpy(),result.boxes.conf.cpu().numpy(),result.boxes.xyxy.cpu().numpy(),result.masks.data.cpu().numpy())):
        name=result.names[int(cls)]; mb=np.squeeze(rm).astype(np.float32)
        if mb.shape!=original_mask.shape: mb=cv2.resize(mb,(raw.shape[1],raw.shape[0]),interpolation=cv2.INTER_LINEAR)
        binary=mb>.5
        yolo_candidates.append(dict(index=idx,class_id=int(cls),name=name,confidence=float(conf),xyxy=box,raw_mask_shape=rm.shape,area_ratio=float(binary.mean()),selector_score=float(conf*np.sqrt(max(binary.mean(),1e-8))),eligible=name.lower()=='bird' and conf>=cfg.yolo_confidence,selected=bool(np.array_equal(binary,original_mask))))
    # Color pipeline: preserve weighted counts -> circular smoothing -> regional L1.
    hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
    bbox=core.mask_bbox(mask); x1,y1,x2,y2=bbox
    boundaries=np.linspace(x1,x2,4,dtype=int)
    color_stages=[]
    for r,bins in [(-1,(18,4,4)),(0,(12,3,2)),(1,(12,3,2)),(2,(12,3,2))]:
        m=mask.copy()
        if r>=0:
            m[:]=False;m[y1:y2,boundaries[r]:boundaries[r+1]]=mask[y1:y2,boundaries[r]:boundaries[r+1]]
        pixels=hsv[m];ws=.1+.9*pixels[:,1].astype(np.float32)/255
        counts=np.histogramdd(pixels.astype(np.float32),bins=bins,range=((0,180),(0,256),(0,256)),weights=ws)[0].astype(np.float32)
        smooth=.5*counts+.25*np.roll(counts,1,0)+.25*np.roll(counts,-1,0)
        normalized=smooth.ravel()/float(smooth.sum()) if smooth.sum()>0 else np.zeros(np.prod(bins))
        expected=bundle.color[:288] if r==-1 else bundle.color[288+72*r:360+72*r]
        np.testing.assert_allclose(normalized,expected,atol=1e-7)
        color_stages.append(dict(region=r,bins=bins,foreground_pixels=int(m.sum()),weighted_counts=counts.ravel(),smoothed_counts=smooth.ravel(),sum_weights=float(ws.sum()),normalized=normalized))
    py,px=np.argwhere(mask)[len(np.argwhere(mask))//2]
    hp,sp,vp=[int(v) for v in hsv[py,px]]
    color_pixel=dict(x=int(px),y=int(py),bgr=image[py,px],hsv=[hp,sp,vp],weight=float(.1+.9*np.float32(sp)/255),global_bin=[hp//10,sp//64,vp//64],global_flat=16*(hp//10)+4*(sp//64)+vp//64)
    # GLCM trace and independent moments.
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    quantized=np.minimum(gray.astype(np.uint16)*32//256,31).astype(np.uint8)
    glcm_stages=[]
    for dy,dx in [(0,1),(-1,1),(-1,0),(-1,-1)]:
        P=texture._masked_glcm(quantized,mask,dy,dx)
        glcm_stages.append(dict(dy=dy,dx=dx,matrix=P,stats=texture._glcm_properties(P)))
    pairs=np.argwhere(mask[:,:-1]&mask[:,1:]); yy,xx=pairs[len(pairs)//2]
    glcm_pair=dict(y=int(yy),x=int(xx),neighbor=[int(yy),int(xx+1)],gray=[int(gray[yy,xx]),int(gray[yy,xx+1])],quantized=[int(quantized[yy,xx]),int(quantized[yy,xx+1])])
    # Gabor real response, valid-mask erosion and statistics.
    gg=gray.astype(np.float32)/255;fill=float(gg[mask].mean());gg[~mask]=fill
    ginput=cv2.resize(gg,(128,128),interpolation=cv2.INTER_AREA)
    gmask=cv2.resize(mask.astype(np.uint8),(128,128),interpolation=cv2.INTER_NEAREST)
    gabors=[]; responses=[]
    for j,(wl,kernel) in enumerate(gabor.GABOR_KERNELS):
        radius=max(1,round(wl/2));valid=cv2.erode(gmask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*radius+1,2*radius+1))).astype(bool)
        fallback=not np.any(valid)
        if fallback:valid=gmask.astype(bool)
        response=np.abs(cv2.filter2D(ginput,cv2.CV_32F,kernel,borderType=cv2.BORDER_REFLECT));responses.append(response)
        gabors.append(dict(index=j,wavelength=wl,orientation=j%6*np.pi/6,sigma=.56*wl,kernel_size=kernel.shape[0],kernel_mean=float(kernel.mean()),kernel_l2=float(np.linalg.norm(kernel)),kernel_flip_error=float(np.max(np.abs(kernel-kernel[::-1,::-1]))),erosion_radius=radius,valid_pixels=int(valid.sum()),fallback=fallback,mean=float(response[valid].mean()),std=float(response[valid].std())))
    np.testing.assert_allclose([v for d in gabors for v in [d['mean'],d['std']]],bundle.texture[38:],atol=1e-7)
    smask=shape._bbox_normalized_mask(mask)
    occupancy=np.array([[smask[r*16:(r+1)*16,c*16:(c+1)*16].mean() for c in range(8)] for r in range(8)])
    np.testing.assert_allclose(occupancy.ravel(),bundle.shape[:64],atol=0)
    moments=cv2.moments(mask.astype(np.uint8),binaryImage=True)
    phi=cv2.HuMoments(moments).ravel()
    n20,n02,n11,n30,n12,n21,n03=[moments[k] for k in ['nu20','nu02','nu11','nu30','nu12','nu21','nu03']]
    A,B,C,D=n30+n12,n21+n03,n30-3*n12,3*n21-n03
    manual_phi=np.array([n20+n02,(n20-n02)**2+4*n11*n11,C*C+D*D,A*A+B*B,C*A*(A*A-3*B*B)+D*B*(3*A*A-B*B),(n20-n02)*(A*A-B*B)+4*n11*A*B,D*A*(A*A-3*B*B)-C*B*(3*A*A-B*B)])
    np.testing.assert_allclose(phi,manual_phi,rtol=1e-10,atol=1e-25)
    # Installed HOG's actual cell histogram + independent central differences and normalization.
    hgray=gray.astype(np.float32)/255;hgray[~mask]=0
    hinput=cv2.resize(hgray,(160,160),interpolation=cv2.INTER_AREA);J=np.sqrt(hinput)
    gy,gx=_hog._hog_channel_gradient(J)
    hist=np.zeros((10,10,9),dtype=float)
    _hoghistogram.hog_histograms(gx.astype(float),gy.astype(float),16,16,160,160,10,10,9,hist)
    mag=np.hypot(gx.astype(float),gy.astype(float));ang=np.rad2deg(np.arctan2(gy.astype(float),gx.astype(float)))%180
    mh=np.zeros_like(hist)
    for r in range(10):
        for c in range(10):
            m=mag[r*16:r*16+16,c*16:c*16+16];a=ang[r*16:r*16+16,c*16:c*16+16]
            mh[r,c]=[m[(a>=20*k)&(a<20*(k+1))].sum()/256 for k in range(9)]
    hist_error=float(np.max(np.abs(hist-mh)))
    # Cython uses a float accumulator, so small error is expected.
    np.testing.assert_allclose(hist,mh,rtol=2e-6,atol=1e-8)
    reconstructed=[]
    for r in range(9):
        for c in range(9):
            v=hist[r:r+2,c:c+2].copy();u=v/np.sqrt((v*v).sum()+1e-10);clip=np.minimum(u,.2);z=clip/np.sqrt((clip*clip).sum()+1e-10);reconstructed.extend(z.ravel())
    np.testing.assert_allclose(reconstructed,bundle.shape[71:],rtol=2e-6,atol=1e-7)
    hv,hvis=hog(hinput,orientations=9,pixels_per_cell=(16,16),cells_per_block=(2,2),block_norm='L2-Hys',transform_sqrt=True,visualize=True,feature_vector=True)
    np.testing.assert_allclose(hv,bundle.shape[71:],atol=1e-7)
    cr,cc=np.unravel_index(np.argmax(hist.sum(axis=2)),(10,10));br,bc=min(cr,8),min(cc,8)
    block=hist[br:br+2,bc:bc+2].ravel();u=block/np.sqrt(np.dot(block,block)+1e-10);cl=np.minimum(u,.2);hz=cl/np.sqrt(np.dot(cl,cl)+1e-10)
    max_y,max_x=np.unravel_index(np.argmax(mag[1:-1,1:-1]),(158,158));max_y+=1;max_x+=1
    hog_trace=dict(size=160,cells=[10,10],blocks=[9,9],eps=1e-5,pixel=dict(y=max_y,x=max_x,J_center=float(J[max_y,max_x]),J_left=float(J[max_y,max_x-1]),J_right=float(J[max_y,max_x+1]),J_up=float(J[max_y-1,max_x]),J_down=float(J[max_y+1,max_x]),gx=float(gx[max_y,max_x]),gy=float(gy[max_y,max_x]),magnitude=float(mag[max_y,max_x]),angle=float(ang[max_y,max_x]),bin=int(ang[max_y,max_x]//20)),cell=dict(row=int(cr),col=int(cc),histogram=hist[cr,cc]),block=dict(row=int(br),col=int(bc),before=block,first_norm=u,clipped=cl,renormalized=hz,flat_start=int((br*9+bc)*36)),histogram_reconstruction_max_error=hist_error,full_hog_max_error=float(np.max(np.abs(np.array(reconstructed)-bundle.shape[71:]))))
    # Scaler details and independent application checks.
    scalers={}
    for name,rawv,z in [('glcm',bundle.texture[28:38],query.texture[28:38]),('gabor',bundle.texture[38:],query.texture[38:]),('hu',bundle.shape[64:71],query.shape[64:71])]:
        s=getattr(pipeline.normalizers,name); manual=(rawv.astype(float)-s.mean_)/s.scale_
        np.testing.assert_allclose(manual,z,rtol=2e-6,atol=1e-6)
        scalers[name]=dict(mean=s.mean_,var=s.var_,scale=s.scale_,n_samples_seen=s.n_samples_seen_,input=rawv,transformed=z)
    # Independent distances for the WHOLE gallery, then Top5 check.
    independent=[independent_dist(query,c,cfg,pipeline.distance_scaling,weights) for c in gallery]
    inds=sorted(range(len(gallery)),key=lambda i:independent[i][-1],reverse=True)[:5]
    assert inds == [r.candidate_index for r in ranked]
    max_group_error=max(max(abs(v-getattr(component_distances(query,c,cfg),k)) for k,v in independent[i][1].items()) for i,c in enumerate(gallery))
    top=[];distance_rows=[]
    for rank,match in enumerate(ranked,1):
        i=match.candidate_index; ds,grouped,norm,contrib,score=independent[i]
        np.testing.assert_allclose(score,match.similarity,atol=1e-12)
        item=dict(rank=rank,**meta[i],descriptor_distances=ds,group_distances=grouped,normalized_distances=norm,group_contributions=contrib,weights=weights,similarity=score,group_similarities={k:1-v for k,v in norm.items()})
        top.append(item)
        distance_rows.append(dict(rank=rank,image_id=meta[i]['image_id'],file_name=meta[i]['file_name'],metadata=meta[i]['species'],**{'d_'+k:v for k,v in ds.items()},**{'group_'+k:v for k,v in grouped.items()},**{'p95_'+k:getattr(pipeline.distance_scaling,k).p95 for k in norm},**{'normalized_'+k:v for k,v in norm.items()},**{'W_'+k:v for k,v in weights.items()},**{'contribution_'+k:v for k,v in contrib.items()},D=sum(contrib.values()),similarity=score))
    write_csv('TOP5_DISTANCE_BREAKDOWN.csv',distance_rows)
    feature_rows=[]
    for name,rv,z,group,offset in [('global_hsv',bundle.color[:288],query.color[:288],'color',0),('spatial_hsv',bundle.color[288:],query.color[288:],'color',288),('glcm',bundle.texture[28:38],query.texture[28:38],'texture',28),('gabor',bundle.texture[38:],query.texture[38:],'texture',38),('silhouette',bundle.shape[:64],query.shape[:64],'shape',0),('hu',bundle.shape[64:71],query.shape[64:71],'shape',64),('hog',bundle.shape[71:],query.shape[71:],'shape',71)]:
        for j,(a,zv) in enumerate(zip(rv,z)):
            meaning='';count='';smooth='';phi_value='';mean='';scale=''
            if name=='global_hsv':
                h,s,v=np.unravel_index(j,(18,4,4));meaning=f'h={h};s={s};v={v}';count=color_stages[0]['weighted_counts'][j];smooth=color_stages[0]['smoothed_counts'][j]
            elif name=='spatial_hsv':
                r,h,s,v=np.unravel_index(j,(3,12,3,2));meaning=f'r={r};h={h};s={s};v={v}';count=color_stages[r+1]['weighted_counts'][j%72];smooth=color_stages[r+1]['smoothed_counts'][j%72]
            elif name=='glcm':meaning=['contrast','energy','homogeneity','correlation','entropy'][j//2]+'_'+['mean','std'][j%2]
            elif name=='gabor':meaning=f'lambda={gabors[j//2]["wavelength"]};theta={gabors[j//2]["orientation"]};'+['mean','std'][j%2]
            elif name=='silhouette':meaning=f'row={j//8};col={j%8};foreground_fraction'
            elif name=='hu':meaning=f'phi{j+1}_signed_log';phi_value=phi[j]
            elif name=='hog':
                brr,bcc,rr,ccc,k=np.unravel_index(j,(9,9,2,2,9));meaning=f'block=({brr},{bcc});cell=({rr},{ccc});bin={k};angle=[{20*k},{20*(k+1)})'
            if name in scalers:mean=scalers[name]['mean'][j];scale=scalers[name]['scale'][j]
            feature_rows.append(dict(descriptor=name,index=j,group=group,stored_group_index=offset+j,meaning=meaning,weighted_count=count,smoothed_count=smooth,hu_raw=phi_value,raw_descriptor=float(a),scaler_mean=mean,scaler_scale=scale,comparison_value=float(zv)))
    write_csv('QUERY_FEATURES.csv',feature_rows)
    assert len(feature_rows)==3537
    cleaned=core.clean_mask(original_mask,cfg.morphology_kernel)
    padded=core._padded_bbox(core.mask_bbox(cleaned),cleaned.shape,cfg.bbox_padding)
    cw,ch=padded[2]-padded[0],padded[3]-padded[1];resize_scale=min(224/cw,224/ch)
    nw,nh=round(cw*resize_scale),round(ch*resize_scale)
    # Functional verification stays entirely in memory.
    checks=[]
    for label,data in [('empty',b''),('corrupt',b'not an image')]:
        try:core.decode_image(data);ok=False;message='unexpected success'
        except ValueError as exc:ok=True;message=str(exc)
        checks.append(dict(test=label,passed=ok,message=message))
    small=pipeline.rank(query,gallery[:2],mask_quality=processed.quality.quality_score,top_k=5)
    checks.append(dict(test='gallery_smaller_than_k',passed=len(small)==2,returned=len(small)))
    times=[]
    for _ in range(5):
        again,ms=elapsed(lambda:pipeline.rank(query,gallery,mask_quality=processed.quality.quality_score,top_k=5));times.append(ms)
        assert [r.candidate_index for r in again]==inds
    checks.append(dict(test='repeat_top5_5_runs_same_input_order',passed=True))
    # Save pixel arrays needed to reproduce every intermediate image without rerunning YOLO.
    np.savez_compressed(OUT/'evidence/query_arrays.npz',original=raw,selected_mask=original_mask,cleaned_mask=cleaned,image=image,mask=mask,crop_image=processed.cropped_image,crop_mask=processed.cropped_mask,hsv=hsv,gray=gray,quantized=quantized,gabor_input=ginput,gabor_mask=gmask,gabor_responses=np.stack(responses),silhouette128=smask,hog_input=hinput,hog_sqrt=J,hog_gx=gx,hog_gy=gy,hog_magnitude=mag,hog_angles=ang,hog_histograms=hist,hog_visual=hvis,raw_color=bundle.color,raw_texture=bundle.texture,raw_shape=bundle.shape,normalized_color=query.color,normalized_texture=query.texture,normalized_shape=query.shape)
    trace=dict(project=str(ROOT),query=dict(source=str(query_path),source_description='Ảnh image3.png trích nguyên byte từ media của Word do người dùng cung cấp; có nền cành cây',sha256=query_hash,byte_identical_gallery_or_source_matches=hash_matches,novelty_limit='Không trùng byte/path trong bộ hiện tại; chưa kiểm chứng các bản crop/re-encode gần trùng, không là test độc lập'),settings=safe_cfg,profile=json.loads((cfg.scaler_dir/'profile.json').read_text(encoding='utf-8')),gallery_count=len(gallery),gallery_sql_no_order_by=True,preprocessing=dict(raw_shape=raw.shape,decoded_dtype=str(raw.dtype),flip_horizontal=False,model=str(cfg.yolo_model),model_sha256=before[str(cfg.yolo_model)],yolo_kwargs=tap.last_kwargs,predictor_imgsz=getattr(getattr(model,'predictor',None),'imgsz',None),candidates=yolo_candidates,original_selected_area=int(original_mask.sum()),cleaned_area=int(cleaned.sum()),quality=asdict(processed.quality),bbox_clean=core.mask_bbox(cleaned),padded_bbox=padded,crop_shape=processed.cropped_image.shape,resize_scale=resize_scale,resized_wh=[nw,nh],pad_xy=[(224-nw)//2,(224-nh)//2],output_shape=image.shape,output_mask_area=int(mask.sum()),output_mask_bbox=bbox),color=dict(pixel=color_pixel,spatial_boundaries=boundaries,stages=color_stages),glcm=dict(levels=32,pair_example=glcm_pair,directions=glcm_stages,raw10=bundle.texture[28:38]),gabor=dict(foreground_fill=fill,filters=gabors),silhouette=dict(grid=occupancy,example_cell=dict(row=3,col=3,foreground=int(smask[48:64,48:64].sum()),total=256,value=float(occupancy[3,3]))),hu=dict(moments=moments,phi=phi,manual_phi=manual_phi,signed_log=bundle.shape[64:71],standardized=query.shape[64:71]),hog=hog_trace,scalers=scalers,distance_scaling=asdict(pipeline.distance_scaling),weights=weights,top5=top,timing_ms=dict(decode=decode_ms,model_load=model_load_ms,artifact_load=artifact_ms,yolo_cold_first=yolo_ms,crop_resize_pad=preprocess_ms,extract_all=extract_ms,scaler=scaler_ms,sql_materialization=sql_ms,rank_first=rank_ms,rank_warm_5=times,scope='perf_counter local machine; SQL excludes engine creation, first YOLO includes predictor setup; rank excludes SQL/extraction/I/O'),verification=dict(independent_top5_matches=True,all_gallery_max_group_distance_error=max_group_error,hu_formula_max_error=float(np.max(np.abs(phi-manual_phi))),functional_checks=checks),arrays='evidence/query_arrays.npz',gallery_snapshot='evidence/gallery_vectors.npz')
    save('QUERY_TRACE.json',trace)
    save('evidence/functional_checks.json',checks)
    versions={p:md.version(p) for p in ['numpy','opencv-python','scikit-image','scikit-learn','ultralytics','torch','sqlalchemy','psycopg','fastapi','uvicorn','pydantic','pydantic-settings','pillow','jinja2','joblib']}
    save('evidence/environment.json',dict(python=sys.version,executable=sys.executable,platform=platform.platform(),cpu=platform.processor(),versions=versions))
    with engine.connect() as con:
        db_after={t:con.execute(text(fingerprint_sql.format(table=t))).scalar_one() for t in ['images','image_features']}
    after={p:sha(p) for p in before}
    protection=dict(protected_count=len(before),file_sha256_before=before,file_sha256_after=after,files_unchanged=before==after,db_rows_md5_before=db_before,db_rows_md5_after=db_after,db_unchanged=db_before==db_after,transaction_read_only=schema['server'][0]['read_only'],note='File checks cover .env (hash only), app source, active artifacts/model, original Word and every gallery PNG; no secrets exported.')
    save('evidence/production_protection.json',protection)
    assert protection['files_unchanged'] and protection['db_unchanged']
    print(json.dumps(dict(images=len(gallery),query_shape=raw.shape,quality=asdict(processed.quality),top5=[dict(rank=d['rank'],id=d['image_id'],name=d['file_name'],score=d['similarity']) for d in top],timing=trace['timing_ms'],checks=trace['verification'],protected=True),ensure_ascii=False,default=serial))


if __name__=='__main__': main()

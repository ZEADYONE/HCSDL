"""Small public CLI; all math remains in the same modules used by the web app."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from app.config import PROJECT_ROOT, get_settings
from app.database import SessionLocal, create_database_if_missing, create_tables
from app.datasets.rebuild import collect_images, index_dataset
from app.datasets.incremental import bundle_for, commit_prepared, prepare, read_records
from app.datasets.snapshot import restore_snapshot
from app.features.extractor import COLOR_DIM,SHAPE_DIM,TEXTURE_DIM
from app.models import ImageFeature,ImageRecord
from app.pipeline import BirdCBIRPipeline
from app.preprocessing.core import YoloBirdSegmenter,load_image,preprocess_array,rgba_image,write_image


def json_print(value) -> None:
    print(json.dumps(value,ensure_ascii=False,indent=2),flush=True)


def parser() -> argparse.ArgumentParser:
    p=argparse.ArgumentParser(description='Bird CBIR: preprocess → extract → store → retrieve')
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('init-db',help='Create the configured PostgreSQL DB/tables if missing')
    restore=sub.add_parser('restore',help='Restore the included gallery; database MUST be empty')
    restore.add_argument('--snapshot',type=Path,default=PROJECT_ROOT/'data/snapshots/gallery_v11_7features.jsonl.gz')
    pre=sub.add_parser('preprocess',help='Create normalized PNG RGBA images, WITHOUT DB writes')
    pre.add_argument('--input',type=Path,required=True)
    pre.add_argument('--output',type=Path,required=True)
    pre.add_argument('--already-preprocessed',action='store_true')
    pre.add_argument('--flip-horizontal',action='store_true')
    index=sub.add_parser('index',help='Extract/store: append by default; rebuild only on empty DB')
    index.add_argument('--dataset',type=Path,nargs='+',required=True)
    index.add_argument('--mode',choices=['append','rebuild'],default='append')
    index.add_argument('--already-preprocessed',action='store_true')
    index.add_argument('--prepare-only',action='store_true',help='Append: stage without committing')
    commit=sub.add_parser('commit',help='INSERT a previously prepared append batch')
    commit.add_argument('--report',type=Path,required=True)
    search=sub.add_parser('search',help='Run the production pipeline and print Top-K JSON')
    search.add_argument('image',type=Path)
    search.add_argument('--top-k',type=int,default=5)
    search.add_argument('--already-preprocessed',action='store_true')
    search.add_argument('--flip-horizontal',action='store_true')
    check=sub.add_parser('check',help='Check DB, model, vectors and normalization artifacts')
    check.add_argument('--full',action='store_true',help='Validate all gallery vector dimensions')
    serve=sub.add_parser('serve',help='Start the web/API on port8001 by default')
    serve.add_argument('--host',default='127.0.0.1')
    serve.add_argument('--port',type=int,default=8001)
    serve.add_argument('--reload',action='store_true')
    return p


def preprocess(args,config) -> int:
    input_root,output=args.input.resolve(),args.output.resolve()
    if output==input_root or output.is_relative_to(input_root) or input_root.is_relative_to(output):
        raise ValueError('Input/output directories must not overlap')
    if output.exists() and any(output.iterdir()):
        raise FileExistsError('Choose a new/empty output directory')
    files=collect_images([input_root]); output.mkdir(parents=True,exist_ok=True)
    segmenter=None if args.already_preprocessed else YoloBirdSegmenter(config)
    errors=0
    with (output/'manifest.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream); writer.writerow(['source','output','status','mask_quality','error'])
        for source,root in files:
            try:
                result=preprocess_array(load_image(source),already_preprocessed=args.already_preprocessed,
                    flip_horizontal=args.flip_horizontal,segmenter=segmenter,settings=config)
                relative=source.relative_to(root)
                target=output/relative.parent/(relative.name+'.png')
                write_image(target,rgba_image(result.image,result.mask))
                writer.writerow([str(source),str(target),'ok',result.quality.quality_score,''])
            except Exception as exc:
                errors+=1; writer.writerow([str(source),'','failed','',f'{type(exc).__name__}: {exc}'])
            stream.flush()
    json_print({'discovered':len(files),'processed':len(files)-errors,'failed':errors,'output':str(output)})
    return 2 if errors else 0


def run(args) -> int:
    config=get_settings(); config.ensure_directories()
    if args.command=='serve':
        import uvicorn
        uvicorn.run('app.main:app',host=args.host,port=args.port,reload=args.reload); return 0
    if args.command in ('preprocess','index','search'):
        import torch
        torch.set_num_threads(4)
    if args.command=='init-db':
        created=create_database_if_missing(); create_tables()
        json_print({'database':make_url(config.database_url).database,'created':created,'tables_ready':True}); return 0
    if args.command=='preprocess': return preprocess(args,config)
    with SessionLocal() as session:
        if args.command=='restore':
            json_print(restore_snapshot(session,args.snapshot,config)); return 0
        if args.command=='commit':
            commit_prepared(session,args.report,config=config); return 0
        if args.command=='index':
            if args.mode=='rebuild':
                if session.scalar(select(func.count()).select_from(ImageRecord)):
                    raise ValueError('Rebuild is allowed only for an empty DB. Use append to preserve current vectors.')
                if args.prepare_only: raise ValueError('--prepare-only is only for append')
                summary=index_dataset(session,args.dataset,already_preprocessed=args.already_preprocessed,settings=config)
                json_print(vars(summary)); return 2 if summary.failed else 0
            if len(args.dataset)!=1: raise ValueError('Append one dataset root per batch')
            tag=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            report=PROJECT_ROOT/'runs'/f'import_{tag}'
            result=prepare(session,args.dataset[0],config.processed_dir/f'import_{tag}',report,
                config=config,already_preprocessed=args.already_preprocessed)
            if not args.prepare_only: commit_prepared(session,report,config=config)
            return 2 if result['statuses'].get('failed') else 0
        records=read_records(session)
        if args.command=='check':
            if args.full:
                for record in records: bundle_for(record)
            ready=[config.yolo_model,config.distance_stats_path]+[config.scaler_dir/name for name in
                ('glcm_scaler.joblib','gabor_scaler.joblib','hu_scaler.joblib')]
            missing=[str(p) for p in ready if not p.is_file()]
            wrong=[r.id for r in records if r.feature is None or r.feature.feature_version!=config.feature_version]
            json_print({'database':make_url(config.database_url).database,'images':len(records),
                'features':session.scalar(select(func.count()).select_from(ImageFeature)),
                'feature_version':config.feature_version,'target_size':config.target_size,
                'scaler_dir':str(config.scaler_dir),
                'stored_dimensions':COLOR_DIM+TEXTURE_DIM+SHAPE_DIM,
                'active_dimensions':config.active_dimensions,
                'missing_artifacts':missing,
                'incompatible_ids':wrong,'processed_dir':str(config.processed_dir)})
            return 2 if missing or wrong else 0
        if args.command=='search':
            if args.top_k<=0: raise ValueError('--top-k must be positive')
            records=[r for r in records if r.feature is not None and r.feature.feature_version==config.feature_version]
            if not records: raise ValueError('Gallery is empty. Restore the included snapshot or index a dataset.')
            pipeline=BirdCBIRPipeline.from_saved_artifacts(config)
            tick=perf_counter()
            result=pipeline.process(load_image(args.image),already_preprocessed=args.already_preprocessed,
                flip_horizontal=args.flip_horizontal)
            query=pipeline.normalize(result.features)
            matches=pipeline.rank(query,[bundle_for(r) for r in records],
                mask_quality=result.processed.quality.quality_score,top_k=args.top_k)
            json_print({'query':str(args.image.resolve()),'feature_version':config.feature_version,
                'seconds':perf_counter()-tick,'gallery':len(records),'results':[
                    {'rank':rank,'image_id':records[m.candidate_index].id,
                     'file_name':records[m.candidate_index].file_name,'folder_metadata':records[m.candidate_index].species,
                     'similarity':m.similarity,'color':m.color_similarity,'texture':m.texture_similarity,'shape':m.shape_similarity}
                    for rank,m in enumerate(matches,1)]}); return 0
    return 0


def main() -> int:
    args=parser().parse_args()
    try:
        return run(args)
    except SQLAlchemyError as exc:
        print(f'Database error ({type(exc).__name__}). Check .env and run init-db. No URL/password is printed.')
        return 2
    except (ValueError,FileNotFoundError,FileExistsError,RuntimeError) as exc:
        print(f'Error: {exc}'); return 2

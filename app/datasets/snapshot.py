"""Restore a portable normalized-vector gallery into an EMPTY database only."""
from __future__ import annotations

from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from sqlalchemy import func, select, text

from app.config import Settings
from app.features.extractor import COLOR_DIM, TEXTURE_DIM, SHAPE_DIM, FeatureBundle
from app.models import ImageFeature, ImageRecord


def file_hash(path: Path) -> str:
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): digest.update(block)
    return digest.hexdigest()


def safe_asset(root: Path, relative: str) -> Path:
    candidate=(root/relative).resolve()
    if not candidate.is_relative_to(root.resolve()) or candidate==root.resolve():
        raise ValueError('Snapshot contains an unsafe asset path')
    return candidate


def read_snapshot(path: Path, config: Settings) -> tuple[dict,list[dict]]:
    with gzip.open(path,'rt',encoding='utf-8') as stream:
        header=json.loads(next(stream))
        rows=[json.loads(line) for line in stream if line.strip()]
    if header.get('format')!=1 or header.get('feature_version')!=config.feature_version:
        raise ValueError('Snapshot format/feature version does not match configuration')
    if header.get('dimensions')!={'color':COLOR_DIM,'texture':TEXTURE_DIM,'shape':SHAPE_DIM}:
        raise ValueError('Unexpected vector layout')
    if len(rows)!=header['image_count']:
        raise ValueError('Snapshot row count mismatch')
    if len({r['id'] for r in rows})!=len(rows) or len({r['source_path'] for r in rows})!=len(rows):
        raise ValueError('Duplicate IDs or source keys in snapshot')
    for name,expected in header['model_artifact_sha256'].items():
        asset=safe_asset(config.scaler_dir,name)
        if file_hash(asset)!=expected:
            raise ValueError(f'Normalization artifact differs: {name}')
    for row in rows:
        FeatureBundle(*(np.asarray(row[k],dtype=np.float32) for k in ('color','texture','shape'))).validate()
        asset=safe_asset(config.processed_dir,row['processed_relative'])
        if file_hash(asset)!=row['processed_sha256']:
            raise ValueError(f'Processed image differs: {row["id"]}')
    return header,rows


def restore_snapshot(session, path: Path, config: Settings) -> dict:
    if session.scalar(select(func.count()).select_from(ImageRecord)) or session.scalar(
        select(func.count()).select_from(ImageFeature)):
        raise ValueError('Restore requires empty tables; existing data will NOT be overwritten')
    header,rows=read_snapshot(path,config)
    try:
        for row in rows:
            record=ImageRecord(id=row['id'],file_name=row['file_name'],file_path=row['source_path'],
                processed_path=str(safe_asset(config.processed_dir,row['processed_relative'])),
                species=row['folder_metadata'],width=row['width'],height=row['height'],
                created_at=datetime.fromisoformat(row['created_at']))
            record.feature=ImageFeature(id=row['feature_id'],feature_version=header['feature_version'],
                color_vector=row['color'],texture_vector=row['texture'],shape_vector=row['shape'],
                created_at=datetime.fromisoformat(row['feature_created_at']))
            session.add(record)
        session.flush()
        for table in ('images','image_features'):
            session.execute(text(f"SELECT setval(pg_get_serial_sequence('{table}','id'), "
                f"COALESCE((SELECT max(id) FROM {table}),1), (SELECT count(*)>0 FROM {table}))"))
        session.commit()
    except Exception:
        session.rollback(); raise
    return {'restored':len(rows),'feature_version':header['feature_version'],
        'processed_root':str(config.processed_dir),'scalers_refit':False,'source_database_modified':False}

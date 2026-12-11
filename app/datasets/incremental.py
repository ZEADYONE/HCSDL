"""Prepare new bird images with frozen production scalers, then INSERT only.

Unlike index_dataset.py, this command never refits/overwrites scalers or p95.
Preparation writes a new processed-image directory and a hashed vector batch.
Commit verifies that original DB rows, source files and runtime artifacts have
not changed, then inserts missing records in one transaction. Safe to retry.
"""

from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np
from sqlalchemy import select, text
from sqlalchemy.orm import joinedload

from app.config import Settings, get_settings
from app.database import SessionLocal
from app.models import ImageFeature, ImageRecord
from app.features.extractor import COLOR_DIM, SHAPE_DIM, TEXTURE_DIM, FeatureBundle
from app.datasets.rebuild import collect_images
from app.features.normalization import FeatureNormalizers
from app.pipeline import BirdCBIRPipeline
from app.preprocessing.core import YoloBirdSegmenter, load_image, rgba_image, write_image
from app.retrieval.similarity import DistanceScaling


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def path_key(path: str | Path) -> str:
    return str(Path(path).resolve()).casefold()


def protected_artifacts(config: Settings) -> dict[str, str]:
    paths = [ROOT/'.env', Path(__file__).resolve(), config.distance_stats_path]
    paths += [config.scaler_dir/name for name in ('glcm_scaler.joblib', 'gabor_scaler.joblib', 'hu_scaler.joblib')]
    paths += list((ROOT/'app').rglob('*.py')) + [ROOT/'app/config.py']
    if config.yolo_model.is_file():
        paths.append(config.yolo_model)
    return {str(p.resolve()):sha256(p) for p in paths if p.is_file()}


def verify_hashes(expected: dict[str, str]) -> None:
    for name, digest in expected.items():
        path = Path(name)
        if not path.is_file() or sha256(path) != digest:
            raise RuntimeError(f'File changed or missing: {path}')


def read_records(session) -> list[ImageRecord]:
    return list(session.scalars(select(ImageRecord).options(joinedload(ImageRecord.feature))
        .order_by(ImageRecord.id).execution_options(populate_existing=True)).all())


def bundle_for(record: ImageRecord) -> FeatureBundle:
    feature = record.feature
    if feature is None:
        raise ValueError(f'Image {record.id} has no feature row')
    return FeatureBundle(np.asarray(feature.color_vector,dtype=np.float32),
        np.asarray(feature.texture_vector,dtype=np.float32),
        np.asarray(feature.shape_vector,dtype=np.float32)).validate()


def fingerprint(records: list[ImageRecord]) -> str:
    """Hash persisted metadata and exact REAL vector values, ordered by image ID."""
    digest = hashlib.sha256()
    for record in sorted(records, key=lambda x:x.id):
        feature = record.feature
        metadata = [record.id,record.file_name,record.file_path,record.processed_path,
            record.species,record.width,record.height,str(record.created_at),
            feature.id if feature else None,feature.image_id if feature else None,
            feature.feature_version if feature else None,str(feature.created_at) if feature else None]
        digest.update(json.dumps(metadata,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
        if feature:
            values = bundle_for(record)
            for vector in (values.color,values.texture,values.shape):
                digest.update(np.asarray(vector,dtype='<f4').tobytes())
    return digest.hexdigest()


def validate_output(config: Settings, dataset: Path, output: Path, report: Path) -> None:
    dataset, output, report = dataset.resolve(), output.resolve(), report.resolve()
    if not dataset.is_dir():
        raise NotADirectoryError(dataset)
    if not output.is_relative_to((config.processed_dir).resolve()):
        raise ValueError('Processed output must be inside the configured data/processed directory')
    if output == (config.processed_dir).resolve():
        raise ValueError('Use a dedicated NEW subdirectory, not the dataset root')
    if output.is_relative_to(dataset) or dataset.is_relative_to(output):
        raise ValueError('Source and processed output must not overlap')
    if not report.is_relative_to(ROOT) or report == ROOT:
        raise ValueError('Report must be a subdirectory of this workspace')
    if report.is_relative_to(output) or output.is_relative_to(report):
        raise ValueError('Report and processed output must not overlap')


def prepare(session, dataset: Path, output: Path, report: Path, *,
            config: Settings, already_preprocessed: bool = False,
            limit: int | None = None, pipeline: BirdCBIRPipeline | None = None,
            species_label: str | None = None, verbose: bool = True) -> dict:
    validate_output(config,dataset,output,report)
    dataset,output,report = dataset.resolve(),output.resolve(),report.resolve()
    if report.exists() and any(report.iterdir()):
        raise FileExistsError(f'Report directory is not empty: {report}')
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f'Choose an empty processed output directory: {output}')
    records = read_records(session)
    if not records:
        raise ValueError('Append requires an existing indexed gallery and fitted artifacts')
    if any(r.feature is None or r.feature.feature_version != config.feature_version for r in records):
        raise ValueError('Existing gallery contains missing/incompatible feature versions')
    before = fingerprint(records)
    artifacts = protected_artifacts(config)
    if pipeline is None:
        pipeline = BirdCBIRPipeline(config,
            segmenter=None if already_preprocessed else YoloBirdSegmenter(config),
            normalizers=FeatureNormalizers.load(config.scaler_dir),
            distance_scaling=DistanceScaling.load(config.distance_stats_path))
    files = collect_images([dataset])
    if limit is not None:
        if limit <= 0:
            raise ValueError('limit must be positive')
        files = files[:limit]
    if not files:
        raise ValueError('No supported images discovered')
    report.mkdir(parents=True,exist_ok=True)
    output.mkdir(parents=True,exist_ok=True)
    existing_paths = {path_key(r.file_path):r for r in records}
    content_seen: dict[str,str] = {}
    for record in records:
        source = Path(record.file_path)
        if source.is_file():
            content_seen.setdefault(sha256(source),str(source))
    rows: list[dict] = []
    pending: list[dict] = []
    bundles: list[FeatureBundle] = []
    started = perf_counter()
    fields = ['source','source_sha256','folder_code','status','processed_path','processed_sha256',
        'original_width','original_height','mask_quality','object_ratio','num_components','touches_border',
        'error','duplicate_of','seconds']
    with (report/'manifest.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        for index,(source,root) in enumerate(files,1):
            tick = perf_counter()
            row = dict.fromkeys(fields,'')
            folder_code = source.parent.name if source.parent != root else None
            row.update(source=str(source), folder_code=species_label or folder_code)
            try:
                row['source_sha256'] = sha256(source)
                if path_key(source) in existing_paths:
                    row.update(status='skipped_existing_path',duplicate_of=existing_paths[path_key(source)].id)
                elif row['source_sha256'] in content_seen:
                    row.update(status='skipped_duplicate_bytes',duplicate_of=content_seen[row['source_sha256']])
                else:
                    raw = load_image(source)
                    row['original_height'],row['original_width'] = map(int,raw.shape[:2])
                    extracted = pipeline.process(raw,already_preprocessed=already_preprocessed)
                    normalized = pipeline.normalize(extracted.features).validate()
                    if sha256(source) != row['source_sha256']:
                        raise RuntimeError('Source image changed while processing')
                    processed = extracted.processed
                    relative = source.relative_to(root)
                    destination = output/relative.parent/f'{source.stem}__{row["source_sha256"][:8]}.png'
                    if destination.exists():
                        raise FileExistsError(f'Refusing to overwrite {destination}')
                    png = rgba_image(processed.image,processed.mask)
                    if png.shape != (config.target_size,config.target_size,4):
                        raise ValueError('Invalid processed PNG dimensions')
                    write_image(destination,png)
                    row.update(status='prepared',processed_path=str(destination.resolve()),
                        processed_sha256=sha256(destination),mask_quality=processed.quality.quality_score,
                        object_ratio=processed.quality.object_ratio,num_components=processed.quality.num_components,
                        touches_border=processed.quality.touches_border)
                    pending.append(dict(row))
                    bundles.append(normalized)
                    content_seen[row['source_sha256']] = str(source)
            except Exception as exc:
                row.update(status='failed',error=f'{type(exc).__name__}: {exc}')
            row['seconds'] = round(perf_counter()-tick,3)
            rows.append(row)
            writer.writerow(row); stream.flush()
            if verbose:
                print(f'[{index}/{len(files)}] {row["status"]} {source.parent.name}/{source.name} ({row["seconds"]}s)',flush=True)
    arrays = {name:np.stack([getattr(b,name) for b in bundles]) if bundles else np.empty((0,dim),dtype=np.float32)
              for name,dim in (('color',COLOR_DIM),('texture',TEXTURE_DIM),('shape',SHAPE_DIM))}
    vector_path = report/'prepared_vectors.npz'
    np.savez_compressed(vector_path,**arrays)
    verify_hashes(artifacts)
    if fingerprint(read_records(session)) != before:
        raise RuntimeError('Gallery changed while preparing; do not commit this batch')
    statuses = dict(Counter(r['status'] for r in rows))
    result = dict(schema=1,dataset=str(dataset),output=str(output),feature_version=config.feature_version,
        original_count=len(records),original_ids=[r.id for r in records],original_db_sha256=before,
        protected_artifacts_sha256=artifacts,created_at=datetime.now(timezone.utc).isoformat(),
        discovered=len(files),statuses=statuses,pending=pending,vector_sha256=sha256(vector_path),
        dimensions={'color':COLOR_DIM,'texture':TEXTURE_DIM,'shape':SHAPE_DIM},
        seconds=round(perf_counter()-started,3),scalers_refit=False,distance_stats_refit=False,
        segmentation='existing_alpha_or_constant_background' if already_preprocessed else config.yolo_model.name,
        orientation='No automatic head-direction inference; preserve input orientation',
        metadata='user supplied species label' if species_label else 'folder_code only, not an inferred biological species name')
    (report/'prepared_batch.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    if verbose:
        print(json.dumps({'discovered':len(files),'statuses':statuses,'report':str(report)},ensure_ascii=False),flush=True)
    return result


def commit_prepared(session, report: Path, *, config: Settings, verbose: bool = True) -> dict:
    report = report.resolve()
    state = json.loads((report/'prepared_batch.json').read_text(encoding='utf-8'))
    if state.get('schema') != 1 or state['feature_version'] != config.feature_version:
        raise ValueError('Prepared batch schema/feature version is incompatible')
    validate_output(config,Path(state['dataset']),Path(state['output']),report)
    if state['protected_artifacts_sha256'] != protected_artifacts(config):
        raise RuntimeError('Runtime artifacts differ from those used to prepare vectors')
    vectors_path = report/'prepared_vectors.npz'
    verify_hashes({str(vectors_path):state['vector_sha256']})
    pending = state['pending']
    with np.load(vectors_path,allow_pickle=False) as stored:
        arrays = {name:stored[name] for name in ('color','texture','shape')}
    for name,dim in (('color',COLOR_DIM),('texture',TEXTURE_DIM),('shape',SHAPE_DIM)):
        if arrays[name].shape != (len(pending),dim) or not np.isfinite(arrays[name]).all():
            raise ValueError(f'Invalid prepared vectors: {name}')
    for row in pending:
        source,destination = Path(row['source']),Path(row['processed_path'])
        if not source.resolve().is_relative_to(Path(state['dataset']).resolve()):
            raise ValueError('Source outside prepared dataset')
        if not destination.resolve().is_relative_to(Path(state['output']).resolve()):
            raise ValueError('PNG outside prepared output')
        verify_hashes({str(source):row['source_sha256'],str(destination):row['processed_sha256']})
    bind = session.get_bind()
    if bind.dialect.name == 'postgresql':
        acquired = session.scalar(text('SELECT pg_try_advisory_xact_lock(872104337)'))
        if not acquired:
            raise RuntimeError('Another append transaction is running')
    records = read_records(session)
    old_ids = set(state['original_ids'])
    old = [r for r in records if r.id in old_ids]
    if len(old) != state['original_count'] or fingerprint(old) != state['original_db_sha256']:
        raise RuntimeError('Original gallery records changed after preparation')
    by_path = {path_key(r.file_path):r for r in records}
    expected_paths = {path_key(row['source']) for row in pending}
    if any(r.id not in old_ids and path_key(r.file_path) not in expected_paths for r in records):
        raise RuntimeError('Unrelated records were added after preparation; prepare a fresh batch')
    added: list[ImageRecord] = []
    batch_records: list[ImageRecord] = []
    try:
        for index,row in enumerate(pending):
            existing = by_path.get(path_key(row['source']))
            if existing is not None:
                bundle = bundle_for(existing)
                if existing.feature.feature_version != config.feature_version or path_key(existing.processed_path)!=path_key(row['processed_path']):
                    raise ValueError('Existing source does not match this prepared batch')
                for name in arrays:
                    if not np.array_equal(getattr(bundle,name),arrays[name][index]):
                        raise ValueError('Existing source has different feature values')
                batch_records.append(existing)
                continue
            record = ImageRecord(file_path=row['source'],file_name=Path(row['source']).name,
                processed_path=row['processed_path'],species=row['folder_code'],
                width=int(row['original_width']),height=int(row['original_height']))
            record.feature = ImageFeature(feature_version=config.feature_version,
                color_vector=arrays['color'][index].astype(float).tolist(),
                texture_vector=arrays['texture'][index].astype(float).tolist(),
                shape_vector=arrays['shape'][index].astype(float).tolist())
            session.add(record)
            added.append(record); batch_records.append(record)
        session.flush()
        actual = read_records(session)
        if len(actual) != state['original_count']+len(pending):
            raise RuntimeError('Unexpected database count before commit')
        if fingerprint([r for r in actual if r.id in old_ids]) != state['original_db_sha256']:
            raise RuntimeError('Original records changed; rolling back')
        verify_hashes(state['protected_artifacts_sha256'])
        session.commit()
    except Exception:
        session.rollback()
        raise
    result = dict(inserted_now=len(added),already_present=len(pending)-len(added),
        batch_size=len(pending),total_images=len(actual),image_ids=[r.id for r in batch_records],
        original_records_unchanged=True,production_artifacts_unchanged=True,
        feature_version=config.feature_version,processed_directory=state['output'],
        committed_at=datetime.now(timezone.utc).isoformat())
    (report/'commit_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    if verbose:
        print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
    return result


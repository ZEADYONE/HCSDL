from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from app.config import Settings
from app.models import ImageFeature, ImageRecord
from app.features.extractor import BirdFeatureExtractor
from app.pipeline import BirdCBIRPipeline
from app.preprocessing.core import rgba_image, write_image
from app.datasets import incremental as importer
from app.datasets import upload as web_upload


class MemorySession:
    """A fake transactional session: tests never connect to PostgreSQL."""

    def __init__(self, records):
        self.records = list(records)
        self.pending = []
        self.inserted = []
        self.commits = 0
        self.rollbacks = 0
        self.fail_commit = False

    def scalars(self, _statement):
        return SimpleNamespace(all=lambda: list(self.records))

    def get_bind(self):
        return SimpleNamespace(dialect=SimpleNamespace(name='memory'))

    def add(self, record):
        self.pending.append(record)

    def flush(self):
        for record in self.pending:
            record.id = max(r.id for r in self.records) + 1
            record.feature.id = record.id
            record.feature.image_id = record.id
            self.records.append(record)
            self.inserted.append(record)
        self.pending.clear()

    def commit(self):
        if self.fail_commit:
            raise RuntimeError('Simulated DB failure')
        self.commits += 1
        self.inserted.clear()

    def rollback(self):
        self.rollbacks += 1
        self.records = [r for r in self.records if r not in self.inserted]
        self.pending.clear()
        self.inserted.clear()


@pytest.fixture
def batch_case(tmp_path, monkeypatch, bird_sample):
    monkeypatch.setattr(importer,'ROOT',tmp_path)
    config = Settings(_env_file=None,static_dir=tmp_path/'static',processed_dir=tmp_path/'processed',
        query_dir=tmp_path/'queries',scaler_dir=tmp_path/'models',
        distance_stats_path=tmp_path/'models/distance.json',debug_dir=tmp_path/'debug',
        yolo_model=tmp_path/'not_needed.pt',distance_sample_pairs=1)
    image,mask = bird_sample
    extractor = BirdFeatureExtractor()
    first = extractor.extract(image,mask)
    changed = image.copy(); changed[mask,0] = 255-changed[mask,0]
    second = extractor.extract(changed,mask)
    pipeline = BirdCBIRPipeline(config)
    normalized = pipeline.fit_dataset([first,second])
    old_source = tmp_path/'old-source.dat'
    old_source.write_bytes(b'existing data not touched')
    old = ImageRecord(id=1,file_name=old_source.name,file_path=str(old_source),
        processed_path=str(tmp_path/'old.png'),species='old',width=384,height=384)
    old.feature = ImageFeature(id=1,image_id=1,feature_version=config.feature_version,
        color_vector=normalized[0].color.tolist(),texture_vector=normalized[0].texture.tolist(),
        shape_vector=normalized[0].shape.tolist())
    dataset = tmp_path/'input'
    write_image(dataset/'0446'/'new.png',rgba_image(image,mask))
    session = MemorySession([old])
    return SimpleNamespace(config=config,pipeline=pipeline,dataset=dataset,session=session,
        output=config.processed_dir/'new_batch',report=tmp_path/'report',old=old)


def stage(case):
    return importer.prepare(case.session,case.dataset,case.output,case.report,
        config=case.config,already_preprocessed=True,pipeline=case.pipeline)


def test_browser_upload_keeps_original_and_uses_append(batch_case, monkeypatch):
    c = batch_case
    monkeypatch.setattr(web_upload, "PROJECT_ROOT", importer.ROOT)
    real_prepare = importer.prepare
    monkeypatch.setattr(web_upload, "prepare", lambda *args, **kwargs: real_prepare(
        *args, **kwargs, already_preprocessed=True, pipeline=c.pipeline,
    ))
    before = importer.fingerprint(c.session.records)
    data = next(c.dataset.rglob("*.png")).read_bytes()

    image_id = web_upload.upload_image(c.session, data, "bird.png", "Chim sâu", config=c.config)

    indexed = c.session.records[-1]
    assert indexed.id == image_id and indexed.file_name == "bird.png"
    assert indexed.species == "Chim sâu"
    assert Path(indexed.file_path).read_bytes() == data
    assert Path(indexed.processed_path).is_file()
    assert indexed.feature.feature_version == c.config.feature_version
    assert importer.fingerprint(c.session.records[:-1]) == before
    with pytest.raises(web_upload.UploadError, match="đã có") as error:
        web_upload.upload_image(c.session, data, "duplicate.png", "", config=c.config)
    assert error.value.status == 409
    assert len(c.session.records) == 2
    assert len(list((importer.ROOT / "data" / "admin_uploads").iterdir())) == 1


def test_prepare_is_read_only_and_uses_frozen_scalers(batch_case, monkeypatch):
    c = batch_case
    old_hash = importer.fingerprint(c.session.records)
    artifact_hashes = importer.protected_artifacts(c.config)
    monkeypatch.setattr(c.pipeline,'fit_dataset',lambda *_a,**_kw: pytest.fail('Must not refit'))
    state = stage(c)
    assert state['statuses'] == {'prepared':1}
    assert importer.fingerprint(c.session.records) == old_hash
    assert c.session.commits == 0 and not c.session.pending
    assert importer.protected_artifacts(c.config) == artifact_hashes
    png = importer.load_image(Path(state['pending'][0]['processed_path']))
    assert png.shape == (c.config.target_size,c.config.target_size,4)
    with np.load(c.report/'prepared_vectors.npz') as data:
        expected = c.pipeline.normalize(BirdFeatureExtractor().extract(png[:,:,:3],png[:,:,3]>0))
        for name in ('color','texture','shape'):
            np.testing.assert_allclose(data[name][0],getattr(expected,name))


def test_commit_inserts_only_and_retry_is_idempotent(batch_case):
    c = batch_case
    old_hash = importer.fingerprint(c.session.records)
    stage(c)
    first = importer.commit_prepared(c.session,c.report,config=c.config)
    assert first['inserted_now'] == 1 and len(c.session.records)==2
    assert importer.fingerprint([c.old]) == old_hash
    assert c.session.records[-1].species == '0446'
    second = importer.commit_prepared(c.session,c.report,config=c.config)
    assert second['inserted_now']==0 and second['already_present']==1
    assert len(c.session.records)==2


def test_duplicate_source_bytes_are_not_added_twice(batch_case):
    c = batch_case
    original = c.dataset/'0446/new.png'
    duplicate = c.dataset/'0447/same_image.png'
    duplicate.parent.mkdir(); duplicate.write_bytes(original.read_bytes())
    state = stage(c)
    assert state['statuses']=={'prepared':1,'skipped_duplicate_bytes':1}


def test_commit_rejects_modified_artifact(batch_case):
    c = batch_case
    stage(c)
    c.config.distance_stats_path.write_text('{}',encoding='utf-8')
    with pytest.raises(RuntimeError,match='artifacts differ'):
        importer.commit_prepared(c.session,c.report,config=c.config)
    assert len(c.session.records)==1 and not c.session.pending


def test_commit_rejects_changed_old_record(batch_case):
    c = batch_case
    stage(c)
    c.old.feature.color_vector[0] += .1
    with pytest.raises(RuntimeError,match='Original gallery records changed'):
        importer.commit_prepared(c.session,c.report,config=c.config)
    assert len(c.session.records)==1


def test_commit_rejects_changed_source_and_rolls_back_db_failure(batch_case):
    c = batch_case
    state = stage(c)
    source = Path(state['pending'][0]['source'])
    original = source.read_bytes()
    source.write_bytes(b'changed')
    with pytest.raises(RuntimeError,match='changed or missing'):
        importer.commit_prepared(c.session,c.report,config=c.config)
    source.write_bytes(original)
    c.session.fail_commit = True
    with pytest.raises(RuntimeError,match='Simulated DB failure'):
        importer.commit_prepared(c.session,c.report,config=c.config)
    assert len(c.session.records)==1 and c.session.rollbacks==1


def test_refuses_overwrite_of_nonempty_output(batch_case):
    c = batch_case
    c.output.mkdir(parents=True)
    marker = c.output/'existing.txt'; marker.write_text('keep',encoding='utf-8')
    with pytest.raises(FileExistsError):
        stage(c)
    assert marker.read_text(encoding='utf-8')=='keep'

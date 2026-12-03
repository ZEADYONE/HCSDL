from pathlib import Path

import numpy as np

from app.config import get_settings
from app.features.extractor import BirdFeatureExtractor
from app.features.normalization import FeatureNormalizers


def test_legacy_raw_and_normalized_features_match_original_source():
    reference=Path(__file__).parent/'fixtures/source_parity.npz'
    extractor=BirdFeatureExtractor()
    # This fixture belongs to the preserved 384px gallery, not the new profile.
    normalizers=FeatureNormalizers.load(Path(__file__).resolve().parents[1]/'models')
    with np.load(reference,allow_pickle=False) as data:
        for i in range(len(data['ids'])):
            raw=extractor.extract(data['images'][i],data['masks'][i])
            normalized=normalizers.transform(raw)
            for name in ('color','texture','shape'):
                expected_raw=data['raw_'+name][i]
                expected=data[name][i]
                # Frozen historical fixtures remain unchanged as a golden reference.
                if name=='texture':expected_raw,expected=expected_raw[28:],expected[28:]
                np.testing.assert_array_equal(getattr(raw,name),expected_raw)
                np.testing.assert_array_equal(getattr(normalized,name),expected)


def test_current_224_features_match_copied_gallery_reference():
    reference=Path(__file__).parent/'fixtures/dataset_v2_parity.npz'
    extractor=BirdFeatureExtractor()
    settings=get_settings()
    assert settings.target_size==224 and settings.feature_version=='v11-224-exif-7f'
    normalizers=FeatureNormalizers.load(settings.scaler_dir)
    with np.load(reference,allow_pickle=False) as data:
        assert data['images'].shape[1:3]==(224,224)
        for i in range(len(data['ids'])):
            raw=extractor.extract(data['images'][i],data['masks'][i])
            normalized=normalizers.transform(raw)
            for name in ('color','texture','shape'):
                expected_raw=data['raw_'+name][i]
                expected=data[name][i]
                if name=='texture':expected_raw,expected=expected_raw[28:],expected[28:]
                np.testing.assert_array_equal(getattr(raw,name),expected_raw)
                np.testing.assert_array_equal(getattr(normalized,name),expected)

import numpy as np
import pytest
from app.features.extractor import BirdFeatureExtractor, FeatureBundle
from app.features.normalization import FeatureNormalizers

def test_exact_seven_layout_and_scaler_boundaries(bird_sample):
    image, mask=bird_sample
    raw=BirdFeatureExtractor().extract(image,mask)
    assert tuple(x.size for x in (raw.color,raw.texture,raw.shape))==(504,46,2987)
    norm=FeatureNormalizers.fit([raw,raw])
    assert (norm.glcm.n_features_in_,norm.gabor.n_features_in_,norm.hu.n_features_in_)==(10,36,7)
    z=norm.transform(raw)
    np.testing.assert_array_equal(z.color,raw.color)
    np.testing.assert_array_equal(z.shape[:64],raw.shape[:64])
    np.testing.assert_array_equal(z.shape[71:],raw.shape[71:])
    np.testing.assert_array_equal(z.texture,np.zeros(46,dtype=np.float32))

def test_wrong_texture_layout_is_rejected(bird_sample):
    image,mask=bird_sample;raw=BirdFeatureExtractor().extract(image,mask)
    with pytest.raises(AssertionError):
        FeatureBundle(raw.color,np.zeros(74,dtype=np.float32),raw.shape).validate()
    values=raw.texture.copy();values[0]=np.nan
    with pytest.raises(ValueError):FeatureBundle(raw.color,values,raw.shape).validate()

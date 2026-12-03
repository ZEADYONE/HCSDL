import numpy as np

from app.config import Settings
from app.preprocessing.core import normalize_bird, validate_mask


def test_mask_validation_rejects_empty_mask():
    quality = validate_mask(np.zeros((100, 100), dtype=np.uint8))
    assert not quality.valid
    assert quality.quality_score == 0.0


def test_normalization_outputs_target_size(bird_sample, tmp_path):
    image, mask = bird_sample
    settings = Settings(target_size=384, scaler_dir=tmp_path, distance_stats_path=tmp_path / "d.json")
    result = normalize_bird(image, mask, settings=settings)
    assert result.image.shape == (384, 384, 3)
    assert result.mask.shape == (384, 384)
    assert result.quality.valid


def test_current_224_normalization_and_debug_filename(bird_sample, tmp_path):
    from app.preprocessing.core import load_image
    from app.preprocessing.visualization import save_debug_outputs
    image,mask=bird_sample
    settings=Settings(_env_file=None,scaler_dir=tmp_path/'models',
        distance_stats_path=tmp_path/'distance.json')
    result=normalize_bird(image,mask,settings=settings)
    assert result.image.shape==(224,224,3)
    assert result.mask.shape==(224,224)
    output=tmp_path/'debug'
    save_debug_outputs(result,output)
    assert load_image(output/'04_processed_224x224.png').shape==(224,224,4)
    assert not (output/'04_processed_384.png').exists()

import numpy as np

from app.features.texture import extract_texture_features


def test_texture_dimensions_and_finite_values(bird_sample):
    image, mask = bird_sample
    vector = extract_texture_features(image, mask)
    assert vector.shape == (10,)
    assert np.all(np.isfinite(vector))
    # Five statistics have mean/std pairs; this is not an L1 histogram.
    assert np.all(vector[1::2] >= 0)
    assert 0 <= vector[2] <= 1  # Energy mean.
    assert 0 <= vector[4] <= 1  # Homogeneity mean.


def test_background_pixels_do_not_change_texture_features(bird_sample):
    image, mask = bird_sample
    changed = image.copy()
    changed[~mask] = (255, 255, 255)
    assert np.allclose(
        extract_texture_features(image, mask),
        extract_texture_features(changed, mask),
        atol=1e-6,
    )

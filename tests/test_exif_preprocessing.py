from io import BytesIO
import json

import cv2
import numpy as np
from PIL import Image, ImageOps
import pytest

from app.config import Settings
from app.preprocessing.core import decode_image, load_image
from app.preprocessing.orientation import normalize_orientation


def encoded_image(fmt, orientation, mode="RGB"):
    shape = (11, 17, 4 if mode == "RGBA" else 3)
    pixels = np.zeros(shape, dtype=np.uint8)
    pixels[:5, :8, :3] = (240, 30, 20)
    pixels[:5, 8:, :3] = (20, 230, 40)
    pixels[5:, :8, :3] = (30, 50, 220)
    pixels[5:, 8:, :3] = (200, 170, 50)
    if mode == "RGBA":
        pixels[:, :, 3] = np.arange(17, dtype=np.uint8)[None, :] * 15
    exif = Image.Exif()
    exif[274] = orientation
    buffer = BytesIO()
    Image.fromarray(pixels).save(buffer, format=fmt, exif=exif, **({"lossless":True} if fmt=="WEBP" else {}))
    return buffer.getvalue()


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP", "TIFF"])
@pytest.mark.parametrize("orientation", range(1, 9))
def test_file_and_upload_honor_all_exif_orientations(fmt, orientation, tmp_path):
    data = encoded_image(fmt, orientation)
    with Image.open(BytesIO(data)) as im:
        expected = cv2.cvtColor(np.array(ImageOps.exif_transpose(im).convert("RGB")), cv2.COLOR_RGB2BGR)
    path = tmp_path / ("chim_đầu_trái." + fmt.lower())
    path.write_bytes(data)
    np.testing.assert_array_equal(decode_image(data), expected)
    np.testing.assert_array_equal(load_image(path), expected)


@pytest.mark.parametrize("orientation", range(1, 9))
def test_exif_transform_preserves_alpha_and_does_not_flip_saved_png_twice(orientation):
    data = encoded_image("PNG", orientation, "RGBA")
    with Image.open(BytesIO(data)) as im:
        expected = cv2.cvtColor(np.array(ImageOps.exif_transpose(im)), cv2.COLOR_RGBA2BGRA)
    corrected = decode_image(data)
    np.testing.assert_array_equal(corrected, expected)
    ok, saved = cv2.imencode(".png", corrected)
    assert ok
    np.testing.assert_array_equal(decode_image(saved.tobytes()), corrected)


def test_missing_exif_preserves_existing_grayscale_and_uint16_conversion():
    gray = np.arange(48, dtype=np.uint16).reshape(6, 8) * 20
    ok, data = cv2.imencode(".png", gray)
    assert ok
    result = decode_image(data.tobytes())
    assert result.ndim == 2
    np.testing.assert_array_equal(result, np.clip(gray, 0, 255).astype(np.uint8))


def test_manual_flip_is_separate_from_exif_correction():
    corrected = decode_image(encoded_image("PNG", 2))
    mask = np.ones(corrected.shape[:2], dtype=bool)
    image, result_mask = normalize_orientation(corrected, mask, flip_horizontal=False)
    np.testing.assert_array_equal(image, corrected)
    np.testing.assert_array_equal(result_mask, mask)
    image, _ = normalize_orientation(corrected, mask, flip_horizontal=True)
    np.testing.assert_array_equal(image, cv2.flip(corrected, 1))


def test_clean_defaults_preserve_gallery_and_use_approved_weights():
    settings = Settings(_env_file=None)
    assert settings.target_size == 224
    assert settings.feature_version == 'v11-224-exif-7f'
    assert settings.active_dimensions == 3537
    assert (settings.weight_color, settings.weight_texture, settings.weight_shape) == (.4, .3, .3)
    assert (settings.color_joint_weight, settings.color_spatial_weight) == (.9, .1)
    assert (settings.texture_glcm_weight, settings.texture_gabor_weight) == (.2, .8)


def test_fusion_uses_approved_weights(bird_sample, tmp_path):
    from app.retrieval.similarity import DistanceRange, DistanceScaling, GroupDistances, effective_weights, similarities
    settings = Settings(_env_file=None)
    ranges = DistanceScaling(*(DistanceRange(0, 1) for _ in range(3)))
    scores = similarities(GroupDistances(.243, .481, .518), ranges, effective_weights(1, settings))
    assert scores[0] == pytest.approx(.4 * .757 + .3 * .519 + .3 * .482)

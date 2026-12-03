"""Seven log-scaled Hu invariant moments extracted from the bird mask."""

from __future__ import annotations

import cv2
import numpy as np


HU_DIM = 7


def extract_hu_moments(mask: np.ndarray) -> np.ndarray:
    """Describe global silhouette geometry with signed log Hu moments.

    OpenCV computes Hu moments from normalized central moments, making them
    invariant to translation and scale and approximately invariant to rotation.
    The signed logarithm compresses their very large dynamic range; dataset
    standardization is applied later by ``FeatureNormalizers``.
    """

    binary = np.asarray(mask, dtype=np.uint8)
    if binary.ndim != 2 or not np.any(binary):
        raise ValueError("Hu Moments require a non-empty 2D mask")
    raw = cv2.HuMoments(cv2.moments(binary, binaryImage=True)).ravel()
    result = np.zeros(HU_DIM, dtype=np.float32)
    nonzero = np.abs(raw) > 1e-30
    result[nonzero] = -np.sign(raw[nonzero]) * np.log10(np.abs(raw[nonzero]))
    result = np.nan_to_num(result, nan=0.0, posinf=30.0, neginf=-30.0)
    if result.shape != (HU_DIM,):
        raise AssertionError(f"Expected {HU_DIM} Hu moments, got {result.shape}")
    return result.astype(np.float32)

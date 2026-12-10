"""Read-only, gallery-referenced descriptor scores for explaining Top-K results.

These independently scaled scores do NOT feed back into production ranking.
Only gallery vectors enter reference estimation; the query is never fitted.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Sequence
from dataclasses import dataclass
from hashlib import sha256
from threading import RLock

import numpy as np

from app.config import Settings
from app.features.color import JOINT_DIM, SPATIAL_DIM, SPATIAL_REGION_DIM, SPATIAL_REGIONS
from app.features.extractor import FeatureBundle
from app.features.gabor import GABOR_DIM
from app.features.hog import HOG_DIM
from app.features.hu import HU_DIM
from app.features.shape import SILHOUETTE_DIM
from app.features.texture import GLCM_DIM
from app.retrieval.similarity import EPSILON, descriptor_distances
from app.schemas.search import FeatureComparison


# Key, display name, group, dimensions, Settings subweight attribute.
DESCRIPTORS = (
    ("global_hsv", "Global HSV", "color", JOINT_DIM, "color_joint_weight"),
    ("spatial_hsv", "Spatial HSV", "color", SPATIAL_DIM, "color_spatial_weight"),
    ("glcm", "GLCM", "texture", GLCM_DIM, "texture_glcm_weight"),
    ("gabor", "Gabor", "texture", GABOR_DIM, "texture_gabor_weight"),
    ("silhouette", "BBox Silhouette", "shape", SILHOUETTE_DIM, "shape_silhouette_weight"),
    ("hu", "Hu Moments", "shape", HU_DIM, "shape_hu_weight"),
    ("hog", "HOG", "shape", HOG_DIM, "shape_hog_weight"),
)


@dataclass(frozen=True)
class DescriptorReference:
    gallery_size: int
    sampled_pairs: int
    p95: tuple[float | None, ...]


# Bounded per-process cache: changes to vectors/version/seed/pair budget invalidate it.
# Neither query vectors nor species labels are part of reference estimation.
_REFERENCE_CACHE: OrderedDict[str, DescriptorReference] = OrderedDict()
_REFERENCE_LOCK = RLock()


def _sample_pairs(count: int, limit: int, seed: int) -> np.ndarray:
    possible = count * (count - 1) // 2
    size = min(limit, possible)
    if size == possible:
        return np.column_stack(np.triu_indices(count, k=1))
    rng = np.random.default_rng(seed)
    pairs: set[tuple[int, int]] = set()
    while len(pairs) < size:
        first, second = (int(value) for value in rng.integers(0, count, size=2))
        if first != second:
            pairs.add((min(first, second), max(first, second)))
    return np.asarray(sorted(pairs), dtype=np.intp)


def _pair_distances(matrices: tuple[np.ndarray, ...], pairs: np.ndarray) -> np.ndarray:
    """Same seven raw metrics as descriptor_distances, bounded-memory batches."""

    color, texture, shape = matrices
    hu_end = SILHOUETTE_DIM + HU_DIM
    result = np.empty((len(pairs), len(DESCRIPTORS)), dtype=np.float64)
    for start in range(0, len(pairs), 128):
        batch = pairs[start : start + 128]
        first, second = batch[:, 0], batch[:, 1]
        a, b = color[first], color[second]
        chi = 0.5 * (a - b) ** 2 / (a + b + EPSILON)
        values = result[start : start + len(batch)]
        values[:, 0] = chi[:, :JOINT_DIM].sum(axis=1)
        values[:, 1] = chi[:, JOINT_DIM:].reshape(
            -1, SPATIAL_REGIONS, SPATIAL_REGION_DIM
        ).sum(axis=2).mean(axis=1)
        for index, matrix, region in (
            (2, texture, slice(0, GLCM_DIM)),
            (3, texture, slice(GLCM_DIM, None)),
            (4, shape, slice(0, SILHOUETTE_DIM)),
            (5, shape, slice(SILHOUETTE_DIM, hu_end)),
            (6, shape, slice(hu_end, None)),
        ):
            values[:, index] = np.linalg.norm(
                matrix[first, region] - matrix[second, region], axis=1
            )
    return result


def gallery_descriptor_reference(
    candidates: Sequence[FeatureBundle], settings: Settings
) -> DescriptorReference:
    """Estimate/cache diagnostic p95 on saved, already normalized gallery only."""

    if not candidates:
        raise ValueError("Descriptor comparison requires a non-empty gallery")
    matrices = tuple(
        np.asarray([getattr(bundle, group) for bundle in candidates], dtype=np.float64)
        for group in ("color", "texture", "shape")
    )
    digest = sha256(repr((
        "descriptor-reference-v1", settings.feature_version,
        settings.random_seed, settings.distance_sample_pairs, len(candidates),
    )).encode("utf-8"))
    for matrix in matrices:
        digest.update(matrix.tobytes())
    key = digest.hexdigest()
    with _REFERENCE_LOCK:
        if key in _REFERENCE_CACHE:
            _REFERENCE_CACHE.move_to_end(key)
            return _REFERENCE_CACHE[key]
        pairs = _sample_pairs(
            len(candidates), settings.distance_sample_pairs, settings.random_seed
        )
        reference = DescriptorReference(
            gallery_size=len(candidates),
            sampled_pairs=len(pairs),
            p95=tuple(float(value) for value in np.percentile(
                _pair_distances(matrices, pairs), 95, axis=0
            )) if len(pairs) else (None,) * len(DESCRIPTORS),
        )
        _REFERENCE_CACHE[key] = reference
        if len(_REFERENCE_CACHE) > 2:
            _REFERENCE_CACHE.popitem(last=False)
        return reference


def compare_descriptors(
    query: FeatureBundle,
    candidate: FeatureBundle,
    reference: DescriptorReference,
    weights: dict[str, float],
    settings: Settings,
) -> list[FeatureComparison]:
    """Explain one returned match; never alter its score, position or vectors."""

    distances = descriptor_distances(query, candidate)
    comparisons = []
    for descriptor, p95 in zip(DESCRIPTORS, reference.p95, strict=True):
        key, name, group, dimensions, weight_name = descriptor
        distance = getattr(distances, key)
        similarity = None
        if p95 is not None:
            if p95 > EPSILON:
                similarity = float(1.0 - np.clip(distance / (p95 + EPSILON), 0, 1))
            elif distance <= EPSILON:
                similarity = 1.0
            # A constant reference with nonzero query distance has no valid scale.
        subweight = getattr(settings, weight_name)
        comparisons.append(FeatureComparison(
            key=key, name=name, group=group, dimensions=dimensions,
            distance=distance, reference_p95=p95, similarity=similarity,
            within_group_weight=subweight, effective_group_weight=weights[group],
            active=subweight > 0 and weights[group] > 0,
        ))
    return comparisons

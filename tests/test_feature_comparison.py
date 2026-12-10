from __future__ import annotations

from dataclasses import asdict
from types import SimpleNamespace

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.database import get_db
from app.features.color import COLOR_DIM, JOINT_DIM, SPATIAL_REGION_DIM, SPATIAL_REGIONS
from app.features.extractor import SHAPE_DIM, TEXTURE_DIM, FeatureBundle
from app.main import app
from app.pipeline import BirdCBIRPipeline
from app.retrieval import explanation
from app.retrieval.explanation import compare_descriptors, gallery_descriptor_reference
from app.retrieval.similarity import (
    DistanceRange, DistanceScaling, GroupDistances, chi_square_distance,
    component_distances, descriptor_distances, effective_weights, euclidean_distance,
)


@pytest.fixture
def gallery():
    rng = np.random.default_rng(21)
    return [FeatureBundle(
        rng.random(COLOR_DIM).astype(np.float32),
        rng.normal(size=TEXTURE_DIM).astype(np.float32),
        rng.normal(size=SHAPE_DIM).astype(np.float32),
    ).validate() for _ in range(5)]


@pytest.fixture
def config(tmp_path):
    return Settings(
        _env_file=None, distance_sample_pairs=6,
        scaler_dir=tmp_path / "models", processed_dir=tmp_path / "processed",
        query_dir=tmp_path / "queries", debug_dir=tmp_path / "debug",
    )


def legacy_distances(query, candidate, config):
    """Frozen pre-extension operations, independent of descriptor_distances."""
    color = config.color_joint_weight * chi_square_distance(
        query.color[:288], candidate.color[:288]
    ) + config.color_spatial_weight * float(np.mean([
        chi_square_distance(query.color[288 + r * 72:288 + (r + 1) * 72],
                            candidate.color[288 + r * 72:288 + (r + 1) * 72])
        for r in range(3)
    ]))
    texture = (
        config.texture_glcm_weight * euclidean_distance(query.texture[:10], candidate.texture[:10])
        + config.texture_gabor_weight * euclidean_distance(query.texture[10:], candidate.texture[10:])
    )
    shape = (
        config.shape_silhouette_weight * euclidean_distance(query.shape[:64], candidate.shape[:64])
        + config.shape_hu_weight * euclidean_distance(query.shape[64:71], candidate.shape[64:71])
        + config.shape_hog_weight * euclidean_distance(query.shape[71:], candidate.shape[71:])
    )
    return GroupDistances(float(color), float(texture), float(shape))


def test_ranking_distances_are_bitwise_unchanged(gallery, config):
    for query in gallery:
        for candidate in gallery:
            assert component_distances(query, candidate, config) == legacy_distances(
                query, candidate, config
            )


def test_batched_reference_uses_exact_descriptor_metrics(gallery):
    pairs = explanation._sample_pairs(len(gallery), 6, 42)
    matrices = tuple(np.asarray([getattr(b, group) for b in gallery], dtype=np.float64)
                     for group in ("color", "texture", "shape"))
    actual = explanation._pair_distances(matrices, pairs)
    expected = [list(asdict(descriptor_distances(gallery[a], gallery[b])).values())
                for a, b in pairs]
    np.testing.assert_allclose(actual, expected, rtol=1e-14, atol=1e-14)


def test_spatial_distance_is_mean_not_sum_of_region_distances(gallery):
    query, candidate = gallery[:2]
    expected = np.mean([
        chi_square_distance(
            query.color[JOINT_DIM + r * SPATIAL_REGION_DIM:JOINT_DIM + (r + 1) * SPATIAL_REGION_DIM],
            candidate.color[JOINT_DIM + r * SPATIAL_REGION_DIM:JOINT_DIM + (r + 1) * SPATIAL_REGION_DIM],
        ) for r in range(SPATIAL_REGIONS)
    ])
    assert descriptor_distances(query, candidate).spatial_hsv == expected


def test_identity_dimensions_and_percentages(gallery, config):
    reference = gallery_descriptor_reference(gallery, config)
    rows = compare_descriptors(gallery[0], gallery[0], reference, effective_weights(1, config), config)
    assert len(rows) == 7
    assert [r.dimensions for r in rows] == [288, 216, 10, 36, 64, 7, 2916]
    assert sum(r.dimensions for r in rows) == 3537
    assert all(r.similarity == 1.0 and r.distance == 0 for r in rows)
    rows = compare_descriptors(gallery[0], gallery[1], reference, effective_weights(.2, config), config)
    assert all(0 <= r.similarity <= 1 for r in rows)
    for row, p95 in zip(rows, reference.p95, strict=True):
        assert row.similarity == 1 - np.clip(row.distance / (p95 + 1e-10), 0, 1)


def test_cache_excludes_queries_and_invalidates_on_gallery_change(gallery, config, monkeypatch):
    explanation._REFERENCE_CACHE.clear()
    original = explanation._pair_distances
    calls = []

    def counted(*args):
        calls.append(1)
        return original(*args)

    monkeypatch.setattr(explanation, "_pair_distances", counted)
    first = gallery_descriptor_reference(gallery, config)
    for query in gallery:
        compare_descriptors(query, gallery[0], first, effective_weights(1, config), config)
        assert gallery_descriptor_reference(gallery, config) is first
    assert len(calls) == 1
    changed = FeatureBundle(gallery[0].color * .5, gallery[0].texture, gallery[0].shape)
    assert gallery_descriptor_reference([changed, *gallery[1:]], config) != first
    assert len(calls) == 2
    gallery_descriptor_reference(gallery, config.model_copy(update={"distance_sample_pairs": 3}))
    assert len(calls) == 3
    assert len(explanation._REFERENCE_CACHE) == 2


def test_reference_is_deterministic_and_has_no_disk_writes(gallery, config, tmp_path):
    first = gallery_descriptor_reference(gallery, config)
    explanation._REFERENCE_CACHE.clear()
    assert gallery_descriptor_reference(gallery, config) == first
    assert first.sampled_pairs == 6 and first.gallery_size == 5
    assert not list(tmp_path.iterdir())


def test_disabled_features_are_still_explained_but_marked_inactive(gallery, config):
    config = config.model_copy(update={"color_joint_weight": 1., "color_spatial_weight": 0.})
    reference = gallery_descriptor_reference(gallery, config)
    rows = compare_descriptors(gallery[0], gallery[1], reference, effective_weights(0, config), config)
    assert rows[0].active
    assert not rows[1].active and rows[1].within_group_weight == 0
    assert all(not r.active and r.effective_group_weight == 0 for r in rows if r.group == "shape")


def test_singleton_and_constant_gallery_do_not_invent_scales(gallery, config):
    weights = effective_weights(1, config)
    singleton = gallery_descriptor_reference(gallery[:1], config)
    assert singleton.sampled_pairs == 0 and singleton.p95 == (None,) * 7
    assert all(r.similarity is None for r in compare_descriptors(
        gallery[0], gallery[0], singleton, weights, config
    ))
    constant = gallery_descriptor_reference([gallery[0], gallery[0]], config)
    assert constant.p95 == (0.,) * 7
    assert all(r.similarity == 1 for r in compare_descriptors(
        gallery[0], gallery[0], constant, weights, config
    ))
    assert all(r.similarity is None for r in compare_descriptors(
        gallery[1], gallery[0], constant, weights, config
    ))
    with pytest.raises(ValueError, match="non-empty"):
        gallery_descriptor_reference([], config)


def test_web_and_api_expose_seven_comparisons_without_changing_rank(gallery, config, monkeypatch):
    from app.retrieval import search

    scaling = DistanceScaling(*(DistanceRange(0, 100) for _ in range(3)))
    pipeline = BirdCBIRPipeline(config, distance_scaling=scaling)
    processed = SimpleNamespace(quality=SimpleNamespace(quality_score=.8))
    monkeypatch.setattr(pipeline, "process", lambda *args, **kwargs: SimpleNamespace(
        processed=processed, features=gallery[0]
    ))
    monkeypatch.setattr(pipeline, "normalize", lambda bundle: bundle)
    monkeypatch.setattr(search.BirdCBIRPipeline, "from_saved_artifacts", lambda *args: pipeline)
    monkeypatch.setattr(search, "get_settings", lambda: config)
    monkeypatch.setattr(search, "decode_image", lambda data: np.zeros((5, 5, 3), dtype=np.uint8))
    monkeypatch.setattr(search, "_save_query_artifacts", lambda *args: ("/original", "/processed", "/mask"))
    records = [SimpleNamespace(
        id=i + 1, file_name="bird<&.png", species="Example <bird>",
        feature=SimpleNamespace(color_vector=b.color, texture_vector=b.texture, shape_vector=b.shape),
    ) for i, b in enumerate(gallery)]
    session = SimpleNamespace(scalars=lambda statement: SimpleNamespace(all=lambda: records))
    expected = pipeline.rank(gallery[0], gallery, mask_quality=.8, top_k=5)
    original_vectors = [(b.color.copy(), b.texture.copy(), b.shape.copy()) for b in gallery]
    app.dependency_overrides[get_db] = lambda: session
    try:
        with TestClient(app) as client:
            api = client.post("/api/search", files={"image": ("query.png", b"query", "image/png")})
            web = client.post("/search", files={"image": ("query.png", b"query", "image/png")})
        assert api.status_code == 200, api.text
        payload = api.json()
        assert [r["image_id"] for r in payload["results"]] == [m.candidate_index + 1 for m in expected]
        assert [r["similarity"] for r in payload["results"]] == [m.similarity for m in expected]
        assert all(len(r["feature_comparisons"]) == 7 for r in payload["results"])
        assert all(r["similarity"] == 1 for r in payload["results"][0]["feature_comparisons"])
        assert payload["feature_comparison_reference"]["sampled_pairs"] == 6
        assert web.status_code == 200, web.text
        assert web.text.count('class="feature-breakdown"') == 5
        assert web.text.count('data-feature="hog"') == 5
        assert "So sánh 7 đặc trưng" in web.text
        assert "không phải xác suất cùng loài" in web.text
        assert "Example &lt;bird&gt;" in web.text
        assert "bird&lt;&amp;.png" in web.text
    finally:
        app.dependency_overrides.clear()
    for bundle, original in zip(gallery, original_vectors, strict=True):
        for group, values in zip(("color", "texture", "shape"), original, strict=True):
            np.testing.assert_array_equal(getattr(bundle, group), values)

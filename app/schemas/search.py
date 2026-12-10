"""Search API schemas."""

from pydantic import BaseModel, Field


class FeatureComparison(BaseModel):
    """Diagnostic distance score, not a species probability or ranking contribution."""

    key: str
    name: str
    group: str
    dimensions: int = Field(gt=0)
    distance: float = Field(ge=0.0)
    reference_p95: float | None = Field(default=None, ge=0.0)
    similarity: float | None = Field(default=None, ge=0.0, le=1.0)
    within_group_weight: float = Field(ge=0.0, le=1.0)
    effective_group_weight: float = Field(ge=0.0, le=1.0)
    active: bool


class FeatureComparisonReference(BaseModel):
    method: str = "gallery_p95_diagnostic_v1"
    gallery_size: int
    sampled_pairs: int


class SearchResult(BaseModel):
    image_id: int
    file_name: str
    species: str | None
    image_url: str
    similarity: float = Field(ge=0.0, le=1.0)
    color_similarity: float = Field(ge=0.0, le=1.0)
    texture_similarity: float = Field(ge=0.0, le=1.0)
    shape_similarity: float = Field(ge=0.0, le=1.0)
    feature_comparisons: list[FeatureComparison] = Field(default_factory=list)


class SearchDebug(BaseModel):
    mask_quality: float
    effective_weights: dict[str, float]


class SearchResponse(BaseModel):
    query_original_url: str
    query_processed_url: str
    query_mask_url: str
    mask_quality: float
    results: list[SearchResult]
    debug: SearchDebug | None = None
    feature_comparison_reference: FeatureComparisonReference | None = None

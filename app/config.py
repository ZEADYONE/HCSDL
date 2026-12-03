"""One local configuration for preprocessing, features, indexing and retrieval."""
from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / '.env',
        env_file_encoding='utf-8', case_sensitive=False, extra='ignore', validate_default=True)
    app_name: str = 'Bird CBIR Clean'
    database_url: str = 'postgresql+psycopg://postgres:password@localhost:5432/bird_cbir_clean_v3_7features'
    yolo_model: Path = PROJECT_ROOT / 'models/yolo11l-seg.pt'
    target_size: int = Field(default=224, gt=0)
    mask_min_ratio: float = Field(default=.01, ge=0, le=1)
    mask_min_dimension: int = Field(default=8, gt=0)
    mask_border_fraction: float = Field(default=.35, ge=0, le=1)
    bbox_padding: float = Field(default=.10, ge=0, le=1)
    morphology_kernel: int = Field(default=3, gt=0)
    yolo_confidence: float = Field(default=.05, ge=0, le=1)
    orientation_mode: str = 'none'
    debug_features: bool = False
    feature_version: str = 'v11-224-exif-7f'
    color_joint_weight: float = Field(default=.90, ge=0, le=1)
    color_spatial_weight: float = Field(default=.10, ge=0, le=1)
    texture_glcm_weight: float = Field(default=.20, ge=0, le=1)
    texture_gabor_weight: float = Field(default=.80, ge=0, le=1)
    shape_silhouette_weight: float = Field(default=.72, ge=0, le=1)
    shape_hu_weight: float = Field(default=.10, ge=0, le=1)
    shape_hog_weight: float = Field(default=.18, ge=0, le=1)
    weight_color: float = Field(default=.40, ge=0, le=1)
    weight_texture: float = Field(default=.30, ge=0, le=1)
    weight_shape: float = Field(default=.30, ge=0, le=1)
    scaler_dir: Path = PROJECT_ROOT / 'models/dataset_v2_224'
    distance_stats_path: Path = PROJECT_ROOT / 'models/dataset_v2_224/distance_stats.json'
    static_dir: Path = PROJECT_ROOT / 'app/static'
    processed_dir: Path = PROJECT_ROOT / 'data/processed_dataset_v2_224'
    query_dir: Path = PROJECT_ROOT / 'data/queries'
    debug_dir: Path = PROJECT_ROOT / 'data/debug'
    max_upload_mb: int = Field(default=15, gt=0)
    random_seed: int = 42
    distance_sample_pairs: int = Field(default=20_000, gt=0)

    @field_validator('yolo_model','scaler_dir','distance_stats_path','static_dir',
        'processed_dir','query_dir','debug_dir')
    @classmethod
    def project_relative_path(cls, value: Path) -> Path:
        return value if value.is_absolute() else PROJECT_ROOT / value

    @model_validator(mode='after')
    def validate_weights(self):
        groups = [self.color_joint_weight+self.color_spatial_weight,
            self.texture_glcm_weight+self.texture_gabor_weight,
            self.shape_silhouette_weight+self.shape_hu_weight+self.shape_hog_weight,
            self.weight_color+self.weight_texture+self.weight_shape]
        if any(abs(total-1)>1e-6 for total in groups):
            raise ValueError('Each set of feature/group weights must sum to 1')
        if self.orientation_mode != 'none':
            raise ValueError('Only manual orientation flips are supported')
        return self

    def ensure_directories(self) -> None:
        for path in (self.scaler_dir,self.processed_dir,self.query_dir,self.debug_dir):
            path.mkdir(parents=True,exist_ok=True)

    @property
    def active_dimensions(self) -> int:
        groups=[(self.weight_color,[(self.color_joint_weight,288),(self.color_spatial_weight,216)]),
            (self.weight_texture,[(self.texture_glcm_weight,10),(self.texture_gabor_weight,36)]),
            (self.weight_shape,[(self.shape_silhouette_weight,64),(self.shape_hu_weight,7),(self.shape_hog_weight,2916)])]
        return sum(dim for group,features in groups for weight,dim in features if group>0 and weight>0)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

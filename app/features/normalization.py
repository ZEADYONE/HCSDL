"""Dataset-fitted normalization for numerical (non-histogram) features."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
from sklearn.preprocessing import StandardScaler

from app.features.extractor import FeatureBundle
from app.features.hu import HU_DIM
from app.features.shape import SILHOUETTE_DIM
from app.features.texture import GLCM_DIM


@dataclass
class FeatureNormalizers:
    glcm: StandardScaler
    gabor: StandardScaler
    hu: StandardScaler

    @classmethod
    def fit(cls, bundles: list[FeatureBundle]) -> "FeatureNormalizers":
        if not bundles:
            raise ValueError("Cannot fit scalers without dataset features")
        glcm = StandardScaler().fit(
            np.stack([bundle.texture[:GLCM_DIM] for bundle in bundles])
        )
        gabor = StandardScaler().fit(
            np.stack([bundle.texture[GLCM_DIM:] for bundle in bundles])
        )
        hu = StandardScaler().fit(
            np.stack(
                [
                    bundle.shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM]
                    for bundle in bundles
                ]
            )
        )
        return cls(glcm=glcm, gabor=gabor, hu=hu)

    def transform(self, bundle: FeatureBundle) -> FeatureBundle:
        texture = bundle.texture.copy()
        shape = bundle.shape.copy()
        texture[:GLCM_DIM] = self.glcm.transform(
            texture[:GLCM_DIM].reshape(1, -1)
        )[0]
        texture[GLCM_DIM:] = self.gabor.transform(
            texture[GLCM_DIM:].reshape(1, -1)
        )[0]
        shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM] = self.hu.transform(
            shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM].reshape(1, -1)
        )[0]
        return FeatureBundle(bundle.color.copy(), texture.astype(np.float32), shape.astype(np.float32)).validate()

    def save(self, directory: Path) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.glcm, directory / "glcm_scaler.joblib")
        joblib.dump(self.gabor, directory / "gabor_scaler.joblib")
        joblib.dump(self.hu, directory / "hu_scaler.joblib")

    @classmethod
    def load(cls, directory: Path) -> "FeatureNormalizers":
        glcm_path = directory / "glcm_scaler.joblib"
        gabor_path = directory / "gabor_scaler.joblib"
        hu_path = directory / "hu_scaler.joblib"
        if not glcm_path.is_file() or not gabor_path.is_file() or not hu_path.is_file():
            raise FileNotFoundError("Feature scalers are missing. Restore the packaged gallery or index an empty database with python -m app index --mode rebuild.")
        return cls(joblib.load(glcm_path), joblib.load(gabor_path), joblib.load(hu_path))

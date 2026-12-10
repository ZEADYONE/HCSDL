"""JSON and image endpoints."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import distinct, func, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import ImageFeature, ImageRecord
from app.schemas.search import SearchResponse
from app.features.color import COLOR_DIM
from app.features.extractor import SHAPE_DIM, TEXTURE_DIM
from app.features.normalization import FeatureNormalizers
from app.retrieval.explanation import DESCRIPTORS
from app.retrieval.search import search_similar_images
from app.schemas.image import ImageDetails, ImageVector


router = APIRouter(prefix="/api", tags=["api"])


def _read_upload(image: UploadFile) -> bytes:
    settings = get_settings()
    if image.content_type and not image.content_type.startswith("image/"):
        raise HTTPException(status_code=415, detail="Only image uploads are accepted")
    data = image.file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"Image exceeds {settings.max_upload_mb} MB")
    return data


@router.post("/search", response_model=SearchResponse)
def search_api(
    image: UploadFile = File(...),
    top_k: int = Form(5),
    flip_horizontal: bool = Form(False),
    session: Session = Depends(get_db),
) -> SearchResponse:
    if top_k not in {5, 10, 20}:
        raise HTTPException(status_code=422, detail="top_k must be 5, 10, or 20")
    try:
        return search_similar_images(
            session,
            _read_upload(image),
            top_k=top_k,
            flip_horizontal=flip_horizontal,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (FileNotFoundError, LookupError, SQLAlchemyError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/images/{image_id}")
def image_file(image_id: int, session: Session = Depends(get_db)) -> FileResponse:
    record = session.get(ImageRecord, image_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Image not found")
    path = Path(record.processed_path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Processed image file is missing")
    return FileResponse(path, media_type="image/png")


@router.get("/images/{image_id}/details", response_model=ImageDetails)
def image_details(image_id: int, session: Session = Depends(get_db)) -> ImageDetails:
    record = session.get(ImageRecord, image_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Image not found")
    version = session.scalar(
        select(ImageFeature.feature_version).where(ImageFeature.image_id == image_id)
    )
    return ImageDetails(
        id=record.id, file_name=record.file_name, species=record.species,
        width=record.width, height=record.height, created_at=record.created_at,
        feature_version=version, image_url=f"/api/images/{image_id}",
    )


@router.get("/images/{image_id}/vectors/{key}", response_model=ImageVector)
def image_vector(image_id: int, key: str, session: Session = Depends(get_db)) -> ImageVector:
    offsets = {"color": 0, "texture": 0, "shape": 0}
    for descriptor_key, _, group, dimensions, _ in DESCRIPTORS:
        offset = offsets[group]
        if descriptor_key == key:
            break
        offsets[group] += dimensions
    else:
        raise HTTPException(status_code=404, detail="Descriptor not found")

    settings = get_settings()
    column = getattr(ImageFeature, f"{group}_vector")
    # PostgreSQL arrays start at 1 and include the final index of a slice.
    stored = session.scalar(
        select(column[offset + 1 : offset + dimensions]).where(
            ImageFeature.image_id == image_id,
            ImageFeature.feature_version == settings.feature_version,
        )
    )
    if stored is None:
        raise HTTPException(status_code=404, detail="Vector not found")

    before_scaling = None
    scaled = key in {"glcm", "gabor", "hu"}
    if scaled:
        try:
            normalizers = FeatureNormalizers.load(settings.scaler_dir)
        except FileNotFoundError:
            pass
        else:
            scaler = getattr(normalizers, key)
            before_scaling = scaler.inverse_transform(
                np.asarray([stored], dtype=np.float64)
            )[0].tolist()
    return ImageVector(stored=stored, scaled=scaled, before_scaling=before_scaling)


@router.get("/health")
def health(session: Session = Depends(get_db)) -> dict[str, object]:
    settings = get_settings()
    try:
        session.execute(text("SELECT 1"))
        database = "connected"
    except Exception:
        database = "unavailable"
    return {
        "status": "ok" if database == "connected" else "degraded",
        "database": database,
        "feature_version": settings.feature_version,
        "search_artifacts_ready": (
            (settings.scaler_dir / "glcm_scaler.joblib").is_file()
            and (settings.scaler_dir / "gabor_scaler.joblib").is_file()
            and (settings.scaler_dir / "hu_scaler.joblib").is_file()
            and settings.distance_stats_path.is_file()
        ),
    }


@router.get("/stats")
def stats(session: Session = Depends(get_db)) -> dict[str, object]:
    settings = get_settings()
    total = session.scalar(select(func.count()).select_from(ImageRecord)) or 0
    species_count = session.scalar(
        select(func.count(distinct(ImageRecord.species))).where(ImageRecord.species.is_not(None))
    ) or 0
    return {
        "total_images": total,
        "species_count": species_count,
        "feature_version": settings.feature_version,
        "dimensions": {"color": COLOR_DIM, "texture": TEXTURE_DIM, "shape": SHAPE_DIM},
    }

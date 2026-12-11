"""Local gallery administration and image inspection."""

from __future__ import annotations

import logging
from pathlib import Path

import cv2
import numpy as np
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import PROJECT_ROOT, get_settings
from app.database import get_db
from app.datasets.rebuild import SUPPORTED_EXTENSIONS
from app.datasets.upload import UploadError, upload_image
from app.features.interpretation import VECTOR_LAYOUTS
from app.models import ImageFeature, ImageRecord
from app.preprocessing.core import load_image
from app.retrieval.explanation import DESCRIPTORS
from app.routes.api import _read_upload


logger = logging.getLogger(__name__)
PAGE_SIZE = 24


def local_admin(request: Request) -> None:
    if (
        request.client is None or request.client.host not in {"127.0.0.1", "::1"}
        or request.url.hostname not in {"localhost", "127.0.0.1", "::1"}
    ):
        raise HTTPException(status_code=404)
    origin = request.headers.get("origin")
    if request.method == "POST" and origin is not None and origin != str(request.base_url).rstrip("/"):
        raise HTTPException(status_code=403)


router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(local_admin)])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "templates")


def gallery_page(
    request: Request, session: Session, *, page: int = 1, q: str = "",
    added: int | None = None, species: str = "", error: str | None = None, status: int = 200,
) -> HTMLResponse:
    count = select(func.count()).select_from(ImageRecord)
    images = select(ImageRecord)
    if q:
        matches = or_(ImageRecord.file_name.icontains(q, autoescape=True),
                      ImageRecord.species.icontains(q, autoescape=True))
        count = count.where(matches)
        images = images.where(matches)
    try:
        total = session.scalar(count) or 0
        pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
        page = min(page, pages)
        records = session.scalars(images.order_by(ImageRecord.id.desc())
                                  .offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE)).all()
    except SQLAlchemyError:
        logger.exception("Could not list gallery images")
        total, pages, page, records = 0, 1, 1, []
        error, status = "Chưa đọc được thư viện ảnh. Hãy kiểm tra kết nối PostgreSQL.", 503
    return templates.TemplateResponse(
        request=request, name="admin.html", status_code=status,
        context={
            "images": records, "q": q, "page": page, "pages": pages, "total": total,
            "added": added, "error": error, "species": species, "max_upload_mb": get_settings().max_upload_mb,
        },
    )


@router.get("", response_class=HTMLResponse)
def admin_index(
    request: Request, session: Session = Depends(get_db),
    page: int = Query(1, ge=1), q: str = Query("", max_length=120), added: int | None = None,
) -> HTMLResponse:
    return gallery_page(request, session, page=page, q=q.strip(), added=added)


@router.post("/images", response_class=HTMLResponse)
def admin_add(
    request: Request, image: UploadFile = File(...), species: str = Form(""),
    session: Session = Depends(get_db),
) -> Response:
    settings = get_settings()
    species = species.strip()
    try:
        image_id = upload_image(session, _read_upload(image), image.filename or "", species, config=settings)
    except UploadError as exc:
        return gallery_page(request, session, species=species, error=str(exc), status=exc.status)
    except HTTPException as exc:
        error = (f"Tệp vượt quá {settings.max_upload_mb} MB." if exc.status_code == 413
                 else "Hãy chọn một tệp ảnh hợp lệ.")
        return gallery_page(request, session, species=species, error=error, status=exc.status_code)
    except (OSError, SQLAlchemyError, ValueError, RuntimeError):
        session.rollback()
        logger.exception("Could not append gallery image")
        return gallery_page(
            request, session, species=species, status=503,
            error="Chưa thêm được ảnh. Hãy kiểm tra thư viện và thử lại.",
        )
    return RedirectResponse(f"/admin?added={image_id}", status_code=303)


def gallery_record(session: Session, image_id: int) -> ImageRecord:
    record = session.get(ImageRecord, image_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy ảnh.")
    return record


def source_image(record: ImageRecord) -> Path | None:
    path = Path(record.file_path)
    return path if path.suffix.lower() in SUPPORTED_EXTENSIONS and path.is_file() else None


@router.get("/images/{image_id}", response_class=HTMLResponse)
def admin_image(
    request: Request, image_id: int, session: Session = Depends(get_db),
) -> HTMLResponse:
    record = gallery_record(session, image_id)
    version = session.scalar(
        select(ImageFeature.feature_version).where(ImageFeature.image_id == image_id)
    )
    processed = Path(record.processed_path)
    processed_size = None
    mask_available = False
    if processed.is_file():
        try:
            pixels = load_image(processed)
        except ValueError:
            logger.warning("Could not read processed image %s", image_id)
        else:
            processed_size = (pixels.shape[1], pixels.shape[0])
            mask_available = pixels.ndim == 3 and pixels.shape[2] == 4
    return templates.TemplateResponse(
        request=request, name="admin_image.html",
        context={
            "image": record, "version": version, "original_available": source_image(record) is not None,
            "processed_size": processed_size, "mask_available": mask_available,
            "has_vectors": version == get_settings().feature_version,
            "descriptors": DESCRIPTORS, "vector_layouts": VECTOR_LAYOUTS,
        },
    )


def png_response(image: np.ndarray) -> Response:
    _, png = cv2.imencode(".png", image)
    return Response(png.tobytes(), media_type="image/png")


@router.get("/images/{image_id}/original")
def admin_original(image_id: int, session: Session = Depends(get_db)) -> Response:
    path = source_image(gallery_record(session, image_id))
    if path is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp ảnh gốc.")
    if path.suffix.lower() in {".tif", ".tiff"}:
        try:
            return png_response(load_image(path))
        except ValueError as exc:
            raise HTTPException(status_code=404, detail="Không mở được tệp ảnh gốc.") from exc
    return FileResponse(path)


@router.get("/images/{image_id}/mask")
def admin_mask(image_id: int, session: Session = Depends(get_db)) -> Response:
    record = gallery_record(session, image_id)
    try:
        image = load_image(record.processed_path)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Không tìm thấy ảnh đã xử lý.") from exc
    if image.ndim != 3 or image.shape[2] != 4:
        raise HTTPException(status_code=404, detail="Ảnh không có mặt nạ tách nền.")
    mask = (image[:, :, 3] > 0).astype("uint8") * 255
    return png_response(mask)

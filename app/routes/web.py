"""Server-rendered web UI."""

from __future__ import annotations

import cv2
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.config import PROJECT_ROOT, get_settings
from app.database import get_db
from app.features.interpretation import VECTOR_LAYOUTS
from app.models import ImageRecord
from app.preprocessing.core import decode_image, remove_background
from app.retrieval.explanation import DESCRIPTORS
from app.routes.api import _read_upload
from app.retrieval.search import search_similar_images


router = APIRouter(tags=["web"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "templates")


def _stats(session: Session) -> dict[str, int]:
    return {
        "total_images": session.scalar(select(func.count()).select_from(ImageRecord)) or 0,
        "species_count": session.scalar(
            select(func.count(distinct(ImageRecord.species))).where(ImageRecord.species.is_not(None))
        )
        or 0,
    }


@router.get("/", response_class=HTMLResponse)
def index(request: Request, session: Session = Depends(get_db)) -> HTMLResponse:
    try:
        stats = _stats(session)
        error = None
    except Exception:
        stats = {"total_images": 0, "species_count": 0}
        error = "Chưa kết nối được PostgreSQL. Hãy kiểm tra DATABASE_URL và khởi tạo database."
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"stats": stats, "error": error, "settings": get_settings()},
    )


@router.get("/tach-nen", response_class=HTMLResponse)
def cutout_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request, name="cutout.html", context={"max_upload_mb": get_settings().max_upload_mb},
    )


@router.post("/tach-nen", responses={200: {"content": {"image/png": {}}}})
def cutout_image(image: UploadFile = File(...)) -> Response:
    try:
        data = _read_upload(image)
    except HTTPException as exc:
        message = (f"Ảnh vượt quá {get_settings().max_upload_mb} MB." if exc.status_code == 413
                   else "Hãy chọn một tệp ảnh hợp lệ.")
        raise HTTPException(exc.status_code, detail=message) from exc
    try:
        original = decode_image(data)
    except (ValueError, cv2.error) as exc:
        raise HTTPException(422, detail="Không đọc được ảnh. Hãy thử tệp PNG, JPG hoặc WebP.") from exc
    try:
        cutout = remove_background(original)
    except ValueError as exc:
        raise HTTPException(422, detail="Không tách được chim trong ảnh. Hãy thử ảnh có chim rõ hơn.") from exc
    except (FileNotFoundError, RuntimeError, cv2.error) as exc:
        raise HTTPException(503, detail="Bộ tách nền chưa sẵn sàng. Hãy thử lại.") from exc
    ok, png = cv2.imencode(".png", cutout)
    if not ok:
        raise HTTPException(500, detail="Không tạo được ảnh PNG.")
    return Response(png.tobytes(), media_type="image/png", headers={"Cache-Control": "no-store"})


@router.post("/search", response_class=HTMLResponse)
def search_page(
    request: Request,
    image: UploadFile = File(...),
    top_k: int = Form(5),
    flip_horizontal: bool = Form(False),
    session: Session = Depends(get_db),
) -> HTMLResponse:
    try:
        if top_k not in {5, 10, 20}:
            raise ValueError("Top K không hợp lệ")
        response = search_similar_images(
            session,
            _read_upload(image),
            top_k=top_k,
            flip_horizontal=flip_horizontal,
        )
        return templates.TemplateResponse(
            request=request,
            name="results.html",
            context={"search": response, "descriptors": DESCRIPTORS, "vector_layouts": VECTOR_LAYOUTS},
        )
    except Exception as exc:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"stats": {"total_images": 0, "species_count": 0}, "error": str(exc), "settings": get_settings()},
            status_code=422,
        )

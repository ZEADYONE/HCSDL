"""Add a browser upload with the same append workflow as the CLI."""

from pathlib import Path, PureWindowsPath
from shutil import rmtree
from uuid import uuid4

from sqlalchemy.orm import Session

from app.config import PROJECT_ROOT, Settings
from app.datasets.incremental import commit_prepared, prepare
from app.datasets.rebuild import SUPPORTED_EXTENSIONS


class UploadError(ValueError):
    def __init__(self, message: str, status: int = 422) -> None:
        super().__init__(message)
        self.status = status


def upload_image(
    session: Session, data: bytes, filename: str, species: str, *, config: Settings,
) -> int:
    name = PureWindowsPath(filename).name.strip()
    if not data:
        raise UploadError("Tệp ảnh rỗng.")
    if Path(name).suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise UploadError("Định dạng ảnh không được hỗ trợ.")
    if len(name) > 150 or any(char in '<>:"/\\|?*' or ord(char) < 32 for char in name):
        raise UploadError("Tên tệp không hợp lệ hoặc quá dài.")
    if len(species) > 255 or any(ord(char) < 32 for char in species):
        raise UploadError("Nhãn loài không hợp lệ.")

    token = "admin_" + uuid4().hex
    source_root = (PROJECT_ROOT / "data" / "admin_uploads").resolve()
    output_root = config.processed_dir.resolve()
    report_root = (PROJECT_ROOT / "runs").resolve()
    source, output, report = (root / token for root in (source_root, output_root, report_root))
    source.mkdir(parents=True, exist_ok=False)
    keep_files = False
    try:
        (source / name).write_bytes(data)
        batch = prepare(
            session, source, output, report, config=config, species_label=species or None,
            verbose=False,
        )
        if batch["statuses"].get("skipped_duplicate_bytes"):
            raise UploadError("Ảnh này đã có trong thư viện.", 409)
        if not batch["pending"]:
            raise UploadError("Không xử lý được ảnh. Hãy chọn ảnh chim rõ nét và kiểm tra định dạng tệp.")

        # A commit can succeed even if the final report cannot be written.
        # Keep the source and processed files once the database write begins.
        keep_files = True
        result = commit_prepared(session, report, config=config, verbose=False)
        return result["image_ids"][0]
    finally:
        if not keep_files:
            for directory, root in ((source, source_root), (output, output_root), (report, report_root)):
                if directory.resolve().parent == root and directory.is_dir():
                    rmtree(directory, ignore_errors=True)

from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from PIL import Image

from app.config import get_settings

settings = get_settings()


def validate_image_file(file: UploadFile) -> None:
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in settings.allowed_extensions:
        allowed = ", ".join(sorted(settings.allowed_extensions))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file extension '{suffix}'. Allowed: {allowed}",
        )


def save_upload_file(file: UploadFile) -> tuple[str, str, int]:
    validate_image_file(file)

    suffix = Path(file.filename or "").suffix.lower()
    stored_filename = f"{uuid4().hex}{suffix}"
    file_path = settings.upload_dir / stored_filename

    content = file.file.read()
    max_size_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(content) > max_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File is too large. Max size is {settings.max_upload_size_mb} MB",
        )

    file_path.write_bytes(content)

    try:
        with Image.open(file_path) as img:
            img.verify()
    except Exception as exc:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is not a valid image",
        ) from exc

    return stored_filename, str(file_path), len(content)

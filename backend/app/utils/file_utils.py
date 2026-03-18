"""
CivicSense AI — File Utilities

Handles:
  - Filename sanitisation
  - Extension validation
  - Image compression / resizing via Pillow
  - Async disk write
"""
import io
import logging
import re
import uuid
from pathlib import Path
from typing import Optional

import aiofiles
from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def _safe_filename(original: str) -> str:
    """Return a collision-proof, filesystem-safe filename."""
    # Strip everything except alphanumeric, dots, underscores, hyphens
    stem = re.sub(r"[^\w\-.]", "_", Path(original).stem)[:40]
    extension = Path(original).suffix.lower().lstrip(".")
    return f"{stem}_{uuid.uuid4().hex[:8]}.{extension}"


def _validate_extension(filename: str) -> str:
    """Raise 400 if the file extension is not allowed; return the extension."""
    ext = Path(filename).suffix.lower().lstrip(".")
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"File type '.{ext}' is not allowed. "
                f"Allowed types: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            ),
        )
    return ext


def _compress_image(raw_bytes: bytes, quality: int, max_width: int) -> bytes:
    """
    Open image bytes with Pillow, auto-correct EXIF orientation,
    resize if wider than max_width, and re-encode as JPEG.
    Returns the compressed byte string.
    """
    try:
        img = Image.open(io.BytesIO(bytes(raw_bytes)))
    except UnidentifiedImageError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is not a valid image.",
        )

    img = ImageOps.exif_transpose(img)          # Correct EXIF rotation

    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")

    if img.width > max_width:
        ratio = max_width / img.width
        img = img.resize(
            (max_width, int(img.height * ratio)),
            Image.LANCZOS,
        )

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True)
    return buffer.getvalue()


async def save_upload(file: UploadFile, subdir: Optional[str] = None) -> str:
    """
    Validate, compress, and persist an uploaded image to disk.

    Returns:
        The relative URL path (e.g. "uploads/issues/abc_1234abcd.jpg")
        that can be stored in the database and served statically.

    Raises:
        HTTPException 400  – invalid type or corrupt image
        HTTPException 413  – file too large
    """
    # 1. Validate extension
    _validate_extension(file.filename or "unknown.jpg")

    # 2. Read raw bytes
    raw = await file.read()

    # 3. Check size limit
    if len(raw) > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=(
                f"File size {len(raw) / 1024 / 1024:.1f} MB exceeds the "
                f"{settings.MAX_FILE_SIZE_MB} MB limit."
            ),
        )

    # 4. Compress / resize
    compressed = _compress_image(
        raw, quality=settings.IMAGE_QUALITY, max_width=settings.IMAGE_MAX_WIDTH
    )

    # 5. Build destination path
    target_dir = settings.upload_dir_path
    if subdir:
        target_dir = target_dir / subdir
        target_dir.mkdir(parents=True, exist_ok=True)

    safe_name = _safe_filename(file.filename or f"upload.jpg")
    # Force .jpg since we always re-encode as JPEG
    safe_name = Path(safe_name).with_suffix(".jpg").name
    dest: Path = target_dir / safe_name

    # 6. Write to disk (async)
    async with aiofiles.open(dest, "wb") as f:
        await f.write(compressed)

    relative_path = str(dest.relative_to(Path(".")))
    logger.info("Saved upload → %s  (%d KB)", relative_path, len(compressed) // 1024)
    return relative_path


def delete_file(relative_path: str) -> None:
    """Best-effort file deletion (no error if missing)."""
    try:
        Path(relative_path).unlink(missing_ok=True)
    except OSError as exc:
        logger.warning("Could not delete file %s: %s", relative_path, exc)

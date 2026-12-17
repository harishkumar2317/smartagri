"""Upload validation: file type, size, resolution, corruption and a leaf-likeness heuristic."""
from __future__ import annotations

import io
import uuid
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import settings

SAFE_EXTENSIONS = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


class ImageValidationError(ValueError):
    """Raised when an uploaded file is not an acceptable leaf image."""


def safe_filename(content_type: str) -> str:
    """Return a random, safe filename for an accepted content type."""
    return f"{uuid.uuid4().hex}{SAFE_EXTENSIONS.get(content_type, '.img')}"


def _leaf_likeness_score(image: Image.Image) -> float:
    """Rough fraction of pixels with vegetation-ish colours (green/yellow/brown).

    This is intentionally lenient - it rejects clearly non-leaf uploads
    (text documents, screenshots, plain walls) but never claims to be a
    botanical classifier. Saturation is required so neutral gray does not
    count as "brown".
    """
    small = image.convert("RGB").resize((64, 64))
    rgb = np.asarray(small, dtype=np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    saturation = (mx - mn) / (mx + 1e-6)
    saturated = saturation > 0.12
    greenish = (g > r * 0.9) & (g > b * 1.05) & (g > 0.12) & saturated
    brownish = (r > 0.2) & (r > g * 0.9) & (g > b * 0.8) & (r < 0.85) & saturated
    return float(np.mean(greenish | brownish))


def validate_upload(data: bytes, content_type: str) -> Image.Image:
    """Validate raw upload bytes and return a decoded RGB PIL image.

    Raises:
        ImageValidationError: wrong type, too large, too small, corrupt, or clearly not a leaf.
    """
    if not data:
        raise ImageValidationError("Empty upload.")
    if content_type.lower().split(";")[0] not in settings.allowed_content_type_list:
        raise ImageValidationError(
            f"Unsupported file type '{content_type}'. Allowed: {', '.join(settings.allowed_content_type_list)}."
        )
    max_bytes = int(settings.max_upload_mb * 1024 * 1024)
    if len(data) > max_bytes:
        raise ImageValidationError(f"File is too large ({len(data) / 1e6:.1f} MB). Limit is {settings.max_upload_mb:.0f} MB.")
    try:
        image = Image.open(io.BytesIO(data))
        image.verify()
        image = Image.open(io.BytesIO(data))
        image = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError("The file is corrupt or not a valid image.") from exc

    if image.width < settings.min_image_width or image.height < settings.min_image_height:
        raise ImageValidationError(
            f"Image resolution too low ({image.width}x{image.height}). "
            f"Minimum is {settings.min_image_width}x{settings.min_image_height}."
        )
    gray = image.convert("L")
    if float(np.std(np.asarray(gray, dtype=np.float32))) < 8.0:
        raise ImageValidationError("The image looks blank or featureless. Upload a clear photo of a leaf.")
    if _leaf_likeness_score(image) < 0.12:
        raise ImageValidationError(
            "This does not look like a crop leaf. Upload a close-up photo of a single leaf."
        )
    return image


def save_thumbnail(image: Image.Image, upload_dir: Path, filename: str, size: int = 480) -> Path:
    """Save a resized JPEG copy for history and return its path."""
    upload_dir.mkdir(parents=True, exist_ok=True)
    thumb = image.copy()
    thumb.thumbnail((size, size))
    path = upload_dir / filename
    thumb.save(path, format="JPEG", quality=85)
    return path

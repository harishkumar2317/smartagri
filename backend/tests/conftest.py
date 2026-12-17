"""Shared pytest fixtures. Environment is configured before the app is imported."""
from __future__ import annotations

import io
import os
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TMP_DIR = Path(tempfile.mkdtemp(prefix="smart_agri_test_"))
os.environ.update(
    {
        "DATABASE_URL": f"sqlite:///{(TMP_DIR / 'test.db').as_posix()}",
        "UPLOAD_DIR": str(TMP_DIR / "uploads"),
        "MODEL_PATH": str(REPO_ROOT / "ml" / "outputs" / "export" / "model.keras"),
        "CLASS_NAMES_PATH": str(REPO_ROOT / "ml" / "outputs" / "export" / "class_names.json"),
        "RATE_LIMIT_PER_MINUTE": "1000",
        "CONFIDENCE_THRESHOLD": "0.60",
        "CORS_ORIGINS": "http://localhost:5173",
    }
)
sys.path.insert(0, str(REPO_ROOT / "backend"))

import pytest  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

MODEL_AVAILABLE = (REPO_ROOT / "ml" / "outputs" / "export" / "model.keras").exists()


def make_leaf_image(size: int = 224) -> Image.Image:
    """Create a synthetic leaf image for tests (green leaf, brown lesions, veins)."""
    img = Image.new("RGB", (size, size), (96, 78, 52))
    draw = ImageDraw.Draw(img)
    margin = size // 6
    draw.ellipse((margin, margin // 2, size - margin, size - margin // 2), fill=(64, 122, 52))
    draw.line((size // 2, margin, size // 2, size - margin), fill=(40, 86, 34), width=3)
    for i in range(-2, 3):
        y = size // 2 + i * size // 8
        draw.line((size // 2, y, margin + 8, y + 14), fill=(40, 86, 34), width=2)
        draw.line((size // 2, y, size - margin - 8, y + 14), fill=(40, 86, 34), width=2)
    for x, y, r in ((70, 80, 12), (140, 120, 16), (90, 160, 9), (160, 60, 7)):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(120, 82, 36))
        draw.ellipse((x - r // 2, y - r // 2, x + r // 2, y + r // 2), fill=(80, 52, 24))
    return img


def image_bytes(fmt: str = "JPEG", size: int = 224) -> bytes:
    """Encode the synthetic leaf as JPEG/PNG bytes."""
    buffer = io.BytesIO()
    make_leaf_image(size).save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.fixture(scope="session")
def leaf_bytes() -> bytes:
    return image_bytes()


@pytest.fixture(scope="session")
def client():
    """FastAPI test client with lifespan (model + DB startup) enabled."""
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client

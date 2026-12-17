"""Input validation tests."""
from __future__ import annotations

import io

import pytest
from PIL import Image

from app.services.validation import ImageValidationError, safe_filename, validate_upload
from tests.conftest import image_bytes, make_leaf_image


def test_valid_leaf_accepted():
    image = validate_upload(image_bytes(), "image/jpeg")
    assert image.mode == "RGB"
    assert image.size == (224, 224)


def test_unsupported_content_type_rejected():
    with pytest.raises(ImageValidationError, match="Unsupported file type"):
        validate_upload(image_bytes(), "application/pdf")


def test_corrupt_image_rejected():
    with pytest.raises(ImageValidationError, match="corrupt"):
        validate_upload(b"not an image at all", "image/jpeg")


def test_empty_upload_rejected():
    with pytest.raises(ImageValidationError, match="Empty"):
        validate_upload(b"", "image/jpeg")


def test_too_small_resolution_rejected():
    with pytest.raises(ImageValidationError, match="resolution too low"):
        validate_upload(image_bytes(size=50), "image/jpeg")


def test_oversized_upload_rejected():
    with pytest.raises(ImageValidationError, match="too large"):
        validate_upload(b"\xff" * (5 * 1024 * 1024 + 10), "image/jpeg")


def test_blank_image_rejected():
    buffer = io.BytesIO()
    Image.new("RGB", (200, 200), (128, 128, 128)).save(buffer, format="PNG")
    with pytest.raises(ImageValidationError, match="blank|featureless|leaf"):
        validate_upload(buffer.getvalue(), "image/png")


def test_non_leaf_screenshot_rejected():
    # A blue/white UI-like image has almost no vegetation-coloured pixels.
    img = Image.new("RGB", (300, 300), (30, 60, 200))
    for x in range(0, 300, 15):
        for y in range(0, 300, 15):
            img.putpixel((x, y), (250, 250, 250))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    with pytest.raises(ImageValidationError, match="does not look like a crop leaf"):
        validate_upload(buffer.getvalue(), "image/png")


def test_safe_filename_is_random_and_typed():
    name = safe_filename("image/png")
    assert name.endswith(".png")
    assert name != safe_filename("image/png")
    assert "/" not in name and "\\" not in name


def test_make_leaf_helper_is_valid():
    assert make_leaf_image().size == (224, 224)

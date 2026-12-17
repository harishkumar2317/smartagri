"""Inference helpers and service-state tests (no trained model required)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from app.services.inference import (
    InferenceService,
    class_id_from_label,
    label_parts,
    preprocess_image,
    summarize_predictions,
)
from tests.conftest import make_leaf_image


def test_class_id_mapping_matches_knowledge_base_ids():
    from app.services.knowledge_base import load_knowledge_base

    kb_ids = {entry["id"] for entry in load_knowledge_base()}
    for label in (
        "Tomato___Early_blight",
        "Potato___Late_blight",
        "Corn___Northern_Leaf_Blight",
        "Pepper_bell___Bacterial_spot",
        "Apple___Apple_scab",
    ):
        assert class_id_from_label(label) in kb_ids


def test_label_parts_display_names():
    assert label_parts("Tomato___Early_blight") == ("Tomato", "Early blight")
    assert label_parts("Pepper_bell___healthy") == ("Pepper Bell", "Healthy")


def test_preprocess_image_shape_and_range():
    arr = preprocess_image(make_leaf_image())
    assert arr.shape == (1, 224, 224, 3)
    assert arr.dtype == np.float32
    # Raw [0, 255] pixels: the exported model contains MobileNetV2 preprocessing.
    assert arr.min() >= 0.0 and arr.max() <= 255.0


def test_summarize_predictions_top3_and_uncertainty():
    class_names = ["Tomato___Early_blight", "Potato___Late_blight", "Tomato___healthy"]
    probs = np.array([0.7, 0.2, 0.1], dtype=np.float32)
    result = summarize_predictions(probs, class_names, threshold=0.6)
    assert result["uncertain"] is False
    assert result["confidence"] == pytest.approx(0.7, abs=1e-5)
    assert [t["class_id"] for t in result["top3"]] == [
        "tomato_early_blight",
        "potato_late_blight",
        "tomato_healthy",
    ]

    low = summarize_predictions(probs, class_names, threshold=0.8)
    assert low["uncertain"] is True


def test_predict_without_loaded_model_raises():
    service = InferenceService(model_path=Path("missing.keras"), class_names_path=Path("missing.json"))
    assert service.model_loaded is False
    with pytest.raises(RuntimeError, match="not loaded"):
        service.predict(make_leaf_image())

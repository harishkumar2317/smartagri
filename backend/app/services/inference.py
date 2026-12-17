"""Model loading and inference.

The model is loaded once at application startup and reused for every request.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image
from tensorflow import keras

from app.core.config import settings
from app.services.gradcam import gradcam_artifacts
from app.services.labels import class_id_from_label, label_parts
from app.services.recommendation import affected_area_ratio

logger = logging.getLogger(__name__)
IMG_SIZE = 224


def preprocess_image(image: Image.Image) -> np.ndarray:
    """Resize to 224x224 and return raw [0, 255] float32. Shape (1, 224, 224, 3).

    The exported model already contains MobileNetV2's preprocessing layers, so
    scaling here would apply preprocessing twice and destroy the prediction.
    """
    rgb = image.convert("RGB").resize((IMG_SIZE, IMG_SIZE))
    arr = np.asarray(rgb, dtype=np.float32)
    return np.expand_dims(arr, axis=0)


def summarize_predictions(
    probabilities: np.ndarray, class_names: list[str], threshold: float, top_k: int = 3
) -> dict[str, Any]:
    """Turn a probability vector into top-k predictions and an uncertainty flag."""
    probs = np.asarray(probabilities, dtype=float).ravel()
    order = np.argsort(probs)[::-1][:top_k]
    top = []
    for idx in order:
        label = class_names[int(idx)]
        crop, disease = label_parts(label)
        top.append(
            {
                "class_id": class_id_from_label(label),
                "label": label,
                "crop": crop,
                "disease": disease,
                "confidence": round(float(probs[int(idx)]), 6),
            }
        )
    confidence = float(probs[int(order[0])])
    return {"top3": top, "confidence": confidence, "uncertain": confidence < threshold}


class InferenceService:
    """Loads the Keras model once and serves predictions."""

    def __init__(
        self,
        model_path: Path | None = None,
        class_names_path: Path | None = None,
        confidence_threshold: float | None = None,
        gradcam_layer: str | None = None,
    ) -> None:
        self.model_path = Path(model_path or settings.model_path)
        self.class_names_path = Path(class_names_path or settings.class_names_path)
        self.confidence_threshold = (
            settings.confidence_threshold if confidence_threshold is None else confidence_threshold
        )
        self.gradcam_layer = gradcam_layer or settings.gradcam_layer
        self._model: keras.Model | None = None
        self._class_names: list[str] = []

    @property
    def model_loaded(self) -> bool:
        return self._model is not None

    @property
    def class_names(self) -> list[str]:
        return list(self._class_names)

    def load(self) -> bool:
        """Load artifacts; return True on success. Never raises at startup."""
        try:
            if not self.model_path.exists():
                logger.warning("Model not found at %s - predictions disabled until it is exported.", self.model_path)
                return False
            self._model = keras.models.load_model(self.model_path)
            self._class_names = json.loads(self.class_names_path.read_text(encoding="utf-8"))
            logger.info("Loaded model %s with %d classes", self.model_path, len(self._class_names))
            return True
        except Exception:  # noqa: BLE001 - startup must keep the health endpoint alive
            logger.exception("Failed to load model artifacts")
            self._model = None
            return False

    def predict(self, image: Image.Image, top_k: int = 3) -> dict[str, Any]:
        """Run the model on a leaf image and return predictions plus Grad-CAM.

        Raises:
            RuntimeError: when the model has not been loaded.
        """
        if self._model is None:
            raise RuntimeError("Model is not loaded")
        arr = preprocess_image(image)
        probs = np.asarray(self._model.predict(arr, verbose=0))[0]
        summary = summarize_predictions(probs, self._class_names, self.confidence_threshold, top_k)
        top_index = int(np.argmax(probs))
        artifacts = gradcam_artifacts(arr, self._model, top_index, image.convert("RGB").resize((IMG_SIZE, IMG_SIZE)),
                                     self.gradcam_layer)
        heatmap = artifacts["heatmap"]
        summary["gradcam_image"] = artifacts["data_url"]
        summary["affected_area_ratio"] = affected_area_ratio(heatmap) if heatmap is not None else 0.0
        return summary


inference_service = InferenceService()

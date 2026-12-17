"""Grad-CAM heatmap generation for the backend inference service."""
from __future__ import annotations

import base64
import io
import logging
from typing import Any

import numpy as np
import tensorflow as tf
from PIL import Image
from tensorflow import keras

logger = logging.getLogger(__name__)


def find_last_conv_layer(layer: keras.layers.Layer) -> keras.layers.Layer | None:
    """Recursively find the last Conv2D layer (handles nested backbones)."""
    if isinstance(layer, keras.layers.Conv2D):
        return layer
    for sub in reversed(getattr(layer, "layers", [])):
        found = find_last_conv_layer(sub)
        if found is not None:
            return found
    return None


def _contains_layer(root: keras.layers.Layer, target: keras.layers.Layer) -> bool:
    """True if ``target`` is ``root`` or nested anywhere inside it."""
    if root is target:
        return True
    return any(_contains_layer(sub, target) for sub in getattr(root, "layers", []))


def make_gradcam_heatmap(
    img_array: np.ndarray,
    model: keras.Model,
    class_index: int,
    conv_layer_name: str | None = None,
) -> np.ndarray:
    """Compute a normalized Grad-CAM heatmap.

    Args:
        img_array: raw batch of images in ``[0, 255]``, shape ``(1, H, W, 3)``.
            The model's own preprocessing is applied where needed.
        model: the trained classifier.
        class_index: class to explain.
        conv_layer_name: optional conv layer name; auto-detected otherwise.

    Returns:
        Heatmap in ``[0, 1]`` with the conv output's spatial shape.

    Note:
        Keras 3 cannot connect a nested backbone's conv output to the outer
        model inputs, so gradients are taken inside the backbone and the
        classification head is applied manually.
    """
    conv_layer: keras.layers.Layer | None = None
    if conv_layer_name:
        for layer in model.layers:
            try:
                conv_layer = layer.get_layer(conv_layer_name)
                break
            except (ValueError, AttributeError):
                continue
    if conv_layer is None:
        conv_layer = find_last_conv_layer(model)
    if conv_layer is None:
        raise ValueError("No convolutional layer found for Grad-CAM")

    backbone = next(
        (layer for layer in model.layers if layer is not conv_layer and _contains_layer(layer, conv_layer)),
        None,
    )

    if backbone is None or backbone is model:
        grad_model = keras.Model(model.inputs, [conv_layer.output, model.output])
        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array, training=False)
            loss = predictions[:, class_index]
    else:
        # The backbone expects MobileNetV2-preprocessed input, while the outer
        # model receives raw [0, 255] pixels (its preprocessing is inside).
        backbone_input = keras.applications.mobilenet_v2.preprocess_input(np.asarray(img_array, dtype=np.float32))
        feature_model = keras.Model(backbone.input, [conv_layer.output, backbone.output])
        with tf.GradientTape() as tape:
            conv_outputs, logits = feature_model(backbone_input, training=False)
            seen = False
            for layer in model.layers:
                if layer is backbone:
                    seen = True
                    continue
                if seen:
                    logits = layer(logits, training=False)
            loss = logits[:, class_index]

    grads = tape.gradient(loss, conv_outputs)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0) / (tf.reduce_max(heatmap) + 1e-8)
    return heatmap.numpy()


def _jet(values: np.ndarray) -> np.ndarray:
    """Approximate the jet colormap for values in [0, 1] (avoids a matplotlib dependency)."""
    x = np.clip(values, 0, 1)
    r = np.clip(1.5 - np.abs(4 * x - 3), 0, 1)
    g = np.clip(1.5 - np.abs(4 * x - 2), 0, 1)
    b = np.clip(1.5 - np.abs(4 * x - 1), 0, 1)
    return np.stack([r, g, b], axis=-1)


def overlay_heatmap(heatmap: np.ndarray, original: Image.Image, alpha: float = 0.45) -> Image.Image:
    """Blend the jet heatmap over the original image."""
    size = original.size
    jet = _jet(heatmap)
    jet_img = Image.fromarray(np.uint8(jet * 255)).resize(size, Image.Resampling.BILINEAR)
    return Image.blend(original.convert("RGB"), jet_img, alpha)


def heatmap_to_data_url(heatmap: np.ndarray, original: Image.Image, alpha: float = 0.45) -> str:
    """Render the overlay and return it as a base64 PNG data URL."""
    overlay = overlay_heatmap(heatmap, original, alpha)
    buffer = io.BytesIO()
    overlay.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def gradcam_artifacts(
    img_array: np.ndarray,
    model: keras.Model,
    class_index: int,
    original: Image.Image,
    conv_layer_name: str | None = None,
) -> dict[str, Any]:
    """Return ``{"heatmap", "data_url"}``; data_url is None when Grad-CAM fails."""
    try:
        heatmap = make_gradcam_heatmap(img_array, model, class_index, conv_layer_name)
        return {"heatmap": heatmap, "data_url": heatmap_to_data_url(heatmap, original)}
    except Exception:  # noqa: BLE001 - explainability must never break a prediction
        logger.exception("Grad-CAM generation failed")
        return {"heatmap": None, "data_url": None}

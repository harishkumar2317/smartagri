"""Grad-CAM explainability for the crop disease classifier.

The heatmap highlights the leaf regions that pushed the model towards the
predicted class.  Usable as a library (``make_gradcam_heatmap`` /
``overlay_heatmap``) or from the command line for a single image.

Usage::

    python ml/gradcam.py --image path/to/leaf.jpg
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
from matplotlib import colormaps  # noqa: E402
from PIL import Image  # noqa: E402
from tensorflow import keras  # noqa: E402

IMG_SIZE = 224


def _contains_layer(root: keras.layers.Layer, target: keras.layers.Layer) -> bool:
    if root is target:
        return True
    return any(_contains_layer(sub, target) for sub in getattr(root, "layers", []))


def make_gradcam_heatmap(
    img_array: np.ndarray, model: keras.Model, class_index: int, last_conv_layer_name: str | None = None
) -> np.ndarray:
    """Compute a normalized Grad-CAM heatmap for one preprocessed image.

    Args:
        img_array: batch of preprocessed images, shape ``(1, 224, 224, 3)``.
        model: trained classifier.
        class_index: class to explain.
        last_conv_layer_name: conv layer to hook; auto-detected when omitted.

    Returns:
        Heatmap with values in ``[0, 1]`` and the spatial size of the conv output.
    """
    import tensorflow as tf

    conv_layer: keras.layers.Layer | None = None
    if last_conv_layer_name:
        for layer in model.layers:
            try:
                conv_layer = layer.get_layer(last_conv_layer_name)
                break
            except (ValueError, AttributeError):
                continue
    if conv_layer is None:
        for layer in reversed(model.layers):
            if isinstance(layer, keras.layers.Conv2D):
                conv_layer = layer
                break
            if hasattr(layer, "layers"):
                found = _find_last_conv(layer)
                if found is not None:
                    conv_layer = found
                    break
    if conv_layer is None:
        raise ValueError("No Conv2D layer found in model")

    backbone = next(
        (layer for layer in model.layers if layer is not conv_layer and _contains_layer(layer, conv_layer)),
        None,
    )
    if backbone is None:
        grad_model = keras.Model(model.inputs, [conv_layer.output, model.output])
        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array, training=False)
            loss = predictions[:, class_index]
    else:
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


def _find_last_conv(layer: keras.layers.Layer) -> keras.layers.Layer | None:
    if isinstance(layer, keras.layers.Conv2D):
        return layer
    for sub in reversed(getattr(layer, "layers", [])):
        found = _find_last_conv(sub)
        if found is not None:
            return found
    return None


def overlay_heatmap(heatmap: np.ndarray, original: Image.Image, alpha: float = 0.45) -> Image.Image:
    """Blend a jet-coloured heatmap over the original RGB image."""
    original = original.convert("RGB").resize((IMG_SIZE, IMG_SIZE))
    jet = colormaps["jet"](np.uint8(255 * heatmap))[..., :3]
    jet_img = Image.fromarray(np.uint8(jet * 255)).resize(original.size, Image.Resampling.BILINEAR)
    return Image.blend(original, jet_img, alpha)


def main() -> None:
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--model", type=Path, default=here / "outputs" / "crop_disease_mobilenetv2.keras")
    p.add_argument("--output", type=Path, default=here / "outputs" / "gradcam.png")
    args = p.parse_args()

    model = keras.models.load_model(args.model)
    class_names = json.loads((args.model.parent / "class_names.json").read_text())
    img = Image.open(args.image).convert("RGB").resize((IMG_SIZE, IMG_SIZE))
    arr = np.array(img, dtype=np.float32)[None, ...]
    probs = model.predict(arr, verbose=0)[0]
    idx = int(np.argmax(probs))
    heatmap = make_gradcam_heatmap(arr, model, idx)
    overlay = overlay_heatmap(heatmap, img)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    overlay.save(args.output)
    print(f"{class_names[idx]} ({probs[idx]:.3f}) -> {args.output}")


if __name__ == "__main__":
    main()

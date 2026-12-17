"""Label helpers shared by the inference service and the knowledge base."""
from __future__ import annotations

import re


def class_id_from_label(label: str) -> str:
    """Map a PlantVillage folder label to a canonical id.

    ``Tomato___Early_blight`` -> ``tomato_early_blight``.
    """
    crop, _, disease = label.partition("___")
    return re.sub(r"[^a-z0-9]+", "_", f"{crop}_{disease}".lower()).strip("_")


def label_parts(label: str) -> tuple[str, str]:
    """Return display ``(crop, disease)`` for a folder label."""
    crop, _, disease = label.partition("___")
    disease = disease.replace("_", " ").strip()
    if not disease or disease.lower() == "healthy":
        disease = "Healthy"
    return crop.replace("_", " ").title(), disease

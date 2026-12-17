"""Recommendation engine.

Combines the predicted disease with a severity estimate derived from the
model confidence and the Grad-CAM affected-area ratio, then produces a
prioritised action plan.
"""
from __future__ import annotations

from typing import Any

LEVELS = ("low", "moderate", "high", "critical")
_BASE_LEVEL_SCORE = {"low": 0.15, "moderate": 0.4, "high": 0.65, "critical": 0.9}


def affected_area_ratio(heatmap: Any, threshold: float = 0.5) -> float:
    """Fraction of the Grad-CAM heatmap above ``threshold`` (0-1)."""
    import numpy as np

    arr = np.asarray(heatmap, dtype=float)
    if arr.size == 0:
        return 0.0
    if arr.max() > 1.0:
        arr = arr / (arr.max() + 1e-8)
    return float((arr >= threshold).mean())


def derive_severity(confidence: float, area_ratio: float, base_level: str = "moderate") -> dict[str, Any]:
    """Blend confidence and affected area into a severity score and level.

    Args:
        confidence: Top-class probability (0-1).
        area_ratio: Grad-CAM affected-area ratio (0-1).
        base_level: Severity label from the knowledge base.

    Returns:
        ``{"level": str, "score": float, "affected_area_ratio": float}``.
    """
    if base_level == "healthy":
        return {"level": "healthy", "score": 0.0, "affected_area_ratio": round(area_ratio, 4)}
    base = _BASE_LEVEL_SCORE.get(base_level, 0.4)
    score = max(0.0, min(1.0, 0.35 * base + 0.30 * confidence + 0.35 * area_ratio))
    level = "low"
    for name, cutoff in (("moderate", 0.3), ("high", 0.55), ("critical", 0.8)):
        if score >= cutoff:
            level = name
    return {"level": level, "score": round(score, 4), "affected_area_ratio": round(area_ratio, 4)}


def build_recommendations(
    disease: dict[str, Any] | None,
    severity: dict[str, Any],
    uncertain: bool = False,
) -> dict[str, Any]:
    """Build the prioritised action list for a prediction.

    Returns immediate actions, preventive measures and long-term practices.
    """
    if uncertain:
        return {
            "summary": "Low confidence: the photo could not be diagnosed reliably. Retake it before treating anything.",
            "immediate_actions": [
                "Retake the photo in daylight, holding one leaf flat and filling most of the frame.",
                "Avoid blur, shadows and busy backgrounds; keep the camera 20-30 cm from the leaf.",
                "If symptoms persist, upload several affected leaves or consult an agricultural officer.",
            ],
            "preventive_measures": [
                "Isolate the suspicious plant from healthy ones until it is identified.",
                "Do not spray chemicals without a confirmed diagnosis.",
            ],
            "long_term_practices": ["Scout fields weekly and keep a photo log of symptom progression."],
            "consult_officer_when": ["Uncertain results repeat, or plants decline quickly."],
        }

    if disease is None:
        return {
            "summary": "No knowledge-base entry found for this class; follow general integrated pest management.",
            "immediate_actions": ["Inspect the plant and remove heavily affected leaves."],
            "preventive_measures": ["Keep good spacing and avoid overhead irrigation."],
            "long_term_practices": ["Use resistant varieties and rotate crops."],
            "consult_officer_when": ["Symptoms spread to more plants."],
        }

    level = severity["level"]
    is_healthy = disease.get("type") == "healthy"
    crop, name = disease["crop"], disease["disease"]

    if is_healthy:
        return {
            "summary": f"The {crop.lower()} leaf looks healthy. Keep up good field hygiene and regular scouting.",
            "immediate_actions": [
                "No treatment needed. Keep monitoring the plant for early symptoms.",
                "Photograph the same plant weekly to detect changes early.",
            ],
            "preventive_measures": ["Water at the base early in the day and keep foliage dry."],
            "long_term_practices": ["Rotate crops, use resistant varieties and maintain balanced nutrition."],
            "consult_officer_when": ["New spots, wilting or yellowing appear and spread."],
        }

    urgency = {
        "low": "Early signs detected",
        "moderate": "Moderate risk detected",
        "high": "High severity detected",
        "critical": "Severe infection detected",
    }.get(level, "Disease detected")

    immediate = [f"Isolate or mark affected plants and remove severely infected leaves (do not compost them)."]
    if level in ("high", "critical"):
        immediate.append(f"Act within 24-48 h: {name} can spread quickly under favourable weather.")
        if disease.get("chemical_treatment", {}).get("active_ingredients"):
            immediate.append(
                "If a chemical is justified, apply one listed active ingredient strictly by label dose, "
                "rotate modes of action, and observe the pre-harvest interval."
            )
    else:
        immediate.append("Start with cultural/organic measures and re-check the field every 2-3 days.")
    immediate.extend(disease.get("organic_treatment", [])[:2])

    preventive = list(disease.get("preventive_measures", []))[:4]
    practices = disease.get("recommended_practices", {})
    long_term = [
        f"Crop rotation: {practices.get('crop_rotation')}" if practices.get("crop_rotation") else None,
        f"Spacing: {practices.get('spacing')}" if practices.get("spacing") else None,
        f"Irrigation: {practices.get('irrigation')}" if practices.get("irrigation") else None,
    ]
    long_term += [f"Resistant varieties: {v}" for v in practices.get("resistant_varieties", [])]
    long_term = [item for item in long_term if item]

    return {
        "summary": f"{urgency}: {name} on {crop.lower()} (severity {level}).",
        "immediate_actions": immediate,
        "preventive_measures": preventive,
        "long_term_practices": long_term,
        "consult_officer_when": disease.get("consult_agricultural_officer_when", []),
    }

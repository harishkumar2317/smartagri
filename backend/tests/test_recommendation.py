"""Recommendation engine tests."""
from __future__ import annotations

import numpy as np

from app.services.knowledge_base import get_disease, load_knowledge_base
from app.services.recommendation import affected_area_ratio, build_recommendations, derive_severity


def test_affected_area_ratio():
    assert affected_area_ratio(None) == 0.0
    assert affected_area_ratio(np.zeros((10, 10))) == 0.0
    half = np.zeros((10, 10))
    half[:5, :] = 1.0
    assert affected_area_ratio(half, threshold=0.5) == 0.5


def test_derive_severity_healthy():
    severity = derive_severity(0.99, 0.9, base_level="healthy")
    assert severity["level"] == "healthy"
    assert severity["score"] == 0.0


def test_derive_severity_scales_with_confidence_and_area():
    low = derive_severity(0.62, 0.05, base_level="moderate")
    high = derive_severity(0.98, 0.8, base_level="high")
    assert high["score"] > low["score"]
    assert high["level"] in ("high", "critical")
    assert 0.0 <= low["score"] <= 1.0


def test_uncertain_recommendations_do_not_prescribe_chemicals():
    severity = {"level": "unknown", "score": 0.0, "affected_area_ratio": 0.0}
    rec = build_recommendations(None, severity, uncertain=True)
    assert "Low confidence" in rec["summary"]
    assert rec["immediate_actions"]
    assert not any("active ingredient" in a for a in rec["immediate_actions"])


def test_healthy_recommendation_has_no_treatment():
    disease = get_disease("tomato_healthy")
    assert disease is not None
    severity = derive_severity(0.99, 0.0, base_level="healthy")
    rec = build_recommendations(disease, severity)
    assert "looks healthy" in rec["summary"]
    assert "No treatment needed" in rec["immediate_actions"][0]


def test_diseased_recommendation_is_prioritised():
    disease = get_disease("potato_late_blight")
    assert disease is not None
    severity = derive_severity(0.95, 0.7, base_level="high")
    rec = build_recommendations(disease, severity)
    assert "Late blight" in rec["summary"]
    assert rec["immediate_actions"][0].startswith("Isolate") or "remove" in rec["immediate_actions"][0].lower()
    assert any("24-48 h" in action for action in rec["immediate_actions"])
    assert rec["preventive_measures"]
    assert any("Crop rotation" in item for item in rec["long_term_practices"])
    assert rec["consult_officer_when"]


def test_knowledge_base_integrity():
    entries = load_knowledge_base()
    assert len(entries) >= 10
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids))
    required = {
        "id", "crop", "disease", "pathogen", "type", "symptoms", "causes",
        "favourable_conditions", "spread", "severity", "preventive_measures",
        "organic_treatment", "chemical_treatment", "recommended_practices",
        "consult_agricultural_officer_when",
    }
    for entry in entries:
        assert required <= set(entry), f"{entry['id']} missing keys"
        assert entry["type"] in ("fungal", "bacterial", "viral", "pest", "healthy")
        assert entry["symptoms"] and entry["preventive_measures"]
        assert "safety_note" in entry["chemical_treatment"]

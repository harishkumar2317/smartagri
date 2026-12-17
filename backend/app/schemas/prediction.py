"""Pydantic schemas for the public API."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TopPrediction(BaseModel):
    class_id: str
    label: str
    crop: str
    disease: str
    confidence: float = Field(ge=0, le=1)


class SeverityInfo(BaseModel):
    level: str
    score: float = Field(ge=0, le=1)
    affected_area_ratio: float = Field(ge=0, le=1)


class DiseaseInfo(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    id: str
    crop: str
    disease: str
    pathogen: str
    scientific_name: str | None = None
    type: str
    category: str = "General"
    model_supported: bool = False
    image_urls: list[str] = []
    symptoms: list[str]
    causes: list[str]
    favourable_conditions: list[str]
    spread: str
    severity: dict[str, Any]
    preventive_measures: list[str]
    organic_treatment: list[str]
    chemical_treatment: dict[str, Any]
    recommended_practices: dict[str, Any]
    consult_agricultural_officer_when: list[str]


class Recommendations(BaseModel):
    summary: str
    immediate_actions: list[str]
    preventive_measures: list[str]
    long_term_practices: list[str]
    consult_officer_when: list[str]


class PredictionResponse(BaseModel):
    id: int
    crop: str
    disease: str
    class_id: str
    is_healthy: bool
    uncertain: bool
    unsupported: bool = False
    message: str
    confidence: float
    threshold: float
    top3: list[TopPrediction]
    severity: SeverityInfo
    gradcam_image: str | None = None
    image_url: str
    disease_info: DiseaseInfo | None = None
    recommendations: Recommendations
    created_at: datetime


class HistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    crop: str
    disease: str
    class_id: str
    confidence: float
    severity_level: str
    uncertain: bool
    thumbnail_url: str
    created_at: datetime


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
    total: int
    limit: int
    offset: int


class HealthResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    status: str
    model_loaded: bool
    model_path: str
    classes: int
    database: str
    version: str
    environment: str


class ErrorResponse(BaseModel):
    detail: str

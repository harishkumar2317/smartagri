"""GET /api/diseases - browse and search the disease knowledge base."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.schemas.prediction import DiseaseInfo
from app.services.knowledge_base import get_disease, list_diseases

router = APIRouter(tags=["diseases"])


@router.get("/diseases", response_model=list[DiseaseInfo])
def get_diseases(
    q: str | None = Query(None, description="Free-text search (crop, disease, pathogen, symptoms)"),
    crop: str | None = Query(None, description="Filter by crop, e.g. Tomato"),
    type: str | None = Query(None, description="Filter by type: fungal, bacterial, viral, pest, healthy"),  # noqa: A002
    category: str | None = Query(None, description="Filter by category, e.g. Medicinal plant"),
) -> list[DiseaseInfo]:
    """List knowledge-base entries, optionally filtered."""
    return [DiseaseInfo(**entry) for entry in list_diseases(q=q, crop=crop, type=type, category=category)]


@router.get("/diseases/{disease_id}", response_model=DiseaseInfo)
def get_disease_by_id(disease_id: str) -> DiseaseInfo:
    """Fetch one disease entry by id (e.g. ``tomato_early_blight``)."""
    entry = get_disease(disease_id)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"Disease '{disease_id}' not found.")
    return DiseaseInfo(**entry)

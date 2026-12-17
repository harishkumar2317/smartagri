"""GET /api/health - service, model and database status."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.db import get_db
from app.schemas.prediction import HealthResponse
from app.services.inference import inference_service

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(db: Session = Depends(get_db)) -> HealthResponse:
    """Report whether the API, model and database are usable."""
    try:
        db.execute(text("SELECT 1"))
        database = "ok"
    except Exception:  # noqa: BLE001
        database = "error"
    model_loaded = inference_service.model_loaded
    return HealthResponse(
        status="ok" if model_loaded and database == "ok" else "degraded",
        model_loaded=model_loaded,
        model_path=str(inference_service.model_path),
        classes=len(inference_service.class_names),
        database=database,
        version=settings.app_version,
        environment=settings.environment,
    )

"""POST /api/predict - upload a leaf image, get a diagnosis and recommendations."""
from __future__ import annotations

import json
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.db import get_db
from app.core.rate_limit import rate_limit
from app.models.prediction import Prediction as PredictionRecord
from app.schemas.prediction import (
    DiseaseInfo,
    PredictionResponse,
    Recommendations,
    SeverityInfo,
    TopPrediction,
)
from app.services.inference import inference_service
from app.services.knowledge_base import get_disease
from app.services.recommendation import build_recommendations, derive_severity
from app.services.validation import ImageValidationError, save_thumbnail, validate_upload

logger = logging.getLogger(__name__)
router = APIRouter(tags=["predict"])


@router.post("/predict", response_model=PredictionResponse, responses={400: {}, 413: {}, 429: {}, 503: {}})
async def predict(
    file: UploadFile = File(..., description="Leaf photo (JPEG/PNG/WebP, max 5 MB)"),
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit),
) -> PredictionResponse:
    """Classify a crop leaf image and return disease info, severity and recommendations."""
    if not inference_service.model_loaded:
        raise HTTPException(status_code=503, detail="Model is not available. Check /api/health.")

    max_bytes = int(settings.max_upload_mb * 1024 * 1024)
    data = await file.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds the {settings.max_upload_mb:.0f} MB limit.")

    try:
        image = validate_upload(data, file.content_type or "application/octet-stream")
    except ImageValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    result = inference_service.predict(image)
    top1 = result["top3"][0]
    unsupported = top1["class_id"].startswith("other_")
    uncertain = bool(result["uncertain"]) or unsupported
    disease = get_disease(top1["class_id"])
    is_healthy = bool(disease and disease.get("type") == "healthy")

    if uncertain:
        severity = {"level": "unknown", "score": 0.0, "affected_area_ratio": result["affected_area_ratio"]}
        if unsupported:
            crop, disease_name = "Unsupported", "Unknown plant"
            message = (
                "This leaf does not match any of the supported crops. "
                "Check the Disease Library for reference information on other plants."
            )
        else:
            crop, disease_name = top1["crop"], "Uncertain"
            message = "Uncertain result - please upload a clearer, closer photo of a single leaf."
        disease_info = None
    else:
        base_level = "healthy" if is_healthy else str(disease.get("severity", {}).get("level", "moderate")) if disease else "moderate"
        severity = derive_severity(result["confidence"], result["affected_area_ratio"], base_level)
        crop, disease_name = top1["crop"], top1["disease"]
        message = f"{crop}: {disease_name} detected."
        disease_info = DiseaseInfo(**disease) if disease else None

    recommendations = build_recommendations(disease, severity, uncertain=uncertain)

    from app.services.validation import safe_filename

    filename = safe_filename("image/jpeg")
    thumbnail_path = save_thumbnail(image, settings.upload_dir, filename)
    record = PredictionRecord(
        filename=filename,
        thumbnail_path=str(thumbnail_path),
        crop=crop,
        disease=disease_name,
        class_id=top1["class_id"],
        confidence=result["confidence"],
        severity_level=severity["level"],
        affected_area_ratio=severity["affected_area_ratio"],
        uncertain=uncertain,
        top3=json.dumps(result["top3"]),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return PredictionResponse(
        id=record.id,
        crop=crop,
        disease=disease_name,
        class_id=top1["class_id"],
        is_healthy=is_healthy,
        uncertain=uncertain,
        unsupported=unsupported,
        message=message,
        confidence=result["confidence"],
        threshold=inference_service.confidence_threshold,
        top3=[TopPrediction(**t) for t in result["top3"]],
        severity=SeverityInfo(**severity),
        gradcam_image=result.get("gradcam_image"),
        image_url=f"/media/{Path(thumbnail_path).name}",
        disease_info=disease_info,
        recommendations=Recommendations(**recommendations),
        created_at=record.created_at,
    )

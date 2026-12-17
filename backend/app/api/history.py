"""GET/DELETE /api/history - past predictions."""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.prediction import Prediction as PredictionRecord
from app.schemas.prediction import HistoryItem, HistoryResponse

router = APIRouter(tags=["history"])


@router.get("/history", response_model=HistoryResponse)
def get_history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> HistoryResponse:
    """Return past predictions, newest first."""
    total = int(db.scalar(select(func.count()).select_from(PredictionRecord)) or 0)
    rows = db.scalars(
        select(PredictionRecord)
        .order_by(PredictionRecord.created_at.desc(), PredictionRecord.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    items = [
        HistoryItem(
            id=r.id,
            crop=r.crop,
            disease=r.disease,
            class_id=r.class_id,
            confidence=r.confidence,
            severity_level=r.severity_level,
            uncertain=r.uncertain,
            thumbnail_url=f"/media/{Path(r.thumbnail_path).name}",
            created_at=r.created_at,
        )
        for r in rows
    ]
    return HistoryResponse(items=items, total=total, limit=limit, offset=offset)


@router.delete("/history/{prediction_id}", status_code=204)
def delete_history_entry(prediction_id: int, db: Session = Depends(get_db)) -> None:
    """Delete one history entry and its thumbnail."""
    record = db.get(PredictionRecord, prediction_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Prediction {prediction_id} not found.")
    thumb = Path(record.thumbnail_path)
    if thumb.exists():
        thumb.unlink(missing_ok=True)
    db.delete(record)
    db.commit()

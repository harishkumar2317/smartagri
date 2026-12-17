"""ORM model for stored predictions."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Prediction(Base):
    """One saved prediction (thumbnail path, result, confidence, timestamp)."""

    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    thumbnail_path: Mapped[str] = mapped_column(String(512), nullable=False)
    crop: Mapped[str] = mapped_column(String(64), nullable=False)
    disease: Mapped[str] = mapped_column(String(128), nullable=False)
    class_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    severity_level: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")
    affected_area_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    uncertain: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    top3: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

"""Knowledge-base access: load, search and look up disease entries.

The knowledge base is split into several JSON files under
``app/knowledge_base/`` (one per subject area) and merged at load time.
Entries are annotated with ``model_supported`` so the library can show which
ones the trained AI model can actually diagnose.
"""
from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.services.labels import class_id_from_label

logger = logging.getLogger(__name__)
KB_DIR = Path(__file__).resolve().parents[1] / "knowledge_base"


@lru_cache(maxsize=1)
def load_knowledge_base() -> tuple[dict[str, Any], ...]:
    """Load and merge all knowledge-base JSON files (cached)."""
    merged: dict[str, dict[str, Any]] = {}
    for path in sorted(KB_DIR.glob("*.json")):
        entries = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(entries, list):
            raise ValueError(f"{path} must contain a JSON list of entries")
        for entry in entries:
            if entry["id"] in merged:
                logger.warning("Duplicate knowledge-base id %s in %s (overriding)", entry["id"], path.name)
            merged[entry["id"]] = entry
    return tuple(merged.values())


@lru_cache(maxsize=1)
def model_class_ids() -> frozenset[str]:
    """Class ids the exported model can predict (empty if no model is exported)."""
    try:
        names = json.loads(Path(settings.class_names_path).read_text(encoding="utf-8"))
        return frozenset(class_id_from_label(name) for name in names)
    except (OSError, ValueError):
        return frozenset()


def _annotate(entry: dict[str, Any]) -> dict[str, Any]:
    annotated = dict(entry)
    annotated.setdefault("category", "General")
    annotated["model_supported"] = entry["id"] in model_class_ids()
    return annotated


def get_disease(class_id: str) -> dict[str, Any] | None:
    """Return one knowledge-base entry by id, annotated, or None."""
    for entry in load_knowledge_base():
        if entry["id"] == class_id:
            return _annotate(entry)
    return None


def list_diseases(
    q: str | None = None,
    crop: str | None = None,
    type: str | None = None,  # noqa: A002 - matches API query name
    category: str | None = None,
) -> list[dict[str, Any]]:
    """Filter entries by free-text query, crop, disease type and category."""
    results = []
    needle = (q or "").strip().lower()
    for entry in load_knowledge_base():
        if crop and entry["crop"].lower() != crop.lower():
            continue
        if type and entry["type"].lower() != type.lower():
            continue
        if category and entry.get("category", "").lower() != category.lower():
            continue
        if needle:
            haystack = " ".join(
                [
                    entry["crop"],
                    entry["disease"],
                    entry.get("pathogen", ""),
                    entry.get("category", ""),
                    " ".join(entry.get("symptoms", [])),
                ]
            ).lower()
            if needle not in haystack:
                continue
        results.append(_annotate(entry))
    return results


def list_categories() -> list[str]:
    """Distinct categories present in the knowledge base, sorted."""
    return sorted({entry.get("category", "General") for entry in load_knowledge_base()})

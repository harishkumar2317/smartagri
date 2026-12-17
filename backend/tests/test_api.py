"""API endpoint tests (integration with the exported model when available)."""
from __future__ import annotations

import pytest

from tests.conftest import MODEL_AVAILABLE, image_bytes

pytestmark = pytest.mark.skipif(
    not MODEL_AVAILABLE,
    reason="Model artifacts missing - run train.py --quick and export_model.py first",
)


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] in ("ok", "degraded")
    assert body["model_loaded"] is True
    assert body["classes"] >= 10
    assert body["database"] == "ok"


def test_list_diseases_and_filters(client):
    all_entries = client.get("/api/diseases")
    assert all_entries.status_code == 200
    assert len(all_entries.json()) >= 50
    assert all(isinstance(entry["model_supported"], bool) for entry in all_entries.json())

    tomatoes = client.get("/api/diseases", params={"crop": "Tomato"})
    assert tomatoes.status_code == 200
    assert {e["crop"] for e in tomatoes.json()} == {"Tomato"}
    assert len(tomatoes.json()) == 3

    healthy = client.get("/api/diseases", params={"type": "healthy"})
    assert healthy.json() and all(e["type"] == "healthy" for e in healthy.json())

    search = client.get("/api/diseases", params={"q": "blight"})
    assert len(search.json()) >= 3

    medicinal = client.get("/api/diseases", params={"category": "Medicinal plant"})
    assert medicinal.status_code == 200
    assert medicinal.json() and all(e["category"] == "Medicinal plant" for e in medicinal.json())
    assert any(e["crop"].startswith("Neem") for e in medicinal.json())

    neem = client.get("/api/diseases", params={"q": "neem"}).json()
    assert neem and all(e["model_supported"] is False for e in neem)


def test_get_disease_by_id_and_404(client):
    response = client.get("/api/diseases/tomato_early_blight")
    assert response.status_code == 200
    body = response.json()
    assert body["crop"] == "Tomato"
    assert body["model_supported"] is True
    assert body["image_urls"] and body["image_urls"][0].startswith("/library-images/")
    assert client.get(body["image_urls"][0]).status_code == 200
    assert client.get("/api/diseases/does_not_exist").status_code == 404


def test_predict_saves_history_and_returns_full_payload(client):
    files = {"file": ("leaf.jpg", image_bytes(), "image/jpeg")}
    response = client.post("/api/predict", files=files)
    assert response.status_code == 200, response.text
    body = response.json()

    assert body["id"] > 0
    assert len(body["top3"]) == 3
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["threshold"] == pytest.approx(0.6)
    assert body["severity"]["level"] in ("low", "moderate", "high", "critical", "unknown", "healthy")
    assert body["recommendations"]["immediate_actions"]
    assert body["image_url"].startswith("/media/")
    assert body["gradcam_image"] is None or body["gradcam_image"].startswith("data:image/png;base64,")
    if not body["uncertain"]:
        assert body["disease_info"] is not None

    history = client.get("/api/history").json()
    assert history["total"] >= 1
    saved = next(item for item in history["items"] if item["id"] == body["id"])
    assert saved["thumbnail_url"].startswith("/media/")

    # Thumbnail is actually served.
    assert client.get(saved["thumbnail_url"]).status_code == 200

    # Delete it again.
    assert client.delete(f"/api/history/{body['id']}").status_code == 204
    assert client.delete(f"/api/history/{body['id']}").status_code == 404


def test_predict_rejects_non_image(client):
    files = {"file": ("notes.txt", b"hello world", "text/plain")}
    response = client.post("/api/predict", files=files)
    assert response.status_code == 400


def test_predict_rejects_corrupt_image(client):
    files = {"file": ("leaf.jpg", b"definitely not a jpeg", "image/jpeg")}
    response = client.post("/api/predict", files=files)
    assert response.status_code == 400


def test_predict_rejects_non_leaf(client):
    from PIL import Image
    import io

    buffer = io.BytesIO()
    Image.new("RGB", (300, 300), (40, 60, 220)).save(buffer, format="PNG")
    files = {"file": ("screenshot.png", buffer.getvalue(), "image/png")}
    response = client.post("/api/predict", files=files)
    assert response.status_code == 400


def test_root_and_docs(client):
    assert client.get("/").status_code == 200
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200

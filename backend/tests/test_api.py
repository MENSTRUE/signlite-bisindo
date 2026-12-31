from __future__ import annotations

import io
from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app


def test_health_and_metadata() -> None:
    with TestClient(app) as client:
        r = client.get("/api/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok"
        assert body["num_classes"] == 26

        m = client.get("/api/metadata")
        assert m.status_code == 200
        mbody = m.json()
        assert len(mbody["samples"]) >= 1

        rep = client.get("/api/reports")
        assert rep.status_code == 200
        assert "validation_comparison" in rep.json()


def test_predict_sample_and_synthetic_image() -> None:
    with TestClient(app) as client:
        meta = client.get("/api/metadata").json()
        sample_id = meta["samples"][0]["id"]
        rs = client.get(f"/api/predict/sample/{sample_id}")
        assert rs.status_code == 200
        sbody = rs.json()
        assert len(sbody["top_k"]) == 5
        assert 0.0 <= sbody["confidence"] <= 1.0

        buf = io.BytesIO()
        Image.new("RGB", (256, 256), color=(140, 120, 100)).save(buf, format="JPEG")
        buf.seek(0)
        ri = client.post("/api/predict/image", files={"file": ("test.jpg", buf.read(), "image/jpeg")})
        assert ri.status_code == 200
        assert ri.json()["predicted_label"] in list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

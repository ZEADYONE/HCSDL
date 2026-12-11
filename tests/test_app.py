from types import SimpleNamespace

import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.database import get_db
from app.main import app
from app.preprocessing import core


class FakeSession:
    def execute(self, _statement):
        return 1

    def scalar(self, _statement):
        return 0


def fake_db():
    yield FakeSession()


def test_health_and_home_routes():
    app.dependency_overrides[get_db] = fake_db
    try:
        with TestClient(app) as client:
            health = client.get("/api/health")
            home = client.get("/")
        assert health.status_code == 200
        assert health.json()["feature_version"] == "v11-224-exif-7f"
        assert home.status_code == 200
        assert "Bird Image Retrieval" in home.text
        assert "same_species" not in home.text
    finally:
        app.dependency_overrides.clear()


def test_cutout_returns_transparent_png_in_original_frame(monkeypatch):
    image = np.full((72, 108, 3), (30, 100, 200), dtype=np.uint8)
    mask = np.zeros(image.shape[:2], dtype=bool)
    mask[15:55, 25:75] = True
    monkeypatch.setattr(core, "get_yolo_segmenter", lambda: SimpleNamespace(segment=lambda _: mask))
    _, encoded = cv2.imencode(".png", image)

    with TestClient(app) as client:
        assert client.get("/tach-nen").status_code == 200
        response = client.post(
            "/tach-nen", files={"image": ("test.png", encoded.tobytes(), "image/png")},
        )
        invalid = client.post("/tach-nen", files={"image": ("bad.png", b"bad", "image/png")})

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    cutout = cv2.imdecode(np.frombuffer(response.content, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    assert cutout.shape == (72, 108, 4)
    np.testing.assert_array_equal(cutout[35, 50], [30, 100, 200, 255])
    assert not cutout[0, 0].any()
    assert invalid.status_code == 422

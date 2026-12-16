from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings


client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == settings.APP_NAME


def test_health_check():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_features():
    response = client.get("/api/features")

    assert response.status_code == 200
    assert len(response.json()["features"]) == 6


def test_invalid_endpoint():
    response = client.get("/invalid-endpoint")

    assert response.status_code == 404

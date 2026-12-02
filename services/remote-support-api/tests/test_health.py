from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_returns_minimal_status():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_identifies_scaffold_only():
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "scaffold-ready"}

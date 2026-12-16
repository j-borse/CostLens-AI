from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "CostLens AI"
    assert response.json()["status"] == "running"


def test_invalid_endpoint():
    response = client.get("/api/invalid")

    assert response.status_code == 404
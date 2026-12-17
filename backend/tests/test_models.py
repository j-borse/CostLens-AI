from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_list_models():
    response = client.get("/api/models")

    assert response.status_code == 200
    assert len(response.json()) >= 17


def test_list_providers():
    response = client.get("/api/providers")

    assert response.status_code == 200
    assert len(response.json()) >= 6


def test_filter_models_by_provider():
    response = client.get("/api/models?provider=OpenAI")

    assert response.status_code == 200

    models = response.json()

    assert len(models) >= 3

    assert all(
        model["provider"] == "OpenAI"
        for model in models
    )


def test_get_model_details():
    response = client.get(
        "/api/models/openai-gpt-6.2-sol"
    )

    assert response.status_code == 200
    assert response.json()["id"] == "openai-gpt-6.2-sol"


def test_invalid_model():
    response = client.get("/api/models/invalid-model")

    assert response.status_code == 404
    assert response.json()["detail"] == "Model not found"
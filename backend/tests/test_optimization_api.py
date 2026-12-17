from decimal import Decimal

from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def sample_request():

    return {
        "workloads": [
            {
                "name": "Support Bot",
                "provider": "OpenAI",
                "model_id": "openai-gpt-6.2-sol",
                "monthly_requests": 100000,
                "input_tokens": 2000,
                "output_tokens": 500,
                "task_type": "chat",
                "quality_requirement": "good_enough_is_fine",
                "repeated_prefix_percentage": 60,
                "batch_eligible_percentage": 20,
            }
        ]
    }


def test_calculate_cost_api():

    response = client.post(
        "/api/calculate",
        json=sample_request()
    )

    assert response.status_code == 200

    data = response.json()

    assert Decimal(
        data["total_monthly_cost"]
    ) == Decimal("900")

    assert Decimal(
        data["total_annual_cost"]
    ) == Decimal("10800")


def test_calculate_multiple_workloads():

    payload = sample_request()

    payload["workloads"].append(
        payload["workloads"][0].copy()
    )

    response = client.post(
        "/api/calculate",
        json=payload
    )

    assert response.status_code == 200

    assert Decimal(
        response.json()["total_monthly_cost"]
    ) == Decimal("1800")


def test_calculate_unknown_model():

    payload = sample_request()

    payload["workloads"][0]["model_id"] = "invalid-model"

    response = client.post(
        "/api/calculate",
        json=payload
    )

    assert response.status_code == 400


def test_calculate_invalid_workload():

    payload = sample_request()

    payload["workloads"][0]["monthly_requests"] = -100

    response = client.post(
        "/api/calculate",
        json=payload
    )

    assert response.status_code == 422


def test_calculate_empty_workloads():

    response = client.post(
        "/api/calculate",
        json={"workloads": []}
    )

    assert response.status_code == 422
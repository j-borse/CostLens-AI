from decimal import Decimal

from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def create_workload(**updates):

    data = {
        "name": "Customer Support Classification",
        "provider": "OpenAI",
        "model_id": "openai-gpt-6.2-sol",
        "monthly_requests": 100000,
        "input_tokens": 2000,
        "output_tokens": 500,
        "task_type": "classification_extraction",
        "quality_requirement": "good_enough_is_fine",
        "repeated_prefix_percentage": 60,
        "batch_eligible_percentage": 20,
    }

    data.update(updates)

    return data


def test_optimize_api_success():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [create_workload()]
        },
    )

    assert response.status_code == 200


def test_optimize_api_baseline_cost():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [create_workload()]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert Decimal(
        data["total_baseline_monthly_cost"]
    ) == Decimal("900")


def test_optimize_api_positive_savings():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [create_workload()]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert Decimal(
        data["total_monthly_savings"]
    ) > 0


def test_optimize_multiple_workloads():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [
                create_workload(),
                create_workload(name="Document Processing"),
            ]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["workloads"]) == 2

    assert Decimal(
        data["total_baseline_monthly_cost"]
    ) == Decimal("1800")


def test_optimize_top_three_options():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [create_workload()]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert 1 <= len(
        data["workloads"][0]["top_options"]
    ) <= 3


def test_optimize_meterline_is_hypothetical():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [create_workload()]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert (
        data["workloads"][0]["meterline"]["hypothetical"]
        is True
    )


def test_optimize_unknown_model():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [
                create_workload(model_id="invalid-model")
            ]
        },
    )

    assert response.status_code == 400


def test_optimize_invalid_workload():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [
                create_workload(monthly_requests=-100)
            ]
        },
    )

    assert response.status_code == 422


def test_optimize_empty_workloads():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": []
        },
    )

    assert response.status_code == 422


def test_optimize_api_no_double_counting():

    response = client.post(
        "/api/optimize",
        json={
            "workloads": [create_workload()]
        },
    )

    assert response.status_code == 200

    data = response.json()

    baseline = Decimal(
        data["total_baseline_monthly_cost"]
    )

    optimized = Decimal(
        data["total_optimized_monthly_cost"]
    )

    savings = Decimal(
        data["total_monthly_savings"]
    )

    assert baseline - optimized == savings
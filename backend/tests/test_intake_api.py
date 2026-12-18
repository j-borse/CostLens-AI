import sqlite3

from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app

from app.services.ai_budget import BudgetExceededError

from app.services.gemini_service import GeminiServiceError

from app.services.intake_validator import validate_intake


client = TestClient(app)


DESCRIPTION = (
    "We use OpenAI GPT-6.2 Sol for customer support "
    "with 100000 monthly requests."
)


def create_extraction(**updates):

    workload = {
        "name": "Customer Support",
        "provider": "OpenAI",
        "model_id": "openai-gpt-6.2-sol",
        "monthly_requests": 100000,
        "input_tokens": 2000,
        "output_tokens": 500,
        "task_type": "chat",
        "quality_requirement": "good_enough_is_fine",
        "repeated_prefix_percentage": 60,
        "batch_eligible_percentage": 20,
        "inferred_fields": ["task_type"],
    }

    workload.update(updates)

    return validate_intake({
        "workloads": [workload]
    })


@patch("app.api.intake.extract_workloads")
def test_intake_success(mock_extract):

    mock_extract.return_value = create_extraction()

    response = client.post(
        "/api/intake",
        json={"description": DESCRIPTION},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ready_for_calculation"] is True
    assert data["requires_user_review"] is True

    mock_extract.assert_called_once()


@patch("app.api.intake.extract_workloads")
def test_intake_inferred_fields(mock_extract):

    mock_extract.return_value = create_extraction()

    response = client.post(
        "/api/intake",
        json={"description": DESCRIPTION},
    )

    workload = response.json()["workloads"][0]["workload"]

    assert "task_type" in workload["inferred_fields"]


@patch("app.api.intake.extract_workloads")
def test_intake_missing_fields(mock_extract):

    mock_extract.return_value = create_extraction(
        input_tokens=None
    )

    response = client.post(
        "/api/intake",
        json={"description": DESCRIPTION},
    )

    data = response.json()

    assert data["ready_for_calculation"] is False

    assert "input_tokens" in (
        data["workloads"][0]["missing_fields"]
    )


@patch("app.api.intake.extract_workloads")
def test_intake_budget_fallback(mock_extract):

    mock_extract.side_effect = BudgetExceededError()

    response = client.post(
        "/api/intake",
        json={"description": DESCRIPTION},
    )

    data = response.json()

    assert response.status_code == 200
    assert data["manual_fallback_available"] is True
    assert data["ready_for_calculation"] is False
    assert data["workloads"] == []


@patch("app.api.intake.extract_workloads")
def test_intake_gemini_failure(mock_extract):

    mock_extract.side_effect = GeminiServiceError(
        "Internal provider error"
    )

    response = client.post(
        "/api/intake",
        json={"description": DESCRIPTION},
    )

    data = response.json()

    assert response.status_code == 200
    assert data["manual_fallback_available"] is True
    assert "Internal provider error" not in response.text


@patch("app.api.intake.extract_workloads")
def test_intake_empty_extraction(mock_extract):

    mock_extract.return_value = validate_intake({
        "workloads": []
    })

    response = client.post(
        "/api/intake",
        json={"description": DESCRIPTION},
    )

    data = response.json()

    assert data["workloads"] == []
    assert data["manual_fallback_available"] is True
    assert data["ready_for_calculation"] is False


@patch("app.api.intake.extract_workloads")
def test_intake_storage_failure(mock_extract):

    mock_extract.side_effect = sqlite3.OperationalError(
        "Database unavailable"
    )

    response = client.post(
        "/api/intake",
        json={"description": DESCRIPTION},
    )

    data = response.json()

    assert response.status_code == 200
    assert data["ready_for_calculation"] is False
    assert data["manual_fallback_available"] is True


@patch("app.api.intake.extract_workloads")
def test_intake_short_description(mock_extract):

    response = client.post(
        "/api/intake",
        json={"description": "Hello"},
    )

    assert response.status_code == 422

    mock_extract.assert_not_called()


@patch("app.api.intake.extract_workloads")
def test_intake_whitespace_description(mock_extract):

    response = client.post(
        "/api/intake",
        json={"description": " " * 20},
    )

    assert response.status_code == 422

    mock_extract.assert_not_called()


@patch("app.api.intake.extract_workloads")
def test_intake_description_too_long(mock_extract):

    response = client.post(
        "/api/intake",
        json={"description": "A" * 6001},
    )

    assert response.status_code == 422

    mock_extract.assert_not_called()
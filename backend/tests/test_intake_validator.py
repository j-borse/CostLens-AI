import pytest

from pydantic import ValidationError

from app.services.intake_validator import validate_intake


def create_draft(**updates):

    data = {
        "name": "Customer Support Bot",
        "provider": "OpenAI",
        "model_id": "openai-gpt-6.2-sol",
        "monthly_requests": 100000,
        "input_tokens": 2000,
        "output_tokens": 500,
        "task_type": "chat",
        "quality_requirement": "good_enough_is_fine",
        "repeated_prefix_percentage": 60,
        "batch_eligible_percentage": 20,
        "inferred_fields": [],
    }

    data.update(updates)

    return data


def test_valid_ai_output():

    result = validate_intake({
        "workloads": [create_draft()]
    })

    assert result.ready_for_calculation is True
    assert result.requires_user_review is True


def test_missing_workload_information():

    result = validate_intake({
        "workloads": [
            create_draft(input_tokens=None)
        ]
    })

    assert result.ready_for_calculation is False

    assert "input_tokens" in (
        result.workloads[0].missing_fields
    )


def test_negative_request_count():

    with pytest.raises(ValidationError):

        validate_intake({
            "workloads": [
                create_draft(monthly_requests=-100)
            ]
        })


def test_invalid_cache_percentage():

    with pytest.raises(ValidationError):

        validate_intake({
            "workloads": [
                create_draft(
                    repeated_prefix_percentage=150
                )
            ]
        })


def test_unknown_ai_generated_model():

    result = validate_intake({
        "workloads": [
            create_draft(model_id="unknown-ai-model")
        ]
    })

    assert result.ready_for_calculation is False

    assert any(
        issue.field == "model_id"
        for issue in result.workloads[0].issues
    )


def test_provider_model_mismatch():

    result = validate_intake({
        "workloads": [
            create_draft(provider="Anthropic")
        ]
    })

    assert result.ready_for_calculation is False

    assert any(
        issue.field == "provider"
        for issue in result.workloads[0].issues
    )


def test_inferred_fields_are_preserved():

    result = validate_intake({
        "workloads": [
            create_draft(
                inferred_fields=[
                    "quality_requirement"
                ]
            )
        ]
    })

    assert "quality_requirement" in (
        result.workloads[0].workload.inferred_fields
    )

    assert result.requires_user_review is True


def test_empty_ai_extraction():

    result = validate_intake({
        "workloads": []
    })

    assert result.ready_for_calculation is False
    assert result.manual_fallback_available is True
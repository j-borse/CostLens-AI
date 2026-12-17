from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.workload import Workload

from app.engine.calculator import (
    calculate_baseline,
    calculate_total_cost,
)


@pytest.fixture
def sample_workload():

    return Workload(
        name="Customer Support Bot",
        provider="OpenAI",
        model_id="openai-gpt-6.2-sol",
        monthly_requests=100000,
        input_tokens=2000,
        output_tokens=500,
        task_type="chat",
        quality_requirement="good_enough_is_fine",
        repeated_prefix_percentage=60,
        batch_eligible_percentage=20,
    )


def test_baseline_input_cost(sample_workload):

    result = calculate_baseline(sample_workload)

    assert result.monthly_input_cost == Decimal("400")


def test_baseline_output_cost(sample_workload):

    result = calculate_baseline(sample_workload)

    assert result.monthly_output_cost == Decimal("500")


def test_baseline_monthly_cost(sample_workload):

    result = calculate_baseline(sample_workload)

    assert result.monthly_cost == Decimal("900")


def test_baseline_annual_cost(sample_workload):

    result = calculate_baseline(sample_workload)

    assert result.annual_cost == Decimal("10800")


def test_multiple_workloads(sample_workload):

    result = calculate_total_cost([
        sample_workload,
        sample_workload,
    ])

    assert result.total_monthly_cost == Decimal("1800")

    assert result.total_annual_cost == Decimal("21600")


def test_invalid_model(sample_workload):

    workload = sample_workload.model_copy(
        update={"model_id": "invalid-model"}
    )

    with pytest.raises(ValueError, match="Unknown model"):
        calculate_baseline(workload)


def test_provider_mismatch(sample_workload):

    workload = sample_workload.model_copy(
        update={"provider": "Google"}
    )

    with pytest.raises(ValueError, match="provider"):
        calculate_baseline(workload)


def test_invalid_request_count(sample_workload):

    data = sample_workload.model_dump()
    data["monthly_requests"] = -100

    with pytest.raises(ValidationError):
        Workload.model_validate(data)


def test_invalid_cache_percentage(sample_workload):

    data = sample_workload.model_dump()
    data["repeated_prefix_percentage"] = 120

    with pytest.raises(ValidationError):
        Workload.model_validate(data)
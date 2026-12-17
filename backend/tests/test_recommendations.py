from decimal import Decimal

import pytest

from app.schemas.workload import Workload

from app.engine.optimizer import (
    get_model_options,
    recommend_model,
)


@pytest.fixture
def workload():

    return Workload(
        name="Customer Support Bot",
        provider="OpenAI",
        model_id="openai-gpt-6.2-sol",
        monthly_requests=100000,
        input_tokens=2000,
        output_tokens=500,
        task_type="chat",
        quality_requirement="good_enough_is_fine",
    )


def test_returns_top_three_models(workload):

    options = get_model_options(workload)

    assert len(options) == 3


def test_options_sorted_by_cost(workload):

    options = get_model_options(workload)

    costs = [
        option.monthly_cost
        for option in options
    ]

    assert costs == sorted(costs)


def test_respects_quality_requirement(workload):

    options = get_model_options(workload)

    assert all(
        option.quality_tier >= 2
        for option in options
    )


def test_recommendation_has_positive_savings(workload):

    recommendation = recommend_model(workload)

    assert recommendation is not None

    assert recommendation.monthly_savings > Decimal("0")

    assert recommendation.is_current_model is False


def test_large_workload_not_automatically_recommended(workload):

    updated = workload.model_copy(
        update={"input_tokens": 50000}
    )

    assert recommend_model(updated) is None
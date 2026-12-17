from decimal import Decimal

from app.engine.discounts import calculate_discounts
from app.engine.routing import (
    get_routing_options,
    recommend_routing,
)
from app.schemas.workload import Workload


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

    return Workload(**data)


def test_routing_recommendation_exists():

    result = recommend_routing(create_workload())

    assert result is not None
    assert result.requires_validation is True


def test_routing_request_distribution():

    result = recommend_routing(create_workload())

    assert result is not None

    assert result.routed_requests == 30000
    assert result.original_model_requests == 70000

    assert (
        result.routed_requests
        + result.original_model_requests
        == result.total_requests
    )


def test_routing_positive_savings():

    result = recommend_routing(create_workload())

    assert result is not None

    assert result.routing_savings > 0
    assert result.monthly_savings > 0


def test_routing_no_double_counting():

    result = recommend_routing(create_workload())

    assert result is not None

    assert result.monthly_savings == (
        result.routing_savings
        + result.batch_savings
        + result.cache_savings
    )

    assert result.optimized_monthly_cost == (
        result.baseline_cost - result.monthly_savings
    )


def test_routing_beats_current_model_discounts():

    workload = create_workload()

    current = calculate_discounts(workload)

    result = recommend_routing(workload)

    assert result is not None

    assert (
        result.optimized_monthly_cost
        < current.optimized_cost
    )


def test_frontier_workload_not_routed():

    workload = create_workload(
        quality_requirement="must_stay_frontier"
    )

    assert recommend_routing(workload) is None


def test_agentic_workload_not_routed():

    workload = create_workload(
        task_type="agentic_multi_step"
    )

    assert get_routing_options(workload) == []


def test_single_request_not_routed():

    workload = create_workload(
        monthly_requests=1
    )

    assert recommend_routing(workload) is None


def test_routing_annual_savings():

    result = recommend_routing(create_workload())

    assert result is not None

    assert result.annual_savings == (
        result.monthly_savings * Decimal("12")
    )
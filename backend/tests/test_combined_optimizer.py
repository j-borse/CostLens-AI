from decimal import Decimal, ROUND_HALF_UP

from app.engine.combined_optimizer import (
    calculate_meterline,
    optimize_workload,
    optimize_workloads,
)

from app.engine.discounts import calculate_discounts
from app.schemas.workload import Workload


def create_workload(**updates):

    data = {
        "name": "Customer Support",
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


def test_baseline_cost_preserved():

    result = optimize_workload(create_workload())

    assert result.baseline_monthly_cost == Decimal("900")


def test_best_option_has_lowest_cost():

    result = optimize_workload(create_workload())

    assert result.recommended_option.monthly_cost == min(
        option.monthly_cost
        for option in result.top_options
    )


def test_optimization_reduces_cost():

    result = optimize_workload(create_workload())

    assert (
        result.recommended_option.monthly_cost
        < result.baseline_monthly_cost
    )


def test_returns_maximum_three_options():

    result = optimize_workload(create_workload())

    assert 1 <= len(result.top_options) <= 3


def test_combined_no_double_counting():

    result = optimize_workload(create_workload())

    best = result.recommended_option

    assert best.monthly_savings == (
        best.model_switch_savings
        + best.routing_savings
        + best.cache_savings
        + best.batch_savings
        + best.rounding_adjustment
    )


def test_savings_equal_cost_difference():

    result = optimize_workload(create_workload())

    best = result.recommended_option

    assert best.monthly_savings == (
        result.baseline_monthly_cost
        - best.monthly_cost
    )


def test_annual_savings():

    result = optimize_workload(create_workload())

    best = result.recommended_option

    expected = (
        best.monthly_savings * Decimal("12")
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    assert best.annual_savings == expected


def test_multiple_workload_optimization():

    workloads = [
        create_workload(),
        create_workload(name="Document Processing"),
    ]

    result = optimize_workloads(workloads)

    assert len(result.workloads) == 2

    assert (
        result.total_baseline_monthly_cost
        == Decimal("1800")
    )

    assert result.total_monthly_savings == (
        result.total_baseline_monthly_cost
        - result.total_optimized_monthly_cost
    )


def test_meterline_is_hypothetical():

    scenario = calculate_meterline(
        Decimal("900")
    )

    assert scenario.hypothetical is True

    assert scenario.discount_percentage == Decimal("20")

    assert scenario.monthly_cost == Decimal("720")

    assert scenario.monthly_savings == Decimal("180")


def test_meterline_not_double_counted():

    result = optimize_workloads(
        [create_workload()]
    )

    actual_savings = (
        result.workloads[0]
        .recommended_option.monthly_savings
    )

    assert (
        result.total_monthly_savings
        == actual_savings
    )


def test_model_switch_and_routing_not_combined():

    result = optimize_workload(create_workload())

    for option in result.top_options:

        assert not (
            option.model_switch_savings > 0
            and option.routing_savings > 0
        )


def test_best_option_never_worse_than_current():

    workload = create_workload()

    current = calculate_discounts(workload)

    result = optimize_workload(workload)

    assert (
        result.recommended_option.monthly_cost
        <= current.optimized_cost
    )
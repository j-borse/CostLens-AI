from decimal import Decimal

import pytest

from app.schemas.workload import Workload

from app.engine.discounts import calculate_discounts

from app.services.discount_catalog import load_discounts

from app.services.model_catalog import get_all_models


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
        repeated_prefix_percentage=60,
        batch_eligible_percentage=20,
    )


def test_discount_catalog_coverage():

    catalog = load_discounts()

    for model in get_all_models():

        assert model.id in catalog.models


def test_batch_savings(workload):

    result = calculate_discounts(workload)

    assert result.batch_requests == 20000

    assert result.batch_savings == Decimal("90")


def test_cache_savings(workload):

    result = calculate_discounts(workload)

    assert result.cache_savings == Decimal("113.28")


def test_combined_savings(workload):

    result = calculate_discounts(workload)

    assert result.total_savings == Decimal("203.28")

    assert result.optimized_cost == Decimal("696.72")


def test_no_double_counting(workload):

    result = calculate_discounts(workload)

    assert result.online_requests == 80000

    assert (
        result.batch_requests
        + result.online_requests
    ) == workload.monthly_requests

    assert result.baseline_cost == (
        result.optimized_cost
        + result.total_savings
    )


def test_batch_only(workload):

    updated = workload.model_copy(
        update={
            "batch_eligible_percentage": Decimal("100")
        }
    )

    result = calculate_discounts(updated)

    assert result.batch_savings == Decimal("450")

    assert result.cache_savings == Decimal("0")

    assert result.optimized_cost == Decimal("450")


def test_prefix_below_cache_threshold(workload):

    updated = workload.model_copy(
        update={
            "repeated_prefix_percentage": Decimal("10")
        }
    )

    result = calculate_discounts(updated)

    assert result.cache_savings == Decimal("0")


def test_cache_write_cost_can_remove_savings(workload):

    result = calculate_discounts(
        workload,
        cache_hit_rate=Decimal("0.10")
    )

    assert result.cache_savings == Decimal("0")


def test_invalid_cache_hit_rate(workload):

    with pytest.raises(ValueError):

        calculate_discounts(
            workload,
            cache_hit_rate=Decimal("1.50")
        )


def test_no_eligible_discounts(workload):

    updated = workload.model_copy(
        update={
            "repeated_prefix_percentage": Decimal("0"),
            "batch_eligible_percentage": Decimal("0")
        }
    )

    result = calculate_discounts(updated)

    assert result.total_savings == Decimal("0")

    assert result.optimized_cost == Decimal("900")


def test_unsupported_discounts(workload):

    updated = workload.model_copy(
        update={
            "provider": "Together AI",
            "model_id": "together-qwen3.5-9b"
        }
    )

    result = calculate_discounts(updated)

    assert result.batch_savings == Decimal("0")

    assert result.cache_savings == Decimal("0")
from decimal import Decimal

from app.schemas.workload import Workload
from app.schemas.discount import DiscountResult

from app.engine.calculator import calculate_baseline

from app.services.model_catalog import (
    get_model_by_id,
    load_catalog,
)

from app.services.discount_catalog import (
    get_model_discount,
)


ZERO = Decimal("0")
ONE = Decimal("1")
HUNDRED = Decimal("100")


def calculate_discounts(
    workload: Workload,
    cache_hit_rate: Decimal = Decimal("0.70")
) -> DiscountResult:

    if (
        not cache_hit_rate.is_finite()
        or not ZERO <= cache_hit_rate <= ONE
    ):
        raise ValueError(
            "Cache hit rate must be between 0 and 1"
        )

    baseline = calculate_baseline(workload)

    model = get_model_by_id(workload.model_id)

    if model is None:
        raise ValueError("Model not found")

    pricing = get_model_discount(model.id)

    unit = Decimal(load_catalog().pricing_unit)

    notes = []

    batch_requests = 0
    batch_savings = ZERO
    cache_savings = ZERO

    # Step 1: Batch processing

    if (
        pricing.batch.supported
        and pricing.batch.discount_percentage > ZERO
    ):

        batch_requests = int(
            Decimal(workload.monthly_requests)
            * workload.batch_eligible_percentage
            / HUNDRED
        )

        batch_standard_cost = (
            Decimal(batch_requests)
            * (
                Decimal(workload.input_tokens)
                * model.input_price
                +
                Decimal(workload.output_tokens)
                * model.output_price
            )
            / unit
        )

        batch_savings = (
            batch_standard_cost
            * pricing.batch.discount_percentage
            / HUNDRED
        )

    elif workload.batch_eligible_percentage > ZERO:

        notes.append(
            "Verified batch discount is unavailable."
        )

    # Step 2: Separate online and batch requests

    online_requests = (
        workload.monthly_requests
        - batch_requests
    )

    # Step 3: Prompt caching

    cache = pricing.cache

    if (
        cache.supported
        and cache.read_price is not None
        and cache.write_price is not None
        and cache.storage_price_per_hour in (None, ZERO)
        and online_requests > 1
        and workload.repeated_prefix_percentage > ZERO
    ):

        prefix_tokens = int(
            Decimal(workload.input_tokens)
            * workload.repeated_prefix_percentage
            / HUNDRED
        )

        # Mistral cache uses 64-token blocks.

        if model.provider == "Mistral":

            prefix_tokens = (
                prefix_tokens // 64 * 64
            )

        if prefix_tokens >= cache.minimum_prefix_tokens:

            hit_requests = min(
                int(
                    Decimal(online_requests)
                    * cache_hit_rate
                ),
                online_requests - 1
            )

            miss_requests = (
                online_requests
                - hit_requests
            )

            original_prefix_cost = (
                Decimal(online_requests)
                * Decimal(prefix_tokens)
                * model.input_price
                / unit
            )

            cache_read_cost = (
                Decimal(hit_requests)
                * Decimal(prefix_tokens)
                * cache.read_price
                / unit
            )

            cache_write_cost = (
                Decimal(miss_requests)
                * Decimal(prefix_tokens)
                * cache.write_price
                / unit
            )

            potential_savings = (
                original_prefix_cost
                - cache_read_cost
                - cache_write_cost
            )

            cache_savings = max(
                ZERO,
                potential_savings
            )

            notes.append(
                "Caching uses an estimated cache-hit "
                "rate and includes cache-write costs."
            )

            if cache_savings == ZERO:

                notes.append(
                    "Caching is not economical under "
                    "the current assumptions."
                )

        else:

            notes.append(
                "Repeated prompt is below the "
                "configured caching threshold."
            )

    elif workload.repeated_prefix_percentage > ZERO:

        notes.append(
            "Caching unavailable or insufficient "
            "eligible online requests."
        )

    # Step 4: Calculate final savings

    total_savings = (
        batch_savings
        + cache_savings
    )

    optimized_cost = (
        baseline.monthly_cost
        - total_savings
    )

    notes.append(
        "Caching and batch discounts are applied "
        "to separate request segments."
    )

    return DiscountResult(
        baseline_cost=baseline.monthly_cost,
        batch_requests=batch_requests,
        online_requests=online_requests,
        batch_savings=batch_savings,
        cache_savings=cache_savings,
        total_savings=total_savings,
        optimized_cost=optimized_cost,
        annual_savings=total_savings * Decimal("12"),
        assumed_cache_hit_rate=cache_hit_rate,
        notes=notes,
    )
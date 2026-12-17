from decimal import Decimal

from app.engine.calculator import calculate_baseline
from app.engine.discounts import calculate_discounts
from app.engine.optimizer import get_model_options
from app.engine.quality import (
    get_quality_tier,
    get_required_tier,
)
from app.schemas.routing import RoutingResult
from app.schemas.workload import Workload
from app.services.model_catalog import (
    get_all_models,
    get_model_by_id,
)


ROUTING_PERCENTAGE = Decimal("30")

ROUTABLE_TASKS = {
    "chat",
    "classification_extraction",
    "summarization",
}


def get_routing_options(
    workload: Workload,
) -> list[RoutingResult]:

    # Validate the original workload
    baseline = calculate_baseline(workload)

    if workload.task_type.value not in ROUTABLE_TASKS:
        return []

    if workload.quality_requirement.value == "must_stay_frontier":
        return []

    # Ensure the original model meets the selected quality requirement
    current_tier = get_quality_tier(
        workload.model_id,
        workload.task_type,
    )

    required_tier = get_required_tier(
        workload.quality_requirement
    )

    if current_tier is None or current_tier < required_tier:
        return []

    routed_requests = int(
        Decimal(workload.monthly_requests)
        * ROUTING_PERCENTAGE
        / Decimal("100")
    )

    original_requests = (
        workload.monthly_requests - routed_requests
    )

    if routed_requests <= 0 or original_requests <= 0:
        return []

    original_discount_result = calculate_discounts(workload)

    candidates = get_model_options(
        workload,
        limit=len(get_all_models()),
    )

    results: list[RoutingResult] = []

    for candidate in candidates:

        if candidate.model_id == workload.model_id:
            continue

        model = get_model_by_id(candidate.model_id)

        if model is None:
            continue

        if model.category != "small":
            continue

        original_workload = workload.model_copy(
            update={
                "monthly_requests": original_requests
            }
        )

        routed_workload = workload.model_copy(
            update={
                "monthly_requests": routed_requests,
                "provider": model.provider,
                "model_id": model.id,
            }
        )

        original_cost = calculate_baseline(
            original_workload
        )

        routed_cost = calculate_baseline(
            routed_workload
        )

        routing_cost = (
            original_cost.monthly_cost
            + routed_cost.monthly_cost
        )

        routing_savings = (
            baseline.monthly_cost - routing_cost
        )

        if routing_savings <= 0:
            continue

        original_discounts = calculate_discounts(
            original_workload
        )

        routed_discounts = calculate_discounts(
            routed_workload
        )

        batch_savings = (
            original_discounts.batch_savings
            + routed_discounts.batch_savings
        )

        cache_savings = (
            original_discounts.cache_savings
            + routed_discounts.cache_savings
        )

        optimized_cost = (
            original_discounts.optimized_cost
            + routed_discounts.optimized_cost
        )

        # Routing must be better than keeping the
        # current model with available discounts.
        if optimized_cost >= original_discount_result.optimized_cost:
            continue

        monthly_savings = (
            baseline.monthly_cost - optimized_cost
        )

        results.append(
            RoutingResult(
                original_model_id=baseline.model_id,
                original_model_name=baseline.model_name,
                routing_model_id=model.id,
                routing_model_name=model.name,
                routing_provider=model.provider,
                total_requests=workload.monthly_requests,
                original_model_requests=original_requests,
                routed_requests=routed_requests,
                routing_percentage=(
                    Decimal(routed_requests)
                    / Decimal(workload.monthly_requests)
                    * Decimal("100")
                ),
                baseline_cost=baseline.monthly_cost,
                routing_cost_before_discounts=routing_cost,
                routing_savings=routing_savings,
                batch_savings=batch_savings,
                cache_savings=cache_savings,
                optimized_monthly_cost=optimized_cost,
                monthly_savings=monthly_savings,
                annual_savings=(
                    monthly_savings * Decimal("12")
                ),
                reason=(
                    "Route an estimated 30% of simpler "
                    "requests to a lower-cost, quality-eligible "
                    "model while retaining the original model "
                    "for remaining requests. Validate this "
                    "assumption against real workload data."
                ),
                requires_validation=True,
            )
        )

    return sorted(
        results,
        key=lambda result: (
            result.optimized_monthly_cost,
            result.routing_model_id,
        ),
    )


def recommend_routing(
    workload: Workload,
) -> RoutingResult | None:

    options = get_routing_options(workload)

    return options[0] if options else None
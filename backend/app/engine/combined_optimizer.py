from decimal import Decimal, ROUND_HALF_UP

from app.engine.calculator import calculate_baseline
from app.engine.discounts import calculate_discounts
from app.engine.optimizer import get_model_options
from app.engine.routing import get_routing_options

from app.schemas.optimization import (
    MeterlineScenario,
    OptimizationOption,
    OptimizationResult,
    WorkloadOptimizationResult,
)

from app.schemas.workload import Workload

from app.services.discount_catalog import get_meterline_discount
from app.services.model_catalog import get_all_models


ZERO = Decimal("0.00")


def money(value: Decimal) -> Decimal:

    return value.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def calculate_savings_percentage(
    baseline: Decimal,
    optimized: Decimal,
) -> Decimal:

    if baseline <= ZERO:
        return ZERO

    return money(
        (baseline - optimized)
        / baseline
        * Decimal("100")
    )


def build_option(
    workload: Workload,
    baseline_cost: Decimal,
    strategy: str,
    reason: str,
) -> OptimizationOption:

    model_cost = calculate_baseline(workload)

    discounts = calculate_discounts(workload)

    optimized_cost = discounts.optimized_cost

    monthly_savings = (
        baseline_cost - optimized_cost
    )

    switch_savings = ZERO

    if strategy == "model_switch":

        switch_savings = (
            baseline_cost - model_cost.monthly_cost
        )

    rounding_adjustment = monthly_savings - (
        switch_savings
        + discounts.cache_savings
        + discounts.batch_savings
    )

    return OptimizationOption(
        strategy=strategy,
        model_id=workload.model_id,
        model_name=model_cost.model_name,
        provider=workload.provider,
        monthly_cost=optimized_cost,
        annual_cost=money(
            optimized_cost * 12
        ),
        model_switch_savings=switch_savings,
        cache_savings=discounts.cache_savings,
        batch_savings=discounts.batch_savings,
        rounding_adjustment=rounding_adjustment,
        monthly_savings=monthly_savings,
        annual_savings=money(
            monthly_savings * 12
        ),
        savings_percentage=calculate_savings_percentage(
            baseline_cost,
            optimized_cost,
        ),
        reason=reason,
        requires_validation=True,
    )


def calculate_meterline(
    baseline_cost: Decimal,
    *,
    after_optimization: bool = False,
) -> MeterlineScenario:

    discount_percentage = get_meterline_discount()

    # Preserve sub-cent values until annualization and display.
    monthly_savings = baseline_cost * discount_percentage / Decimal("100")

    monthly_cost = (
        baseline_cost - monthly_savings
    )

    return MeterlineScenario(
        hypothetical=True,
        discount_percentage=discount_percentage,
        monthly_cost=monthly_cost,
        annual_cost=money(monthly_cost * 12),
        monthly_savings=monthly_savings,
        annual_savings=money(monthly_savings * 12),
        note=(
            "Assumes the entire optimized bill qualifies for an additional "
            "commitment discount. Excluded from headline savings."
            if after_optimization else
            "Illustrative committed-spend discount. "
            "Meterline is hypothetical and is not "
            "combined with provider discounts."
        ),
    )


def optimize_workload(
    workload: Workload,
) -> WorkloadOptimizationResult:

    baseline = calculate_baseline(workload)

    baseline_cost = baseline.monthly_cost

    options: list[OptimizationOption] = []

    # Strategy 1: Keep the current model
    current_option = build_option(
        workload=workload,
        baseline_cost=baseline_cost,
        strategy="keep_current",
        reason=(
            "Keep the existing model and apply "
            "eligible caching and batch discounts."
        ),
    )

    options.append(current_option)

    # Strategy 2: Evaluate eligible alternative models
    candidates = get_model_options(
        workload,
        limit=len(get_all_models()),
    )

    for candidate in candidates:

        if candidate.model_id == workload.model_id:
            continue

        alternative = workload.model_copy(
            update={
                "provider": candidate.provider,
                "model_id": candidate.model_id,
            }
        )

        option = build_option(
            workload=alternative,
            baseline_cost=baseline_cost,
            strategy="model_switch",
            reason=(
                "Switch to a lower-cost model that "
                "meets the estimated task quality "
                "requirement. Validate using real "
                "workload samples before migration."
            ),
        )

        if (
            option.monthly_savings > ZERO
            and option.monthly_cost
            < current_option.monthly_cost
        ):
            options.append(option)

    # Store the three cheapest full-model options
    model_options = sorted(
        options,
        key=lambda option: (
            option.monthly_cost,
            option.model_id,
        ),
    )[:3]

    # Strategy 3: Evaluate smart routing
    for routing in get_routing_options(workload):

        rounding_adjustment = (
            routing.monthly_savings
            - routing.routing_savings
            - routing.cache_savings
            - routing.batch_savings
        )

        option = OptimizationOption(
            strategy="smart_routing",
            model_id=routing.routing_model_id,
            model_name=routing.routing_model_name,
            provider=routing.routing_provider,
            monthly_cost=routing.optimized_monthly_cost,
            annual_cost=money(
                routing.optimized_monthly_cost * 12
            ),
            routing_savings=routing.routing_savings,
            cache_savings=routing.cache_savings,
            batch_savings=routing.batch_savings,
            rounding_adjustment=rounding_adjustment,
            monthly_savings=routing.monthly_savings,
            annual_savings=money(routing.annual_savings),
            savings_percentage=calculate_savings_percentage(
                baseline_cost,
                routing.optimized_monthly_cost,
            ),
            reason=routing.reason,
            requires_validation=True,
            routing_details=routing,
        )

        options.append(option)

    # Rank all eligible strategies by final cost
    options.sort(
        key=lambda option: (
            option.monthly_cost,
            option.strategy != "keep_current",
            option.strategy,
            option.model_id,
        )
    )

    best_option = options[0]

    # Meterline is a separate hypothetical scenario
    meterline = calculate_meterline(baseline_cost)

    return WorkloadOptimizationResult(
        workload_name=workload.name,
        current_provider=workload.provider,
        current_model_id=baseline.model_id,
        current_model_name=baseline.model_name,
        baseline_monthly_cost=baseline_cost,
        baseline_annual_cost=baseline.annual_cost,
        recommended_option=best_option,
        model_options=model_options,
        top_options=options[:3],
        meterline=meterline,
        meterline_after_optimization=calculate_meterline(
            best_option.monthly_cost, after_optimization=True,
        ),
    )


def optimize_workloads(
    workloads: list[Workload],
) -> OptimizationResult:

    if not workloads:
        raise ValueError(
            "At least one workload is required."
        )

    results = [
        optimize_workload(workload)
        for workload in workloads
    ]

    baseline_monthly = sum(
        (
            result.baseline_monthly_cost
            for result in results
        ),
        ZERO,
    )

    optimized_monthly = sum(
        (
            result.recommended_option.monthly_cost
            for result in results
        ),
        ZERO,
    )

    monthly_savings = (
        baseline_monthly - optimized_monthly
    )

    return OptimizationResult(
        workloads=results,
        total_baseline_monthly_cost=baseline_monthly,
        total_baseline_annual_cost=money(
            baseline_monthly * 12
        ),
        total_optimized_monthly_cost=optimized_monthly,
        total_optimized_annual_cost=money(
            optimized_monthly * 12
        ),
        total_monthly_savings=monthly_savings,
        total_annual_savings=money(
            monthly_savings * 12
        ),
        savings_percentage=calculate_savings_percentage(
            baseline_monthly,
            optimized_monthly,
        ),
    )
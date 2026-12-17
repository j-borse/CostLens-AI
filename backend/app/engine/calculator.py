from decimal import Decimal

from app.schemas.workload import Workload

from app.schemas.result import (
    BaselineCostResult,
    TotalCostResult,
)

from app.services.model_catalog import (
    get_model_by_id,
    load_catalog,
)


def calculate_baseline(
    workload: Workload
) -> BaselineCostResult:

    model = get_model_by_id(workload.model_id)

    if model is None:
        raise ValueError(
            f"Unknown model: {workload.model_id}"
        )

    if model.provider.casefold() != workload.provider.casefold():
        raise ValueError(
            "Selected model does not belong to the provider"
        )

    pricing_unit = Decimal(load_catalog().pricing_unit)

    monthly_input_tokens = (
        workload.monthly_requests
        * workload.input_tokens
    )

    monthly_output_tokens = (
        workload.monthly_requests
        * workload.output_tokens
    )

    monthly_input_cost = (
        Decimal(monthly_input_tokens)
        * model.input_price
        / pricing_unit
    )

    monthly_output_cost = (
        Decimal(monthly_output_tokens)
        * model.output_price
        / pricing_unit
    )

    monthly_cost = (
        monthly_input_cost
        + monthly_output_cost
    )

    annual_cost = monthly_cost * Decimal("12")

    return BaselineCostResult(
        workload_name=workload.name,
        provider=model.provider,
        model_id=model.id,
        model_name=model.name,
        monthly_requests=workload.monthly_requests,
        monthly_input_tokens=monthly_input_tokens,
        monthly_output_tokens=monthly_output_tokens,
        monthly_input_cost=monthly_input_cost,
        monthly_output_cost=monthly_output_cost,
        monthly_cost=monthly_cost,
        annual_cost=annual_cost,
    )


def calculate_total_cost(
    workloads: list[Workload]
) -> TotalCostResult:

    results = [
        calculate_baseline(workload)
        for workload in workloads
    ]

    total_monthly_cost = sum(
        (result.monthly_cost for result in results),
        Decimal("0")
    )

    total_annual_cost = (
        total_monthly_cost * Decimal("12")
    )

    return TotalCostResult(
        workloads=results,
        total_monthly_cost=total_monthly_cost,
        total_annual_cost=total_annual_cost,
    )
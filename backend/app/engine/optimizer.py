from decimal import Decimal

from app.schemas.workload import Workload
from app.schemas.result import ModelRecommendation

from app.services.model_catalog import get_all_models

from app.engine.calculator import calculate_baseline

from app.engine.quality import (
    get_quality_tier,
    meets_quality_requirement,
)


def get_model_options(
    workload: Workload,
    limit: int = 3
) -> list[ModelRecommendation]:

    baseline = calculate_baseline(workload)

    options = []

    # Conservative scope until model-specific
    # context and output restrictions are verified.
    if (
        workload.input_tokens + workload.output_tokens > 16000
        or workload.output_tokens > 4000
    ):
        return options

    for model in get_all_models():

        if not meets_quality_requirement(
            model.id,
            workload.task_type,
            workload.quality_requirement
        ):
            continue

        candidate_workload = workload.model_copy(
            update={
                "model_id": model.id,
                "provider": model.provider
            }
        )

        candidate_cost = calculate_baseline(
            candidate_workload
        )

        monthly_savings = (
            baseline.monthly_cost
            - candidate_cost.monthly_cost
        )

        quality_tier = get_quality_tier(
            model.id,
            workload.task_type
        )

        options.append(
            ModelRecommendation(
                model_id=model.id,
                model_name=model.name,
                provider=model.provider,
                quality_tier=quality_tier,
                monthly_cost=candidate_cost.monthly_cost,
                monthly_savings=monthly_savings,
                annual_savings=monthly_savings * Decimal("12"),
                is_current_model=(
                    model.id == workload.model_id
                ),
                reason=(
                    f"Estimated task suitability tier "
                    f"{quality_tier} meets the selected "
                    f"quality requirement. Validate with "
                    f"representative workload examples."
                )
            )
        )

    options.sort(
        key=lambda option: (
            option.monthly_cost,
            -option.quality_tier,
            option.model_id
        )
    )

    return options[:limit]


def recommend_model(
    workload: Workload
) -> ModelRecommendation | None:

    options = get_model_options(workload)

    for option in options:

        if (
            not option.is_current_model
            and option.monthly_savings > Decimal("0")
        ):
            return option

    return None
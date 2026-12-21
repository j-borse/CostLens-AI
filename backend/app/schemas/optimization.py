from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from app.schemas.routing import RoutingResult


class OptimizationOption(BaseModel):

    strategy: Literal[
        "keep_current",
        "model_switch",
        "smart_routing",
    ]

    model_id: str
    model_name: str
    provider: str

    monthly_cost: Decimal
    annual_cost: Decimal

    model_switch_savings: Decimal = Decimal("0.00")
    routing_savings: Decimal = Decimal("0.00")
    cache_savings: Decimal = Decimal("0.00")
    batch_savings: Decimal = Decimal("0.00")
    rounding_adjustment: Decimal = Decimal("0.00")

    monthly_savings: Decimal
    annual_savings: Decimal
    savings_percentage: Decimal

    reason: str
    requires_validation: bool = True

    routing_details: RoutingResult | None = None


class MeterlineScenario(BaseModel):

    hypothetical: Literal[True] = True

    discount_percentage: Decimal

    monthly_cost: Decimal
    annual_cost: Decimal

    monthly_savings: Decimal
    annual_savings: Decimal

    note: str


class WorkloadOptimizationResult(BaseModel):

    workload_name: str

    current_provider: str
    current_model_id: str
    current_model_name: str

    baseline_monthly_cost: Decimal
    baseline_annual_cost: Decimal

    recommended_option: OptimizationOption

    model_options: list[OptimizationOption]
    top_options: list[OptimizationOption]

    meterline: MeterlineScenario
    meterline_after_optimization: MeterlineScenario


class OptimizationResult(BaseModel):

    workloads: list[WorkloadOptimizationResult]

    total_baseline_monthly_cost: Decimal
    total_baseline_annual_cost: Decimal

    total_optimized_monthly_cost: Decimal
    total_optimized_annual_cost: Decimal

    total_monthly_savings: Decimal
    total_annual_savings: Decimal

    savings_percentage: Decimal

    currency: Literal["USD"] = "USD"
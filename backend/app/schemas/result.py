from decimal import Decimal

from pydantic import BaseModel


class BaselineCostResult(BaseModel):

    workload_name: str

    provider: str

    model_id: str

    model_name: str

    monthly_requests: int

    monthly_input_tokens: int

    monthly_output_tokens: int

    monthly_input_cost: Decimal

    monthly_output_cost: Decimal

    monthly_cost: Decimal

    annual_cost: Decimal

    currency: str = "USD"


class TotalCostResult(BaseModel):

    workloads: list[BaselineCostResult]

    total_monthly_cost: Decimal

    total_annual_cost: Decimal

    currency: str = "USD"


class ModelRecommendation(BaseModel):

    model_id: str

    model_name: str

    provider: str

    quality_tier: int

    monthly_cost: Decimal

    monthly_savings: Decimal

    annual_savings: Decimal

    is_current_model: bool

    reason: str

    requires_validation: bool = True
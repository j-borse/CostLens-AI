from decimal import Decimal

from pydantic import BaseModel


class RoutingResult(BaseModel):
    original_model_id: str
    original_model_name: str

    routing_model_id: str
    routing_model_name: str
    routing_provider: str

    total_requests: int
    original_model_requests: int
    routed_requests: int
    routing_percentage: Decimal

    baseline_cost: Decimal
    routing_cost_before_discounts: Decimal

    routing_savings: Decimal
    batch_savings: Decimal
    cache_savings: Decimal

    optimized_monthly_cost: Decimal
    monthly_savings: Decimal
    annual_savings: Decimal

    reason: str
    requires_validation: bool = True
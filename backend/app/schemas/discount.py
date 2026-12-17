from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class CachePricing(BaseModel):

    model_config = ConfigDict(extra="forbid")

    supported: bool = False

    read_price: Decimal | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    write_price: Decimal | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    minimum_prefix_tokens: int = Field(
        default=0,
        ge=0
    )

    storage_price_per_hour: Decimal | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )


class BatchPricing(BaseModel):

    model_config = ConfigDict(extra="forbid")

    supported: bool = False

    discount_percentage: Decimal = Field(
        default=Decimal("0"),
        ge=0,
        le=100,
        allow_inf_nan=False
    )


class ModelDiscount(BaseModel):

    model_config = ConfigDict(extra="forbid")

    verified: bool = False

    source: str | None = None

    cache: CachePricing = Field(
        default_factory=CachePricing
    )

    batch: BatchPricing = Field(
        default_factory=BatchPricing
    )


class MeterlinePricing(BaseModel):

    discount_percentage: Decimal = Field(
        ge=0,
        le=100,
        allow_inf_nan=False
    )

    hypothetical: Literal[True]


class DiscountCatalog(BaseModel):

    currency: Literal["USD"]

    pricing_unit: Literal[1000000]

    pricing_status: Literal[
        "provisional",
        "verified"
    ]

    allow_cache_batch_stacking: Literal[False]

    meterline: MeterlinePricing

    models: dict[str, ModelDiscount]
    
class DiscountResult(BaseModel):

    baseline_cost: Decimal

    batch_requests: int

    online_requests: int

    batch_savings: Decimal

    cache_savings: Decimal

    total_savings: Decimal

    optimized_cost: Decimal

    annual_savings: Decimal

    assumed_cache_hit_rate: Decimal

    notes: list[str]
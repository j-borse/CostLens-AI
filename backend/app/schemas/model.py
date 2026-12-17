from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class LLMModel(BaseModel):

    id: str = Field(min_length=1)

    provider: str = Field(min_length=1)

    name: str = Field(min_length=1)

    category: Literal[
        "flagship",
        "mid",
        "small",
        "efficient"
    ]

    input_price: Decimal = Field(
        ge=0,
        allow_inf_nan=False
    )

    output_price: Decimal = Field(
        ge=0,
        allow_inf_nan=False
    )


class ModelCatalog(BaseModel):

    currency: Literal["USD"]

    pricing_unit: Literal[1000000]

    last_updated: date

    models: list[LLMModel] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_ids(self):

        model_ids = [model.id for model in self.models]

        if len(model_ids) != len(set(model_ids)):
            raise ValueError("Duplicate model IDs found")

        return self
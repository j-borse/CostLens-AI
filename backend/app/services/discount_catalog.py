import json

from pathlib import Path
from functools import lru_cache

from app.schemas.discount import (
    DiscountCatalog,
    ModelDiscount,
)


DISCOUNT_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "discounts.json"
)


@lru_cache(maxsize=1)
def load_discounts() -> DiscountCatalog:

    with DISCOUNT_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    return DiscountCatalog.model_validate(data)


def get_model_discount(
    model_id: str
) -> ModelDiscount:

    catalog = load_discounts()

    discount = catalog.models.get(model_id)

    if discount is None or not discount.verified:
        return ModelDiscount()

    return discount.model_copy(deep=True)


def get_meterline_discount():

    return load_discounts().meterline.discount_percentage
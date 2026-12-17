from decimal import Decimal

import pytest

from pydantic import ValidationError

from app.schemas.discount import (
    CachePricing,
    BatchPricing,
)

from app.services.discount_catalog import (
    load_discounts,
    get_model_discount,
    get_meterline_discount,
)


def test_discount_catalog_loads():

    catalog = load_discounts()

    assert catalog.currency == "USD"

    assert catalog.pricing_unit == 1000000


def test_unknown_model_has_no_discount():

    discount = get_model_discount("invalid-model")

    assert discount.cache.supported is False

    assert discount.batch.supported is False


def test_meterline_discount():

    assert get_meterline_discount() == Decimal("20")


def test_meterline_is_hypothetical():

    assert load_discounts().meterline.hypothetical is True


def test_invalid_batch_percentage():

    with pytest.raises(ValidationError):

        BatchPricing(discount_percentage=120)


def test_negative_cache_price():

    with pytest.raises(ValidationError):

        CachePricing(read_price="-1")


def test_cache_batch_stacking_disabled():

    assert load_discounts().allow_cache_batch_stacking is False
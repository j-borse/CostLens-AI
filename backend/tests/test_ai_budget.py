from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from app.services.ai_budget import (
    AIBudget,
    BudgetExceededError,
)


def test_initial_budget(tmp_path):

    budget = AIBudget(
        tmp_path / "budget.sqlite3"
    )

    assert budget.remaining_usd() == Decimal("5")


def test_budget_reservation(tmp_path):

    budget = AIBudget(
        tmp_path / "budget.sqlite3"
    )

    budget.reserve(500_000)

    assert budget.remaining_usd() == Decimal("4.5")


def test_unused_reservation_released(tmp_path):

    budget = AIBudget(
        tmp_path / "budget.sqlite3"
    )

    reservation = budget.reserve(500_000)

    budget.settle(
        reservation,
        charged_micro_usd=10_000,
    )

    assert budget.remaining_usd() == Decimal("4.99")


def test_budget_limit_enforced(tmp_path):

    budget = AIBudget(
        tmp_path / "budget.sqlite3"
    )

    budget.reserve(5_000_000)

    with pytest.raises(BudgetExceededError):

        budget.reserve(1)


def test_failed_request_keeps_reservation(tmp_path):

    budget = AIBudget(
        tmp_path / "budget.sqlite3"
    )

    reservation = budget.reserve(500_000)

    budget.settle(reservation)

    assert budget.remaining_usd() == Decimal("4.5")


def test_budget_persists_after_restart(tmp_path):

    path = tmp_path / "budget.sqlite3"

    budget = AIBudget(path)

    budget.reserve(500_000)

    restarted = AIBudget(path)

    assert restarted.remaining_usd() == Decimal("4.5")


def test_rolling_daily_window(tmp_path):

    current_time = [100000.0]

    budget = AIBudget(
        tmp_path / "budget.sqlite3",
        clock=lambda: current_time[0],
    )

    reservation = budget.reserve(500_000)

    budget.settle(reservation)

    current_time[0] += 86401

    assert budget.remaining_usd() == Decimal("5")


def test_maximum_budget_cannot_exceed_five(tmp_path):

    with pytest.raises(ValueError):

        AIBudget(
            tmp_path / "budget.sqlite3",
            daily_limit_usd=Decimal("10"),
        )


def test_reservation_cannot_be_settled_twice(tmp_path):

    budget = AIBudget(
        tmp_path / "budget.sqlite3"
    )

    reservation = budget.reserve()

    budget.settle(reservation, 100)

    with pytest.raises(ValueError):

        budget.settle(reservation, 0)


def test_concurrent_requests_respect_limit(tmp_path):

    budget = AIBudget(
        tmp_path / "budget.sqlite3"
    )

    def reserve_request(_):

        try:

            budget.reserve(1_000_000)

            return True

        except BudgetExceededError:

            return False

    with ThreadPoolExecutor(max_workers=10) as executor:

        results = list(
            executor.map(
                reserve_request,
                range(10),
            )
        )

    assert sum(results) == 5

    assert budget.remaining_usd() == Decimal("0")
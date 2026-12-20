"""Rolling 24-hour budget in integer micro-USD, shared by all requests."""
import time
import uuid
from decimal import Decimal
from pathlib import Path

from app.core.guard_store import transaction

MICRO_USD = 1_000_000
DAILY_WINDOW_SECONDS = 86400
MAX_DAILY_BUDGET = Decimal("5.00")
REQUEST_RESERVATION = 500_000
DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "runtime" / "ai_budget.sqlite3"


class BudgetExceededError(Exception):
    pass


class AIBudget:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH,
                 daily_limit_usd: Decimal = MAX_DAILY_BUDGET, clock=time.time):
        limit = Decimal(str(daily_limit_usd))
        if not limit.is_finite() or not 0 < limit <= MAX_DAILY_BUDGET:
            raise ValueError("Daily AI budget must be greater than zero and cannot exceed $5.")
        self.limit = int(limit * MICRO_USD)
        self.db_path = Path(db_path)
        self.clock = clock

    def _transaction(self):
        return transaction("budget", self.db_path, self.clock)

    @staticmethod
    def _used(db, p, now):
        table = "costlens_ai_usage" if p == "%s" else "ai_usage"
        db.execute(f"""CREATE TABLE IF NOT EXISTS {table} (
            id TEXT PRIMARY KEY, reserved_micro_usd INTEGER NOT NULL,
            charged_micro_usd INTEGER, created_at DOUBLE PRECISION NOT NULL,
            settled_at DOUBLE PRECISION)""")
        # Never prune unresolved requests. A crash can leave a paid call outstanding.
        db.execute(f"DELETE FROM {table} WHERE settled_at <= {p}",
                   (now - DAILY_WINDOW_SECONDS,))
        used = db.execute(f"""SELECT COALESCE(SUM(COALESCE(
            charged_micro_usd, reserved_micro_usd)), 0) FROM {table}""").fetchone()[0]
        return table, used

    def reserve(self, amount: int = REQUEST_RESERVATION) -> str:
        if type(amount) is not int or amount <= 0:
            raise ValueError("Reservation must be a positive integer.")
        reservation_id = uuid.uuid4().hex
        with self._transaction() as (db, p, now):
            table, used = self._used(db, p, now)
            if used + amount > self.limit:
                raise BudgetExceededError("Daily AI budget exceeded.")
            db.execute(f"""INSERT INTO {table} (id, reserved_micro_usd, created_at)
                        VALUES ({p}, {p}, {p})""", (reservation_id, amount, now))
        return reservation_id

    def settle(self, reservation_id: str, charged_micro_usd: int | None = None):
        with self._transaction() as (db, p, now):
            table = "costlens_ai_usage" if p == "%s" else "ai_usage"
            row = db.execute(f"""SELECT reserved_micro_usd FROM {table}
                WHERE id = {p} AND settled_at IS NULL""", (reservation_id,)).fetchone()
            if row is None:
                raise ValueError("Unknown or already settled reservation.")
            charge = row[0] if charged_micro_usd is None else charged_micro_usd
            if type(charge) is not int or not 0 <= charge <= row[0]:
                raise ValueError("Invalid AI usage charge.")
            db.execute(f"""UPDATE {table} SET charged_micro_usd = {p},
                settled_at = {p} WHERE id = {p}""", (charge, now, reservation_id))

    def remaining_usd(self) -> Decimal:
        with self._transaction() as (db, p, now):
            _, used = self._used(db, p, now)
        return Decimal(max(0, self.limit - used)) / MICRO_USD

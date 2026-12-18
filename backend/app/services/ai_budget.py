import sqlite3
import time
import uuid

from contextlib import closing
from decimal import Decimal
from pathlib import Path


MICRO_USD = 1_000_000

DAILY_WINDOW_SECONDS = 86400

MAX_DAILY_BUDGET = Decimal("5.00")

REQUEST_RESERVATION = 500_000

DEFAULT_DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "runtime"
    / "ai_budget.sqlite3"
)


class BudgetExceededError(Exception):
    pass


class AIBudget:

    def __init__(
        self,
        db_path: Path = DEFAULT_DB_PATH,
        daily_limit_usd: Decimal = MAX_DAILY_BUDGET,
        clock=time.time,
    ):

        daily_limit_usd = Decimal(
            str(daily_limit_usd)
        )

        if (
            not daily_limit_usd.is_finite()
            or daily_limit_usd <= 0
            or daily_limit_usd > MAX_DAILY_BUDGET
        ):
            raise ValueError(
                "Daily AI budget must be greater than "
                "zero and cannot exceed $5."
            )

        self.db_path = Path(db_path)

        self.limit = int(
            daily_limit_usd * MICRO_USD
        )

        self.clock = clock

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize()


    def connect(self):

        return sqlite3.connect(
            self.db_path,
            timeout=10,
        )


    def initialize(self):

        with closing(self.connect()) as conn:

            with conn:

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS ai_usage (
                        id TEXT PRIMARY KEY,
                        reserved_micro_usd INTEGER NOT NULL,
                        charged_micro_usd INTEGER,
                        created_at REAL NOT NULL,
                        settled_at REAL
                    )
                """)


    def reserve(
        self,
        amount: int = REQUEST_RESERVATION,
    ) -> str:

        if type(amount) is not int or amount <= 0:
            raise ValueError(
                "Reservation must be a positive integer."
            )

        now = self.clock()

        cutoff = now - DAILY_WINDOW_SECONDS

        reservation_id = uuid.uuid4().hex

        with closing(self.connect()) as conn:

            with conn:

                # Lock the database during budget admission.
                conn.execute("BEGIN IMMEDIATE")

                used = conn.execute("""
                    SELECT COALESCE(SUM(
                        COALESCE(
                            charged_micro_usd,
                            reserved_micro_usd
                        )
                    ), 0)
                    FROM ai_usage
                    WHERE settled_at IS NULL
                    OR settled_at > ?
                """, (cutoff,)).fetchone()[0]

                if used + amount > self.limit:

                    raise BudgetExceededError(
                        "Daily AI budget exceeded."
                    )

                conn.execute("""
                    INSERT INTO ai_usage (
                        id,
                        reserved_micro_usd,
                        created_at
                    )
                    VALUES (?, ?, ?)
                """, (
                    reservation_id,
                    amount,
                    now,
                ))

        return reservation_id


    def settle(
        self,
        reservation_id: str,
        charged_micro_usd: int | None = None,
    ):

        with closing(self.connect()) as conn:

            with conn:

                conn.execute("BEGIN IMMEDIATE")

                row = conn.execute("""
                    SELECT reserved_micro_usd
                    FROM ai_usage
                    WHERE id = ?
                    AND settled_at IS NULL
                """, (reservation_id,)).fetchone()

                if row is None:
                    raise ValueError(
                        "Unknown or already settled reservation."
                    )

                reserved = row[0]

                # Keep the entire reservation if usage is unknown.
                charge = (
                    reserved
                    if charged_micro_usd is None
                    else charged_micro_usd
                )

                if (
                    type(charge) is not int
                    or charge < 0
                    or charge > reserved
                ):
                    raise ValueError(
                        "Invalid AI usage charge."
                    )

                conn.execute("""
                    UPDATE ai_usage
                    SET charged_micro_usd = ?,
                        settled_at = ?
                    WHERE id = ?
                """, (
                    charge,
                    self.clock(),
                    reservation_id,
                ))


    def remaining_usd(self) -> Decimal:

        cutoff = (
            self.clock()
            - DAILY_WINDOW_SECONDS
        )

        with closing(self.connect()) as conn:

            used = conn.execute("""
                SELECT COALESCE(SUM(
                    COALESCE(
                        charged_micro_usd,
                        reserved_micro_usd
                    )
                ), 0)
                FROM ai_usage
                WHERE settled_at IS NULL
                OR settled_at > ?
            """, (cutoff,)).fetchone()[0]

        remaining = max(
            0,
            self.limit - used,
        )

        return (
            Decimal(remaining)
            / Decimal(MICRO_USD)
        )
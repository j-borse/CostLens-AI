import os

from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY", ""
).strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite",
).strip()

AI_DAILY_BUDGET_USD = Decimal(
    os.getenv("AI_DAILY_BUDGET_USD", "5.00")
)

AI_REQUEST_TIMEOUT = 30

AI_MAX_OUTPUT_TOKENS = 4096
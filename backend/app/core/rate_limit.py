"""Rolling per-client limits for CostLens POST endpoints with shared PostgreSQL storage."""
import math
import sqlite3
import time
from ipaddress import ip_address
import os
from app.core.guard_store import transaction
from pathlib import Path

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

DB_PATH = Path(__file__).resolve().parents[2] / "runtime" / "rate_limits.sqlite3"
LIMITS = {"/api/intake": 5, "/api/optimize": 30, "/api/calculate": 60, "/api/compare": 30, "/api/reports": 3}
WINDOW = 60


def admit(client: str, path: str, *, clock=time.time) -> int:
    """Return zero on admission or a positive Retry-After in seconds."""
    limit = LIMITS[path]
    with transaction("rate", DB_PATH, clock) as (db, p, now):
        table = "costlens_rate_hits" if p == "%s" else "hits"
        db.execute(f"CREATE TABLE IF NOT EXISTS {table} "
                   "(ip TEXT NOT NULL, route TEXT NOT NULL, at DOUBLE PRECISION NOT NULL)")
        db.execute(f"CREATE INDEX IF NOT EXISTS {table}_time ON {table}(at)")
        db.execute(f"CREATE INDEX IF NOT EXISTS {table}_client ON {table}(ip,route,at)")
        db.execute(f"DELETE FROM {table} WHERE at <= {p}", (now - WINDOW,))
        count, oldest = db.execute(
            f"SELECT COUNT(*), MIN(at) FROM {table} WHERE ip={p} AND route={p}",
            (client, path),
        ).fetchone()
        if count >= limit:
            return max(1, math.ceil(oldest + WINDOW - now))
        db.execute(f"INSERT INTO {table} (ip,route,at) VALUES ({p},{p},{p})",
                   (client, path, now))
        return 0


def client_ip(request):
    peer = request.client.host if request.client else "unknown"
    # Only opt in behind a verified edge that overwrites this header.
    if os.getenv("RENDER") == "true" and os.getenv("TRUST_RENDER_EDGE") == "1":
        values = request.headers.getlist("cf-connecting-ip")
        if len(values) == 1:
            try:
                return str(ip_address(values[0].strip()))
            except ValueError:
                pass
    return peer


async def rate_limit(request: Request, call_next):
    path = request.scope["path"].rstrip("/")
    if request.method != "POST" or path not in LIMITS:
        return await call_next(request)
    client = client_ip(request)
    try:
        delay = await run_in_threadpool(admit, client, path)
    except (sqlite3.Error, OSError, RuntimeError):
        return JSONResponse(
            {"detail": "Request limits temporarily unavailable. Try again shortly."},
            status_code=503,
            headers={"Retry-After": "5", "Cache-Control": "no-store"},
        )
    if delay:
        return JSONResponse(
            {"detail": "Too many requests.", "retry_after_seconds": delay},
            status_code=429,
            headers={"Retry-After": str(delay), "Cache-Control": "no-store"},
        )
    return await call_next(request)

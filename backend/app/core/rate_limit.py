"""Rolling per-client limits for CostLens POST endpoints on one host."""
import math
import sqlite3
import time
from contextlib import closing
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
    DB_PATH.parent.mkdir(exist_ok=True, parents=True)
    with closing(sqlite3.connect(DB_PATH, timeout=2)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS hits "
                       "(ip TEXT NOT NULL, route TEXT NOT NULL, at REAL NOT NULL)")
            db.execute("CREATE INDEX IF NOT EXISTS by_time ON hits(at)")
            db.execute("CREATE INDEX IF NOT EXISTS by_client ON hits(ip,route,at)")
            now = clock()
            db.execute("DELETE FROM hits WHERE at <= ?", (now - WINDOW,))
            count, oldest = db.execute(
                "SELECT COUNT(*), MIN(at) FROM hits WHERE ip=? AND route=?",
                (client, path),
            ).fetchone()
            if count >= limit:
                return max(1, math.ceil(oldest + WINDOW - now))
            db.execute("INSERT INTO hits VALUES (?,?,?)", (client, path, now))
            return 0


async def rate_limit(request: Request, call_next):
    path = request.scope["path"].rstrip("/")
    if request.method != "POST" or path not in LIMITS:
        return await call_next(request)
    client = request.client.host if request.client else "unknown"
    try:
        delay = await run_in_threadpool(admit, client, path)
    except (sqlite3.Error, OSError):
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

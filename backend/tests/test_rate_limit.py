from concurrent.futures import ThreadPoolExecutor
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.core import rate_limit as rl
from main import app

client = TestClient(app)
route = "/api/intake"
origin = "http://localhost:5173"


@pytest.mark.parametrize("path,limit", [
    (route, 5), ("/api/optimize", 30), ("/api/calculate", 60),
])
def test_threshold(path, limit):
    for _ in range(limit):
        assert rl.admit("a", path, clock=lambda: 100) == 0
    assert rl.admit("a", path, clock=lambda: 100) == 60


def test_independent_clients_and_endpoints():
    for _ in range(5):
        rl.admit("a", route)
    assert rl.admit("a", route) > 0
    assert rl.admit("b", route) == 0
    assert rl.admit("a", "/api/optimize") == 0


def test_rolling_window():
    for t in range(100,105):
        assert rl.admit("a", route, clock=lambda: t) == 0
    assert rl.admit("a", route, clock=lambda: 159.5) == 1
    assert rl.admit("a", route, clock=lambda: 160) == 0
    assert rl.admit("a", route, clock=lambda: 160) == 1


def test_concurrent_admission():
    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda _: rl.admit("a", route), range(12)))
    assert results.count(0) == 5


def test_actual_app_429_and_cors():
    # Invalid bodies stop at FastAPI validation. No Gemini call is possible.
    for _ in range(5):
        assert client.post(route, json={}).status_code == 422
    response = client.post(route, json={}, headers={"Origin": origin})
    assert response.status_code == 429
    assert 1 <= int(response.headers["retry-after"]) <= 60
    assert response.headers["access-control-allow-origin"] == origin
    assert "retry-after" in response.headers["access-control-expose-headers"].lower()
    assert client.get("/api/health").status_code == 200
    assert client.post("/api/optimize", json={}).status_code == 422


def test_preflight_does_not_spend_quota():
    for _ in range(6):
        assert client.options(route, headers={
            "Origin": origin, "Access-Control-Request-Method": "POST"
        }).status_code == 200
    assert client.post(route, json={}).status_code == 422


def test_storage_error_fails_closed(monkeypatch):
    def broken(*args):
        raise sqlite3.OperationalError("test database unavailable")
    monkeypatch.setattr(rl, "admit", broken)
    response = client.post(route, json={})
    assert response.status_code == 503
    assert "test database" not in response.text

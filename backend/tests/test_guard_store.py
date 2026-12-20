import os
import sqlite3
import uuid
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

from app.core import rate_limit as rl
from app.services import gemini_service, report_store
from app.services.ai_budget import AIBudget, BudgetExceededError
from main import app


def test_no_render_sqlite_fallback(monkeypatch):
    monkeypatch.setenv("RENDER", "true")
    assert TestClient(app).post("/api/intake", json={}).status_code == 503
    with pytest.raises(RuntimeError):
        AIBudget().reserve()


def test_unavailable_postgres(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://127.0.0.1:1/unavailable")
    response = TestClient(app).post("/api/reports", json={})
    assert response.status_code == 503
    assert "postgresql" not in response.text


def test_no_outbound_request_if_storage_fails(monkeypatch):
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.setattr(gemini_service, "GEMINI_API_KEY", "placeholder")
    monkeypatch.setattr(gemini_service.httpx.Client, "post", lambda *a, **k: pytest.fail())
    with pytest.raises(RuntimeError):
        gemini_service.extract_workloads("A customer support chatbot")


def test_render_link_origin(monkeypatch):
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://demo.onrender.com")
    assert report_store.report_origin() == "https://demo.onrender.com"


def test_forwarded_client_only_when_configured(monkeypatch):
    request = Request(dict(type="http", client=("127.0.0.1", 1234),
                           headers=[(b"cf-connecting-ip", b"192.0.2.1")]))
    assert rl.client_ip(request) == "127.0.0.1"
    monkeypatch.setenv("RENDER", "true")
    assert rl.client_ip(request) == "127.0.0.1"
    monkeypatch.setenv("TRUST_RENDER_EDGE", "1")
    assert rl.client_ip(request) == "192.0.2.1"


def test_local_unresolved_reservation_survives_expiry(tmp_path):
    path = tmp_path / "budget.db"
    budget = AIBudget(path, clock=lambda: 0)
    budget.reserve()
    budget.settle(budget.reserve(), 100)
    assert AIBudget(path, clock=lambda: 86401).remaining_usd() == Decimal("4.5")
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT COUNT(*) FROM ai_usage").fetchone()[0] == 1


@pytest.fixture
def pg(monkeypatch):
    url = os.getenv("COSTLENS_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires a disposable PostgreSQL test database")
    import psycopg
    from psycopg import sql
    from psycopg.conninfo import make_conninfo

    schema = "test_" + uuid.uuid4().hex
    with psycopg.connect(url, autocommit=True) as db:
        db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            monkeypatch.setenv("DATABASE_URL", make_conninfo(url, options="-c search_path=" + schema))
            yield
        finally:
            db.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


def test_pg_atomic_budget(pg):
    def reserve(_):
        try:
            return AIBudget().reserve(1_000_000)
        except BudgetExceededError:
            return None

    with ThreadPoolExecutor(max_workers=8) as pool:
        ids = list(filter(None, pool.map(reserve, range(12))))
    assert len(ids) == 5
    assert AIBudget().remaining_usd() == 0
    AIBudget().settle(ids[0], 250_000)
    assert AIBudget().remaining_usd() == Decimal("0.75")
    with pytest.raises(ValueError):
        AIBudget().settle(ids[0], 0)


def test_pg_daily_rollover(pg):
    b = AIBudget(clock=lambda: 100)
    b.settle(b.reserve())
    assert AIBudget(clock=lambda: 86499).remaining_usd() == Decimal("4.5")
    assert AIBudget(clock=lambda: 86500).remaining_usd() == 5


def test_pg_rate_concurrency_and_expiry(pg):
    def hit(_):
        return rl.admit("a", "/api/reports", clock=lambda: 100)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(hit, range(12)))
    assert results.count(0) == 3 and results.count(60) == 9
    assert rl.admit("b", "/api/reports", clock=lambda: 100) == 0
    assert rl.admit("a", "/api/reports", clock=lambda: 160) == 0


def test_pg_report_roundtrip(pg):
    from app.api.reports import Contact
    report_store.save("test", {"before": "900"}, Contact(email="test@example.com"))
    assert report_store.read("test") == {"before": "900"}
    with report_store.db_session() as (db, _):
        assert db.execute("SELECT COUNT(*) FROM costlens_leads").fetchone()[0] == 1

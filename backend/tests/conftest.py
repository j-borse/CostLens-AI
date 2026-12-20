import pytest


@pytest.fixture(autouse=True)
def isolate_costlens_rate_limits(tmp_path, monkeypatch):
    """Each test gets real limits with an independent, temporary database."""
    from app.core import rate_limit
    monkeypatch.setattr(rate_limit, "DB_PATH", tmp_path / "limits.sqlite3")

    # Ordinary tests must never use a developer's live database or credentials.
    for key in ("DATABASE_URL", "RENDER", "RENDER_EXTERNAL_URL", "PUBLIC_API_URL", "TRUST_RENDER_EDGE"):
        monkeypatch.delenv(key, raising=False)

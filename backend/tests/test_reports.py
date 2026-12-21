from decimal import Decimal
from urllib.parse import urlsplit
import pytest
from fastapi.testclient import TestClient
from app.services import report_store as store
from main import app

client = TestClient(app)
work = dict(name="Internal Zebra project", provider="OpenAI", model_id="openai-gpt-6.2-sol",
            monthly_requests=100000, input_tokens=2000, output_tokens=500,
            task_type="classification_extraction", quality_requirement="good_enough_is_fine",
            repeated_prefix_percentage=60, batch_eligible_percentage=20)
lead = dict(email="test@example.com", company="AcmePrivate", role="Founder", intent="call")
payload = dict(workloads=[work], publish=True)


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    for key in ("DATABASE_URL","RESEND_API_KEY","REPORT_FROM","PUBLIC_API_URL","FRONTEND_URL"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(store, "LOCAL_DB", tmp_path / "reports.sqlite3")


def test_compare_has_model_tiers():
    result = client.post("/api/compare", json={"workloads":[work]}).json()
    assert Decimal(result["total_baseline_monthly_cost"]) == 900
    models = result["workloads"][0]["comparison"]
    assert len(models) == 3 and all(1 <= m["tier"] <= 3 for m in models)
    assert not store.LOCAL_DB.exists()


def test_link_and_private_data():
    saved = client.post("/api/reports", json=dict(payload,lead=lead))
    assert saved.status_code == 201
    assert saved.json()["email_status"] == "disabled"
    url = urlsplit(saved.json()["url"]).path
    html = client.get(url).text
    assert "100,000" in html and "GPT-6.2 Sol" in html
    assert "og:image" in html and "twitter:card" in html
    for text in [work["name"],lead["email"],lead["company"],lead["role"]]:
        assert text not in html
        assert text not in str(store.read(url.split("/")[-1]))
    with store.db_session() as (db,_):
        assert db.execute("SELECT email,intent FROM costlens_leads").fetchone() == (lead["email"],"call")


def test_public_png():
    saved = client.post("/api/reports",json=payload).json()
    assert saved["email_status"] == "not_requested"
    img = client.get(urlsplit(saved["url"]).path + "/card.png")
    assert img.headers["content-type"] == "image/png"
    assert img.content[:8] == bytes.fromhex("89504e470d0a1a0a")


def test_bad_token():
    assert client.get("/r/missing").status_code == 404


def test_unique_links():
    assert len({client.post("/api/reports",json=payload).json()["url"] for _ in range(2)}) == 2


def test_consent_required():
    assert client.post("/api/reports",json={"workloads":[work]}).status_code == 422


def test_invalid_email():
    assert client.post("/api/reports",json=dict(payload,lead={"email":"bad"})).status_code == 422


def test_no_forged_total():
    assert client.post("/api/reports",json=dict(payload,total_monthly_savings=9999)).status_code == 422


def test_report_limit():
    for _ in range(3):
        assert client.post("/api/reports",json={}).status_code == 422
    assert client.post("/api/reports",json={}).status_code == 429


def test_transactional_mail(monkeypatch):
    sent = []
    def capture(*args, **kwargs):
        sent.append(kwargs["json"])
        return store.httpx.Response(200)
    monkeypatch.setenv("RESEND_API_KEY","fake")
    monkeypatch.setenv("REPORT_FROM","hello@example.com")
    monkeypatch.setattr(store.httpx,"post",capture)
    data = client.post("/api/reports",json=dict(payload, lead=lead)).json()
    assert data["email_status"] == "accepted"
    assert sent[0]["to"] == [lead["email"]] and data["url"] in sent[0]["text"]


def test_commitment_after_optimization():
    result = client.post("/api/compare", json={"workloads": [work]}).json()
    row = result["workloads"][0]
    extra = row["meterline_after_optimization"]
    assert extra["hypothetical"] is True
    assert Decimal(extra["monthly_cost"]) == Decimal("28.1376")
    assert Decimal(extra["monthly_savings"]) == Decimal("7.0344")
    assert Decimal(extra["annual_savings"]) == Decimal("84.41")
    assert Decimal(extra["annual_cost"]) == Decimal("337.65")
    assert Decimal(row["meterline"]["monthly_cost"]) == 720
    assert Decimal(result["total_monthly_savings"]) == Decimal("864.828")


def test_commitment_public_report_and_old_snapshot():
    from app.services.public_view import page
    url = client.post("/api/reports", json=payload).json()["url"]
    path = urlsplit(url).path
    assert "$28.14/mo" in client.get(path).text
    old = store.read(path.split("/")[-1])
    old["lines"][0].pop("commitment")
    assert "Hypothetical Meterline" not in page(old, url, "/")


def test_provider_coverage_and_price_integrity():
    from app.services.model_catalog import get_all_models
    from app.services.discount_catalog import load_discounts
    from app.engine.quality import load_quality_data
    models = get_all_models()
    ids = {m.id for m in models}
    assert ids == set(load_discounts().models) == set(load_quality_data()["tiers"])
    for provider in ("OpenAI", "Anthropic", "Google", "Mistral", "Together AI", "DeepInfra"):
        assert {"flagship", "mid", "small"} <= {m.category for m in models if m.provider == provider}
    assert len([m for m in models if m.provider == "DeepSeek"]) == 2
    for model in models:
        item = dict(work, provider=model.provider, model_id=model.id)
        result = client.post("/api/compare", json={"workloads": [item]}).json()
        expected = 200 * model.input_price + 50 * model.output_price
        assert Decimal(result["total_baseline_monthly_cost"]) == expected

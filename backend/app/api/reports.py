import secrets
import sqlite3
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.engine.combined_optimizer import optimize_workloads
from app.engine.discounts import calculate_discounts
from app.engine.optimizer import get_model_options
from app.schemas.workload import WorkloadRequest
from app.services import report_store as store
from app.services.public_view import card, page
from app.services.model_catalog import get_all_models

router = APIRouter(tags=["Reports"])
STORAGE_ERRORS = (OSError, sqlite3.Error, RuntimeError, ValueError)
HEADERS = {"Referrer-Policy": "no-referrer", "X-Robots-Tag": "noindex",
           "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"}


class Contact(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    email: EmailStr = Field(max_length=254)
    company: str = Field(default="", max_length=100)
    role: str = Field(default="", max_length=80)
    spend: Literal["", "under500", "500-5000", "5000-25000", "25000+"] = ""
    intent: Literal["report", "call", "alerts"] = "report"


class Publish(WorkloadRequest):
    model_config = ConfigDict(extra="forbid")
    publish: Literal[True]
    lead: Contact | None = None


def calculate(body):
    try:
        result = optimize_workloads(body.workloads)
        data = result.model_dump(mode="json")
        for w, line in zip(body.workloads, data["workloads"], strict=True):
            choices = []
            for option in get_model_options(w, limit=len(get_all_models())):
                alt = w.model_copy(update={"model_id": option.model_id, "provider": option.provider})
                price = calculate_discounts(alt).optimized_cost
                choices.append((price, -option.quality_tier, option.model_id, option))
            line["comparison"] = [
                {"name": m.model_name, "tier": m.quality_tier, "provider": m.provider,
                 "cost": str(price), "current": m.model_id == w.model_id}
                for price, _, _, m in sorted(choices, key=lambda x: x[:3])[:3]]
        return data
    except ValueError as exc:
        raise HTTPException(400, "Check the provider, model and workload values.") from exc


@router.post("/api/compare")
def compare(body: WorkloadRequest):
    return calculate(body)


def snapshot(body, data):
    lines = []
    for w, row in zip(body.workloads, data["workloads"], strict=True):
        best = row["recommended_option"]
        choice = best["model_name"]
        if best["routing_details"]:
            choice = f'{row["current_model_name"]} + {choice} (split traffic)'
        # Allowlist only catalog, numeric, enum and fixed engine output.
        lines.append(dict(task=getattr(w.task_type, "value", w.task_type).replace("_", " "), volume=w.monthly_requests,
                          input=w.input_tokens, output=w.output_tokens,
                          current=row["current_model_name"], before=row["baseline_monthly_cost"],
                          choice=choice, after=best["monthly_cost"], saving=best["monthly_savings"],
                          reason=best["reason"], models=row["comparison"],
                          commitment=row["meterline_after_optimization"]))
    return dict(date=datetime.now(timezone.utc).date().isoformat(), lines=lines,
                monthly=data["total_monthly_savings"], annual=data["total_annual_savings"],
                pct=data["savings_percentage"], before=data["total_baseline_monthly_cost"],
                after=data["total_optimized_monthly_cost"])


@router.post("/api/reports", status_code=201)
def publish(body: Publish):
    public = snapshot(body, calculate(body))
    token = secrets.token_urlsafe(24)
    try:
        link = f"{store.report_origin()}/r/{token}"
        store.save(token, public, body.lead)
    except STORAGE_ERRORS as exc:
        raise HTTPException(503, "Report storage unavailable.") from exc
    status = store.send_link(body.lead.email, link, token, public) if body.lead else "not_requested"
    return {"url": link, "email_status": status}


def lookup(token):
    if len(token) != 32 or not token.isascii() or not token.replace("-", "").replace("_", "").isalnum():
        raise HTTPException(404, "Report unavailable")
    try:
        data = store.read(token)
    except STORAGE_ERRORS as exc:
        raise HTTPException(503, "Report storage unavailable.") from exc
    if not data:
        raise HTTPException(404, "Report unavailable")
    return data


@router.get("/r/{token}", response_class=HTMLResponse)
def shared(token: str):
    data = lookup(token)
    return HTMLResponse(page(data, f"{store.report_origin()}/r/{token}",
                             store.origin("FRONTEND_URL", "http://localhost:5173")), headers=HEADERS)


@router.get("/r/{token}/card.png")
def preview(token: str):
    return Response(card(lookup(token)), media_type="image/png",
                    headers={"Cache-Control": "public, max-age=86400"})

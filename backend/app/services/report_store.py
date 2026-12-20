"""PostgreSQL for deployment, SQLite for local development and tests."""
import json
import os
import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path
from urllib.parse import urlsplit

import httpx

LOCAL_DB = Path(__file__).resolve().parents[2] / "runtime" / "reports.sqlite3"


def origin(name, default):
    url = os.getenv(name, default).rstrip("/")
    p = urlsplit(url)
    if (not p.hostname or p.username or p.password or p.query or p.fragment or p.path
            or (p.scheme != "https" and not (
                p.scheme == "http" and p.hostname in {"127.0.0.1", "localhost"}))):
        raise ValueError("Invalid public origin")
    return url


def report_origin():
    return origin("PUBLIC_API_URL", os.getenv("RENDER_EXTERNAL_URL") or "http://127.0.0.1:8000")


class MissingReportTable(RuntimeError):
    """A PostgreSQL read occurred before the first report was saved."""


def database_url():
    url = os.getenv("DATABASE_URL", "").strip()
    if not url and (os.getenv("RENDER") == "true" or
                    urlsplit(report_origin()).hostname not in {"localhost", "127.0.0.1"}):
        raise RuntimeError("Configure PostgreSQL for deployment")
    return url


@contextmanager
def db_session():
    url = database_url()
    if url:
        try:
            import psycopg
        except (ImportError, OSError) as exc:
            raise RuntimeError("PostgreSQL driver unavailable") from exc
        try:
            with psycopg.connect(url, connect_timeout=6, prepare_threshold=None) as conn:
                yield conn, "%s"
        except psycopg.errors.UndefinedTable as exc:
            raise MissingReportTable("Report table unavailable") from exc
        except psycopg.Error as exc:
            raise RuntimeError("PostgreSQL storage unavailable") from exc
    else:
        LOCAL_DB.parent.mkdir(exist_ok=True, parents=True)
        with closing(sqlite3.connect(LOCAL_DB, timeout=4)) as conn, conn:
            yield conn, "?"


def save(token, snapshot, lead):
    with db_session() as (conn, p):
        conn.execute("""CREATE TABLE IF NOT EXISTS costlens_reports (
            token TEXT PRIMARY KEY, snapshot TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS costlens_leads (
            token TEXT PRIMARY KEY REFERENCES costlens_reports(token) ON DELETE CASCADE,
            email TEXT NOT NULL, company TEXT, job_role TEXT, spend TEXT, intent TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        conn.execute(f"INSERT INTO costlens_reports(token,snapshot) VALUES ({p},{p})",
                     (token, json.dumps(snapshot)))
        if lead:
            params = ",".join([p] * 6)
            conn.execute("INSERT INTO costlens_leads(token,email,company,job_role,spend,intent)"
                         f" VALUES ({params})",
                         (token, str(lead.email), lead.company, lead.role, lead.spend, lead.intent))


def read(token):
    try:
        with db_session() as (conn, p):
            row = conn.execute(f"SELECT snapshot FROM costlens_reports WHERE token={p}",
                               (token,)).fetchone()
    except MissingReportTable:
        return None
    except sqlite3.OperationalError as exc:
        if "no such table" in str(exc):
            return None
        raise
    return json.loads(row[0]) if row else None


def email_content(report, link):
    """Render only the public snapshot. Avoid links to the recipient's loopback device."""
    from decimal import Decimal, ROUND_HALF_UP
    from html import escape

    def usd(value):
        return f"${Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"

    monthly = usd(report["monthly"])
    summary = [
        f'Current monthly cost   {usd(report["before"])}',
        f'Optimized monthly cost   {usd(report["after"])}',
        f'Estimated annual savings   {usd(report["annual"])}',
        f'Estimated reduction   {report["pct"]}%',
    ]
    title = f'CostLens AI · {report["date"]} UTC'
    text = [title, f"Estimated monthly savings   {monthly}", *summary]
    html = [f"""<div style="max-width:560px;margin:auto;font:16px/1.5 Arial,sans-serif;color:#15362e;background:#ffffff;padding:14px">
    <div style="background:#063e32;color:white;padding:22px;border-radius:14px">
    <b>{escape(title)}</b><p style="margin:20px 0 0">Estimated monthly savings</p>
    <strong style="font-size:32px;color:#a6f5d0">{monthly}</strong></div>"""]
    for item in summary:
        label, value = item.split('   ')
        html.append(f'<p>{escape(label)} &nbsp; <b>{escape(value)}</b></p>')
    for i, row in enumerate(report["lines"], 1):
        heading = f'Workload {i} · {row["task"].capitalize()}'
        details = [
            f'{row["volume"]:,} requests/month · {row["input"]:,} input and {row["output"]:,} output tokens/request',
            f'Current model   {row["current"]} ({usd(row["before"])}/mo)',
            f'Suggested option   {row["choice"]} ({usd(row["after"])}/mo)',
            f'Estimated savings   {usd(row["saving"])}/mo',
        ]
        text.extend(["", heading, *details])
        html.append(f'<div style="border-top:1px solid #cbded7;padding:16px 0"><b>{escape(heading)}</b>')
        html.extend(f'<p style="margin:6px 0">{escape(item)}</p>' for item in details)
        html.append('</div>')
    note = 'Estimates use your workload and catalog rates. Test output quality before switching.'
    if urlsplit(link).hostname in {"localhost", "127.0.0.1", "::1"}:
        note += ' Open the link below on the computer running CostLens AI.'
        html.append(f'<p>{note}</p><p style="word-break:break-all;font-size:13px">{escape(link)}</p>')
    else:
        note += ' Anyone with the link can view this report.'
        html.append(f'<p>{note}</p><p><a style="display:inline-block;padding:12px 18px;background:#00684e;color:white;border-radius:8px;text-decoration:none" href="{escape(link)}">View full report</a></p>')
    text.extend(["", note, link])
    html.append('</div>')
    return {"text": "\n".join(text), "html": "".join(html)}


def send_link(email, link, token, report):
    key, sender = os.getenv("RESEND_API_KEY"), os.getenv("REPORT_FROM")
    if not (key and sender):
        return "disabled"
    try:
        result = httpx.post("https://api.resend.com/emails", timeout=8,
            headers={"Authorization": f"Bearer {key}", "Idempotency-Key": token},
            json={"from": sender, "to": [str(email)], "subject": "Your CostLens AI report",
                  **email_content(report, link)})
        if result.is_success:
            return "accepted"
    except httpx.HTTPError:
        return "unconfirmed"
    return "rejected"

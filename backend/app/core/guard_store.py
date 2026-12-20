"""Atomic guard operations. One writer per guard across all application workers."""
import sqlite3
import time
from contextlib import closing, contextmanager

from app.services.report_store import database_url, db_session

# Separate transaction locks avoid blocking an intake reservation on unrelated hits.
_LOCKS = {"budget": 50401, "rate": 50402}


@contextmanager
def transaction(kind, path, clock=time.time):
    if database_url():
        with db_session() as (db, placeholder):
            db.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            db.execute("SET LOCAL lock_timeout = '5s'")
            db.execute("SET LOCAL statement_timeout = '10s'")
            db.execute("SELECT pg_advisory_xact_lock(%s)", (_LOCKS[kind],))
            now = (db.execute("SELECT EXTRACT(EPOCH FROM clock_timestamp())::float8")
                   .fetchone()[0] if clock is time.time else clock())
            yield db, placeholder, now
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        with closing(sqlite3.connect(path, timeout=10)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db, "?", clock()

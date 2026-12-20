# CostLens storage on Render

Use the same private Neon PostgreSQL database for every API instance. Put the complete pooled connection URI in DATABASE_URL on Render. Keep TLS parameters and credentials intact. Never put it in Vite or Git. Use a dedicated database and a role that can create tables and indexes in the selected schema. No manual migration is required on a fresh database. Existing local reports are not copied.

## Runtime

- Set the Render root to backend. Build with `pip install -r requirements.txt`. Start with `uvicorn main:app --host 0.0.0.0 --port $PORT --no-proxy-headers`.
- RENDER=true enforces PostgreSQL for protected routes. The host provides RENDER_EXTERNAL_URL as the public origin. PUBLIC_API_URL overrides it. Set FRONTEND_URL to the exact browser origin for CORS.
- The default rate limiter uses the network peer. For a Render service exposed exclusively through a trusted edge that overwrites CF-Connecting-IP, set TRUST_RENDER_EDGE=1 after verifying this behavior. Private clients must also be trusted. Missing or malformed headers fall back to the peer, which can group users behind a proxy. Verify limits with two separate clients before enabling live AI.
- Set AI_DAILY_BUDGET_USD to 5.00 or less. Use a dedicated key and a single shared ledger for production. Keep GEMINI_API_KEY unset until storage is verified. Requests from other environments using the same key are outside this ledger. The budget is an application estimate based on configured rates, not a provider billing guarantee.
- The first protected POST creates costlens_rate_hits. The first AI reservation creates costlens_ai_usage. The first saved report creates costlens_reports and costlens_leads. Without DATABASE_URL on localhost the original SQLite files are used.
- Concurrent admissions use PostgreSQL transaction advisory locks, one per guard. This favors correctness over throughput for a small demo. Connections close before provider calls. The limiter tracks POST requests by client and route over 60 seconds. Old hits are deleted on the next check. A storage error blocks admission with HTTP 503.
- The budget reserves USD 0.50 per Gemini attempt before sending. It uses integer micro-USD and charges measured usage rounded upward. Unknown usage retains the reservation. Settled charges expire 24 hours after settlement. A crash before settlement leaves the reservation counted until operator reconciliation. Never clear outstanding rows just to unblock traffic.

## Verification

Run `python -m pytest -q` from backend. Four integration tests skip unless COSTLENS_TEST_DATABASE_URL points to a dedicated disposable PostgreSQL test database with schema creation permission. Use a direct connection for these tests. They create and drop isolated random test schemas. Never set this test variable to production.

To verify deployment, check /api/health and submit a manual workload with /api/compare, then save an anonymous report. A successful health check alone does not verify PostgreSQL. Inspect the Neon tables, restart the service and reopen the same report. Verify a real intake with a dedicated key before publishing. Keep secrets and contact data out of screenshots.

# CostLens AI architecture

## One support queue, from description to report

```mermaid
flowchart TD
    A[React on Vercel] -->|Manual| B[Editable review]
    A -->|Description| C[FastAPI intake on Render]
    C --> D[(Usage and rate limits)]
    C -->|Reserved budget| E[Gemini]
    E --> F[Schema and catalog checks]
    F --> B
    C -->|Fallback| B
    B -->|Confirmed workloads| G[FastAPI compare]
    H[Versioned JSON catalogs] --> I[Python cost engine]
    G --> I
    I --> J[React dashboard]
    J -->|Publish with consent| K[Recalculate and filter]
    K --> L[(Neon PostgreSQL)]
    L --> M[Public HTML and PNG]
    K -->|Optional delivery| N[Resend]
```

The usage ledger and report tables live in the same deployment database. The public HTML and image handlers run on Render. There is no browser dependency for preview crawlers.

## Request path

1. React keeps editable drafts in sessionStorage. The catalog comes from GET /api/models. Switching providers clears the old model selection. Manual entry bypasses the model provider.
2. POST /api/intake accepts a 10–6,000 character description. The server passes it separately from the catalog instructions. Gemini returns draft rows. Pydantic and the catalog validator flag missing values, invalid ranges, unknown IDs and provider mismatches. An HTTP 200 may contain a fallback, so clients inspect the response body.
3. After review, POST /api/compare handles up to 50 workloads. The Python engine multiplies requests by per-request input and output counts, applies separate per-million prices and compares eligible plans using Decimal arithmetic. Prices never come from Gemini.
4. A batch-eligible slice is priced separately. Only remaining requests can receive cache savings. Prefix thresholds, read rates and write costs matter. The default 70% hit rate is an assumption. The routing scenario sends 30% of eligible traffic to a smaller model. It competes with a full switch. A hypothetical 20% Meterline discount on list price is displayed separately.
5. The dashboard distinguishes single-model alternatives from the recommended strategy. POST /api/reports requires explicit publication and recomputes the estimate. A server-generated random token identifies an allowlisted snapshot. Optional contact details occupy a separate table. Delivery follows the database transaction, so rejection leaves a working URL. GET /r/{token} and its card.png child read the snapshot. Treat the URL as a bearer link.

## Why this stack

React and TypeScript suit an editable multi-row form with an asynchronous review step. Vite keeps the browser build independent from the API. FastAPI exposes the same schemas to Swagger and Python tests. SQLite simplifies local setup. PostgreSQL preserves reports and guard state across web service restarts. A static frontend and a separate API allow independent deployment at the cost of an explicit CORS configuration.

## Failure boundaries

Per-client rolling minute limits are 5 intake, 3 publish, 30 compare, 30 optimize and 60 calculate requests. Exceeding one returns 429 with Retry-After. Client identity defaults to the immediate peer. Proxy users can share a bucket. Only enable TRUST_RENDER_EDGE after verifying that the edge overwrites the incoming client header and origins cannot be bypassed. See [guard operations](backend/POSTGRES.md).

A PostgreSQL advisory transaction lock protects each guard. Budget admission reserves $0.50 before the outbound call. The ceiling is $5 per rolling day across clients sharing that database. Usage is rounded up in microdollars. Unknown usage retains the reservation. A missing key or exhausted budget leaves manual entry available. A guard storage failure can return 503. The estimate assumes configured prices and a dedicated key. Other clients using the key bypass this ledger.

Gemini receives at most 4,096 output tokens with a 30-second HTTPX timeout and no transport retries. This is a per-operation timeout. The browser aborts after 45 seconds. Email has an eight-second timeout. No transaction stays open during a provider request.

## At 10,000 reports per day

Ten thousand writes per day average about 0.12 per second. A shared launch link can cause much larger read bursts. Measure p95 latency, database lock waits, failed email attempts and cold starts before splitting services. Cache immutable preview images by token with an invalidation path for deletion. Use a bounded database pool. Move email to a transactional outbox with idempotent retries so a provider outage cannot hold up publication. Partition rate-limit contention by client and route while retaining a single atomic budget check. Define retention windows for public snapshots and shorter ones for contact data. Exercise expiry, concurrent reservations and retries under burst load before increasing limits.

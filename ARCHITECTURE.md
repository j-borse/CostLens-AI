# CostLens AI - Architecture

## Architectural Approach

CostLens AI uses a modular client-server architecture
that separates the user interface, deterministic cost
calculations, AI-assisted workload intake, and data storage.

## System Diagram

```mermaid
flowchart TD
    A[React Frontend] --> B[FastAPI Backend]
    B --> C[AI Intake Service - Planned]
    B --> D[Cost Engine - Planned]
    D --> E[Pricing Catalog - Planned]
    D --> F[Model Quality Tiers - Planned]
    B --> G[Report Service - Planned]
    G --> H[PostgreSQL - Planned]
    G --> I[Email Service - Planned]
```

## Technology Decisions

### React and TypeScript

Selected for reusable UI components, type safety,
and interactive workload analysis.

### FastAPI and Python 3.14

Selected for typed API development, schema validation,
automatic API documentation, and deterministic calculations.

### Vite 7

Selected after encountering native binding compatibility
issues with the newer Vite version on Windows.

### Rollup WebAssembly

Used as an alternative to the native Rollup binary,
which was blocked by Windows Application Control.

### Separation of AI and Calculations

The LLM will only extract structured workload information.
All cost calculations and recommendations will be
performed using deterministic programming logic.

## Current Implementation

- Frontend application
- FastAPI backend
- API health endpoint
- Frontend-backend communication
- Automated API tests

## Planned Implementation

- Model pricing catalog
- Deterministic cost engine
- AI workload extraction
- Optimization recommendations
- Persistent reports
- Lead capture
- Public report sharing
- API abuse protection

## Deterministic Optimization Engine

The backend separates cost calculations from model
recommendations and pricing data.

### Optimization Pipeline

1. Validate workload input.
2. Resolve model pricing from the model catalog.
3. Calculate baseline monthly and annual costs.
4. Identify alternatives using task-specific quality tiers.
5. Evaluate model switching.
6. Evaluate eligible caching and batch discounts.
7. Evaluate smart routing strategies.
8. Compare independent optimization strategies.
9. Select the lowest estimated eligible cost.
10. Generate recommendations and savings breakdowns.

### Core Modules

| Module | Responsibility |
| --- | --- |
| calculator.py | Baseline cost calculation |
| quality.py | Task-specific quality evaluation |
| optimizer.py | Alternative model selection |
| discounts.py | Cache and batch savings calculation |
| routing.py | Smart routing simulation |
| combined_optimizer.py | Compare optimization strategies |

### Financial Calculation Policy

Decimal arithmetic is used for monetary calculations.
Intermediate values retain precision where needed.
Annual monetary results in the combined optimizer are
rounded to two decimal places.

Cache and batch savings are calculated on separate
request groups to prevent overlapping discounts.

Model switching and smart routing are evaluated as
independent strategies.

The hypothetical Meterline discount is calculated
separately and excluded from achievable provider savings.

### Recommendation Policy

Model quality tiers are heuristic eligibility estimates,
not measured accuracy guarantees.

Real workload testing is required before migration.

## AI Intake Architecture

Natural-language descriptions are processed through
the following pipeline:

1. Validate the user description.
2. Enforce endpoint rate limits.
3. Reserve AI usage budget.
4. Send a structured extraction request to Gemini.
5. Parse the generated JSON.
6. Validate extracted fields using Pydantic.
7. Verify model identifiers against the catalog.
8. Record estimated token usage.
9. Return editable workload information.
10. Require user confirmation before optimization.

### Architectural Decisions

The AI model is responsible for information extraction.
Cost calculations remain deterministic and independent
of generated AI responses.

A simplified JSON schema is supplied to Gemini.
Strict validation remains within the Python backend.

### Storage and Abuse Protection

SQLite is used for persistent AI usage accounting
and per-IP request rate limiting.

Database transactions prevent concurrent requests
from independently consuming the same available budget.

Requests with unknown AI usage retain their conservative
reservation amount.

### Deployment Limitations

The current SQLite configuration targets single-host
deployment with persistent storage.

Distributed deployment requires shared atomic storage
and appropriate trusted proxy configuration.

## Report Generation and Delivery

The reporting layer uses the existing deterministic
optimization engine to calculate costs before saving
a report.

### Report Workflow

1. The frontend submits confirmed workloads.
2. The backend validates workload information.
3. The optimization engine recalculates costs.
4. A unique report token is generated.
5. An anonymized report snapshot is stored.
6. Optional contact information is stored separately.
7. The report URL is returned to the frontend.
8. Resend handles optional email delivery.

### Storage Design

The application uses two database tables.

| Table | Responsibility |
|-------|----------------|
| costlens_reports | Report snapshots and access tokens |
| costlens_leads | Contact details and user intent |

SQLite supports local development. PostgreSQL is selected
when a database connection URL is configured.

The PostgreSQL driver is loaded conditionally to avoid
unnecessary native dependency failures during local use.

### Reporting Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | /api/compare | Compare optimization strategies |
| POST | /api/reports | Create a report |
| GET | /r/{token} | Retrieve a public report |
| GET | /r/{token}/card.png | Generate a social preview |

### Security and Privacy

- Random report access tokens
- Server-side cost recalculation
- Separate contact information storage
- Rate limiting on report creation
- Environment-based credential management
- Public reports exclude personal contact information

### Current Limitations

Report links require a publicly accessible backend for
cross-device access. Production PostgreSQL connectivity
and public deployment require separate verification.
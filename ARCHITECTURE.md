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
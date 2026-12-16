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
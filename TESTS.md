# CostLens AI - Testing Documentation

## Backend Automated Tests

| File | Test | Purpose |
|---|---|---|
| backend/tests/test_health.py | test_health_check | Verify API health |
| backend/tests/test_health.py | test_root_endpoint | Verify application response |
| backend/tests/test_health.py | test_invalid_endpoint | Verify HTTP 404 handling |

## Running Backend Tests

    cd backend
    venv\Scripts\activate
    python -m pytest -v

## Initial Backend Test Result

- Total tests: 3
- Passed: 3
- Failed: 0
- Warnings: 1

The current warning concerns the deprecated httpx
integration in Starlette TestClient. It does not
prevent the tests from passing.

## Frontend Quality Checks

    cd frontend
    npm run lint
    npx tsc -b
    npm run build

## Initial Frontend Results

- ESLint: Passed
- TypeScript: Passed
- Production build: Passed

## Planned Automated Tests

- Baseline monthly cost calculation
- Model quality requirement validation
- Model recommendation logic
- Prompt caching calculation
- Batch discount calculation
- Routing savings calculation
- Prevention of double-counted savings
- Valid LLM output validation
- Invalid LLM output validation
- AI intake failure handling

## Day 2 - Backend Optimization Tests

Date: 2026-12-17

| Test Module | Passed |
| --- | ---: |
| test_health.py | 3 |
| test_models.py | 5 |
| test_cost_engine.py | 9 |
| test_optimization_api.py | 5 |
| test_quality.py | 7 |
| test_recommendations.py | 5 |
| test_discounts.py | 7 |
| test_discount_engine.py | 11 |
| test_routing.py | 9 |
| test_combined_optimizer.py | 12 |
| test_optimize_api.py | 10 |
| Total | 83 |

### Test Execution

Command: python -m pytest -v

Result: 83 passed, 1 warning in 1.00s

Environment:
- Windows
- Python 3.14.6
- pytest 9.2.0

### Important Test Coverage

- Baseline monthly and annual cost accuracy.
- Multiple workload calculations.
- Invalid model and provider handling.
- Quality requirement enforcement.
- Caching and batch discount eligibility.
- Cache and batch double-counting prevention.
- Smart routing request distribution.
- Combined optimization strategy selection.
- Annual savings rounding.
- Hypothetical Meterline discount isolation.
- API request and response validation.

### Known Warning

Starlette emits a deprecation warning related to
httpx usage in TestClient.

This warning does not currently prevent test execution.
Dependency compatibility will be reviewed before release.

## Day 3 - AI Integration and Abuse Protection

Date: 2026-12-18

| Test Module | Passed |
| --- | ---: |
| Existing Day 2 tests | 83 |
| AI intake validation | 8 |
| AI usage budget | 10 |
| AI intake API | 10 |
| Request rate limiting | 9 |
| Total | 120 |

### Automated Test Results

Command: python -m pytest -v

- Passed: 120
- Failed: 0
- Warnings: 0
- Execution time: 4.88 seconds

### Dependency Verification

Command: python -m pip check

Result: No broken requirements found.

### Manual Integration Testing

- Live Gemini workload extraction.
- AI-inferred field identification.
- Editable workload review.
- Single workload optimization.
- Multiple workload optimization.
- Workload addition and removal.
- Combined savings calculation.
- Frontend and backend integration.

### Multiple Workload Test Case

Baseline monthly cost: $1,550.00
Estimated optimized monthly cost: $72.15
Estimated monthly savings: $1,477.85
Estimated annual savings: $17,734.24
Estimated reduction: 95.35%

These values represent a simulated workload using
the current pricing catalog and optimization assumptions.

## Day 4 — Reporting and Integration Tests

### Automated Test Coverage

Added 10 reporting tests covering:

- Model comparison and quality tiers
- Report creation
- Private contact data exclusion
- Dynamic PNG preview generation
- Invalid report tokens
- Unique report links
- Explicit publishing consent
- Invalid email rejection
- Client-supplied total rejection
- Rate limiting and transactional email integration

### Local Verification Results

| Check | Result |
|-------|--------|
| Backend automated tests | 130 passed |
| Python dependency check | Passed |
| ESLint | Passed |
| TypeScript compilation | Passed |
| Frontend production build | Passed |

### Manual Verification

- Generated and retrieved shareable reports.
- Opened reports in an incognito browser.
- Verified dynamic 1200 x 630 preview generation.
- Confirmed SQLite report and lead storage.
- Verified email delivery through Resend.
- Verified report fallback when email was disabled.

### Remaining Verification

- Production PostgreSQL connectivity
- Public report access across devices
- Mobile HTML email rendering
- Production deployment smoke testing
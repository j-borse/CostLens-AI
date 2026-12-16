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
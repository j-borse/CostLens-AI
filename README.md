# CostLens AI

CostLens AI is a free LLM cost optimization tool designed
to help developers and technical founders understand their
AI API expenses and identify potential savings.

## Problem Statement

Organizations often overspend on LLM APIs by using expensive
models for simple tasks, overlooking pricing discounts,
and lacking visibility into cost-quality trade-offs.

## Our Approach

CostLens AI focuses on transparent cost calculations,
evidence-based model recommendations, and practical
optimization strategies.

## Project Objectives

- Analyze multiple LLM workloads.
- Calculate current API expenditure.
- Identify suitable lower-cost models.
- Evaluate caching, batching, and routing opportunities.
- Provide transparent and actionable recommendations.

## Technology Stack

### Frontend
- React
- TypeScript
- Vite 7
- Tailwind CSS
- Axios
- Recharts
- Zod

### Backend
- Python 3.14
- FastAPI
- Pydantic
- Uvicorn

### Testing
- Pytest
- ESLint
- TypeScript compiler

## Local Development

### Frontend

    cd frontend
    npm ci
    npm run dev

### Backend

    cd backend
    py -3.14 -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    python -m uvicorn main:app --reload --port 8000

## Development URLs

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Project Status

Under active development.

## Cost Optimization Engine

CostLens AI evaluates multiple AI workloads and calculates
their estimated monthly and annual costs.

### Implemented Features

- Catalog of 18 AI models.
- Multi-provider pricing comparison.
- Multi-workload cost calculation.
- Task-specific quality filtering.
- Model switching recommendations.
- Prompt caching savings estimation.
- Batch processing savings estimation.
- Smart routing simulation.
- Combined optimization strategy selection.
- Prevention of overlapping discount calculations.
- Top three optimization options per workload.
- Hypothetical Meterline committed-spend scenario.

### API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /api/models | Retrieve available models |
| GET | /api/models/{model_id} | Retrieve model details |
| POST | /api/calculate | Calculate baseline costs |
| POST | /api/optimize | Generate optimization recommendations |

### Example Optimization

Using the current catalog and a sample classification workload:

- Baseline monthly cost: $900.00
- Estimated optimized monthly cost: $35.17
- Estimated monthly savings: $864.83
- Estimated annual savings: $10,377.94
- Estimated cost reduction: 96.09%

These results are illustrative estimates based on catalog
pricing, workload assumptions, and heuristic quality tiers.

### Current Limitations

- Model recommendations require real workload validation.
- Smart routing uses an assumed 30% eligible request share.
- Caching estimates assume a 70% cache-hit rate.
- Provider pricing and discount conditions require ongoing review.
- Some provider discounts are excluded due to insufficient evidence.
- DeepSeek-developed models include a third-party hosted model.
- Meterline is a hypothetical scenario, not a commercial offering.

## AI-Powered Workload Intake

CostLens AI supports natural-language workload descriptions
using the Gemini API.

Users can describe their AI usage, review extracted values,
correct missing information, and generate cost optimization
recommendations.

### Features

- Structured JSON extraction using Gemini.
- Editable AI-inferred workload fields.
- Model catalog validation.
- Manual workload entry and fallback.
- Multiple workload management.
- Interactive cost comparison dashboard.
- Individual and combined savings breakdowns.

### AI Configuration

Create a backend/.env file with the following variables:

GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
AI_DAILY_BUDGET_USD=5.00

Never commit API credentials to version control.

### API Abuse Protection

| Endpoint | Rate limit per IP |
| --- | --- |
| POST /api/intake | 5 requests/minute |
| POST /api/optimize | 30 requests/minute |
| POST /api/calculate | 60 requests/minute |

AI usage is tracked using a persistent SQLite database
with a rolling 24-hour application budget limit of $5.

Manual entry remains available when AI extraction fails
or the AI usage budget is exhausted.

## Optimization Dashboard

- Monthly and annual cost comparison
- Workload-level savings breakdown
- Model switching, caching, batching and routing analysis
- Light and dark themes
- Printable cost reports
- Multiple workload support

## Shareable Reports

Users can generate unique report links containing estimated
costs, savings, workload volumes and model recommendations.

Public reports exclude workload names, email addresses,
company names and other contact information.

Anyone with the generated URL can access the report.

## Email Delivery

CostLens AI integrates with Resend for transactional email
delivery. Emails include an HTML savings summary and a
link to the generated report.

Manual report sharing remains available when email
delivery is unavailable.

## Storage

- SQLite for local development
- PostgreSQL support for production deployment
- Separate storage for reports and contact information

## Additional Environment Variables

| Variable | Purpose |
|----------|---------|
| DATABASE_URL | PostgreSQL connection string |
| RESEND_API_KEY | Transactional email authentication |
| REPORT_FROM | Sender email address |
| PUBLIC_API_URL | Public backend URL |
| FRONTEND_URL | Frontend origin |

Never commit real API keys or database credentials.
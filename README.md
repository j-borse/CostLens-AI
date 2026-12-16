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
from fastapi import FastAPI
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

from app.api.models import router as models_router
from app.api.optimization import router as optimization_router
from app.api.intake import router as intake_router
from app.core.rate_limit import rate_limit
from app.api.reports import router as reports_router
from app.services.report_store import origin

load_dotenv()

app = FastAPI(
    title="CostLens AI API",
    description="LLM Cost Optimization and Decision Support API",
    version="0.1.0",
)

app.middleware("http")(rate_limit)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin("FRONTEND_URL", "http://localhost:5173")],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
    expose_headers=["Retry-After"],
)

app.include_router(models_router)
app.include_router(optimization_router)
app.include_router(intake_router)
app.include_router(reports_router)


@app.get("/")
def home():
    return {
        "application": "CostLens AI",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}

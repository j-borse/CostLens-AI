from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.models import router as models_router
from app.api.optimization import router as optimization_router


app = FastAPI(
    title="CostLens AI API",
    description="LLM Cost Optimization and Decision Support API",
    version="0.1.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)

app.include_router(models_router)
app.include_router(optimization_router)

@app.get("/")
def home():
    return {
        "application": "CostLens AI",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy"
    }
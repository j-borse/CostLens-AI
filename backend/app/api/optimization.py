from fastapi import APIRouter, HTTPException

from app.schemas.workload import WorkloadRequest
from app.schemas.result import TotalCostResult
from app.engine.combined_optimizer import optimize_workloads
from app.schemas.optimization import OptimizationResult

from app.engine.calculator import calculate_total_cost


router = APIRouter(
    prefix="/api",
    tags=["Cost Optimization"]
)


@router.post(
    "/calculate",
    response_model=TotalCostResult
)
def calculate_cost(request: WorkloadRequest):

    try:

        return calculate_total_cost(
            request.workloads
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

@router.post(
    "/optimize",
    response_model=OptimizationResult,
    summary="Optimize AI workload costs",
)
def optimize_cost(request: WorkloadRequest):

    try:
        return optimize_workloads(request.workloads)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc
import logging
import sqlite3

from fastapi import APIRouter, HTTPException

from app.schemas.intake import (
    IntakeRequest,
    IntakeResponse,
)

from app.services.gemini_service import (
    extract_workloads,
    GeminiServiceError,
)

from app.services.ai_budget import BudgetExceededError


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api",
    tags=["AI Workload Intake"],
)


def manual_fallback(message: str) -> IntakeResponse:

    return IntakeResponse(
        workloads=[],
        ready_for_calculation=False,
        requires_user_review=True,
        manual_fallback_available=True,
        message=message,
    )


@router.post(
    "/intake",
    response_model=IntakeResponse,
    summary="Extract AI workloads from natural language",
)
def intake_workload(
    request: IntakeRequest,
) -> IntakeResponse:

    description = request.description.strip()

    if len(description) < 10:

        raise HTTPException(
            status_code=422,
            detail="Please provide a valid workload description.",
        )

    try:

        result = extract_workloads(description)

        if not result.workloads:

            return manual_fallback(
                "No workload could be identified. "
                "Enter your workload manually."
            )

        return result

    except BudgetExceededError:

        logger.warning("AI budget limit reached.")

        return manual_fallback(
            "AI intake has reached its daily usage limit. "
            "You can continue with manual entry."
        )

    except GeminiServiceError:

        logger.warning("AI extraction failed.")

        return manual_fallback(
            "AI extraction is temporarily unavailable. "
            "Please enter your workload manually."
        )

    except (sqlite3.Error, OSError, RuntimeError):

        logger.error("AI budget storage unavailable.")

        return manual_fallback(
            "AI intake is temporarily unavailable. "
            "Manual entry is available."
        )

import json

import httpx

from app.core.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    AI_DAILY_BUDGET_USD,
    AI_REQUEST_TIMEOUT,
    AI_MAX_OUTPUT_TOKENS,
)

from app.core.prompts import build_intake_prompt
from app.schemas.gemini_schema import GEMINI_INTAKE_SCHEMA

from app.schemas.intake import (
    IntakeRequest,
    IntakeResponse,
)
from app.services.ai_budget import (
    AIBudget,
    REQUEST_RESERVATION,
)

from app.services.ai_usage import (
    calculate_usage_micro_usd,
    SUPPORTED_MODEL,
)

from app.services.intake_validator import validate_intake


class GeminiServiceError(Exception):
    pass


def extract_workloads(
    description: str,
) -> IntakeResponse:

    request = IntakeRequest(
        description=description.strip()
    )

    if not GEMINI_API_KEY:
        raise GeminiServiceError(
            "Gemini API key is not configured."
        )

    if GEMINI_MODEL != SUPPORTED_MODEL:
        raise GeminiServiceError(
            "Model pricing is not configured."
        )

    budget = AIBudget(
        daily_limit_usd=AI_DAILY_BUDGET_USD
    )

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{GEMINI_MODEL}:generateContent"
    )

    headers = {
        "x-goog-api-key": GEMINI_API_KEY,
        "Content-Type": "application/json",
    }

    payload = {
        "systemInstruction": {
            "parts": [
                {
                    "text": build_intake_prompt()
                }
            ]
        },
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": request.description
                    }
                ],
            }
        ],
       "generationConfig": {
            "maxOutputTokens": AI_MAX_OUTPUT_TOKENS,
            "responseMimeType": "application/json",
            "responseJsonSchema": GEMINI_INTAKE_SCHEMA,
        },
    }

    # Reserve budget before sending a live request.
    reservation_id = budget.reserve()

    charge = None

    try:

        with httpx.Client(
            timeout=AI_REQUEST_TIMEOUT,
            transport=httpx.HTTPTransport(
                retries=0
            ),
            follow_redirects=False,
        ) as client:

            response = client.post(
                url,
                headers=headers,
                json=payload,
            )

        if response.status_code != 200:

            try:
                
                error_data = response.json().get("error", {})

                error_message = str(
                    error_data.get("message", "Unknown error")
                ).replace(GEMINI_API_KEY, "[REDACTED]")

                error_status = error_data.get(
                    "status", "UNKNOWN"
                )

            except (ValueError, AttributeError):

                error_message = "Invalid error response"
                error_status = "UNKNOWN"

            raise GeminiServiceError(
                f"HTTP {response.status_code} | "
                f"{error_status} | "
                f"{error_message[:500]}"
           )

        data = response.json()

        if not isinstance(data, dict):
            raise GeminiServiceError(
                "Invalid Gemini response."
            )

        usage = data.get("usageMetadata")

        charge = calculate_usage_micro_usd(
            usage
        )

        if (
            charge is not None
            and charge > REQUEST_RESERVATION
        ):

            charge = None

            raise GeminiServiceError(
                "Unexpected AI usage detected."
            )

        candidates = data.get("candidates") or []

        if not candidates:
            raise GeminiServiceError(
                "Gemini returned no candidates."
            )

        candidate = candidates[0]

        if candidate.get("finishReason") != "STOP":

            raise GeminiServiceError(
                "Gemini response was incomplete."
            )

        parts = candidate.get(
            "content", {}
        ).get("parts", [])

        text = "".join(
            part.get("text", "")
            for part in parts
            if not part.get("thought", False)
        )

        if not text.strip():
            raise GeminiServiceError(
                "Gemini returned empty content."
            )

        extracted = json.loads(text)

        return validate_intake(extracted)

    except httpx.TimeoutException as exc:

        raise GeminiServiceError(
            "Gemini request timed out."
        ) from exc

    except httpx.HTTPError as exc:

        raise GeminiServiceError(
            "Unable to connect to Gemini."
        ) from exc

    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
    ) as exc:

        raise GeminiServiceError(
            "AI response failed validation."
        ) from exc

    finally:

        # Never release an unknown charge as zero.
        budget.settle(
            reservation_id,
            charged_micro_usd=charge,
        )
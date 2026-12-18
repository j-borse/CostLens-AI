from pydantic import ValidationError

from app.schemas.intake import (
    IntakeExtraction,
    IntakeIssue,
    IntakeResponse,
    WorkloadReview,
)

from app.schemas.workload import Workload

from app.services.model_catalog import get_model_by_id


REQUIRED_FIELDS = (
    "name",
    "provider",
    "model_id",
    "monthly_requests",
    "input_tokens",
    "output_tokens",
    "task_type",
    "quality_requirement",
    "repeated_prefix_percentage",
    "batch_eligible_percentage",
)


def validate_intake(
    raw_output: dict,
) -> IntakeResponse:

    extraction = IntakeExtraction.model_validate(
        raw_output
    )

    reviews: list[WorkloadReview] = []

    for draft in extraction.workloads:

        missing_fields = []
        issues: list[IntakeIssue] = []

        for field in REQUIRED_FIELDS:

            value = getattr(draft, field)

            if value is None:
                missing_fields.append(field)

            elif isinstance(value, str) and not value.strip():
                missing_fields.append(field)

        # Verify model against the trusted catalog
        if draft.model_id and draft.model_id.strip():

            model = get_model_by_id(
                draft.model_id
            )

            if model is None:

                issues.append(
                    IntakeIssue(
                        field="model_id",
                        message=(
                            "Model is not available "
                            "in the supported catalog."
                        ),
                    )
                )

            elif (
                draft.provider
                and model.provider != draft.provider
            ):

                issues.append(
                    IntakeIssue(
                        field="provider",
                        message=(
                            "Provider does not match "
                            "the selected model."
                        ),
                    )
                )

        # Validate against the existing cost engine schema
        if not missing_fields and not issues:

            try:

                Workload.model_validate(
                    draft.model_dump(
                        exclude={"inferred_fields"}
                    )
                )

            except ValidationError as exc:

                for error in exc.errors():

                    issues.append(
                        IntakeIssue(
                            field=".".join(
                                str(part)
                                for part in error["loc"]
                            ),
                            message=error["msg"],
                        )
                    )

        is_complete = (
            not missing_fields
            and not issues
        )

        reviews.append(
            WorkloadReview(
                workload=draft,
                missing_fields=missing_fields,
                issues=issues,
                is_complete=is_complete,
            )
        )

    ready = bool(reviews) and all(
        review.is_complete
        for review in reviews
    )

    return IntakeResponse(
        workloads=reviews,
        ready_for_calculation=ready,
        requires_user_review=True,
        manual_fallback_available=True,
        message=(
            "Review and confirm the extracted workloads."
            if ready
            else
            "Complete or correct the missing and invalid fields."
        ),
    )
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.schemas.workload import (
    TaskType,
    QualityRequirement,
)


IntakeField = Literal[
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
]


class IntakeRequest(BaseModel):

    description: str = Field(
        min_length=10,
        max_length=6000,
    )


class DraftWorkload(BaseModel):

    model_config = ConfigDict(extra="forbid")

    name: str | None
    provider: str | None
    model_id: str | None

    monthly_requests: StrictInt | None = Field(
        gt=0,
        le=1_000_000_000,
    )

    input_tokens: StrictInt | None = Field(
        gt=0,
        le=100_000,
    )

    output_tokens: StrictInt | None = Field(
        ge=0,
        le=100_000,
    )

    task_type: TaskType | None

    quality_requirement: QualityRequirement | None

    repeated_prefix_percentage: float | None = Field(
        ge=0,
        le=100,
        allow_inf_nan=False,
    )

    batch_eligible_percentage: float | None = Field(
        ge=0,
        le=100,
        allow_inf_nan=False,
    )

    inferred_fields: list[IntakeField]


class IntakeExtraction(BaseModel):

    model_config = ConfigDict(extra="forbid")

    workloads: list[DraftWorkload] = Field(
        max_length=50,
    )


class IntakeIssue(BaseModel):

    field: str
    message: str


class WorkloadReview(BaseModel):

    workload: DraftWorkload

    missing_fields: list[str]

    issues: list[IntakeIssue]

    is_complete: bool


class IntakeResponse(BaseModel):

    workloads: list[WorkloadReview]

    ready_for_calculation: bool = False

    requires_user_review: bool = True

    manual_fallback_available: bool = True

    message: str
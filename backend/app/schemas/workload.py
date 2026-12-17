from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field, StrictInt, ConfigDict


class TaskType(str, Enum):

    CHAT = "chat"
    CLASSIFICATION_EXTRACTION = "classification_extraction"
    SUMMARIZATION = "summarization"
    CODE_GENERATION = "code_generation"
    RAG_QA = "rag_qa"
    AGENTIC_MULTI_STEP = "agentic_multi_step"


class QualityRequirement(str, Enum):

    FRONTIER = "must_stay_frontier"
    BALANCED = "good_enough_is_fine"
    ECONOMY = "cheapest_that_works"


class Workload(BaseModel):

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        min_length=1,
        max_length=100
    )

    provider: str = Field(
        min_length=1,
        max_length=100
    )

    model_id: str = Field(
        min_length=1,
        max_length=150
    )

    monthly_requests: StrictInt = Field(
        gt=0,
        le=1_000_000_000
    )

    input_tokens: StrictInt = Field(
        gt=0,
        le=100_000
    )

    output_tokens: StrictInt = Field(
        ge=0,
        le=100_000
    )

    task_type: TaskType

    quality_requirement: QualityRequirement

    repeated_prefix_percentage: Decimal = Field(
        default=Decimal("0"),
        ge=0,
        le=100,
        allow_inf_nan=False
    )

    batch_eligible_percentage: Decimal = Field(
        default=Decimal("0"),
        ge=0,
        le=100,
        allow_inf_nan=False
    )


class WorkloadRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    workloads: list[Workload] = Field(
        min_length=1,
        max_length=50
    )
import json

from pathlib import Path
from functools import lru_cache

from app.schemas.workload import (
    TaskType,
    QualityRequirement,
)


QUALITY_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "model_tiers.json"
)


@lru_cache(maxsize=1)
def load_quality_data():

    with QUALITY_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    tasks = data["task_order"]

    if set(tasks) != {task.value for task in TaskType}:
        raise ValueError("Invalid quality task configuration")

    if len(tasks) != len(TaskType):
        raise ValueError("Duplicate quality task entries")

    for model_id, tiers in data["tiers"].items():

        if len(tiers) != len(tasks):
            raise ValueError(
                f"Invalid quality tiers for {model_id}"
            )

        if any(
            type(tier) is not int or tier not in (0, 1, 2, 3)
            for tier in tiers
        ):
            raise ValueError(
                f"Invalid quality value for {model_id}"
            )

    return data


def get_quality_tier(
    model_id: str,
    task_type: TaskType
) -> int:

    data = load_quality_data()

    tiers = data["tiers"].get(model_id)

    if tiers is None:
        return 0

    task_index = data["task_order"].index(
        task_type.value
    )

    return tiers[task_index]


def get_required_tier(
    requirement: QualityRequirement
) -> int:

    requirements = {
        QualityRequirement.FRONTIER: 3,
        QualityRequirement.BALANCED: 2,
        QualityRequirement.ECONOMY: 1,
    }

    return requirements[requirement]


def meets_quality_requirement(
    model_id: str,
    task_type: TaskType,
    requirement: QualityRequirement
) -> bool:

    actual_tier = get_quality_tier(
        model_id,
        task_type
    )

    required_tier = get_required_tier(
        requirement
    )

    return actual_tier >= required_tier
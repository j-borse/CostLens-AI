from app.schemas.workload import (
    TaskType,
    QualityRequirement,
)

from app.engine.quality import (
    get_quality_tier,
    get_required_tier,
    meets_quality_requirement,
    load_quality_data,
)

from app.services.model_catalog import get_all_models


def test_frontier_requirement():

    assert get_required_tier(
        QualityRequirement.FRONTIER
    ) == 3


def test_balanced_requirement():

    assert get_required_tier(
        QualityRequirement.BALANCED
    ) == 2


def test_frontier_model_eligible():

    assert meets_quality_requirement(
        "openai-gpt-6.3-astra",
        TaskType.CODE_GENERATION,
        QualityRequirement.FRONTIER
    )


def test_small_model_rejected_for_frontier():

    assert not meets_quality_requirement(
        "openai-gpt-6-luna",
        TaskType.CODE_GENERATION,
        QualityRequirement.FRONTIER
    )


def test_small_model_classification():

    assert get_quality_tier(
        "openai-gpt-6-luna",
        TaskType.CLASSIFICATION_EXTRACTION
    ) == 2


def test_unknown_model_has_no_quality_evidence():

    assert get_quality_tier(
        "invalid-model",
        TaskType.CHAT
    ) == 0


def test_all_models_have_quality_tiers():

    tier_data = load_quality_data()["tiers"]

    for model in get_all_models():

        assert model.id in tier_data
import json
from pathlib import Path
from functools import lru_cache

from app.schemas.model import LLMModel, ModelCatalog


CATALOG_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "models.json"
)


@lru_cache(maxsize=1)
def load_catalog() -> ModelCatalog:

    with CATALOG_PATH.open(
        mode="r",
        encoding="utf-8"
    ) as file:
        data = json.load(file)

    return ModelCatalog.model_validate(data)


def get_all_models() -> list[LLMModel]:

    catalog = load_catalog()

    return catalog.models.copy()


def get_model_by_id(model_id: str) -> LLMModel | None:

    for model in get_all_models():

        if model.id == model_id:
            return model

    return None


def get_models_by_provider(provider: str) -> list[LLMModel]:

    return [
        model
        for model in get_all_models()
        if model.provider.casefold() == provider.casefold()
    ]


def get_all_providers() -> list[str]:

    return sorted({
        model.provider
        for model in get_all_models()
    })
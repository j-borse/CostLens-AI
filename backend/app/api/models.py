from fastapi import APIRouter, HTTPException, Query

from app.schemas.model import LLMModel

from app.services.model_catalog import (
    get_all_models,
    get_model_by_id,
    get_models_by_provider,
    get_all_providers,
)


router = APIRouter(
    prefix="/api",
    tags=["Model Catalog"]
)


@router.get("/models", response_model=list[LLMModel])
def list_models(
    provider: str | None = Query(
        default=None,
        min_length=1
    )
):

    if provider is not None:
        return get_models_by_provider(provider)

    return get_all_models()


@router.get("/models/{model_id}", response_model=LLMModel)
def model_details(model_id: str):

    model = get_model_by_id(model_id)

    if model is None:
        raise HTTPException(
            status_code=404,
            detail="Model not found"
        )

    return model


@router.get("/providers", response_model=list[str])
def list_providers():

    return get_all_providers()
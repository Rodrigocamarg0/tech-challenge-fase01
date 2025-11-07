from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from api.models.ml import (
    BookFeaturesResponse,
    PredictionRequest,
    PredictionResponse,
    TrainingDataResponse,
)
from api.dependencies import get_repository
from api.services.repository import BookRepository

router = APIRouter(prefix="/api/v1/ml", tags=["ml"])


@router.get("/features", response_model=BookFeaturesResponse)
def list_features(repo: BookRepository = Depends(get_repository)) -> BookFeaturesResponse:
    items = repo.ml_features()
    return BookFeaturesResponse(items=items, total=len(items))


@router.get("/training-data", response_model=TrainingDataResponse)
def training_data(
    repo: BookRepository = Depends(get_repository),
) -> TrainingDataResponse:
    items = repo.training_dataset()
    return TrainingDataResponse(items=items, total=len(items))


@router.post("/predictions", response_model=PredictionResponse)
def receive_predictions(
    payload: PredictionRequest,
    repo: BookRepository = Depends(get_repository),
) -> PredictionResponse:
    valid_ids = {book.id for book in repo.list_books()}
    accepted = []
    for item in payload.predictions:
        if item.book_id not in valid_ids:
            raise HTTPException(status_code=404, detail=f"Book {item.book_id} not found")
        accepted.append(item.book_id)

    # Placeholder: here we'd persist predictions or forward to downstream systems.
    return PredictionResponse(
        model_name=payload.model_name,
        received=len(payload.predictions),
        accepted_ids=accepted,
    )

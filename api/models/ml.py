from __future__ import annotations

from pydantic import BaseModel, Field


class BookFeatures(BaseModel):
    id: int
    price_gbp: float
    rating: int
    availability_count: int = Field(..., ge=0)
    category: str


class BookFeaturesResponse(BaseModel):
    items: list[BookFeatures]
    total: int


class TrainingRecord(BaseModel):
    id: int
    features: BookFeatures
    target_rating: int


class TrainingDataResponse(BaseModel):
    items: list[TrainingRecord]
    total: int


class PredictionItem(BaseModel):
    book_id: int
    prediction: float


class PredictionRequest(BaseModel):
    model_name: str
    predictions: list[PredictionItem]


class PredictionResponse(BaseModel):
    model_name: str
    received: int
    accepted_ids: list[int]

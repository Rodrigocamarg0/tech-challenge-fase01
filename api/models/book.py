from __future__ import annotations

from pydantic import BaseModel, Field, HttpUrl


class Book(BaseModel):
    id: int = Field(..., ge=1)
    title: str
    price_gbp: float
    rating: int = Field(..., ge=0, le=5)
    availability: str
    category: str
    detail_page: HttpUrl
    image_url: HttpUrl


class BookListResponse(BaseModel):
    items: list[Book]
    total: int


class CategorySummary(BaseModel):
    name: str
    book_count: int


class OverviewStats(BaseModel):
    total_books: int
    average_price: float
    rating_distribution: dict[int, int]


class CategoryStats(BaseModel):
    category: str
    book_count: int
    average_price: float
    average_rating: float


class CategoryStatsResponse(BaseModel):
    items: list[CategoryStats]


class HealthStatus(BaseModel):
    status: str
    books_loaded: int
    source_path: str

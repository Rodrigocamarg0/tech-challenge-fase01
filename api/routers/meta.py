from __future__ import annotations

from fastapi import APIRouter, Depends

from api.models.book import (
    CategoryStatsResponse,
    CategorySummary,
    HealthStatus,
    OverviewStats,
)
from api.services.repository import BookRepository
from api.dependencies import get_repository

router = APIRouter(prefix="/api/v1", tags=["meta"])


@router.get("/categories", response_model=list[CategorySummary])
def list_categories(repo: BookRepository = Depends(get_repository)) -> list[CategorySummary]:
    return repo.list_categories()


@router.get("/health", response_model=HealthStatus, tags=["health"])
def health(repo: BookRepository = Depends(get_repository)) -> HealthStatus:
    return HealthStatus(
        status="ok",
        books_loaded=len(repo.list_books()),
        source_path=str(repo.source_path),
    )


@router.get("/stats/overview", response_model=OverviewStats, tags=["stats"])
def stats_overview(repo: BookRepository = Depends(get_repository)) -> OverviewStats:
    return repo.overview_stats()


@router.get("/stats/categories", response_model=CategoryStatsResponse, tags=["stats"])
def stats_by_category(
    repo: BookRepository = Depends(get_repository),
) -> CategoryStatsResponse:
    return CategoryStatsResponse(items=repo.category_stats())

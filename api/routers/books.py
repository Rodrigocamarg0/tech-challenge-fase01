from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from api.models.book import Book, BookListResponse
from api.services.repository import BookRepository
from api.dependencies import get_repository

router = APIRouter(prefix="/api/v1/books", tags=["books"])


@router.get("", response_model=BookListResponse)
def list_books(repo: BookRepository = Depends(get_repository)) -> BookListResponse:
    items = repo.list_books()
    return BookListResponse(items=items, total=len(items))


@router.get("/search", response_model=BookListResponse)
def search_books(
    title: str | None = Query(default=None, description="Title substring filter"),
    category: str | None = Query(
        default=None, description="Exact category match (case-insensitive)"
    ),
    repo: BookRepository = Depends(get_repository),
) -> BookListResponse:
    items = repo.search_books(title=title, category=category)
    return BookListResponse(items=items, total=len(items))


@router.get("/top-rated", response_model=BookListResponse)
def top_rated_books(
    limit: int = Query(default=10, ge=1, le=100),
    repo: BookRepository = Depends(get_repository),
) -> BookListResponse:
    items = repo.top_rated(limit=limit)
    return BookListResponse(items=items, total=len(items))


@router.get("/price-range", response_model=BookListResponse)
def books_in_price_range(
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    repo: BookRepository = Depends(get_repository),
) -> BookListResponse:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=422, detail="min_price cannot exceed max_price")
    items = repo.price_range(minimum=min_price, maximum=max_price)
    return BookListResponse(items=items, total=len(items))


@router.get("/{book_id}", response_model=Book)
def get_book(book_id: int, repo: BookRepository = Depends(get_repository)) -> Book:
    book = repo.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

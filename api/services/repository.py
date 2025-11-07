from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence
import re

from api.models.book import (
    Book,
    CategoryStats,
    CategorySummary,
    OverviewStats,
)
from api.models.ml import BookFeatures, TrainingRecord


@dataclass
class BookRepository:
    source_path: Path

    def __post_init__(self) -> None:
        self._books: list[Book] = list(self._load_books())

    def _load_books(self) -> Iterable[Book]:
        with self.source_path.open("r", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for idx, row in enumerate(reader, start=1):
                yield Book(
                    id=idx,
                    title=row["title"],
                    price_gbp=float(row["price_gbp"]),
                    rating=int(row["rating"]),
                    availability=row["availability"],
                    category=row["category"],
                    detail_page=row["detail_page"],
                    image_url=row["image_url"],
                )

    # Core queries -----------------------------------------------------------------
    def list_books(self) -> Sequence[Book]:
        return self._books

    def get_book(self, book_id: int) -> Book | None:
        if book_id < 1 or book_id > len(self._books):
            return None
        return self._books[book_id - 1]

    def search_books(
        self,
        title: str | None = None,
        category: str | None = None,
    ) -> list[Book]:
        results = self._books
        if title:
            needle = title.lower()
            results = [book for book in results if needle in book.title.lower()]
        if category:
            needle = category.lower()
            results = [book for book in results if book.category.lower() == needle]
        return results

    def list_categories(self) -> list[CategorySummary]:
        counter = Counter(book.category for book in self._books)
        return [
            CategorySummary(name=category, book_count=count)
            for category, count in sorted(counter.items())
        ]

    # Insight helpers --------------------------------------------------------------
    def overview_stats(self) -> OverviewStats:
        total = len(self._books)
        avg_price = (
            sum(book.price_gbp for book in self._books) / total if total else 0.0
        )
        rating_dist = Counter(book.rating for book in self._books)
        return OverviewStats(
            total_books=total,
            average_price=round(avg_price, 2),
            rating_distribution=dict(sorted(rating_dist.items())),
        )

    def category_stats(self) -> list[CategoryStats]:
        aggregates: dict[str, dict[str, float]] = defaultdict(
            lambda: {"count": 0, "price_sum": 0.0, "rating_sum": 0.0}
        )
        for book in self._books:
            bucket = aggregates[book.category]
            bucket["count"] += 1
            bucket["price_sum"] += book.price_gbp
            bucket["rating_sum"] += book.rating

        stats: list[CategoryStats] = []
        for category, values in aggregates.items():
            count = values["count"]
            stats.append(
                CategoryStats(
                    category=category,
                    book_count=count,
                    average_price=round(values["price_sum"] / count, 2),
                    average_rating=round(values["rating_sum"] / count, 2),
                )
            )
        return sorted(stats, key=lambda s: s.category)

    def top_rated(self, limit: int = 10) -> list[Book]:
        return sorted(
            self._books,
            key=lambda book: (book.rating, -book.price_gbp),
            reverse=True,
        )[:limit]

    def price_range(self, minimum: float | None, maximum: float | None) -> list[Book]:
        results = self._books
        if minimum is not None:
            results = [book for book in results if book.price_gbp >= minimum]
        if maximum is not None:
            results = [book for book in results if book.price_gbp <= maximum]
        return results

    # ML helpers -------------------------------------------------------------------
    def _availability_count(self, availability: str) -> int:
        match = re.search(r"(\d+)", availability)
        return int(match.group(1)) if match else 0

    def ml_features(self) -> list[BookFeatures]:
        return [
            BookFeatures(
                id=book.id,
                price_gbp=book.price_gbp,
                rating=book.rating,
                availability_count=self._availability_count(book.availability),
                category=book.category,
            )
            for book in self._books
        ]

    def training_dataset(self) -> list[TrainingRecord]:
        features = self.ml_features()
        return [
            TrainingRecord(
                id=feat.id,
                features=feat,
                target_rating=feat.rating,
            )
            for feat in features
        ]

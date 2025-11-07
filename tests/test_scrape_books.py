from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest
from bs4 import BeautifulSoup

from scripts import scrape_books

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_extract_categories(monkeypatch):
    html = load_fixture("index.html")

    def fake_get_soup(session, url):
        return BeautifulSoup(html, "html.parser")

    monkeypatch.setattr(scrape_books, "get_soup", fake_get_soup)

    categories = scrape_books.extract_categories(session=None)

    assert categories == [
        ("Travel", "https://books.toscrape.com/catalogue/category/books/travel_2/index.html"),
        ("Mystery", "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"),
    ]


def test_parse_book(monkeypatch):
    html = load_fixture("book_detail.html")

    def fake_get_soup(session, url):
        return BeautifulSoup(html, "html.parser")

    monkeypatch.setattr(scrape_books, "get_soup", fake_get_soup)

    record = scrape_books.parse_book(
        session=None,
        detail_url="https://books.toscrape.com/catalogue/example-book_123/index.html",
        category="Travel",
    )

    assert record.title == "Example Book"
    assert record.price_gbp == pytest.approx(51.77)
    assert record.rating == 4
    assert record.availability == "In stock (5 available)"
    assert record.category == "Travel"
    assert record.detail_page.endswith("example-book_123/index.html")
    assert record.image_url == "https://books.toscrape.com/media/cache/ab/cd/abcd.jpg"


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("£23.88", 23.88),
        ("Â£14.00", 14.0),
        ("Price: £9.99*", 9.99),
    ],
)
def test_parse_price(raw, expected):
    assert scrape_books.parse_price(raw) == pytest.approx(expected)


def test_write_csv(tmp_path):
    records = [
        scrape_books.BookRecord(
            title="Book A",
            price_gbp=10.0,
            rating=5,
            availability="In stock",
            category="Travel",
            detail_page="https://example.com/a",
            image_url="https://example.com/a.jpg",
        ),
        scrape_books.BookRecord(
            title="Book B",
            price_gbp=7.5,
            rating=3,
            availability="Out of stock",
            category="Mystery",
            detail_page="https://example.com/b",
            image_url="https://example.com/b.jpg",
        ),
    ]

    output = tmp_path / "books.csv"
    scrape_books.write_csv(records, output)

    lines = output.read_text(encoding="utf-8").splitlines()
    assert lines[0].split(",") == list(scrape_books.BookRecord.__annotations__.keys())
    assert "Book A" in lines[1]
    assert "Book B" in lines[2]

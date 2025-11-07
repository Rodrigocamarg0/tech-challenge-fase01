#!/usr/bin/env python3
"""Scrape https://books.toscrape.com and dump structured data into CSV."""

from __future__ import annotations

import argparse
import csv
import logging
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
import re
from typing import Generator, Iterable, List
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
RATINGS_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


@dataclass
class BookRecord:
    """Normalized representation of a scraped book entry."""

    title: str
    price_gbp: float
    rating: int
    availability: str
    category: str
    detail_page: str
    image_url: str


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape Books to Scrape and export the catalogue to CSV."
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("data/raw/books.csv"),
        help="Destination CSV file.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.25,
        help="Delay in seconds between HTTP requests (default: 0.25).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional limit of books to scrape (useful for smoke tests).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose logging.",
    )
    return parser.parse_args(argv)


def get_soup(session: requests.Session, url: str) -> BeautifulSoup:
    resp = session.get(url, timeout=15)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding
    return BeautifulSoup(resp.text, "html.parser")


def extract_categories(session: requests.Session) -> List[tuple[str, str]]:
    soup = get_soup(session, BASE_URL)
    categories: List[tuple[str, str]] = []
    for anchor in soup.select("div.side_categories ul ul li a"):
        name = anchor.get_text(strip=True)
        url = urljoin(BASE_URL, anchor["href"])
        categories.append((name, url))
    return categories


def scrape_category(
    session: requests.Session,
    category_name: str,
    category_url: str,
    delay: float,
    remaining: int | None,
) -> Generator[BookRecord, None, None]:
    page_url = category_url
    while page_url:
        soup = get_soup(session, page_url)
        for article in soup.select("article.product_pod"):
            book_url = urljoin(page_url, article.find("h3").a["href"])
            yield parse_book(session, book_url, category_name)
            if remaining is not None:
                remaining -= 1
                if remaining <= 0:
                    return
            time.sleep(delay)

        next_link = soup.select_one("li.next > a")
        page_url = urljoin(page_url, next_link["href"]) if next_link else None
        if page_url:
            time.sleep(delay)


def parse_book(
    session: requests.Session,
    detail_url: str,
    category: str,
) -> BookRecord:
    soup = get_soup(session, detail_url)
    main = soup.select_one("div.product_main")
    title = main.find("h1").get_text(strip=True)
    price_text = main.select_one("p.price_color").get_text(strip=True)
    price = parse_price(price_text)

    rating_class = main.find("p", class_="star-rating")["class"]
    rating = next((RATINGS_MAP.get(cls) for cls in rating_class if cls in RATINGS_MAP), 0)

    availability = (
        soup.select_one("p.instock.availability").get_text(strip=True)
        if soup.select_one("p.instock.availability")
        else "Unknown"
    )

    image_src = soup.select_one("div.item.active img")["src"]
    image_url = urljoin(detail_url, image_src)

    return BookRecord(
        title=title,
        price_gbp=price,
        rating=rating,
        availability=availability,
        category=category,
        detail_page=detail_url,
        image_url=image_url,
    )


def write_csv(records: Iterable[BookRecord], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        fieldnames = list(BookRecord.__annotations__)
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(asdict(record))


def parse_price(price_text: str) -> float:
    cleaned = re.sub(r"[^0-9.]", "", price_text)
    if not cleaned:
        raise ValueError(f"Unable to parse price from {price_text!r}")
    return float(cleaned)


def run(argv: List[str]) -> int:
    args = parse_args(argv)
    logging.basicConfig(
        format="%(levelname)s %(message)s",
        level=logging.DEBUG if args.verbose else logging.INFO,
    )

    session = requests.Session()
    categories = extract_categories(session)
    logging.info("Discovered %d categories", len(categories))

    records: List[BookRecord] = []
    remaining = args.limit
    for name, url in categories:
        if remaining is not None and remaining <= 0:
            break
        logging.info("Scraping category %s", name)
        for record in scrape_category(session, name, url, args.delay, remaining):
            records.append(record)
            if args.limit is not None:
                remaining = args.limit - len(records)
                if remaining <= 0:
                    break
        if args.limit is not None and len(records) >= args.limit:
            break

    write_csv(records, args.output)
    logging.info("Saved %d books to %s", len(records), args.output)
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))

from __future__ import annotations

import logging
import re
from datetime import UTC, datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from market_scraper.config import settings
from market_scraper.schemas import ProductObservation

logger = logging.getLogger(__name__)

BOOKS_URL = "https://books.toscrape.com/catalogue/category/books_1/index.html"

RATING_MAP = {"One": 1.0, "Two": 2.0, "Three": 3.0, "Four": 4.0, "Five": 5.0}


def parse_books_html(html: str, base_url: str = BOOKS_URL) -> list[ProductObservation]:
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select("article.product_pod")
    captured_at = datetime.now(UTC)
    rows: list[ProductObservation] = []

    for idx, card in enumerate(cards, start=1):
        title_node = card.select_one("h3 a")
        price_node = card.select_one("p.price_color")
        availability_node = card.select_one("p.instock.availability")
        rating_node = card.select_one("p.star-rating")
        if not title_node or not price_node or not availability_node or not rating_node:
            continue

        raw_price = price_node.get_text(strip=True).replace("Â", "")
        price = _extract_numeric(raw_price)
        rating = _extract_rating(rating_node.get("class", []))
        availability_text = availability_node.get_text(" ", strip=True).lower()
        href = title_node.get("href", "")
        sku = _slugify(title_node.get("title", f"book-{idx}"))
        rows.append(
            ProductObservation(
                source_name="books_toscrape_static",
                competitor="books_toscrape",
                category="books",
                sku=sku,
                product_name=title_node.get("title", "unknown"),
                brand="unknown",
                currency="GBP",
                price=price,
                in_stock="in stock" in availability_text,
                rating=rating,
                review_count=0,
                position=idx,
                captured_at=captured_at,
                source_url=urljoin(base_url, href),
            )
        )
    return rows


@retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(settings.retry_attempts))
def fetch_books_html(url: str = BOOKS_URL) -> str:
    response = requests.get(
        url,
        timeout=settings.request_timeout_seconds,
        headers={"User-Agent": "PyPractice educational scraper"},
    )
    response.raise_for_status()
    return response.text


def scrape_static_source() -> list[ProductObservation]:
    logger.info("Scraping static source: %s", BOOKS_URL)
    html = fetch_books_html()
    data = parse_books_html(html)
    logger.info("Static scrape collected %s records", len(data))
    return data


def _extract_numeric(raw_value: str) -> float:
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", raw_value)
    return float(match.group(1)) if match else 0.0


def _extract_rating(classes: list[str]) -> float:
    for cls in classes:
        if cls in RATING_MAP:
            return RATING_MAP[cls]
    return 0.0


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower())
    return clean.strip("-")


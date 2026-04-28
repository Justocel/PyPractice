from __future__ import annotations

import logging
import re
from datetime import UTC, datetime

from playwright.sync_api import sync_playwright

from market_scraper.schemas import ProductObservation

logger = logging.getLogger(__name__)

DYNAMIC_URL = "https://webscraper.io/test-sites/e-commerce/ajax/computers/laptops"


def scrape_dynamic_source(url: str = DYNAMIC_URL, limit: int = 24) -> list[ProductObservation]:
    logger.info("Scraping dynamic source: %s", url)
    captured_at = datetime.now(UTC)
    rows: list[ProductObservation] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_selector(".thumbnail", timeout=20000)

        cards = page.locator(".thumbnail")
        total = min(cards.count(), limit)
        for idx in range(total):
            card = cards.nth(idx)
            title = card.locator(".title").first.get_attribute("title") or f"item-{idx+1}"
            price_text = card.locator(".price").first.inner_text()
            review_text = card.locator(".review-count").first.inner_text()
            description = card.locator(".description").first.inner_text()
            in_stock = "out of stock" not in description.lower()
            rating = float(card.locator(".ratings .glyphicon-star").count()) / 5.0
            ProductObservation(
                    source_name="webscraperio_dynamic",
                    competitor="webscraperio",
                    category="laptops",
                    sku=_slugify(title),
                    product_name=title,
                    brand=title.split(" ")[0],
                    currency="USD",
                    price=_extract_numeric(price_text),
                    in_stock=in_stock,
                    rating=rating,
                    review_count=int(_extract_numeric(review_text)),
                    position=idx + 1,
                    captured_at=captured_at,
                    source_url=url,
                )
        browser.close()
    logger.info("Dynamic scrape collected %s records", len(rows))
    return rows


def _extract_numeric(raw_value: str) -> float:
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", raw_value)
    return float(match.group(1)) if match else 0.0


def _extract_star_count(raw_value: str) -> float:
    try:
        return float(raw_value)
    except ValueError:
        return 0.0


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower())
    return clean.strip("-")


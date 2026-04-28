from __future__ import annotations

from market_scraper.schemas import ProductObservation
from market_scraper.scrapers.dynamic_scraper import scrape_dynamic_source
from market_scraper.scrapers.static_scraper import scrape_static_source


def collect_all_sources() -> list[ProductObservation]:
    rows: list[ProductObservation] = []
    rows.extend(scrape_static_source())
    rows.extend(scrape_dynamic_source())
    return rows


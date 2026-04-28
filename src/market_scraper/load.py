from __future__ import annotations

import logging
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from market_scraper.models import PriceObservation, Product, SourceRun, StockObservation
from market_scraper.schemas import ProductObservation

logger = logging.getLogger(__name__)


def upsert_observations(session: Session, source_name: str, competitor: str, rows: list[ProductObservation]) -> int:
    run = SourceRun(
        source_name=source_name,
        competitor=competitor,
        started_at=datetime.now(UTC),
        finished_at=datetime.now(UTC),
        records_collected=len(rows),
        status="running",
    )
    session.add(run)
    session.flush()

    inserted = 0
    for row in rows:
        product = _get_or_create_product(session, row)
        session.add(
            PriceObservation(
                product_id=product.id,
                run_id=run.id,
                currency=row.currency,
                price=row.price,
                rating=row.rating,
                review_count=row.review_count,
                position=row.position,
                captured_at=row.captured_at,
            )
        )
        session.add(
            StockObservation(
                product_id=product.id,
                run_id=run.id,
                in_stock=row.in_stock,
                captured_at=row.captured_at,
            )
        )
        inserted += 1

    run.finished_at = datetime.now(UTC)
    run.records_collected = inserted
    run.status = "success"
    logger.info("Run %s finished for %s (%s rows)", run.id, source_name, inserted)
    return inserted


def _get_or_create_product(session: Session, row: ProductObservation) -> Product:
    stmt = select(Product).where(Product.competitor == row.competitor, Product.sku == row.sku)
    product = session.execute(stmt).scalar_one_or_none()
    if product:
        product.product_name = row.product_name
        product.brand = row.brand
        product.category = row.category
        product.source_url = row.source_url
        return product

    product = Product(
        competitor=row.competitor,
        sku=row.sku,
        product_name=row.product_name,
        brand=row.brand,
        category=row.category,
        source_url=row.source_url,
    )
    session.add(product)
    session.flush()
    return product


from __future__ import annotations

from datetime import datetime

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


def build_kpi_report(engine: Engine, captured_after: datetime | None = None) -> pd.DataFrame:
    filter_sql = ""
    params: dict[str, object] = {}
    if captured_after:
        filter_sql = "WHERE po.captured_at >= :captured_after"
        params["captured_after"] = captured_after

    query = text(
        f"""
        WITH latest AS (
            SELECT
                p.competitor,
                p.category,
                p.brand,
                p.sku,
                po.price,
                po.rating,
                po.review_count,
                po.position,
                so.in_stock,
                po.captured_at
            FROM products p
            JOIN price_observations po ON p.id = po.product_id
            JOIN stock_observations so ON so.product_id = p.id AND so.run_id = po.run_id
            {filter_sql}
        ),
        per_competitor AS (
            SELECT
                competitor,
                AVG(price) AS avg_price,
                AVG(CASE WHEN in_stock THEN 0.0 ELSE 1.0 END) AS stockout_rate,
                SUM(rating * GREATEST(review_count, 1)) / NULLIF(SUM(GREATEST(review_count, 1)), 0) AS weighted_rating,
                AVG(CASE WHEN position <= 10 THEN 1.0 ELSE 0.0 END) AS share_of_shelf_top10,
                COUNT(DISTINCT sku) AS assortment_count
            FROM latest
            GROUP BY competitor
        ),
        benchmark AS (
            SELECT AVG(avg_price) AS benchmark_price
            FROM per_competitor
        )
        SELECT
            c.competitor,
            c.avg_price,
            (c.avg_price / NULLIF(b.benchmark_price, 0)) * 100 AS price_index_vs_market,
            ((c.avg_price - b.benchmark_price) / NULLIF(b.benchmark_price, 0)) * 100 AS price_gap_pct_vs_market,
            c.stockout_rate,
            c.weighted_rating,
            c.share_of_shelf_top10,
            c.assortment_count,
            c.assortment_count / NULLIF(MAX(c.assortment_count) OVER (), 0)::float AS assortment_coverage
        FROM per_competitor c
        CROSS JOIN benchmark b
        ORDER BY c.competitor
        """
    )
    return pd.read_sql(query, con=engine, params=params)


def build_day_over_day_report(engine: Engine) -> pd.DataFrame:
    query = text(
        """
        WITH daily AS (
            SELECT
                p.competitor,
                DATE_TRUNC('day', po.captured_at) AS captured_day,
                AVG(po.price) AS avg_price,
                AVG(CASE WHEN so.in_stock THEN 0.0 ELSE 1.0 END) AS stockout_rate,
                ROW_NUMBER() OVER (
                    PARTITION BY p.competitor
                    ORDER BY DATE_TRUNC('day', po.captured_at) DESC
                ) AS day_rank
            FROM products p
            JOIN price_observations po ON p.id = po.product_id
            JOIN stock_observations so ON so.product_id = p.id AND so.run_id = po.run_id
            GROUP BY p.competitor, DATE_TRUNC('day', po.captured_at)
        ),
        current_day AS (
            SELECT competitor, captured_day, avg_price, stockout_rate
            FROM daily
            WHERE day_rank = 1
        ),
        previous_day AS (
            SELECT competitor, captured_day, avg_price, stockout_rate
            FROM daily
            WHERE day_rank = 2
        )
        SELECT
            c.competitor,
            c.captured_day AS current_day,
            p.captured_day AS previous_day,
            c.avg_price AS current_avg_price,
            p.avg_price AS previous_avg_price,
            c.avg_price - p.avg_price AS avg_price_delta,
            c.stockout_rate AS current_stockout_rate,
            p.stockout_rate AS previous_stockout_rate,
            c.stockout_rate - p.stockout_rate AS stockout_rate_delta
        FROM current_day c
        LEFT JOIN previous_day p ON c.competitor = p.competitor
        ORDER BY c.competitor
        """
    )
    return pd.read_sql(query, con=engine)


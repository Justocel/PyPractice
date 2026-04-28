from __future__ import annotations

import argparse
from pathlib import Path

from sqlalchemy.exc import OperationalError

from market_scraper.config import settings
from market_scraper.db import engine, get_session
from market_scraper.kpis import build_day_over_day_report, build_kpi_report
from market_scraper.load import upsert_observations
from market_scraper.logging_setup import configure_logging
from market_scraper.models import Base
from market_scraper.pipeline import collect_all_sources


def main() -> None:
    parser = argparse.ArgumentParser(description="Run didactic market scraping pipeline")
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory for CSV exports",
    )
    args = parser.parse_args()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    configure_logging(settings.log_level)
    try:
        Base.metadata.create_all(engine)
    except OperationalError as exc:
        raise RuntimeError(
            "No se pudo conectar a PostgreSQL. Revisa DATABASE_URL en .env y credenciales."
        ) from exc

    rows = collect_all_sources()
    grouped: dict[tuple[str, str], list] = {}
    for row in rows:
        grouped.setdefault((row.source_name, row.competitor), []).append(row)

    with get_session() as session:
        for (source_name, competitor), group_rows in grouped.items():
            upsert_observations(session, source_name=source_name, competitor=competitor, rows=group_rows)
        session.commit()

    report_df = build_kpi_report(engine)
    trend_df = build_day_over_day_report(engine)
    report_path = out_dir / "kpi_report.csv"
    trend_path = out_dir / "kpi_day_over_day.csv"
    report_df.to_csv(report_path, index=False)
    trend_df.to_csv(trend_path, index=False)
    print(f"KPI report generated at: {report_path}")
    print(f"Day-over-day report generated at: {trend_path}")
    print(report_df)


if __name__ == "__main__":
    main()


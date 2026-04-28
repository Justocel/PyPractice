from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:Flow34.x@localhost:5432/market_scraping",
    )
    request_timeout_seconds: int = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))
    retry_attempts: int = int(os.getenv("RETRY_ATTEMPTS", "3"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()


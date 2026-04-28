from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ProductObservation:
    source_name: str
    competitor: str
    category: str
    sku: str
    product_name: str
    brand: str
    currency: str
    price: float
    in_stock: bool
    rating: float
    review_count: int
    position: int
    captured_at: datetime
    source_url: str


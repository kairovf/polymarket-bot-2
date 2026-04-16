# polymarket_system/data/market_filter.py

from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import Iterable, List, Mapping

DEFAULT_MIN_VOLUME_24H = 10_000.0
DEFAULT_MAX_DAYS_TO_EXPIRY = 365


def filter_markets(
    markets: Iterable[Mapping],
    min_volume_24h: float = DEFAULT_MIN_VOLUME_24H,
    max_days_to_expiry: int = DEFAULT_MAX_DAYS_TO_EXPIRY,
    allowed_categories: List[str] | None = None,
) -> list[Mapping]:
    """Filtra mercados por liquidez, tempo até expiração e categoria.

    Espera dicionários no formato retornado pela API da Polymarket.
    """

    now = datetime.now(timezone.utc)
    out: list[Mapping] = []

    for m in markets:
        vol = float(m.get("volume24hr", 0.0) or m.get("volume_24h", 0.0))
        if vol < min_volume_24h:
            continue

        end_date_str = m.get("endDate") or m.get("end_date")
        if end_date_str:
            try:
                end_dt = datetime.fromisoformat(end_date_str.replace("Z", "+00:00"))
                if end_dt - now > timedelta(days=max_days_to_expiry):
                    continue
            except Exception:
                pass

        if allowed_categories:
            cat = (m.get("category") or "").lower()
            if not any(c.lower() in cat for c in allowed_categories):
                continue

        out.append(m)

    return out

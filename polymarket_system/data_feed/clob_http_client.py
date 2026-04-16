"""Cliente HTTP do CLOB com fallback de snapshots para cenários de falha do WS."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import logging
from typing import Any, Optional

import aiohttp

from polymarket_system.config import get_settings

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class OrderBookSnapshot:
    market_id: str
    timestamp: datetime
    best_bid: float
    best_ask: float
    mid_price: float
    bids: list[tuple[float, float]]
    asks: list[tuple[float, float]]
    volume_24h: float
    raw: dict[str, Any]


class ClobHttpClient:
    def __init__(self, session: aiohttp.ClientSession | None = None) -> None:
        settings = get_settings()
        self.base_url = settings.polymarket_host.rstrip("/")
        self._timeout = aiohttp.ClientTimeout(total=settings.http_timeout_seconds)
        self._session = session

    async def _get_json(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}{path}"
        own_session = self._session is None
        session = self._session or aiohttp.ClientSession(timeout=self._timeout)
        try:
            async with session.get(url, params=params) as resp:
                resp.raise_for_status()
                return await resp.json()
        finally:
            if own_session:
                await session.close()

    @staticmethod
    def _to_float(value: Any) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def _normalize_side(rows: list[dict[str, Any]] | list[list[Any]], depth: int = 5) -> list[tuple[float, float]]:
        normalized: list[tuple[float, float]] = []
        for row in rows[:depth]:
            if isinstance(row, dict):
                px = float(row.get("price", 0.0))
                qty = float(row.get("size", row.get("quantity", 0.0)))
            elif isinstance(row, list) and len(row) >= 2:
                px = float(row[0])
                qty = float(row[1])
            else:
                continue
            normalized.append((px, qty))
        return normalized

    async def get_order_book(self, market_id: str) -> dict[str, Any]:
        return await self._get_json("/book", params={"token_id": market_id})

    async def get_prices(self, market_ids: list[str]) -> list[dict[str, Any]]:
        return await self._get_json("/prices", params={"token_ids": ",".join(market_ids)})

    async def get_price_history(self, market_id: str, interval: str = "1m", fidelity: int = 1440) -> list[dict[str, Any]]:
        payload = await self._get_json(
            "/prices-history",
            params={"token_id": market_id, "interval": interval, "fidelity": fidelity},
        )
        if isinstance(payload, dict):
            return payload.get("history", [])
        return payload

    async def get_snapshot(self, market_id: str, volume_24h: Optional[float] = None) -> OrderBookSnapshot:
        payload = await self.get_order_book(market_id)
        bids = self._normalize_side(payload.get("bids", []))
        asks = self._normalize_side(payload.get("asks", []))
        best_bid = bids[0][0] if bids else 0.0
        best_ask = asks[0][0] if asks else 0.0
        mid = (best_bid + best_ask) / 2.0 if best_bid and best_ask else 0.0

        snapshot = OrderBookSnapshot(
            market_id=market_id,
            timestamp=datetime.now(timezone.utc),
            best_bid=best_bid,
            best_ask=best_ask,
            mid_price=mid,
            bids=bids,
            asks=asks,
            volume_24h=volume_24h if volume_24h is not None else self._to_float(payload.get("volume24hr")),
            raw=payload,
        )
        logger.info(
            "clob.snapshot",
            extra={"market_id": market_id, "best_bid": best_bid, "best_ask": best_ask, "depth": len(bids) + len(asks)},
        )
        return snapshot
"""Cliente assíncrono da Gamma API para descoberta institucional de mercados."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import logging
from typing import Any, Optional

import aiohttp

from polymarket_system.config import get_settings

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class GammaFilter:
    """Filtros de universo negociável para descoberta de mercados."""

    min_volume_24h: float = 5_000.0
    max_hours_to_expiry: int = 24 * 90
    categories: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    series: tuple[str, ...] = ()


@dataclass(slots=True)
class MarketMeta:
    """Modelo interno normalizado para metadata de mercado."""

    market_id: str
    question: str
    category: str
    end_timestamp: Optional[datetime]
    volume_24h: float
    volume_total: float
    liquidity: float
    active: bool
    closed: bool
    token_yes: Optional[str]
    token_no: Optional[str]
    raw: dict[str, Any]


class GammaClient:
    """Cliente resiliente para endpoints Gamma (`/markets`, `/events`)."""

    def __init__(self, session: aiohttp.ClientSession | None = None) -> None:
        settings = get_settings()
        self.base_url = settings.polymarket_gamma_host.rstrip("/")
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
    def _parse_dt(value: str | None) -> Optional[datetime]:
        if not value:
            return None
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.astimezone(timezone.utc)

    @staticmethod
    def _to_float(value: Any) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    def _normalize_market(self, payload: dict[str, Any]) -> MarketMeta:
        tokens = payload.get("tokens") or []
        token_yes = tokens[0].get("token_id") if len(tokens) > 0 and isinstance(tokens[0], dict) else None
        token_no = tokens[1].get("token_id") if len(tokens) > 1 and isinstance(tokens[1], dict) else None
        return MarketMeta(
            market_id=str(payload.get("id") or payload.get("market_id") or ""),
            question=str(payload.get("question") or payload.get("title") or ""),
            category=str(payload.get("category") or "unknown").lower(),
            end_timestamp=self._parse_dt(payload.get("end_date_iso") or payload.get("endDate")),
            volume_24h=self._to_float(payload.get("volume24hr") or payload.get("volume_24h")),
            volume_total=self._to_float(payload.get("volume") or payload.get("volume_total")),
            liquidity=self._to_float(payload.get("liquidity") or payload.get("liquidity_num")),
            active=bool(payload.get("active", True)),
            closed=bool(payload.get("closed", False)),
            token_yes=token_yes,
            token_no=token_no,
            raw=payload,
        )

    def _matches_filter(self, market: MarketMeta, flt: GammaFilter) -> bool:
        if not market.active or market.closed:
            return False
        if market.volume_24h < flt.min_volume_24h:
            return False
        if flt.categories and market.category not in {x.lower() for x in flt.categories}:
            return False

        if market.end_timestamp is not None:
            max_expiry = datetime.now(timezone.utc) + timedelta(hours=flt.max_hours_to_expiry)
            if market.end_timestamp > max_expiry:
                return False

        if flt.tags:
            tags = {str(tag).lower() for tag in market.raw.get("tags") or []}
            if not tags.intersection({x.lower() for x in flt.tags}):
                return False

        if flt.series:
            series_slug = str(market.raw.get("seriesSlug") or market.raw.get("series") or "").lower()
            if series_slug not in {x.lower() for x in flt.series}:
                return False

        return True

    async def list_markets(self, limit: int = 200, offset: int = 0) -> list[MarketMeta]:
        payload = await self._get_json("/markets", params={"limit": limit, "offset": offset})
        rows = payload if isinstance(payload, list) else payload.get("data", [])
        return [self._normalize_market(row) for row in rows if isinstance(row, dict)]

    async def list_markets_filtered(
        self,
        flt: GammaFilter,
        page_size: int = 200,
        max_pages: int = 15,
    ) -> list[MarketMeta]:
        accepted: list[MarketMeta] = []
        offset = 0
        for _ in range(max_pages):
            page = await self.list_markets(limit=page_size, offset=offset)
            if not page:
                break
            accepted.extend([m for m in page if self._matches_filter(m, flt)])
            offset += page_size
        logger.info("gamma.markets.filtered", extra={"accepted": len(accepted), "offset": offset})
        return accepted

    async def get_market(self, market_id: str) -> Optional[MarketMeta]:
        payload = await self._get_json(f"/markets/{market_id}")
        if not isinstance(payload, dict):
            return None
        return self._normalize_market(payload)

    async def get_event(self, event_id: str) -> dict[str, Any]:
        payload = await self._get_json(f"/events/{event_id}")
        if isinstance(payload, dict):
            return payload
        return {"data": payload}
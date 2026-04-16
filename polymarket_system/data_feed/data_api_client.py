"""Cliente da Data API para reconciliação de conta (fills, posições, holders)."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp

from polymarket_system.config import get_settings

logger = logging.getLogger(__name__)


class DataApiClient:
    def __init__(self, session: aiohttp.ClientSession | None = None) -> None:
        settings = get_settings()
        self.base_url = settings.polymarket_data_host.rstrip("/")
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

    async def get_trades(self, user: str, market_id: str | None = None, limit: int = 500) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"user": user, "limit": limit}
        if market_id:
            params["market"] = market_id
        payload = await self._get_json("/trades", params=params)
        trades = payload if isinstance(payload, list) else payload.get("data", [])
        logger.info("data_api.trades", extra={"user": user, "count": len(trades)})
        return trades

    async def get_positions(self, user: str, market_id: str | None = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"user": user}
        if market_id:
            params["market"] = market_id
        payload = await self._get_json("/positions", params=params)
        positions = payload if isinstance(payload, list) else payload.get("data", [])
        logger.info("data_api.positions", extra={"user": user, "count": len(positions)})
        return positions

    async def get_top_holders(self, market_id: str, limit: int = 50) -> list[dict[str, Any]]:
        payload = await self._get_json("/holders", params={"market": market_id, "limit": limit})
        holders = payload if isinstance(payload, list) else payload.get("data", [])
        logger.info("data_api.holders", extra={"market_id": market_id, "count": len(holders)})
        return holders
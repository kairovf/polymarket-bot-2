import asyncio
import json
import logging
from collections.abc import AsyncIterator

import aiohttp

from polymarket_system.config import get_settings

logger = logging.getLogger(__name__)


class MarketDataFeed:
    """Feed assíncrono para stream de book/trades e polling de metadados."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.ws_url = self.settings.polymarket_host.replace("https", "wss") + "/ws"

    async def stream_messages(self, channels: list[dict]) -> AsyncIterator[dict]:
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect(self.ws_url, heartbeat=20) as ws:
                for channel in channels:
                    await ws.send_json(channel)
                logger.info("WebSocket conectado", extra={"channels": channels})
                async for message in ws:
                    if message.type == aiohttp.WSMsgType.TEXT:
                        yield json.loads(message.data)
                    elif message.type == aiohttp.WSMsgType.ERROR:
                        logger.error("Erro no WebSocket: %s", ws.exception())
                        break

    async def fetch_market_metadata(self) -> list[dict]:
        url = f"{self.settings.polymarket_host}/markets"
        params = {"limit": self.settings.max_markets}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=30) as resp:
                resp.raise_for_status()
                payload = await resp.json()
                return payload.get("data", payload)

    async def poll_metadata_loop(self, interval_seconds: int = 900) -> None:
        while True:
            try:
                markets = await self.fetch_market_metadata()
                logger.info("Metadados coletados", extra={"num_markets": len(markets)})
            except Exception as exc:
                logger.exception("Falha no polling de metadados: %s", exc)
            await asyncio.sleep(interval_seconds)

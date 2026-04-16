"""Fase 1: script de descoberta de mercados + snapshots HTTP CLOB."""

from __future__ import annotations

import asyncio

from polymarket_system.data_feed.clob_http_client import ClobHttpClient
from polymarket_system.data_feed.gamma_client import GammaClient, GammaFilter
from polymarket_system.logging_utils import configure_logging


async def main() -> None:
    configure_logging()
    gamma = GammaClient()
    clob = ClobHttpClient()

    flt = GammaFilter(min_volume_24h=2_000, max_hours_to_expiry=24 * 30)
    markets = await gamma.list_markets_filtered(flt=flt, page_size=50, max_pages=2)
    print(f"markets_filtered={len(markets)}")

    for market in markets[:5]:
        if not market.token_yes:
            continue
        snap = await clob.get_snapshot(market.token_yes, volume_24h=market.volume_24h)
        print(
            {
                "market_id": market.market_id,
                "question": market.question[:80],
                "token_yes": market.token_yes,
                "best_bid": snap.best_bid,
                "best_ask": snap.best_ask,
                "mid": snap.mid_price,
                "volume_24h": snap.volume_24h,
            }
        )


if __name__ == "__main__":
    asyncio.run(main())
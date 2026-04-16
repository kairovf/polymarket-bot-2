"""Orquestrador principal 24/7 para paper/live com módulos desacoplados."""

import asyncio
import logging
import pandas as pd

from polymarket_system.data_feed.market_feed import MarketDataFeed
from polymarket_system.feature_engineering.pipeline import build_feature_vector
from polymarket_system.logging_utils import configure_logging
from polymarket_system.strategies.router import StrategyRouter

logger = logging.getLogger(__name__)


async def run_event_loop() -> None:
    feed = MarketDataFeed()
    router = StrategyRouter()
    prices = pd.Series(dtype=float)
    channels = [{"type": "market", "assets_ids": []}]
    portfolio_state = {"inventory": {}, "daily_pnl": 0.0, "drawdown": 0.0, "market_exposure": {}}

    async for msg in feed.stream_messages(channels):
        market_state = {
            "market_id": str(msg.get("asset_id", "unknown")),
            "mid_price": float(msg.get("mid", 0.5)),
            "best_bid": float(msg.get("best_bid", 0.49)),
            "best_ask": float(msg.get("best_ask", 0.51)),
        }
        prices = pd.concat([prices, pd.Series([market_state["mid_price"]])], ignore_index=True).tail(120)
        features = build_feature_vector(
            market_id=market_state["market_id"],
            book=msg.get("book", {"bids": [], "asks": []}),
            best_bid=market_state["best_bid"],
            best_ask=market_state["best_ask"],
            price_series=prices,
            trades=msg.get("trades", []),
            inventory=portfolio_state["inventory"].get(market_state["market_id"], 0.0),
            unrealized_pnl=0.0,
        )
        signals = router.generate_all(market_state, features, portfolio_state)
        if signals:
            logger.info("Sinais gerados", extra={"signals": [s.__dict__ for s in signals]})


def main() -> None:
    configure_logging()
    asyncio.run(run_event_loop())


if __name__ == "__main__":
    main()

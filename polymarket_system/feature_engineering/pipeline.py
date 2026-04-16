from datetime import datetime, UTC
import pandas as pd

from polymarket_system.db import SessionLocal
from polymarket_system.models import FeatureRecord
from polymarket_system.feature_engineering.features import (
    aggressive_order_flow,
    book_imbalance,
    ewma_volatility,
    spread_features,
    trend_returns,
)


def build_feature_vector(market_id: str, book: dict, best_bid: float, best_ask: float, price_series: pd.Series, trades: list[dict], inventory: float, unrealized_pnl: float) -> dict:
    abs_spread, rel_spread = spread_features(best_bid, best_ask)
    values = {
        "book_imbalance": book_imbalance(book),
        "spread_abs": abs_spread,
        "spread_rel": rel_spread,
        "ewma_vol": ewma_volatility(price_series),
        "aggressive_flow": aggressive_order_flow(trades),
        "inventory": inventory,
        "unrealized_pnl": unrealized_pnl,
    }
    values.update(trend_returns(price_series))
    with SessionLocal() as session:
        session.add(
            FeatureRecord(
                market_id=market_id,
                timestamp=datetime.now(UTC),
                values=values,
            )
        )
        session.commit()
    return values

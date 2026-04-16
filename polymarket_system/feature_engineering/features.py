from __future__ import annotations

import numpy as np
import pandas as pd


def book_imbalance(book: dict, levels: int = 5) -> float:
    bids = book.get("bids", [])[:levels]
    asks = book.get("asks", [])[:levels]
    bid_qty = sum(level[1] for level in bids)
    ask_qty = sum(level[1] for level in asks)
    denom = bid_qty + ask_qty
    return (bid_qty - ask_qty) / denom if denom else 0.0


def spread_features(best_bid: float, best_ask: float) -> tuple[float, float]:
    abs_spread = max(best_ask - best_bid, 0.0)
    mid = (best_bid + best_ask) / 2.0 if best_bid and best_ask else 0.0
    rel = abs_spread / mid if mid else 0.0
    return abs_spread, rel


def ewma_volatility(prices: pd.Series, alpha: float = 0.2) -> float:
    returns = prices.pct_change().fillna(0.0)
    var = returns.ewm(alpha=alpha).var().iloc[-1]
    return float(np.sqrt(var)) if np.isfinite(var) else 0.0


def trend_returns(prices: pd.Series) -> dict[str, float]:
    out = {}
    for name, window in {"ret_5m": 5, "ret_15m": 15, "ret_1h": 60}.items():
        if len(prices) > window:
            out[name] = float(prices.iloc[-1] / prices.iloc[-window - 1] - 1)
        else:
            out[name] = 0.0
    return out


def aggressive_order_flow(trades: list[dict]) -> float:
    buy_volume = sum(t["size"] for t in trades if t.get("taker_side") == "BUY")
    sell_volume = sum(t["size"] for t in trades if t.get("taker_side") == "SELL")
    denom = buy_volume + sell_volume
    return (buy_volume - sell_volume) / denom if denom else 0.0

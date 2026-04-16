import pandas as pd
from polymarket_system.feature_engineering.features import book_imbalance, spread_features, trend_returns


def test_book_imbalance_bounds() -> None:
    b = {"bids": [(0.5, 10)], "asks": [(0.6, 5)]}
    val = book_imbalance(b)
    assert -1 <= val <= 1


def test_spread_features() -> None:
    abs_spread, rel = spread_features(0.48, 0.52)
    assert abs_spread == 0.04
    assert rel > 0


def test_trend_returns_keys() -> None:
    prices = pd.Series([0.4 + i * 0.001 for i in range(100)])
    trend = trend_returns(prices)
    assert set(trend.keys()) == {"ret_5m", "ret_15m", "ret_1h"}

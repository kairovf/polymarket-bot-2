from datetime import datetime, timedelta, timezone

from polymarket_system.data_feed.clob_http_client import ClobHttpClient
from polymarket_system.data_feed.gamma_client import GammaClient, GammaFilter
from polymarket_system.data_feed.types import MarketSnapshotData


def test_gamma_filter_accepts_liquid_active_market() -> None:
    client = GammaClient()
    payload = {
        "id": "123",
        "question": "Will X happen?",
        "category": "crypto",
        "active": True,
        "closed": False,
        "volume24hr": 10_000,
        "end_date_iso": (datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
        "tokens": [{"token_id": "yes"}, {"token_id": "no"}],
    }
    market = client._normalize_market(payload)
    assert client._matches_filter(market, GammaFilter(min_volume_24h=5_000, categories=("crypto",)))


def test_clob_normalize_side_accepts_dict_and_list() -> None:
    rows = [{"price": "0.51", "size": "100"}, [0.5, 40]]
    parsed = ClobHttpClient._normalize_side(rows)
    assert parsed[0] == (0.51, 100.0)
    assert parsed[1] == (0.5, 40.0)


def test_snapshot_data_depth_property() -> None:
    snap = MarketSnapshotData(
        market_id="a",
        timestamp=datetime.now(timezone.utc),
        best_bid=0.49,
        best_ask=0.51,
        mid_price=0.5,
        bids=[(0.49, 10)],
        asks=[(0.51, 20)],
        volume_24h=1000,
    )
    assert snap.spread == 0.02
    assert snap.depth == 30.0

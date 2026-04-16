import asyncio
from datetime import datetime, timedelta, timezone

from polymarket_system.data_feed.ingest_pipeline import discover_markets, ingest_snapshots
from polymarket_system.data_feed.types import MarketMeta, MarketSnapshotData
from polymarket_system.db import Base


class FakeGamma:
    def _matches_filter(self, market: MarketMeta, _flt) -> bool:
        return market.volume_24h >= 1000

    async def list_markets(self, limit: int = 200, offset: int = 0):
        _ = (limit, offset)
        return [
            MarketMeta(
                market_id="m1",
                question="q1",
                category="crypto",
                end_timestamp=datetime.now(timezone.utc) + timedelta(days=2),
                volume_24h=2000,
                volume_total=10000,
                liquidity=1000,
                active=True,
                closed=False,
                token_yes="t1",
                token_no="t2",
            ),
            MarketMeta(
                market_id="m2",
                question="q2",
                category="crypto",
                end_timestamp=datetime.now(timezone.utc) + timedelta(days=2),
                volume_24h=100,
                volume_total=10000,
                liquidity=1000,
                active=True,
                closed=False,
                token_yes="t3",
                token_no="t4",
            ),
        ]


class FakeClob:
    async def get_snapshot(self, market_id: str, volume_24h: float | None = None):
        if market_id == "boom":
            raise RuntimeError("network")
        return MarketSnapshotData(
            market_id=market_id,
            timestamp=datetime.now(timezone.utc),
            best_bid=0.49,
            best_ask=0.51,
            mid_price=0.5,
            bids=[(0.49, 10)],
            asks=[(0.51, 10)],
            volume_24h=volume_24h or 0.0,
        )


def test_discover_markets_filters() -> None:
    markets = asyncio.run(discover_markets(gamma_client=FakeGamma(), min_volume_24h=1000, max_days_to_expiry=30))
    assert len(markets) == 1
    assert markets[0].market_id == "m1"


def test_ingest_snapshots_persists(monkeypatch) -> None:
    from polymarket_system import db
    from polymarket_system.models import MarketSnapshot

    db.engine.dispose()
    db.engine = db.create_engine("sqlite:///:memory:", future=True)
    db.SessionLocal = db.sessionmaker(bind=db.engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=db.engine)

    from polymarket_system import data_feed as _
    from polymarket_system.data_feed import ingest_pipeline as ip

    ip.SessionLocal = db.SessionLocal

    markets = [
        MarketMeta(
            market_id="m1",
            question="q1",
            category="crypto",
            end_timestamp=None,
            volume_24h=2000,
            volume_total=0,
            liquidity=0,
            active=True,
            closed=False,
            token_yes="t1",
            token_no="t2",
        )
    ]
    stats = asyncio.run(ingest_snapshots(markets, clob_client=FakeClob()))
    assert stats.snapshots_saved == 1

    with db.SessionLocal() as session:
        count = session.query(MarketSnapshot).count()
    assert count == 1

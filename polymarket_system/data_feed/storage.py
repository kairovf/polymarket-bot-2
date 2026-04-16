from datetime import datetime, UTC
from polymarket_system.db import SessionLocal
from polymarket_system.models import MarketSnapshot


def persist_snapshot(market_id: str, best_bid: float, best_ask: float, l1_l5_book: dict, volume_24h: float) -> None:
    mid = (best_bid + best_ask) / 2.0 if best_bid and best_ask else 0.0
    with SessionLocal() as session:
        session.add(
            MarketSnapshot(
                market_id=market_id,
                timestamp=datetime.now(UTC),
                mid_price=mid,
                best_bid=best_bid,
                best_ask=best_ask,
                l1_l5_book=l1_l5_book,
                volume_24h=volume_24h,
            )
        )
        session.commit()

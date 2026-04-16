"""Executa backtest a partir dos snapshots já persistidos no banco.

Pré-condição: rode `python -m polymarket_system.scripts.ingest_historical` antes.
"""

from __future__ import annotations

import argparse

import pandas as pd

from polymarket_system.backtest.report import format_report
from polymarket_system.backtest.simulator import MarketReplaySimulator
from polymarket_system.db import SessionLocal
from polymarket_system.models import MarketSnapshot


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Backtest usando snapshots no DB")
    parser.add_argument("--market-id", type=str, required=True)
    return parser.parse_args()


def read_df(market_id: str) -> pd.DataFrame:
    with SessionLocal() as session:
        rows = (
            session.query(MarketSnapshot)
            .filter(MarketSnapshot.market_id == market_id)
            .order_by(MarketSnapshot.timestamp.asc())
            .all()
        )
    payload = []
    for row in rows:
        book = row.l1_l5_book or {}
        bids = book.get("bids", [])
        asks = book.get("asks", [])
        depth = sum(float(level[1]) for level in bids[:5]) + sum(float(level[1]) for level in asks[:5])
        payload.append(
            {
                "mid_price": row.mid_price,
                "spread": max(row.best_ask - row.best_bid, 0.0),
                "depth": float(depth),
            }
        )
    return pd.DataFrame(payload)


def signal_fn(row):
    if row.get("spread", 0.0) < 0.02:
        return {"side": "BUY", "size": 5}
    return {}


def main() -> None:
    args = parse_args()
    df = read_df(args.market_id)
    if df.empty:
        print("Sem snapshots para o market_id informado.")
        return
    simulator = MarketReplaySimulator()
    result = simulator.run(df, signal_fn)
    print(format_report(result))


if __name__ == "__main__":
    main()

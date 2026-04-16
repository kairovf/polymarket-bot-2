"""Ingestão histórica HTTP: descoberta via Gamma + snapshots via CLOB HTTP."""

from __future__ import annotations

import argparse
import asyncio

from polymarket_system.data_feed.ingest_pipeline import discover_markets, export_snapshots_to_csv, ingest_snapshots
from polymarket_system.db import init_db
from polymarket_system.logging_utils import configure_logging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingestão histórica de snapshots para DB")
    parser.add_argument("--min-volume", type=float, default=5000.0, help="Volume 24h mínimo")
    parser.add_argument("--max-days-to-expiry", type=int, default=90, help="Dias máximos até expiração")
    parser.add_argument("--categories", type=str, default="", help="Categorias separadas por vírgula")
    parser.add_argument("--out-csv", type=str, default="", help="Caminho opcional para exportar CSV")
    return parser.parse_args()


async def main() -> None:
    args = parse_args()
    configure_logging()
    init_db()
    categories = [x.strip() for x in args.categories.split(",") if x.strip()] if args.categories else []

    markets = await discover_markets(
        min_volume_24h=args.min_volume,
        max_days_to_expiry=args.max_days_to_expiry,
        categories=categories,
    )
    stats = await ingest_snapshots(markets)
    print(f"discover={stats.discovered} filtered={stats.filtered} saved={stats.snapshots_saved} errors={stats.errors}")

    if args.out_csv:
        export_snapshots_to_csv(args.out_csv, market_ids=[m.market_id for m in markets])
        print(f"csv_exported={args.out_csv}")


if __name__ == "__main__":
    asyncio.run(main())

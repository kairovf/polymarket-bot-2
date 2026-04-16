from __future__ import annotations

import asyncio
import logging
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Sequence

import pandas as pd

from polymarket_system.config import get_settings
from polymarket_system.data_feed.clob_http_client import ClobHttpClient
from polymarket_system.data_feed.gamma_client import GammaClient
from polymarket_system.data_feed.types import MarketMeta, MarketSnapshotData
from polymarket_system.db import SessionLocal
from polymarket_system.models import MarketSnapshot

logger = logging.getLogger(__name__)
settings = get_settings()


# ---------------------------------------------------------------------------
# Descoberta de mercados (Gamma)
# ---------------------------------------------------------------------------


def _passes_filters(
    market: MarketMeta,
    min_volume_24h: float,
    max_days_to_expiry: int,
    categories: list[str] | None,
) -> bool:
    """Aplica filtros institucionais, mas sem descartar tudo.

    Regras atuais:
    - Apenas mercados ativos e não fechados.
    - Volume 24h mínimo.
    - Se categories não for None ou ["all"], filtra por categoria (substring case-insensitive).
    - (Opcional) filtro de tempo até expiração quando end_timestamp for futuro.
    """
    # Excluir mercados inativos ou já fechados
    if not market.active:
        return False
    if market.closed:
        return False

    # Volume 24h mínimo
    if market.volume_24h < min_volume_24h:
        return False

    # Filtro de categorias
    if categories and categories != ["all"]:
        cat = (market.category or "").lower()
        if not any(c.lower() in cat for c in categories):
            return False

    # Filtro opcional por data futura (não queremos coisas já expirada há anos)
    if market.end_timestamp is not None:
        now = datetime.now(timezone.utc)
        # se já expirou há mais de 7 dias, descarta
        if market.end_timestamp < now and (now - market.end_timestamp).days > 7:
            return False
        # se está muito longe no futuro, descarta
        if market.end_timestamp > now and (market.end_timestamp - now).days > max_days_to_expiry:
            return False

    return True


async def discover_markets(
    min_volume_24h: float,
    max_days_to_expiry: int,
    categories: list[str] | None,
    gamma_client: GammaClient | None = None,
) -> list[MarketMeta]:
    """Descobre mercados via Gamma API com filtros institucionais.

    Retorna uma lista de MarketMeta pronta para ser usada na ingestão HTTP
    e, posteriormente, na assinatura de canais WS.
    """
    client = gamma_client or GammaClient()
    markets: list[MarketMeta] = await client.list_markets()

    filtered = [
        m
        for m in markets
        if _passes_filters(m, min_volume_24h=min_volume_24h, max_days_to_expiry=max_days_to_expiry, categories=categories)
    ]

    logger.info(
        "ingest.discover_markets",
        extra={
            "raw": len(markets),
            "filtered": len(filtered),
            "min_volume_24h": min_volume_24h,
            "max_days_to_expiry": max_days_to_expiry,
            "categories": categories,
        },
    )
    return filtered


# ---------------------------------------------------------------------------
# Ingestão de snapshots (CLOB HTTP)
# ---------------------------------------------------------------------------


async def ingest_snapshots(
    markets: Sequence[MarketMeta],
    clob_client: ClobHttpClient | None = None,
) -> int:
    """Ingere snapshots de preço/book via CLOB HTTP e persiste no DB.

    Retorna o número de snapshots gravados.
    """
    if not markets:
        logger.info("ingest.snapshots.completed", extra={"saved": 0, "errors": 0})
        return 0

    client = clob_client or ClobHttpClient()
    saved = 0
    errors = 0

    with SessionLocal() as session:
        for m in markets:
            try:
                snapshot: MarketSnapshotData | None = await client.fetch_snapshot(m.market_id)
                if snapshot is None:
                    continue

                session.add(
                    MarketSnapshot(
                        market_id=snapshot.market_id,
                        timestamp=snapshot.timestamp,
                        mid_price=snapshot.mid_price,
                        best_bid=snapshot.best_bid,
                        best_ask=snapshot.best_ask,
                        l1_l5_book=snapshot.l1_l5_book,
                        volume_24h=snapshot.volume_24h,
                    )
                )
                saved += 1
            except Exception as exc:  # noqa: BLE001
                errors += 1
                logger.exception(
                    "ingest.snapshot.error",
                    extra={"market_id": m.market_id, "error": str(exc)},
                )

        session.commit()

    logger.info(
        "ingest.snapshots.completed",
        extra={"saved": saved, "errors": errors},
    )
    return saved


# ---------------------------------------------------------------------------
# Exportar snapshots para CSV (para backtest)
# ---------------------------------------------------------------------------


def export_snapshots_to_csv(
    outfile: str | Path,
    limit: int | None = None,
) -> int:
    """Exporta snapshots do DB para CSV no formato esperado pelo simulador.

    Colunas: timestamp, market_id, mid_price, spread, depth.
    """
    from polymarket_system.models import MarketSnapshot as MS  # import local para evitar ciclos
    from polymarket_system.db import engine  # se existir, ou use SessionLocal

    with SessionLocal() as session:
        query = session.query(MS).order_by(MS.timestamp.asc())
        if limit:
            query = query.limit(limit)
        rows: list[MS] = list(query.all())

    if not rows:
        # Cria CSV vazio com cabeçalho
        df = pd.DataFrame(columns=["timestamp", "market_id", "mid_price", "spread", "depth"])
        df.to_csv(outfile, index=False)
        logger.info("ingest.export.csv", extra={"outfile": str(outfile), "rows": 0})
        return 0

    data = []
    for r in rows:
        best_bid = float(r.best_bid or 0.0)
        best_ask = float(r.best_ask or 0.0)
        spread = max(best_ask - best_bid, 0.0)
        depth = 100.0  # placeholder; pode ser estimado a partir de l1_l5_book se desejado
        data.append(
            {
                "timestamp": r.timestamp.isoformat(),
                "market_id": r.market_id,
                "mid_price": r.mid_price,
                "spread": spread,
                "depth": depth,
            }
        )

    df = pd.DataFrame(data)
    df.to_csv(outfile, index=False)
    logger.info("ingest.export.csv", extra={"outfile": str(outfile), "rows": len(data)})
    return len(data)


# ---------------------------------------------------------------------------
# Utilitário para rodar isoladamente (debug local)
# ---------------------------------------------------------------------------


async def _debug_discover_and_ingest() -> None:
    markets = await discover_markets(
        min_volume_24h=0.0,
        max_days_to_expiry=365,
        categories=["all"],
    )
    print(f"discover={len(markets)}")
    await ingest_snapshots(markets)


if __name__ == "__main__":
    asyncio.run(_debug_discover_and_ingest())

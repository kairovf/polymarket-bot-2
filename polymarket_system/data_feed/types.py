"""Tipos de domínio da infraestrutura de dados (HTTP + WS)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional


@dataclass(slots=True)
class MarketMeta:
    market_id: str
    question: str
    category: str
    end_timestamp: Optional[datetime]
    volume_24h: float
    volume_total: float
    liquidity: float
    active: bool
    closed: bool
    token_yes: Optional[str]
    token_no: Optional[str]
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class MarketSnapshotData:
    market_id: str
    timestamp: datetime
    best_bid: float
    best_ask: float
    mid_price: float
    bids: list[tuple[float, float]]
    asks: list[tuple[float, float]]
    volume_24h: float
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def spread(self) -> float:
        return max(self.best_ask - self.best_bid, 0.0)

    @property
    def depth(self) -> float:
        return float(sum(size for _, size in self.bids[:5]) + sum(size for _, size in self.asks[:5]))


@dataclass(slots=True)
class MarketEvent:
    event_type: str
    market_id: str
    timestamp: datetime
    payload: dict[str, Any] = field(default_factory=dict)

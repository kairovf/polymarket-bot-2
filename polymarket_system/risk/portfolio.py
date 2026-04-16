# polymarket_system/risk/portfolio.py

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Position:
    market_id: str
    size: float = 0.0  # positivo = long YES, negativo = short YES
    avg_price: float = 0.0


@dataclass
class PortfolioState:
    cash: float = 0.0
    positions: Dict[str, Position] = field(default_factory=dict)
    daily_pnl: float = 0.0
    drawdown: float = 0.0
    equity_high: float = 0.0

    def market_exposure(self) -> Dict[str, float]:
        return {m: abs(p.size) for m, p in self.positions.items()}

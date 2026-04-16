from dataclasses import dataclass


@dataclass
class RiskLimits:
    max_market_exposure: float = 500.0
    max_category_exposure: float = 2000.0
    max_directional_exposure: float = 3000.0
    max_order_pct_volume: float = 0.03
    daily_stop: float = -500.0
    max_drawdown: float = -2000.0


class RiskManager:
    def __init__(self, limits: RiskLimits) -> None:
        self.limits = limits

    def _kelly_fraction(self, edge: float, variance_proxy: float) -> float:
        if variance_proxy <= 0:
            return 0.0
        f = edge / variance_proxy
        return max(0.0, min(0.25, 0.5 * f))

    def check_signal(self, signal: dict, portfolio_state: dict, market_meta: dict) -> tuple[bool, str]:
        if portfolio_state.get("daily_pnl", 0.0) <= self.limits.daily_stop:
            return False, "daily_stop"
        if portfolio_state.get("drawdown", 0.0) <= self.limits.max_drawdown:
            return False, "max_drawdown"

        market_id = signal["market_id"]
        new_market_exposure = abs(portfolio_state.get("market_exposure", {}).get(market_id, 0.0) + signal["size"])
        if new_market_exposure > self.limits.max_market_exposure:
            return False, "market_exposure_limit"

        vol = market_meta.get("volume_24h", 0.0)
        if vol > 0 and signal["size"] > self.limits.max_order_pct_volume * vol:
            return False, "liquidity_limit"

        return True, "ok"

    def size_from_edge(self, edge: float, variance_proxy: float, bankroll: float) -> float:
        return bankroll * self._kelly_fraction(edge, variance_proxy)

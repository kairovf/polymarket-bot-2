from polymarket_system.strategies.base import Signal, Strategy


class StructuralArbitrageStrategy(Strategy):
    name = "structural_arbitrage"

    def __init__(self, min_edge: float = 0.015, size: float = 40.0):
        self.min_edge = min_edge
        self.size = size

    def generate_pair(self, yes_market: dict, no_market: dict) -> list[Signal]:
        total = yes_market["mid_price"] + no_market["mid_price"]
        if total < 1 - self.min_edge:
            return [
                Signal(self.name, yes_market["market_id"], "BUY", yes_market["best_ask"], self.size, "SIM+NÃO<1"),
                Signal(self.name, no_market["market_id"], "BUY", no_market["best_ask"], self.size, "SIM+NÃO<1"),
            ]
        if total > 1 + self.min_edge:
            return [
                Signal(self.name, yes_market["market_id"], "SELL", yes_market["best_bid"], self.size, "SIM+NÃO>1"),
                Signal(self.name, no_market["market_id"], "SELL", no_market["best_bid"], self.size, "SIM+NÃO>1"),
            ]
        return []

    def generate(self, market_state: dict, features: dict, portfolio_state: dict) -> list[Signal]:
        return []

from polymarket_system.strategies.base import Signal, Strategy


class InventoryAwareMarketMaker(Strategy):
    name = "inventory_market_maker"

    def __init__(self, base_spread: float = 0.02, inventory_skew: float = 0.015, quote_size: float = 20.0):
        self.base_spread = base_spread
        self.inventory_skew = inventory_skew
        self.quote_size = quote_size

    def generate(self, market_state: dict, features: dict, portfolio_state: dict) -> list[Signal]:
        mid = market_state["mid_price"]
        inventory = portfolio_state.get("inventory", {}).get(market_state["market_id"], 0.0)
        skew = -self.inventory_skew * inventory
        bid = max(0.01, mid - self.base_spread / 2 + skew)
        ask = min(0.99, mid + self.base_spread / 2 + skew)
        return [
            Signal(self.name, market_state["market_id"], "BUY", bid, self.quote_size, "captura de spread"),
            Signal(self.name, market_state["market_id"], "SELL", ask, self.quote_size, "captura de spread"),
        ]

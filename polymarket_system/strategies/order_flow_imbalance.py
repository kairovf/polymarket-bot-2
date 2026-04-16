from polymarket_system.strategies.base import Signal, Strategy


class OrderFlowImbalanceStrategy(Strategy):
    name = "order_flow_imbalance"

    def __init__(self, threshold: float = 0.25, size: float = 30.0):
        self.threshold = threshold
        self.size = size

    def generate(self, market_state: dict, features: dict, portfolio_state: dict) -> list[Signal]:
        imbalance = features.get("book_imbalance", 0.0)
        flow = features.get("aggressive_flow", 0.0)
        score = 0.6 * imbalance + 0.4 * flow
        mid = market_state["mid_price"]
        if score > self.threshold:
            return [Signal(self.name, market_state["market_id"], "BUY", min(0.99, mid + 0.003), self.size, "pressão compradora")] 
        if score < -self.threshold:
            return [Signal(self.name, market_state["market_id"], "SELL", max(0.01, mid - 0.003), self.size, "pressão vendedora")]
        return []

from polymarket_system.strategies.base import Signal
from polymarket_system.strategies.market_making import InventoryAwareMarketMaker
from polymarket_system.strategies.order_flow_imbalance import OrderFlowImbalanceStrategy
from polymarket_system.strategies.value_betting import ValueMispricingStrategy


class StrategyRouter:
    def __init__(self) -> None:
        self.strategies = [
            InventoryAwareMarketMaker(),
            OrderFlowImbalanceStrategy(),
            ValueMispricingStrategy(),
        ]

    def generate_all(self, market_state: dict, features: dict, portfolio_state: dict) -> list[Signal]:
        signals: list[Signal] = []
        for strategy in self.strategies:
            signals.extend(strategy.generate(market_state, features, portfolio_state))
        return signals

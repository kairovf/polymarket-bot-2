from dataclasses import dataclass


@dataclass
class Signal:
    strategy: str
    market_id: str
    side: str
    price: float
    size: float
    reason: str


class Strategy:
    name = "base"

    def generate(self, market_state: dict, features: dict, portfolio_state: dict) -> list[Signal]:
        raise NotImplementedError

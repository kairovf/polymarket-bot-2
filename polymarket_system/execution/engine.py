from datetime import datetime, UTC, timedelta
from polymarket_system.execution.client import ExecutionClient, LogicalOrder
from polymarket_system.risk.manager import RiskManager


class ExecutionEngine:
    def __init__(self, execution_client: ExecutionClient, risk_manager: RiskManager) -> None:
        self.client = execution_client
        self.risk = risk_manager
        self.open_orders: dict[str, tuple[datetime, dict]] = {}

    def submit_signals(self, signals: list, portfolio_state: dict, market_meta: dict) -> list[dict]:
        responses = []
        for signal in signals:
            signal_dict = {
                "market_id": signal.market_id,
                "side": signal.side,
                "price": signal.price,
                "size": signal.size,
            }
            ok, reason = self.risk.check_signal(signal_dict, portfolio_state, market_meta)
            if not ok:
                continue
            response = self.client.place_order(
                LogicalOrder(
                    market_id=signal.market_id,
                    side=signal.side,
                    price=signal.price,
                    size=signal.size,
                )
            )
            order_id = response.get("orderID", "")
            if order_id:
                self.open_orders[order_id] = (datetime.now(UTC), signal_dict)
            responses.append(response)
        return responses

    def cancel_stale_orders(self, max_age_seconds: int = 45) -> list[dict]:
        cancelled = []
        now = datetime.now(UTC)
        for order_id, (created_at, _) in list(self.open_orders.items()):
            if now - created_at > timedelta(seconds=max_age_seconds):
                cancelled.append(self.client.cancel_order(order_id))
                self.open_orders.pop(order_id, None)
        return cancelled

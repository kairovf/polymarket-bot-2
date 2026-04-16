from dataclasses import dataclass
import logging
from typing import Any

from py_clob_client.client import ClobClient

from polymarket_system.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class LogicalOrder:
    market_id: str
    side: str
    price: float
    size: float
    tif: str = "GTC"


class ExecutionClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = ClobClient(
            host=settings.polymarket_host,
            key=settings.private_key,
            chain_id=settings.chain_id,
            signature_type=0,
            funder=settings.proxy_address or None,
        )
        if settings.api_key and settings.api_secret and settings.passphrase:
            self.client.set_api_creds(
                {
                    "key": settings.api_key,
                    "secret": settings.api_secret,
                    "passphrase": settings.passphrase,
                }
            )

    def place_order(self, order: LogicalOrder) -> dict[str, Any]:
        payload = {
            "token_id": order.market_id,
            "price": order.price,
            "size": order.size,
            "side": order.side,
            "time_in_force": order.tif,
        }
        logger.info("Enviando ordem", extra=payload)
        return self.client.create_and_post_order(payload)

    def cancel_order(self, order_id: str) -> dict[str, Any]:
        return self.client.cancel(order_id)

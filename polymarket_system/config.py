from functools import lru_cache
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os


class Settings(BaseModel):
    # CLOB / trading HTTP
    polymarket_host: str = Field(default="https://clob.polymarket.com")
    chain_id: int = 137
    private_key: str = ""
    proxy_address: str = ""
    api_key: str = ""
    api_secret: str = ""
    passphrase: str = ""

    # Gamma & Data APIs
    polymarket_gamma_host: str = Field(default="https://gamma-api.polymarket.com")
    polymarket_data_host: str = Field(default="https://data-api.polymarket.com")

    # Infra de rede
    http_timeout_seconds: float = 10.0
    http_max_retries: int = 3
    http_backoff_base: float = 0.5

    # Banco / risco / outros
    database_url: str = "sqlite:///polymarket_trader.db"
    max_markets: int = 1500
    risk_daily_stop: float = -500
    risk_max_drawdown: float = -2000
    binance_price_feed_url: str = "wss://fstream.binance.com/ws/btcusdt@bookTicker"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv()
    return Settings(
        polymarket_host=os.getenv("POLYMARKET_HOST", "https://clob.polymarket.com"),
        chain_id=int(os.getenv("POLYMARKET_CHAIN_ID", "137")),
        private_key=os.getenv("POLYMARKET_PRIVATE_KEY", ""),
        proxy_address=os.getenv("POLYMARKET_PROXY_ADDRESS", ""),
        api_key=os.getenv("POLYMARKET_API_KEY", ""),
        api_secret=os.getenv("POLYMARKET_API_SECRET", ""),
        passphrase=os.getenv("POLYMARKET_PASSPHRASE", ""),

        polymarket_gamma_host=os.getenv(
            "POLYMARKET_GAMMA_HOST", "https://gamma-api.polymarket.com"
        ),
        polymarket_data_host=os.getenv(
            "POLYMARKET_DATA_HOST", "https://data-api.polymarket.com"
        ),

        http_timeout_seconds=float(os.getenv("HTTP_TIMEOUT_SECONDS", "10")),
        http_max_retries=int(os.getenv("HTTP_MAX_RETRIES", "3")),
        http_backoff_base=float(os.getenv("HTTP_BACKOFF_BASE", "0.5")),

        database_url=os.getenv("DATABASE_URL", "sqlite:///polymarket_trader.db"),
        max_markets=int(os.getenv("MAX_MARKETS", "1500")),
        risk_daily_stop=float(os.getenv("RISK_DAILY_STOP", "-500")),
        risk_max_drawdown=float(os.getenv("RISK_MAX_DRAWDOWN", "-2000")),
        binance_price_feed_url=os.getenv(
            "BINANCE_PRICE_FEED_URL",
            "wss://fstream.binance.com/ws/btcusdt@bookTicker",
        ),
    )

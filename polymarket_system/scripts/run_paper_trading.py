import asyncio
from polymarket_system.data_feed.market_feed import MarketDataFeed


async def main() -> None:
    feed = MarketDataFeed()
    channels = [{"type": "market", "assets_ids": []}]
    async for msg in feed.stream_messages(channels):
        print("paper-feed", msg)


if __name__ == "__main__":
    asyncio.run(main())

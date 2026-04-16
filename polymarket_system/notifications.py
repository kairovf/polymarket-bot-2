# polymarket_system/notifications.py

import aiohttp


async def send_slack(webhook_url: str, text: str) -> None:
    if not webhook_url:
        return
    async with aiohttp.ClientSession() as session:
        await session.post(webhook_url, json={"text": text}, timeout=10)

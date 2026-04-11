import aiohttp
from app.config import TON_API

async def get_balance(address):

    url = f"{TON_API}/accounts/{address}"

    async with aiohttp.ClientSession() as s:
        async with s.get(url) as r:
            data = await r.json()

            balance = data.get("balance", 0) / 1e9

            return f"💰 Balance: {balance} TON"
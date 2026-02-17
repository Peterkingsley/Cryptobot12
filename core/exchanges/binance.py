import httpx
from decimal import Decimal

class BinanceAdapter:
    BASE_URL = "https://fapi.binance.com"

    async def get_mark_price(self, pair: str) -> Decimal:
        url = f"{self.BASE_URL}/fapi/v1/premiumIndex?symbol={pair.upper()}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            return Decimal(data['markPrice'])

    async def get_24h_stats(self, pair: str):
        url = f"{self.BASE_URL}/fapi/v1/ticker/24hr?symbol={pair.upper()}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()

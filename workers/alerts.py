import asyncio
import json
import logging
import websockets
import httpx
from telegram import Bot
import os
from dotenv import load_dotenv
from core.database import AsyncSessionLocal
from core.models import Group
from sqlalchemy.future import select

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
bot = Bot(token=TELEGRAM_BOT_TOKEN)

async def handle_liquidation(data):
    liqc = data['o']
    pair = liqc['s']
    side = liqc['S']
    quantity = float(liqc['q'])
    price = float(liqc['p'])
    usd_size = quantity * price

    if usd_size < 500000:
        return

    direction = "SHORT" if side == "BUY" else "LONG"
    emoji = "🔴" if direction == "SHORT" else "🟢"

    text = f"{emoji} *LIQUIDATION*  •  {pair} PERP\n"
    text += "─────────────────────\n"
    text += f"Direction   {direction} (forced {'buy' if side == 'BUY' else 'sell'})\n"
    text += f"Size        \${usd_size:,.0f}\n"
    text += f"Price       {price:,.2f}\n"
    text += "─────────────────────\n"

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Group))
        groups = result.scalars().all()
        for group in groups:
            try:
                await bot.send_message(chat_id=group.tg_group_id, text=text, parse_mode='Markdown')
            except Exception as e:
                logger.error(f"Failed to send liq alert to {group.tg_group_id}: {e}")

async def track_liquidations():
    uri = "wss://fstream.binance.com/ws/!forceOrder@arr"
    while True:
        try:
            async with websockets.connect(uri) as websocket:
                while True:
                    message = await websocket.recv()
                    data = json.loads(message)
                    await handle_liquidation(data)
        except Exception as e:
            logger.error(f"Alerts WebSocket error: {e}. Reconnecting...")
            await asyncio.sleep(5)

async def check_funding_rates():
    url = "https://fapi.binance.com/fapi/v1/premiumIndex"
    while True:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url)
                data = response.json()
                for item in data:
                    rate = float(item['lastFundingRate'])
                    pair = item['symbol']
                    if abs(rate) >= 0.001:
                        emoji = "⚠️" if rate > 0 else "❄️"
                        text = f"📊 *FUNDING RATE ALERT*  •  {pair}\n"
                        text += "─────────────────────\n"
                        text += f"Current Rate    {rate*100:+.4f}%  {emoji}\n"
                        text += f"Annualized      {rate*3*365*100:+.2f}%\n"
                        text += "─────────────────────\n"

                        async with AsyncSessionLocal() as session:
                            result = await session.execute(select(Group))
                            groups = result.scalars().all()
                            for group in groups:
                                try:
                                    await bot.send_message(chat_id=group.tg_group_id, text=text, parse_mode='Markdown')
                                except: pass
            await asyncio.sleep(3600)
        except Exception as e:
            logger.error(f"Funding check error: {e}")
            await asyncio.sleep(60)

async def main():
    await asyncio.gather(
        track_liquidations(),
        check_funding_rates()
    )

if __name__ == "__main__":
    asyncio.run(main())

import asyncio
import json
import logging
import websockets
from decimal import Decimal
from core.database import AsyncSessionLocal
from core.models import Signal, User, Group
from core.utils import format_signal_card
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from telegram import Bot
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
bot = Bot(token=TELEGRAM_BOT_TOKEN)

def calculate_pnl(signal, exit_price):
    avg_entry = signal.entry_price_hit or signal.entry_low
    if signal.direction == 'LONG':
        return ((exit_price - avg_entry) / avg_entry) * 100
    else:
        return ((avg_entry - exit_price) / avg_entry) * 100

async def update_signal_status(signal, price, session):
    changed = False

    if signal.status == 'PENDING':
        if signal.entry_high:
            if signal.entry_low <= price <= signal.entry_high:
                signal.status = 'ACTIVE'
                signal.entry_price_hit = price
                changed = True
        else:
            if (signal.direction == 'LONG' and price <= signal.entry_low) or                (signal.direction == 'SHORT' and price >= signal.entry_low):
                signal.status = 'ACTIVE'
                signal.entry_price_hit = price
                changed = True

    elif signal.status == 'ACTIVE':
        if (signal.direction == 'LONG' and price <= signal.stop_loss) or            (signal.direction == 'SHORT' and price >= signal.stop_loss):
            signal.status = 'CLOSED_LOSS'
            signal.exit_price = price
            signal.pnl_pct = calculate_pnl(signal, price)
            changed = True

        elif (signal.direction == 'LONG' and price >= signal.tp1) or              (signal.direction == 'SHORT' and price <= signal.tp1):
             if not signal.tp1_hit:
                 signal.tp1_hit = True
                 if not signal.tp2:
                     signal.status = 'CLOSED_WIN'
                     signal.exit_price = price
                     signal.pnl_pct = calculate_pnl(signal, price)
                 changed = True

    if changed:
        await session.commit()
        logger.info(f"Signal {signal.id} updated to {signal.status}")

        # Edit Telegram message
        try:
            # We need the user and group info to format the card
            # In a real app, we'd join these in the query
            user_result = await session.execute(select(User).where(User.id == signal.user_id))
            user = user_result.scalars().first()
            group_result = await session.execute(select(Group).where(Group.id == signal.group_id))
            group = group_result.scalars().first()

            text, reply_markup = format_signal_card(signal, user)
            await bot.edit_message_text(
                chat_id=group.tg_group_id,
                message_id=signal.tg_message_id,
                text=text,
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Failed to edit message for signal {signal.id}: {e}")

async def track_prices():
    uri = "wss://fstream.binance.com/ws/!miniTicker@arr"
    while True:
        try:
            async with websockets.connect(uri) as websocket:
                while True:
                    message = await websocket.recv()
                    data = json.loads(message)
                    prices = {item['s']: Decimal(item['c']) for item in data}

                    async with AsyncSessionLocal() as session:
                        result = await session.execute(
                            select(Signal).where(Signal.status.in_(['PENDING', 'ACTIVE']))
                        )
                        active_signals = result.scalars().all()

                        for signal in active_signals:
                            pair = signal.pair.upper()
                            if pair in prices:
                                await update_signal_status(signal, prices[pair], session)
        except Exception as e:
            logger.error(f"WebSocket error: {e}. Reconnecting...")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(track_prices())

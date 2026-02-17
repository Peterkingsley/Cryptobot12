from telegram import Update
from telegram.ext import ContextTypes
from core.database import AsyncSessionLocal
from core.crud import get_or_create_user, get_or_create_group, create_signal
from core.exchanges.binance import BinanceAdapter
from core.utils import format_signal_card
import logging
from decimal import Decimal

logger = logging.getLogger(__name__)
binance = BinanceAdapter()

async def signal_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 5:
        await update.message.reply_text("Usage: /signal <pair> <dir> <entry> <sl> <tp1> [tp2] [tp3] [lev] [note]")
        return

    try:
        pair = context.args[0].upper()
        direction = context.args[1].upper()
        entry_raw = context.args[2]
        sl = Decimal(context.args[3])
        tp1 = Decimal(context.args[4])

        tp2 = Decimal(context.args[5]) if len(context.args) > 5 and context.args[5].replace('.','',1).isdigit() else None
        tp3 = Decimal(context.args[6]) if len(context.args) > 6 and context.args[6].replace('.','',1).isdigit() else None

        if '-' in entry_raw:
            entry_low, entry_high = map(Decimal, entry_raw.split('-'))
        else:
            entry_low = Decimal(entry_raw)
            entry_high = None

        if direction not in ['LONG', 'SHORT']:
            await update.message.reply_text("Direction must be LONG or SHORT.")
            return

        async with AsyncSessionLocal() as session:
            user = await get_or_create_user(session, str(update.effective_user.id), update.effective_user.username)
            group = await get_or_create_group(session, str(update.effective_chat.id), update.effective_chat.title)

            signal = await create_signal(
                session,
                group_id=group.id,
                user_id=user.id,
                pair=pair,
                direction=direction,
                entry_low=entry_low,
                entry_high=entry_high,
                stop_loss=sl,
                tp1=tp1,
                tp2=tp2,
                tp3=tp3,
                status='PENDING'
            )

            text, reply_markup = format_signal_card(signal, user)
            sent_msg = await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

            signal.tg_message_id = sent_msg.message_id
            await session.commit()

    except Exception as e:
        logger.error(f"Error creating signal: {e}")
        await update.message.reply_text(f"Error creating signal: {e}")

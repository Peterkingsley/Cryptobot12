from telegram import Update
from telegram.ext import ContextTypes
from core.exchanges.binance import BinanceAdapter
import logging

logger = logging.getLogger(__name__)
binance = BinanceAdapter()

async def price_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /p <pair> (e.g., /p BTCUSDT)")
        return

    pair = context.args[0].upper()
    if not pair.endswith("USDT") and not pair.endswith("BUSD"):
        pair += "USDT"

    try:
        price = await binance.get_mark_price(pair)
        stats = await binance.get_24h_stats(pair)

        change_24h = float(stats['priceChangePercent'])
        change_str = f"({change_24h:+.2f}%)"

        text = f"📈 *{pair}* Futures\n"
        text += f"Price: ${float(price):,.2f} {change_str}\n"
        text += f"24h Vol: ${float(stats['quoteVolume']):,.0f}"

        await update.message.reply_text(text, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"Error fetching price for {pair}: {e}")
        await update.message.reply_text(f"Error fetching price for {pair}. Make sure the pair is valid on Binance Futures.")
from core.charts import ChartRenderer

chart_renderer = ChartRenderer()

async def chart_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /c <pair> [timeframe]")
        return

    pair = context.args[0].upper()
    if not pair.endswith("USDT") and not pair.endswith("BUSD"):
        pair += "USDT"

    interval = context.args[1] if len(context.args) > 1 else '1h'

    status_msg = await update.message.reply_text(f"Generating chart for {pair}...")

    try:
        df = await chart_renderer.fetch_ohlcv(pair, interval=interval)
        buf = chart_renderer.render_chart(df, pair)

        await update.message.reply_photo(photo=buf, caption=f"Chart for {pair} ({interval})")
        await status_msg.delete()
    except Exception as e:
        logger.error(f"Error generating chart for {pair}: {e}")
        await status_msg.edit_text(f"Error generating chart for {pair}.")

import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler
from dotenv import load_dotenv
from bot.handlers import price_command, chart_command
from bot.signals import signal_command
from bot.stats import stats_command, leaderboard_command

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome to the Crypto Futures Signal Bot! Type /help for commands.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
/signal <pair> <dir> <entry> <sl> <tp1> [...] - Post a full signal card.
/sig <pair> <L/S> <entry> <sl> <tp1> - Quick shorthand signal post.
/p <pair> - Live futures price.
/c <pair> [tf] [indicators] - Generate a price chart.
/lb [tf] [pair] [dir] - Show group leaderboard.
/stats [@user] - Detailed per-caller performance breakdown.
    """
    await update.message.reply_text(help_text)

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Error: TELEGRAM_BOT_TOKEN not found in environment.")
        return

    application = ApplicationBuilder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("p", price_command))
    application.add_handler(CommandHandler("c", chart_command))
    application.add_handler(CommandHandler("signal", signal_command))
    application.add_handler(CommandHandler("sig", signal_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("lb", leaderboard_command))

    print("Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()

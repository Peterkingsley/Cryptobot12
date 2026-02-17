from telegram import Update
from telegram.ext import ContextTypes
from core.database import AsyncSessionLocal
from core.models import User, Signal
from sqlalchemy.future import select
from sqlalchemy import func
import logging

logger = logging.getLogger(__name__)

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # /stats [@username]
    target_username = context.args[0].replace('@', '') if context.args else update.effective_user.username

    async with AsyncSessionLocal() as session:
        # Find user
        result = await session.execute(select(User).where(User.username == target_username))
        user = result.scalars().first()

        if not user:
            await update.message.reply_text(f"User @{target_username} not found in database.")
            return

        # Calculate stats
        result = await session.execute(
            select(
                func.count(Signal.id).label('total'),
                func.count(Signal.id).filter(Signal.status == 'CLOSED_WIN').label('wins'),
                func.avg(Signal.pnl_pct).label('avg_pnl')
            ).where(Signal.user_id == user.id)
        )
        stats = result.one()

        text = f"📊 *TRADER STATS*  •  @{user.username}  •  All Time\n"
        text += "════════════════════════\n"
        text += f"Total Signals     {stats.total}\n"
        win_rate = (stats.wins / stats.total * 100) if stats.total > 0 else 0
        text += f"Win Rate          {win_rate:.1f}%\n"
        text += f"Avg PNL           {float(stats.avg_pnl or 0):+.2f}%\n"

        await update.message.reply_text(text, parse_mode='Markdown')

async def leaderboard_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # /lb [timeframe]
    async with AsyncSessionLocal() as session:
        # Simplified: all time group leaderboard
        # In real case, filter by group and timeframe
        result = await session.execute(
            select(
                User.username,
                func.count(Signal.id).label('total'),
                func.sum(Signal.pnl_pct).label('total_pnl')
            ).join(Signal).group_by(User.id).order_by(func.sum(Signal.pnl_pct).desc()).limit(10)
        )
        leaders = result.all()

        if not leaders:
            await update.message.reply_text("No signals recorded yet.")
            return

        text = "🏆 *LEADERBOARD*  •  All Time\n"
        text += "════════════════════════\n"
        for i, leader in enumerate(leaders, 1):
            text += f"{i}. @{leader.username} • {leader.total} sigs • {float(leader.total_pnl or 0):+.2f}%\n"

        await update.message.reply_text(text, parse_mode='Markdown')

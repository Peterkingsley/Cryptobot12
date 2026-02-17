from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def format_signal_card(signal, user):
    direction_emoji = "📈" if signal.direction == 'LONG' else "📉"
    text = f"{direction_emoji} *{signal.direction}*  •  {signal.pair}  •  #sig_{signal.id}\n"
    text += "════════════════════════\n"
    entry_str = f"{signal.entry_low:,.2f}" + (f" - {signal.entry_high:,.2f}" if signal.entry_high else "")
    text += f"Entry    {entry_str}\n"
    text += f"Stop     {signal.stop_loss:,.2f}\n"
    text += f"TP1  🎯  {signal.tp1:,.2f}\n"
    if signal.tp2: text += f"TP2  🎯  {signal.tp2:,.2f}\n"
    if signal.tp3: text += f"TP3  🎯  {signal.tp3:,.2f}\n"
    text += "════════════════════════\n"

    status_emoji = "⏳" if signal.status == 'PENDING' else "✅" if signal.status == 'ACTIVE' else "🏁"
    text += f"Caller   @{user.username}  •  Status   {status_emoji} {signal.status}\n"

    if signal.status in ['CLOSED_WIN', 'CLOSED_LOSS']:
        text += f"Exit Price: {signal.exit_price:,.2f}\n"
        text += f"Final PNL: {float(signal.pnl_pct or 0):+.2f}%\n"

    keyboard = [
        [
            InlineKeyboardButton("📊 Chart", callback_data=f"chart_{signal.id}"),
            InlineKeyboardButton("💰 PNL", callback_data=f"pnl_{signal.id}"),
            InlineKeyboardButton("🔔 Alert Me", callback_data=f"alert_{signal.id}")
        ]
    ]
    return text, InlineKeyboardMarkup(keyboard)

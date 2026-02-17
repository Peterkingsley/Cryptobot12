import unittest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from bot.handlers import price_command

class TestHandlers(unittest.IsolatedAsyncioTestCase):
    @patch('bot.handlers.binance')
    async def test_price_command(self, mock_binance):
        mock_binance.get_mark_price = AsyncMock(return_value=65000.0)
        mock_binance.get_24h_stats = AsyncMock(return_value={
            'priceChangePercent': '5.5',
            'quoteVolume': '1000000000'
        })

        update = MagicMock()
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ['BTC']

        await price_command(update, context)

        update.message.reply_text.assert_called_once()
        args, kwargs = update.message.reply_text.call_args
        self.assertIn('BTCUSDT', args[0])
        self.assertIn('65,000', args[0])

if __name__ == '__main__':
    unittest.main()

import mplfinance as mpf
import pandas as pd
import pandas_ta as ta
import httpx
from io import BytesIO

class ChartRenderer:
    BASE_URL = "https://fapi.binance.com"

    async def fetch_ohlcv(self, pair: str, interval: str = '1h', limit: int = 100):
        url = f"{self.BASE_URL}/fapi/v1/klines?symbol={pair.upper()}&interval={interval}&limit={limit}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()

            df = pd.DataFrame(data, columns=[
                'Open time', 'Open', 'High', 'Low', 'Close', 'Volume',
                'Close time', 'Quote asset volume', 'Number of trades',
                'Taker buy base asset volume', 'Taker buy quote asset volume', 'Ignore'
            ])
            df['Open time'] = pd.to_datetime(df['Open time'], unit='ms')
            df.set_index('Open time', inplace=True)
            for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
                df[col] = df[col].astype(float)
            return df

    def render_chart(self, df, pair: str, signal=None):
        buf = BytesIO()

        # Calculate indicators using pandas-ta
        df.ta.sma(length=20, append=True)
        df.ta.sma(length=50, append=True)
        df.ta.rsi(length=14, append=True)
        df.ta.macd(append=True)
        df.ta.bbands(append=True)

        apds = [
            mpf.make_addplot(df['SMA_20'], color='blue', width=0.7),
            mpf.make_addplot(df['SMA_50'], color='orange', width=0.7),
            mpf.make_addplot(df['BBU_5_2.0'], color='gray', width=0.5, linestyle='dashed'),
            mpf.make_addplot(df['BBL_5_2.0'], color='gray', width=0.5, linestyle='dashed'),
            mpf.make_addplot(df['RSI_14'], panel=1, color='purple', ylabel='RSI'),
            mpf.make_addplot(df['MACD_12_26_9'], panel=2, color='blue', ylabel='MACD'),
            mpf.make_addplot(df['MACDs_12_26_9'], panel=2, color='red'),
        ]

        hlines = []
        if signal:
            hlines = [
                dict(hlines=[float(signal.entry_low)], colors=['green'], linestyle='solid'),
                dict(hlines=[float(signal.stop_loss)], colors=['red'], linestyle='dashed'),
                dict(hlines=[float(signal.tp1)], colors=['green'], linestyle='dashed')
            ]

        mpf.plot(
            df,
            type='candle',
            style='charles',
            title=f"{pair} {len(df)} candles",
            ylabel='Price',
            volume=True,
            addplot=apds,
            hlines=hlines if signal else None,
            savefig=buf,
            format='png',
            panel_ratios=(6,2,2)
        )
        buf.seek(0)
        return buf

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

# === Configuration ===
SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT",
    "DOGEUSDT", "SOLUSDT", "AVAXUSDT", "DOTUSDT", "LTCUSDT"
]
INTERVAL = "1h"
YEARS = 6  # Change as needed
RATE_LIMIT_DELAY = 1.2  # seconds between requests

def fetch_historical_klines(symbol, interval, years):
    end = datetime.now()
    start = end - timedelta(days=years * 365)
    print(f"\n📅 Fetching {symbol} {interval} data from {start.date()} to {end.date()}...")

    url = "https://api.binance.com/api/v3/klines"
    limit = 1000
    df = pd.DataFrame()

    while start < end:
        params = {
            "symbol": symbol,
            "interval": interval,
            "startTime": int(start.timestamp() * 1000),
            "limit": limit
        }

        try:
            response = requests.get(url, params=params)
            if response.status_code == 429:
                print("⏳ Rate limit hit. Sleeping 60 seconds...")
                time.sleep(60)
                continue
            elif response.status_code == 418:
                print("🚫 IP banned. Exiting.")
                break

            response.raise_for_status()
            data = response.json()
            if not data:
                print("✅ All data fetched.")
                break

            temp_df = pd.DataFrame(data, columns=[
                "open_time", "open", "high", "low", "close", "volume",
                "close_time", "quote_asset_volume", "number_of_trades",
                "taker_buy_base", "taker_buy_quote", "ignore"
            ])
            temp_df["open_time"] = pd.to_datetime(temp_df["open_time"], unit="ms")
            temp_df["close_time"] = pd.to_datetime(temp_df["close_time"], unit="ms")

            df = pd.concat([df, temp_df], ignore_index=True)

            last_time = int(data[-1][0])
            start = datetime.fromtimestamp((last_time + 1) / 1000)

            print(f"📈 {symbol}: {len(df)} rows so far. Next start: {start}")
            time.sleep(RATE_LIMIT_DELAY)

        except requests.RequestException as e:
            print(f"❌ Request error: {e}")
            time.sleep(10)

    df.drop_duplicates(subset=["open_time"], inplace=True)
    df.sort_values("open_time", inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df

def save_data(df, symbol, interval, years):
    df = df[["open_time", "open", "high", "low", "close", "volume"]].copy()
    df.columns = ["Date", "Open", "High", "Low", "Close", "Volume"]
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    filename = f"{symbol}_{interval}_{years}Years.xlsx"
    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw", filename)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_excel(output_path, index=False)
    print(f"✅ Saved: {os.path.abspath(output_path)}")

# === Run for all symbols ===
if __name__ == "__main__":
    print("📥 Binance Hourly Data Downloader")

    for symbol in SYMBOLS:
        df = fetch_historical_klines(symbol, INTERVAL, YEARS)
        if not df.empty:
            save_data(df, symbol, INTERVAL, YEARS)
        else:
            print(f"⚠️ No data retrieved for {symbol}.")

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

def fetch_historical_klines(symbol="BTCUSDT", interval="1d", years=5):
    end = datetime.now()
    start = end - timedelta(days=years * 365)
    print(f"📅 Fetching {symbol} {interval} data from {start.date()} to {end.date()}...")

    url = "https://api.binance.com/api/v3/klines"
    limit = 1000
    df = pd.DataFrame()

    while start < end:
        params = {
            "symbol": symbol.upper(),
            "interval": interval,
            "startTime": int(start.timestamp() * 1000),
            "limit": limit
        }

        try:
            response = requests.get(url, params=params)

            if response.status_code == 429:
                print("⏳ Rate limit exceeded. Sleeping 60 seconds...")
                time.sleep(60)
                continue
            elif response.status_code == 418:
                print("🚫 IP banned temporarily. Exiting.")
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

            temp_df["open_time"] = pd.to_datetime(temp_df["open_time"], unit='ms')
            temp_df["close_time"] = pd.to_datetime(temp_df["close_time"], unit='ms')

            df = pd.concat([df, temp_df], ignore_index=True)

            # Advance start to next candle (last_time + 1ms)
            last_time = int(data[-1][0])
            start = datetime.fromtimestamp((last_time + 1) / 1000)

            print(f"📈 Downloaded: {len(df)} rows so far. Next start: {start.date()}")
            time.sleep(0.3)  # respectful pacing

        except requests.RequestException as e:
            print(f"❌ Request error: {e}")
            time.sleep(10)

    # Remove duplicates just in case
    df.drop_duplicates(subset=["open_time"], inplace=True)
    df.sort_values("open_time", inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


def save_data(df, symbol, interval, years):
    df = df[["open_time", "open", "high", "low", "close", "volume"]].copy()
    df.columns = ["Date", "Open", "High", "Low", "Close", "Volume"]

    # Convert to float
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    filename = f"{symbol.upper()}_{interval}_{years}Years.xlsx"
    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw", filename)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_excel(output_path, index=False)

    print(f"✅ Data saved to: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    print("📥 Binance Kline Downloader")
    symbol = input("Enter the coin symbol (e.g. BTCUSDT): ").strip().upper()
    interval = input("Enter the time interval (e.g. 1d, 1h, 15m): ").strip()
    years = input("Enter the number of years to download (e.g. 5): ").strip()

    try:
        years = int(years)
        df = fetch_historical_klines(symbol=symbol, interval=interval, years=years)
        if not df.empty:
            save_data(df, symbol, interval, years)
        else:
            print("⚠️ No data retrieved. Please check the symbol and interval.")
    except ValueError:
        print("❌ Invalid number of years. Please enter a numeric value.")

"""Download public OHLCV candles using CCXT; no credentials are needed."""
import argparse
from pathlib import Path
import time
import ccxt
import pandas as pd

DATA_DIR = Path("data/historical")


def fetch_ohlcv(symbol: str, timeframe: str = "1h", days: int = 180,
                exchange_id: str = "binance") -> pd.DataFrame:
    if days < 2:
        raise ValueError("days must be at least 2")
    exchange_class = getattr(ccxt, exchange_id)
    exchange = exchange_class({"enableRateLimit": True})
    since = exchange.parse8601((pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)).isoformat())
    rows, cursor = [], since
    limit = 1000
    while cursor < exchange.milliseconds():
        batch = exchange.fetch_ohlcv(symbol, timeframe=timeframe, since=cursor, limit=limit)
        if not batch:
            break
        rows.extend(batch)
        next_cursor = batch[-1][0] + 1
        if next_cursor <= cursor:
            break
        cursor = next_cursor
        if len(batch) < limit:
            break
        time.sleep(exchange.rateLimit / 1000)
    if not rows:
        raise RuntimeError(f"No OHLCV data returned for {symbol}")
    df = pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.drop_duplicates("timestamp").set_index("timestamp").sort_index()
    return df.astype(float)


def save_candles(df: pd.DataFrame, symbol: str, timeframe: str) -> Path:
    safe_symbol = symbol.replace("/", "_")
    path = DATA_DIR / f"{safe_symbol}_{timeframe}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index_label="timestamp")
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbols", nargs="+", default=["BTC/USDT", "ETH/USDT"])
    parser.add_argument("--timeframe", default="1h")
    parser.add_argument("--days", type=int, default=180)
    args = parser.parse_args()
    for symbol in args.symbols:
        df = fetch_ohlcv(symbol, args.timeframe, args.days)
        print(f"Saved {len(df)} candles to {save_candles(df, symbol, args.timeframe)}")


if __name__ == "__main__":
    main()

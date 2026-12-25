"""Technical indicators used by the research strategy."""
import numpy as np
import pandas as pd


def add_indicators(
    candles: pd.DataFrame,
    fast_ema: int = 20,
    slow_ema: int = 50,
    rsi_period: int = 14,
    momentum_period: int = 12,
    volatility_period: int = 20,
) -> pd.DataFrame:
    required = {"open", "high", "low", "close", "volume"}
    missing = required.difference(candles.columns)
    if missing:
        raise ValueError(f"Missing candle columns: {sorted(missing)}")
    if fast_ema <= 0 or slow_ema <= fast_ema:
        raise ValueError("EMA periods must satisfy 0 < fast_ema < slow_ema")

    df = candles.copy().sort_index()
    close = pd.to_numeric(df["close"], errors="coerce")
    df["ema_fast"] = close.ewm(span=fast_ema, adjust=False).mean()
    df["ema_slow"] = close.ewm(span=slow_ema, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / rsi_period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / rsi_period, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    df["rsi"] = (100 - (100 / (1 + rs))).fillna(50)

    df["momentum"] = close.pct_change(momentum_period)
    returns = close.pct_change()
    df["volatility"] = returns.rolling(volatility_period).std() * np.sqrt(24 * 365)
    df["trend_up"] = (df["ema_fast"] > df["ema_slow"]).astype(int)
    return df

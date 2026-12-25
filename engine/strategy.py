"""Signal generation for a long/flat research strategy."""
import pandas as pd
from engine.indicators import add_indicators
from engine.factor_engine import add_factor_score


def generate_signals(
    candles: pd.DataFrame,
    fast_ema: int = 20,
    slow_ema: int = 50,
    entry_score: float = 0.60,
    exit_score: float = 0.35,
) -> pd.DataFrame:
    if not 0 <= exit_score < entry_score <= 1:
        raise ValueError("Require 0 <= exit_score < entry_score <= 1")
    df = add_indicators(candles, fast_ema=fast_ema, slow_ema=slow_ema)
    df = add_factor_score(df)
    df["signal"] = 0
    df.loc[df["factor_score"] >= entry_score, "signal"] = 1
    df.loc[(df["factor_score"] <= exit_score) | (df["ema_fast"] <= df["ema_slow"]), "signal"] = -1
    return df

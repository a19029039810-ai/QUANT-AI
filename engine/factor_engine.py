"""Transparent multi-factor scoring; not a predictive AI model."""
import pandas as pd


def add_factor_score(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    # Factors are bounded to [0, 1]. Missing warm-up values contribute neutral 0.5.
    trend = (out["ema_fast"] > out["ema_slow"]).astype(float)
    momentum = (0.5 + out["momentum"].fillna(0).clip(-0.10, 0.10) / 0.20).clip(0, 1)
    rsi_quality = (1 - (out["rsi"].fillna(50) - 55).abs() / 55).clip(0, 1)
    volatility_quality = (1 - out["volatility"].replace([float("inf"), -float("inf")], pd.NA)
                          .fillna(0.5).clip(0, 2) / 2).clip(0, 1)
    out["factor_score"] = (
        0.40 * trend + 0.30 * momentum + 0.20 * rsi_quality + 0.10 * volatility_quality
    )
    return out

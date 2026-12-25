import pandas as pd
import pytest
from engine.risk_manager import calculate_position_units
from engine.paper_trader import PaperAccount, simulated_buy, simulated_sell
from engine.indicators import add_indicators
from engine.strategy import generate_signals


def sample_candles(n=120):
    idx = pd.date_range("2024-01-01", periods=n, freq="h", tz="UTC")
    close = pd.Series([100 + i * 0.15 for i in range(n)], index=idx)
    return pd.DataFrame({"open": close, "high": close * 1.01, "low": close * 0.99,
                         "close": close, "volume": 1000.0}, index=idx)


def test_indicators_and_signals_are_created():
    result = generate_signals(sample_candles())
    assert {"ema_fast", "ema_slow", "rsi", "factor_score", "signal"} <= set(result.columns)
    assert result["factor_score"].between(0, 1).all()


def test_position_sizing_respects_cap():
    units = calculate_position_units(10_000, 100, max_position_fraction=0.25)
    assert units * 100 <= 2_500


def test_simulated_round_trip_charges_costs():
    account = PaperAccount(cash=1_000)
    simulated_buy(account, 100, 2)
    assert account.cash < 800
    simulated_sell(account, 110)
    assert account.units == 0
    assert account.cash > 1_000


def test_invalid_risk_parameters_raise():
    with pytest.raises(ValueError):
        calculate_position_units(1000, 0)

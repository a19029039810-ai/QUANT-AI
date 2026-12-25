"""Long/flat candle backtest with next-bar execution and basic costs."""
import argparse
from pathlib import Path
import pandas as pd
from engine.strategy import generate_signals
from engine.risk_manager import calculate_position_units
from engine.paper_trader import PaperAccount, simulated_buy, simulated_sell


def run_backtest(candles: pd.DataFrame, initial_cash: float = 10_000.0,
                 risk_per_trade: float = 0.01, max_position_fraction: float = 0.25,
                 stop_loss_fraction: float = 0.03, fee_rate: float = 0.001,
                 slippage_rate: float = 0.0005) -> tuple[pd.DataFrame, dict]:
    if len(candles) < 60:
        raise ValueError("At least 60 candles are required for indicator warm-up")
    signals = generate_signals(candles)
    account = PaperAccount(cash=initial_cash)
    in_position = False
    stop_price = 0.0
    equity_rows = []

    # A signal observed at candle close is acted on at the next candle open.
    for i in range(1, len(signals)):
        row = signals.iloc[i]
        prev_signal = int(signals.iloc[i - 1]["signal"])
        open_price = float(row["open"])
        low_price = float(row["low"])
        close_price = float(row["close"])

        if in_position and low_price <= stop_price:
            simulated_sell(account, min(open_price, stop_price), fee_rate, slippage_rate)
            in_position, stop_price = False, 0.0
        elif in_position and prev_signal == -1:
            simulated_sell(account, open_price, fee_rate, slippage_rate)
            in_position, stop_price = False, 0.0
        elif not in_position and prev_signal == 1:
            units = calculate_position_units(account.cash, open_price, risk_per_trade,
                                             stop_loss_fraction, max_position_fraction)
            if units > 0:
                simulated_buy(account, open_price, units, fee_rate, slippage_rate)
                in_position = True
                stop_price = account.entry_price * (1 - stop_loss_fraction)

        equity_rows.append({"timestamp": signals.index[i], "equity": account.equity(close_price),
                            "cash": account.cash, "units": account.units,
                            "close": close_price, "factor_score": float(row["factor_score"])})

    if in_position:
        simulated_sell(account, float(signals.iloc[-1]["close"]), fee_rate, slippage_rate)
        equity_rows[-1]["equity"] = account.cash
        equity_rows[-1]["cash"] = account.cash
        equity_rows[-1]["units"] = 0.0

    curve = pd.DataFrame(equity_rows).set_index("timestamp")
    returns = curve["equity"].pct_change().dropna()
    drawdown = curve["equity"] / curve["equity"].cummax() - 1
    metrics = {
        "initial_cash": initial_cash,
        "final_equity": float(curve["equity"].iloc[-1]),
        "total_return_pct": float((curve["equity"].iloc[-1] / initial_cash - 1) * 100),
        "max_drawdown_pct": float(drawdown.min() * 100),
        "sharpe_annualized": float((returns.mean() / returns.std()) * (24 * 365) ** 0.5)
            if returns.std() and pd.notna(returns.std()) else 0.0,
        "candles": len(curve),
    }
    return curve, metrics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", default="BTC/USDT")
    parser.add_argument("--timeframe", default="1h")
    parser.add_argument("--days", type=int, default=180)
    args = parser.parse_args()
    path = Path("data/historical") / f"{args.symbol.replace('/', '_')}_{args.timeframe}.csv"
    if not path.exists():
        from engine.data_loader import fetch_ohlcv, save_candles
        save_candles(fetch_ohlcv(args.symbol, args.timeframe, args.days), args.symbol, args.timeframe)
    candles = pd.read_csv(path, index_col="timestamp", parse_dates=True)
    curve, metrics = run_backtest(candles)
    print(pd.Series(metrics).to_string())
    curve.to_csv("data/processed/backtest_equity.csv")


if __name__ == "__main__":
    main()

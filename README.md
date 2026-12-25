# QUANT AI

A research-first cryptocurrency market analysis and paper-trading project.

> **Safety boundary:** this initial release is for public market-data research, historical backtesting, and simulated trading only. It does not connect exchange credentials, submit orders, use leverage, or manage real funds.

## First release

- Public OHLCV candles for BTC/USDT and ETH/USDT via CCXT (Binance public market data).
- Trend/momentum/RSI/volatility indicators and a transparent multi-factor score.
- Long/flat backtest with next-candle execution, fees, slippage, and position sizing.
- Streamlit dashboard and unit tests.

## Setup

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Download public market data

```bash
python -m engine.data_loader --symbols BTC/USDT ETH/USDT --timeframe 1h --days 180
```

This uses public candle endpoints only; no API key is required. Respect exchange rate limits and terms.

## Run a backtest

```bash
python -m backtest.backtest_engine --symbol BTC/USDT --timeframe 1h --days 180
```

## Launch dashboard

```bash
streamlit run dashboard/app.py
```

## Run tests

```bash
pytest -q
```

## Project layout

- `config/settings.yaml`: strategy and simulation defaults
- `engine/data_loader.py`: public OHLCV download and CSV storage
- `engine/indicators.py`: technical indicators
- `engine/factor_engine.py`: explainable multi-factor score
- `engine/strategy.py`: signal generation
- `engine/risk_manager.py`: simulation position sizing
- `engine/paper_trader.py`: simulated execution helpers
- `backtest/backtest_engine.py`: historical simulation
- `dashboard/app.py`: interactive research dashboard
- `tests/`: core behavior tests

## Important limitations

Backtests are not forecasts. Results depend on data quality, fees, slippage, parameter choices, and market regime. The first version is long/flat rather than leveraged derivatives; it does not model funding, liquidation, borrow costs, or exchange execution failures. Do not treat simulated performance as evidence of future returns.

"""Streamlit research dashboard for local historical data."""
from pathlib import Path
import pandas as pd
import streamlit as st
from backtest.backtest_engine import run_backtest
from engine.data_loader import fetch_ohlcv, save_candles

st.set_page_config(page_title="QUANT AI", page_icon="📈", layout="wide")
st.title("QUANT AI — Research Dashboard")
st.caption("Historical research and simulated trading only. No live orders or exchange credentials.")

symbol = st.selectbox("Trading pair", ["BTC/USDT", "ETH/USDT"])
timeframe = st.selectbox("Candle interval", ["1h", "4h", "1d"])
days = st.slider("History (days)", 30, 365, 180, 30)
path = Path("data/historical") / f"{symbol.replace('/', '_')}_{timeframe}.csv"

if st.button("Download public market data"):
    with st.spinner("Fetching public OHLCV candles..."):
        data = fetch_ohlcv(symbol, timeframe, days)
        save_candles(data, symbol, timeframe)
    st.success(f"Downloaded {len(data):,} candles.")

if path.exists():
    candles = pd.read_csv(path, index_col="timestamp", parse_dates=True)
    st.write(f"Loaded {len(candles):,} candles · {candles.index.min()} to {candles.index.max()}")
    if st.button("Run historical simulation"):
        curve, metrics = run_backtest(candles)
        cols = st.columns(4)
        cols[0].metric("Final equity", f"${metrics['final_equity']:,.2f}")
        cols[1].metric("Total return", f"{metrics['total_return_pct']:.2f}%")
        cols[2].metric("Max drawdown", f"{metrics['max_drawdown_pct']:.2f}%")
        cols[3].metric("Annualized Sharpe*", f"{metrics['sharpe_annualized']:.2f}")
        st.line_chart(curve["equity"])
        st.caption("*Sharpe is a simplified estimate based on candle returns; interpret cautiously.")
else:
    st.info("Download public market data to begin.")

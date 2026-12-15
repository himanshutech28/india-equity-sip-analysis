from pathlib import Path

import pandas as pd
import yfinance as yf

folder = Path.cwd()
stocks = pd.read_csv(folder / "data" / "nifty50_constituents.csv")
stocks.columns = stocks.columns.str.strip()

symbols = stocks["Symbol"].astype("string").str.strip()
if len(stocks) != 50 or not symbols.fillna("").ne("").all() or symbols.nunique() != 50:
    raise ValueError("The constituent CSV must contain 50 rows with 50 unique symbols.")

stocks["Symbol"] = symbols
frames = []
failed = []

for number, (symbol, industry) in enumerate(
    stocks[["Symbol", "Industry"]].itertuples(index=False, name=None), start=1
):
    ticker = f"{symbol}.NS"
    history = yf.download(
        ticker,
        start="2019-12-01",
        end="2026-12-01",
        auto_adjust=True,
        multi_level_index=False,
        progress=False,
    )

    if history is None or history.empty or history["Close"].dropna().empty:
        failed.append(ticker)
        print(f"{number}/50 {ticker}: no prices downloaded")
        continue

    prices = history[["Close"]].dropna().reset_index()
    prices.columns = ["date", "adjusted_close"]
    prices["ticker"] = ticker
    prices["sector"] = industry
    frames.append(prices)

    print(f"{number}/50 {ticker}: {len(prices)} trading days")

if failed:
    raise RuntimeError("Download incomplete. Check these tickers: " + ", ".join(failed))

pd.concat(frames, ignore_index=True).to_csv(folder / "stock_prices.csv", index=False)
print("Saved stock_prices.csv for 50 stocks.")
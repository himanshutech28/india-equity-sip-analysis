from pathlib import Path

import pandas as pd

folder = Path.cwd()
prices = pd.read_csv(folder / "stock_prices.csv", parse_dates=["date"])

if prices.duplicated(["ticker", "date"]).any():
    raise ValueError("Duplicate stock dates found.")
if prices["ticker"].nunique() != 50:
    raise ValueError("Expected prices for 50 stocks.")

# Use dates present in the downloaded stock data as the coverage calendar.
calendar = pd.DatetimeIndex(prices["date"]).unique().sort_values()

# Prepare the dates for each period, including the previous year's last close.
period_dates = {}
for year in range(2020, 2027):
    dates = calendar[calendar.year == year]
    previous_year_dates = calendar[calendar.year == year - 1]

    if dates.empty or previous_year_dates.empty:
        raise ValueError(f"Missing trading dates needed for {year}.")

    period_dates[year] = previous_year_dates[-1:].append(dates)

rows = []
for ticker, stock in prices.groupby("ticker"):
    close = stock.set_index("date")["adjusted_close"].sort_index()
    sector = stock["sector"].iloc[0]

    for year, dates in period_dates.items():
        period_prices = close.reindex(dates)
        complete = period_prices.gt(0).all()

        annual_return = None
        volatility = None

        if complete:
            annual_return = period_prices.iloc[-1] / period_prices.iloc[0] - 1
            daily_returns = period_prices.pct_change(fill_method=None)
            volatility = daily_returns.std() * (252 ** 0.5)

        rows.append({
            "ticker": ticker,
            "sector": sector,
            "year": year,
            "period": "2026 YTD" if year == 2026 else str(year),
            "return": annual_return,
            "volatility": volatility,
            "coverage": "Complete" if complete else "Incomplete",
        })

summary = pd.DataFrame(rows)
summary.to_csv(folder / "stock_yearly_metrics.csv", index=False)

print(f"Saved stock_yearly_metrics.csv with {len(summary)} rows.")
print(summary.groupby(["period", "coverage"]).size().to_string())
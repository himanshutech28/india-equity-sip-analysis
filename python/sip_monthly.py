import pandas as pd

prices = pd.read_csv("nifty_tri_clean.csv", parse_dates=["date"])
prices = prices.sort_values("date")
by_month = prices.groupby(prices["date"].dt.to_period("M"))

# Buy on the first trading day and value the investment on the last.
buys = by_month.first()
closes = by_month.last()

scenarios = []
for year in range(2020, 2026):
    months = buys.index[buys.index.year >= year]
    units = (5000 / buys.loc[months, "tri"]).cumsum()

    scenarios.append(pd.DataFrame({
        "start_year": year,
        "month_end": closes.loc[months, "date"],
        "total_invested": range(5000, 5000 * (len(months) + 1), 5000),
        "simulated_value": (units * closes.loc[months, "tri"]).round(2),
    }))

history = pd.concat(scenarios, ignore_index=True)
history.to_csv("sip_monthly.csv", index=False)

print(history.groupby("start_year").tail(1).to_string(index=False))
print("\nSaved sip_monthly.csv")
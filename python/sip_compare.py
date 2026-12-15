import pandas as pd
from scipy.optimize import brentq

MONTHLY_SIP = 5000

prices = pd.read_csv("nifty_tri_clean.csv", parse_dates=["date"])
prices = prices.sort_values("date")

# Use the first trading day of each month.
monthly = prices.groupby(prices["date"].dt.to_period("M")).head(1)


def calculate_sip(start_year, comparison, end_date):
    instalments = monthly.loc[
        monthly["date"].between(f"{start_year}-01-01", end_date)
    ]
    last_price = prices.loc[prices["date"] <= end_date].iloc[-1]
    valuation_date = last_price["date"]

    amount_invested = len(instalments) * MONTHLY_SIP
    units = (MONTHLY_SIP / instalments["tri"]).sum()
    ending_value = units * last_price["tri"]

    # XIRR uses the actual dates of the payments and final value.
    first_date = instalments["date"].iloc[0]
    payment_years = (instalments["date"] - first_date).dt.days / 365
    ending_years = (valuation_date - first_date).days / 365

    def cash_flow_value(rate):
        deposits = (MONTHLY_SIP / (1 + rate) ** payment_years).sum()
        return ending_value / (1 + rate) ** ending_years - deposits

    xirr = brentq(cash_flow_value, -0.99, 10)

    return {
        "start_year": start_year,
        "comparison": comparison,
        "valuation_date": valuation_date.date(),
        "instalments": len(instalments),
        "amount_invested": amount_invested,
        "ending_value": round(ending_value, 2),
        "gain": round(ending_value - amount_invested, 2),
        "xirr": xirr,
    }


results = []
for year in range(2020, 2026):
    results.append(calculate_sip(year, "Same end date", "2026-11-30"))
    results.append(calculate_sip(year, "First 12 months", f"{year}-12-31"))

summary = pd.DataFrame(results)
summary.to_csv("sip_comparison.csv", index=False)

print(summary.to_string(index=False, formatters={"xirr": "{:.5%}".format}))
print("\nSaved sip_comparison.csv")
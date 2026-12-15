from pathlib import Path

import pandas as pd

files = sorted(Path("data").glob("nifty_tri_20??.csv"))
if len(files) != 7:
    raise ValueError(f"Expected 7 CSVs in data/, found {len(files)}.")

frames = []
for file in files:
    frame = pd.read_csv(file, encoding="utf-8-sig")
    frame.columns = frame.columns.str.strip()
    frames.append(frame[["Date", "Total Returns Index"]])

df = pd.concat(frames, ignore_index=True)
df = df.rename(columns={"Date": "date", "Total Returns Index": "tri"})

df["date"] = pd.to_datetime(df["date"], format="mixed", dayfirst=True)
df["tri"] = pd.to_numeric(
    df["tri"].astype(str).str.replace(",", "", regex=False)
)

if df[["date", "tri"]].isna().any().any() or (df["tri"] <= 0).any():
    raise ValueError("Check for missing dates or missing/non-positive TRI values.")

df = df[df["date"].between("2020-01-01", "2026-11-30")]
df = df.sort_values("date")

if df["date"].duplicated().any():
    raise ValueError("Duplicate trading dates found. Check the CSV date ranges.")

expected = pd.period_range("2020-01", "2026-11", freq="M")
missing = expected.difference(df["date"].dt.to_period("M").unique())
if len(missing):
    raise ValueError(f"Missing months: {list(missing.astype(str))}")

if df["date"].max() != pd.Timestamp("2026-11-30"):
    raise ValueError("The 30 November 2026 valuation row is missing.")

df.to_csv("nifty_tri_clean.csv", index=False)

first = df.iloc[0]
print(f"First SIP date: {first['date']:%d %b %Y}")
print(f"TRI value: {first['tri']:,.2f}")
print(f"Simulated units bought: {5000 / first['tri']:.6f}")
print(f"Checked {len(expected)} months and saved nifty_tri_clean.csv")
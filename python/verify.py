"""Recompute each portfolio balance and benchmark from the first trading dates."""
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def read_rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))

rows = read_rows("inputs/sip_monthly_benchmark.csv")
summary = read_rows("analysis/sip_benchmark_summary.csv")
assert len(rows) == 318 and len(summary) == 6
for item in summary:
    year = item["start_year"]
    history = sorted((r for r in rows if r["start_year"] == year), key=lambda r:r["month_end"])
    dates = []
    for row in history:
        end = date.fromisoformat(row["month_end"])
        dates.append(date.fromisoformat(row["instalment_date"]))
        assert dates[-1] <= end and dates[-1].month == end.month
        assert int(row["total_invested"]) == 5000 * len(dates)
        benchmark = sum(5000 * 1.07 ** ((end - day).days / 365) for day in dates)
        assert abs(benchmark - float(row["benchmark_value"])) < 0.011
        assert abs(float(row["simulated_value"]) - benchmark - float(row["sip_minus_benchmark"])) < 0.02
    rate = float(item["sip_xirr"])
    future_value = sum(5000 * (1 + rate) ** ((end - day).days / 365) for day in dates)
    assert abs(future_value - float(history[-1]["simulated_value"])) < 0.1
    assert len(history) == int(item["months_total"])
    print(year, len(history), "months", f"{rate:.2%}", "verified")

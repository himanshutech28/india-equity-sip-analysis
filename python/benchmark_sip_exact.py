import argparse
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

RATE = 0.07
INSTALMENT = 5000
BASIS = "actual instalment dates supplied"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main(input_dir, output_dir):
    prices_by_month = defaultdict(list)
    for row in sorted(read_csv(input_dir / "nifty_tri_clean.csv"), key=lambda row: row["date"]):
        prices_by_month[row["date"][:7]].append(
            (date.fromisoformat(row["date"]), float(row["tri"]))
        )

    scenarios = defaultdict(list)
    for row in read_csv(input_dir / "sip_monthly.csv"):
        scenarios[int(row["start_year"])].append(row)
    comparisons = {
        int(row["start_year"]): row
        for row in read_csv(input_dir / "sip_comparison.csv")
        if row["comparison"] == "Same end date"
    }

    instalment_rows, monthly_rows, summary_rows = [], [], []
    for year, rows in sorted(scenarios.items()):
        pay_dates = []
        units = 0.0
        scenario_results = []
        for row in sorted(rows, key=lambda row: row["month_end"]):
            month_end = date.fromisoformat(row["month_end"])
            month_prices = prices_by_month[row["month_end"][:7]]
            pay_date, entry_tri = month_prices[0]
            last_date, exit_tri = month_prices[-1]
            if month_end != last_date:
                raise ValueError(f"Month-end mismatch for {year}, {month_end}")
            pay_dates.append(pay_date)
            units += INSTALMENT / entry_tri
            invested = int(row["total_invested"])
            sip_value = float(row["simulated_value"])
            if invested != INSTALMENT * len(pay_dates) or abs(round(units * exit_tri, 2) - sip_value) > 0.011:
                raise ValueError(f"SIP cash flows or value do not match for {year}, {month_end}")

            benchmark = round(sum(
                INSTALMENT * (1 + RATE) ** ((month_end - payment).days / 365)
                for payment in pay_dates
            ), 2)
            gap = round(sip_value - benchmark, 2)
            instalment_rows.append({
                "start_year": year, "month_end": month_end, "instalment_date": pay_date,
            })
            scenario_results.append({
                "start_year": year, "month_end": month_end, "total_invested": invested,
                "simulated_value": f"{sip_value:.2f}", "benchmark_value": f"{benchmark:.2f}",
                "sip_minus_benchmark": f"{gap:.2f}", "instalment_date": pay_date,
            })

        last = scenario_results[-1]
        reference = comparisons[year]
        if int(reference["instalments"]) != len(pay_dates) or float(reference["ending_value"]) != float(last["simulated_value"]):
            raise ValueError(f"Ending result mismatch for {year}")
        xirr = float(reference["xirr"])
        summary_rows.append({
            "start_year": year,
            "instalments": len(pay_dates),
            "amount_invested": last["total_invested"],
            "sip_ending_value": last["simulated_value"],
            "benchmark_ending_value": last["benchmark_value"],
            "sip_minus_benchmark": last["sip_minus_benchmark"],
            "sip_xirr": xirr,
            "benchmark_rate": RATE,
            "excess_return_pp": round((xirr - RATE) * 100, 2),
            "months_total": len(pay_dates),
            "months_sip_behind_benchmark": sum(float(row["sip_minus_benchmark"]) < 0 for row in scenario_results),
            "instalment_basis": BASIS,
        })
        monthly_rows.extend(scenario_results)

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "instalment_dates.csv", instalment_rows)
    write_csv(output_dir / "sip_monthly_benchmark.csv", monthly_rows)
    write_csv(output_dir / "sip_benchmark_summary.csv", summary_rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rebuild the SIP benchmark using actual instalment dates.")
    parser.add_argument("--input-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    main(args.input_dir, args.output_dir or args.input_dir)

